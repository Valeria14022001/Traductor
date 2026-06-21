import pandas as pd
import numpy as np
import pickle
import os
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences

def cargar_y_vectorizar(input_path, output_dir):
    """
    Lee el corpus limpio, genera los vocabularios, crea las secuencias
    numéricas con padding y las guarda junto con los tokenizers.
    """
    print(f"Cargando corpus limpio desde: {input_path}")
    df = pd.read_csv(input_path)
    
    # Asegurar que no existan valores nulos rezagados
    df = df.dropna().reset_index(drop=True)
    
    frases_origen = df['frase_origen_limpia'].astype(str).tolist()
    frases_destino = df['frase_destino_limpia'].astype(str).tolist()
    
    # ==========================================
    # 1. CREACIÓN DE TOKENIZERS (Vocabularios)
    # ==========================================
    print("Generando tokenizers y vocabularios...")
    
    # Tokenizer de Origen (Abarca Inglés, Francés y Rumano de forma unificada)
    tokenizer_origen = Tokenizer(filters='')
    tokenizer_origen.fit_on_texts(frases_origen)
    
    # Tokenizer de Destino (Español, mantiene los tokens especiales <start> y <end>)
    tokenizer_destino = Tokenizer(filters='')
    tokenizer_destino.fit_on_texts(frases_destino)
    
    # El tamaño del vocabulario es el número de palabras únicas + 1 (para el token de padding 0)
    vocab_size_origen = len(tokenizer_origen.word_index) + 1
    vocab_size_destino = len(tokenizer_destino.word_index) + 1
    
    # ==========================================
    # 2. CONVERSIÓN A SECUENCIAS NUMÉRICAS
    # ==========================================
    print("Convirtiendo texto a secuencias enteras...")
    secuencias_origen = tokenizer_origen.texts_to_sequences(frases_origen)
    secuencias_destino = tokenizer_destino.texts_to_sequences(frases_destino)
    
    # Calcular las longitudes máximas para el padding
    max_len_origen = max(len(s) for s in secuencias_origen)
    max_len_destino = max(len(s) for s in secuencias_destino)
    
    # ==========================================
    # 3. PREPARACIÓN PARA TEACHER FORCING
    # ==========================================
    # Para el Decoder necesitamos dos conjuntos de datos:
    #   - Entrada del Decoder: contiene el token <start> pero no el <end> (secuencia corrida a la izquierda)
    #   - Objetivo del Decoder: contiene el token <end> pero no el <start> (secuencia corrida a la derecha)
    
    decoder_input_seqs = [seq[:-1] for seq in secuencias_destino]
    decoder_target_seqs = [seq[1:] for seq in secuencias_destino]
    
    # ==========================================
    # 4. APLICACIÓN DE PADDING (Relleno de ceros)
    # ==========================================
    print("Aplicando padding a las secuencias...")
    # El encoder recibe la frase de origen completa
    encoder_input_data = pad_sequences(secuencias_origen, maxlen=max_len_origen, padding='post')
    
    # Las entradas y objetivos del decoder se rellenan con la longitud máxima del destino menos 1 (por el split)
    decoder_input_data = pad_sequences(decoder_input_seqs, maxlen=max_len_destino - 1, padding='post')
    decoder_target_data = pad_sequences(decoder_target_seqs, maxlen=max_len_destino - 1, padding='post')
    
    # ==========================================
    # 5. EXPORTACIÓN DE ARCHIVOS
    # ==========================================
    os.makedirs(output_dir, exist_ok=True)
    
    # Guardar matrices Numpy
    np.save(os.path.join(output_dir, 'encoder_input_data.npy'), encoder_input_data)
    np.save(os.path.join(output_dir, 'decoder_input_data.npy'), decoder_input_data)
    np.save(os.path.join(output_dir, 'decoder_target_data.npy'), decoder_target_data)
    
    # Guardar objetos Tokenizer utilizando pickle
    with open(os.path.join(output_dir, 'tokenizer_origen.pickle'), 'wb') as f:
        pickle.dump(tokenizer_origen, f, protocol=pickle.HIGHEST_PROTOCOL)
        
    with open(os.path.join(output_dir, 'tokenizer_destino.pickle'), 'wb') as f:
        pickle.dump(tokenizer_destino, f, protocol=pickle.HIGHEST_PROTOCOL)
        
    # Imprimir resumen de dimensiones esenciales para el Miembro 4 (Arquitectura)
    print("\n=== PROCESAMIENTO FINALIZADO CON ÉXITO ===")
    print(f"Vocabulario Origen (ENG/FRA/ROM): {vocab_size_origen} palabras.")
    print(f"Vocabulario Destino (ES):         {vocab_size_destino} palabras.")
    print(f"Longitud máxima Origen:           {max_len_origen} tokens.")
    print(f"Longitud máxima Destino:          {max_len_destino} tokens.")
    print(f"Formato de tensores guardados en el directorio: '{output_dir}/'")
    print(f"  - encoder_input_data: {encoder_input_data.shape}")
    print(f"  - decoder_input_data: {decoder_input_data.shape}")
    print(f"  - decoder_target_data: {decoder_target_data.shape}")

if __name__ == "__main__":
    input_csv = os.path.join("data", "corpus_limpio.csv")
    output_folder = "data"
    
    if not os.path.exists(input_csv):
        print(f"ERROR: No se encontró {input_csv}. Ejecuten primero 01_limpieza.py")
    else:
        cargar_y_vectorizar(input_csv, output_folder)