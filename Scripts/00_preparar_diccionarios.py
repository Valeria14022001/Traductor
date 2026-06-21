import pandas as pd
import json
import os

def procesar_archivo(ruta_archivo):
    """
    Lee un archivo CSV o JSON, limpia el texto base y lo convierte en un 
    diccionario de Python estructurado { 'origen': 'traduccion' }.
    """
    _, extension = os.path.splitext(ruta_archivo)
    
    if not os.path.exists(ruta_archivo):
        return {}

    try:
        if extension.lower() == '.csv':
            # Asumimos que el CSV no tiene encabezados o el equipo acuerda usar 
            # estrictamente dos columnas: 'origen' y 'traduccion'.
            # Pandas es excelente para mantener este catálogo limpio.
            df = pd.read_csv(ruta_archivo, names=['origen', 'traduccion'], header=0)
            
            # Limpieza básica: quitar espacios en blanco al inicio/final y pasar a minúsculas
            df['origen'] = df['origen'].astype(str).str.strip().str.lower()
            df['traduccion'] = df['traduccion'].astype(str).str.strip().str.lower()
            
            # Convertir el DataFrame a un diccionario
            return dict(zip(df['origen'], df['traduccion']))

        elif extension.lower() == '.json':
            with open(ruta_archivo, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Estandarizar las llaves y valores (limpieza de espacios y minúsculas)
            return {str(k).strip().lower(): str(v).strip().lower() for k, v in data.items()}

        else:
            print(f"⚠️ Formato no soportado en {ruta_archivo}. Usa CSV o JSON.")
            return {}
            
    except Exception as e:
        print(f"❌ Error procesando {ruta_archivo}: {e}")
        return {}

def compilar_diccionarios(idioma):
    """
    Busca los catálogos de coloquialismos y vocabulario para un idioma específico,
    sin importar si el equipo lo entregó en CSV o JSON, y genera un archivo maestro.
    """
    print(f"--- Procesando catálogos para idioma: {idioma.upper()} ---")
    
    # El script buscará en ambos formatos
    rutas_coloquialismos = [f"data/coloquialismos_{idioma}.csv", f"data/coloquialismos_{idioma}.json"]
    rutas_vocabulario = [f"data/diccionario_{idioma}.csv", f"data/diccionario_{idioma}.json"]

    dict_coloquialismos = {}
    dict_vocabulario = {}

    # Extraer coloquialismos
    for ruta in rutas_coloquialismos:
        if os.path.exists(ruta):
            print(f"Cargando coloquialismos desde: {ruta}")
            dict_coloquialismos = procesar_archivo(ruta)
            break  # Si encuentra el archivo y lo procesa, deja de buscar

    # Extraer vocabulario base
    for ruta in rutas_vocabulario:
        if os.path.exists(ruta):
            print(f"Cargando vocabulario desde: {ruta}")
            dict_vocabulario = procesar_archivo(ruta)
            break

    # Si ambos están vacíos, avisar al equipo
    if not dict_coloquialismos y not dict_vocabulario:
        print(f"⚠️ Atención: No se encontraron datos para {idioma.upper()}.\n")
        return

    # Compilar todo en un único archivo de metadata maestro para agilizar la lectura después
    directorio_salida = 'procesado'
    os.makedirs(directorio_salida, exist_ok=True)
    
    diccionario_maestro = {
        "coloquialismos": dict_coloquialismos,
        "vocabulario": dict_vocabulario
    }

    ruta_salida = os.path.join(directorio_salida, f"master_{idioma}.json")
    
    with open(ruta_salida, 'w', encoding='utf-8') as f:
        json.dump(diccionario_maestro, f, ensure_ascii=False, indent=4)
    
    print(f"✅ Archivo maestro generado con éxito: {ruta_salida}")
    print(f"   -> Coloquialismos procesados: {len(dict_coloquialismos)}")
    print(f"   -> Palabras procesadas: {len(dict_vocabulario)}\n")

if __name__ == "__main__":
    # Aseguramos que existan los directorios para evitar errores si alguien acaba de clonar el repo
    os.makedirs('data', exist_ok=True)
    
    # Lista de idiomas a procesar
    idiomas = ['en', 'fr', 'ro']
    
    print("Iniciando preparación de diccionarios...\n")
    
    for idioma in idiomas:
        compilar_diccionarios(idioma)
        
    print("🚀 Pre-procesamiento completado. Catálogos listos para el script 01_procesar_texto.py.")