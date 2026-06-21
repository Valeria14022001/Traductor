import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model, Model
from tensorflow.keras.layers import Input
import pandas as pd
import pickle
import os
import re

# ==========================================
# 1. CONFIGURACIÓN
# ==========================================
DATA_DIR = "data"
MODEL_DIR = "models"
LATENT_DIM = 512  # Debe coincidir EXACTAMENTE con el valor de 03_entrenamiento.py

def limpiar_texto_inferencia(texto):
    """Aplica la misma limpieza del paso 01 a las frases nuevas."""
    texto = str(texto).lower().strip()
    texto = re.sub(r'[^\w\s]', '', texto, flags=re.UNICODE)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def cargar_pipeline():
    """Carga los tokenizers y el modelo entrenado."""
    print("Cargando tokenizers...")
    with open(os.path.join(DATA_DIR, 'tokenizer_origen.pickle'), 'rb') as f:
        tokenizer_origen = pickle.load(f)
    with open(os.path.join(DATA_DIR, 'tokenizer_destino.pickle'), 'rb') as f:
        tokenizer_destino = pickle.load(f)
        
    print("Cargando modelo principal...")
    modelo_completo = load_model(os.path.join(MODEL_DIR, "traductor_final.keras"))
    return tokenizer_origen, tokenizer_destino, modelo_completo

def construir_modelos_inferencia(modelo_completo):
    """
    Desarma el modelo original para crear un loop iterativo.
    Se extraen las capas por el nombre asignado en el script 03.
    """
    print("Construyendo modelos de inferencia...")
    
    # --- MODELO ENCODER ---
    encoder_inputs = modelo_completo.get_layer("Entrada_Encoder").input
    _, state_h_enc, state_c_enc = modelo_completo.get_layer("LSTM_Encoder").output
    encoder_states = [state_h_enc, state_c_enc]
    modelo_encoder = Model(encoder_inputs, encoder_states)

    # --- MODELO DECODER ---
    decoder_inputs = modelo_completo.get_layer("Entrada_Decoder").input
    decoder_embedding = modelo_completo.get_layer("Embedding_Decoder")
    decoder_lstm = modelo_completo.get_layer("LSTM_Decoder")
    decoder_dense = modelo_completo.get_layer("Salida_Densa")

    # Entradas para los estados de memoria en cada paso
    decoder_state_input_h = Input(shape=(LATENT_DIM,), name="Input_State_H")
    decoder_state_input_c = Input(shape=(LATENT_DIM,), name="Input_State_C")
    decoder_states_inputs = [decoder_state_input_h, decoder_state_input_c]

    # Conectar las capas
    dec_emb2 = decoder_embedding(decoder_inputs)
    decoder_outputs2, state_h_dec2, state_c_dec2 = decoder_lstm(
        dec_emb2, initial_state=decoder_states_inputs
    )
    decoder_states2 = [state_h_dec2, state_c_dec2]
    decoder_outputs2 = decoder_dense(decoder_outputs2)

    modelo_decoder = Model(
        [decoder_inputs] + decoder_states_inputs,
        [decoder_outputs2] + decoder_states2
    )
    
    return modelo_encoder, modelo_decoder

def traducir_frase(frase_origen, tokenizer_origen, tokenizer_destino, modelo_encoder, modelo_decoder, max_len_destino=20):
    """Traduce una frase paso a paso."""
    
    # 1. Limpiar y vectorizar la entrada
    frase_limpia = limpiar_texto_inferencia(frase_origen)
    secuencia = tokenizer_origen.texts_to_sequences([frase_limpia])
    
    # Si la frase contiene palabras fuera del vocabulario, se ignoran
    if not secuencia or not secuencia[0]:
        return "[Error: Palabras desconocidas]"
        
    entrada_red = tf.keras.preprocessing.sequence.pad_sequences(secuencia, padding='post')

    # 2. Obtener el "contexto" del encoder
    estados_memoria = modelo_encoder.predict(entrada_red, verbose=0)

    # 3. Preparar la primera palabra para el decoder (el token <start>)
    target_seq = np.zeros((1, 1))
    target_seq[0, 0] = tokenizer_destino.word_index['start']

    stop_condition = False
    frase_traducida = []

    # 4. Bucle de generación palabra por palabra
    while not stop_condition:
        output_tokens, h, c = modelo_decoder.predict([target_seq] + estados_memoria, verbose=0)

        # Encontrar la palabra con mayor probabilidad
        sampled_token_index = np.argmax(output_tokens[0, -1, :])
        
        if sampled_token_index == 0:
            break
            
        # Buscar la palabra en el diccionario reverso
        sampled_word = None
        for word, index in tokenizer_destino.word_index.items():
            if sampled_token_index == index:
                sampled_word = word
                break

        # Condición de salida: encontrar <end> o alcanzar límite de palabras
        if sampled_word == 'end' or len(frase_traducida) > max_len_destino:
            stop_condition = True
        else:
            if sampled_word is not None:
                frase_traducida.append(sampled_word)

        # Preparar la palabra predicha como entrada para el siguiente ciclo
        target_seq = np.zeros((1, 1))
        target_seq[0, 0] = sampled_token_index
        # Actualizar los estados de memoria
        estados_memoria = [h, c]

    return ' '.join(frase_traducida)

def evaluar_modelo():
    """Toma una muestra del corpus, traduce y genera un reporte en CSV."""
    tokenizer_origen, tokenizer_destino, modelo_completo = cargar_pipeline()
    modelo_encoder, modelo_decoder = construir_modelos_inferencia(modelo_completo)
    
    # Cargar datos de prueba (usaremos una muestra aleatoria del corpus original)
    df_prueba = pd.read_csv(os.path.join(DATA_DIR, "corpus_bruto.csv")).sample(n=30, random_state=42)
    resultados = []

    print("\nIniciando traducción de evaluación...")
    for idx, row in df_prueba.iterrows():
        idioma = row['idioma_origen']
        origen = row['frase_origen']
        traduccion_real = row['frase_destino_espanol']
        
        traduccion_modelo = traducir_frase(
            origen, tokenizer_origen, tokenizer_destino, 
            modelo_encoder, modelo_decoder
        )
        
        print(f"[{idioma}] {origen} -> {traduccion_modelo}")
        
        resultados.append({
            "Idioma": idioma,
            "Original": origen,
            "Objetivo (Sentido)": traduccion_real,
            "Predicción Modelo": traduccion_modelo
        })

    # Exportar reporte a CSV
    df_resultados = pd.DataFrame(resultados)
    ruta_reporte = "reporte_traduccion.csv"
    df_resultados.to_csv(ruta_reporte, index=False, encoding='utf-8')
    print(f"\nReporte de evaluación exportado exitosamente a '{ruta_reporte}'.")

if __name__ == "__main__":
    try:
        evaluar_modelo()
    except Exception as e:
        print(f"Error en la inferencia: {e}")
        print("Verifica que los nombres de las capas en 03_entrenamiento.py no hayan sido modificados.")