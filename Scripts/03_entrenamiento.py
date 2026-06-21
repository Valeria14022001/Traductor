import numpy as np
import tensorflow as tf
from tensorflow.keras.layers import Input, Embedding, LSTM, Dense
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping
import pickle
import os

# ==========================================
# 1. CONFIGURACIÓN DE RUTAS
# ==========================================
# Si se ejecuta en Google Colab con Google Drive montado, modificar estas rutas:
# ej. DATA_DIR = "/content/drive/MyDrive/proyecto_ml/data"
DATA_DIR = "data"
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

def entrenar_modelo():
    # Verificar disponibilidad de GPU
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        print(f"GPU detectada y lista para el entrenamiento: {gpus[0]}")
    else:
        print("ADVERTENCIA: No se detectó GPU. El entrenamiento en CPU será extremadamente lento.")

    # ==========================================
    # 2. CARGA DE DATOS Y VOCABULARIOS
    # ==========================================
    print("Cargando tensores de entrenamiento...")
    encoder_input_data = np.load(os.path.join(DATA_DIR, 'encoder_input_data.npy'))
    decoder_input_data = np.load(os.path.join(DATA_DIR, 'decoder_input_data.npy'))
    decoder_target_data = np.load(os.path.join(DATA_DIR, 'decoder_target_data.npy'))

    print("Cargando objetos Tokenizer...")
    with open(os.path.join(DATA_DIR, 'tokenizer_origen.pickle'), 'rb') as f:
        tokenizer_origen = pickle.load(f)
    with open(os.path.join(DATA_DIR, 'tokenizer_destino.pickle'), 'rb') as f:
        tokenizer_destino = pickle.load(f)

    # Extraer el tamaño del vocabulario (+1 por el token de padding 0)
    vocab_size_origen = len(tokenizer_origen.word_index) + 1
    vocab_size_destino = len(tokenizer_destino.word_index) + 1

    print("\n--- RESUMEN DE DATOS ---")
    print(f"Dimensiones de entrada del Encoder: {encoder_input_data.shape}")
    print(f"Tamaño del Vocabulario Origen:      {vocab_size_origen} palabras.")
    print(f"Tamaño del Vocabulario Destino:     {vocab_size_destino} palabras.")

    # ==========================================
    # 3. HIPERPARÁMETROS DEL MODELO
    # ==========================================
    EMBEDDING_DIM = 256  # Espacio vectorial para la representación de palabras
    LATENT_DIM = 512     # Neuronas de las capas LSTM (capacidad de memoria)
    BATCH_SIZE = 64      # Cantidad de frases procesadas antes de actualizar pesos
    EPOCHS = 40          # Máximo de iteraciones sobre el dataset completo

    # ==========================================
    # 4. CONSTRUCCIÓN DE LA ARQUITECTURA
    # ==========================================
    print("\nConstruyendo la arquitectura Seq2Seq...")
    
    # --- ENCODER ---
    encoder_inputs = Input(shape=(None,), name="Entrada_Encoder")
    encoder_embedding = Embedding(vocab_size_origen, EMBEDDING_DIM, name="Embedding_Encoder")(encoder_inputs)
    encoder_lstm = LSTM(LATENT_DIM, return_state=True, name="LSTM_Encoder")
    encoder_outputs, state_h, state_c = encoder_lstm(encoder_embedding)
    encoder_states = [state_h, state_c]  # Conservamos los estados de contexto

    # --- DECODER ---
    decoder_inputs = Input(shape=(None,), name="Entrada_Decoder")
    decoder_embedding = Embedding(vocab_size_destino, EMBEDDING_DIM, name="Embedding_Decoder")(decoder_inputs)
    decoder_lstm = LSTM(LATENT_DIM, return_sequences=True, return_state=True, name="LSTM_Decoder")
    decoder_outputs, _, _ = decoder_lstm(decoder_embedding, initial_state=encoder_states)
    
    # Proyección densa sobre la distribución de probabilidad del vocabulario en español
    decoder_dense = Dense(vocab_size_destino, activation='softmax', name="Salida_Densa")
    decoder_outputs = decoder_dense(decoder_outputs)

    # --- COMPILACIÓN ---
    model = Model([encoder_inputs, decoder_inputs], decoder_outputs)
    model.compile(
        optimizer='rmsprop', 
        loss='sparse_categorical_crossentropy', 
        metrics=['accuracy']
    )
    
    model.summary()

    # ==========================================
    # 5. ESTRATEGIA DE RETENCIÓN (CALLBACKS)
    # ==========================================
    # Guarda el mejor modelo obtenido hasta el momento para evitar pérdidas por desconexión
    checkpoint_path = os.path.join(MODEL_DIR, "traductor_mejor_loss.keras")
    checkpoint = ModelCheckpoint(
        filepath=checkpoint_path,
        monitor='loss',
        save_best_only=True,
        verbose=1
    )

    # Detiene el entrenamiento si la pérdida deja de mejorar para evitar sobreajuste (overfitting)
    early_stopping = EarlyStopping(
        monitor='loss',
        patience=4,
        restore_best_weights=True,
        verbose=1
    )

    # ==========================================
    # 6. EJECUCIÓN DEL ENTRENAMIENTO
    # ==========================================
    print("\nIniciando entrenamiento del modelo...")
    historial = model.fit(
        [encoder_input_data, decoder_input_data],
        decoder_target_data,
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        callbacks=[checkpoint, early_stopping]
    )

    # Guardar modelo final estructurado
    final_model_path = os.path.join(MODEL_DIR, "traductor_final.keras")
    model.save(final_model_path)
    print(f"\nÉXITO: Modelo final guardado en '{final_model_path}'")

    # Guardar el historial numérico por si se requiere graficar curvas de pérdida
    with open(os.path.join(MODEL_DIR, 'historial.pickle'), 'wb') as f:
        pickle.dump(historial.history, f)
    print("Historial de entrenamiento exportado correctamente.")

if __name__ == "__main__":
    # Validar la existencia de los archivos del pipeline anterior
    if not os.path.exists(os.path.join(DATA_DIR, 'encoder_input_data.npy')):
        print("ERROR: Archivos vectorizados no encontrados. Ejecuten 02_vectorizacion.py primero.")
    else:
        entrenar_modelo()