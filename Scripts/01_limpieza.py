import pandas as pd
import re
import os

def limpiar_texto(texto):
    """
    Estandariza una cadena de texto:
    1. Convierte a minúsculas.
    2. Elimina signos de puntuación, manteniendo solo letras (incluyendo 
       caracteres con tildes/diacríticos de ES, FR, RO) y espacios.
    3. Elimina espacios extra.
    """
    texto = str(texto).lower().strip()
    
    # Expresión regular que mantiene letras (cualquier idioma por el flag re.UNICODE) y espacios.
    # Elimina comillas, puntos, comas, signos de exclamación/interrogación, etc.
    texto = re.sub(r'[^\w\s]', '', texto, flags=re.UNICODE)
    
    # Reemplazar múltiples espacios consecutivos por un solo espacio
    texto = re.sub(r'\s+', ' ', texto).strip()
    
    return texto

def procesar_corpus(input_path, output_path):
    """
    Lee el corpus bruto, aplica la limpieza y añade los tokens 
    especiales al idioma de destino (español).
    """
    print(f"Cargando datos desde: {input_path}")
    df = pd.read_csv(input_path)
    
    print("Limpiando frases de origen...")
    df['frase_origen_limpia'] = df['frase_origen'].apply(limpiar_texto)
    
    print("Limpiando frases de destino y agregando tokens...")
    # Limpiamos el texto en español primero
    df['frase_destino_limpia'] = df['frase_destino_espanol'].apply(limpiar_texto)
    
    # Agregamos los tokens <start> y <end> rodeados de espacios
    # Esto es CRÍTICO para el modelo Teacher Forcing en Keras
    df['frase_destino_limpia'] = '<start> ' + df['frase_destino_limpia'] + ' <end>'
    
    # Seleccionamos solo las columnas útiles para el entrenamiento
    df_final = df[['idioma_origen', 'frase_origen_limpia', 'frase_destino_limpia']]
    
    # Eliminar filas vacías que pudieron generarse si había frases de solo símbolos
    df_final = df_final.dropna()
    df_final = df_final[df_final['frase_origen_limpia'] != '']
    df_final = df_final[df_final['frase_destino_limpia'] != '<start>  <end>']
    
    # Guardar el resultado
    df_final.to_csv(output_path, index=False, encoding='utf-8')
    print(f"Corpus limpio guardado en: {output_path}")
    print(f"Total de pares listos para vectorizar: {len(df_final)}")
    
    return df_final

if __name__ == "__main__":
    input_csv = os.path.join("data", "corpus_bruto.csv")
    output_csv = os.path.join("data", "corpus_limpio.csv")
    
    # Verificar que el script 00 se ejecutó primero
    if not os.path.exists(input_csv):
        print(f"ERROR: No se encontró el archivo {input_csv}.")
        print("Asegúrense de ejecutar 00_extraccion.py primero.")
    else:
        df_limpio = procesar_corpus(input_csv, output_csv)
        
        print("\nMuestra de los datos listos para Keras:")
        # Mostrar una muestra para verificar los tokens
        for index, row in df_limpio.head().iterrows():
            print(f"[{row['idioma_origen']}] Origen : {row['frase_origen_limpia']}")
            print(f"      Destino: {row['frase_destino_limpia']}\n")