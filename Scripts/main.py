#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import argparse
import importlib
from pathlib import Path

# Configuración de rutas
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DICT_FILE = DATA_DIR / "diccionario_maestro.json"

def cargar_diccionario():
    """Carga el diccionario maestro unificado en memoria."""
    if not DICT_FILE.exists():
        print("❌ Error: No se encontró 'diccionario_maestro.json'.")
        print("💡 Solución: Ejecuta primero 'python 00_preparar_diccionarios.py'")
        sys.exit(1)
        
    try:
        with open(DICT_FILE, mode='r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error al leer el diccionario: {e}")
        sys.exit(1)

def traducir_texto(texto, idioma, master_dict):
    """
    Carga dinámicamente los módulos del idioma solicitado y ejecuta el pipeline.
    """
    idioma = idioma.lower()
    if idioma not string in ['en', 'fr', 'ro']:
        print(f"❌ Idioma no soportado: {idioma}. Usa 'en', 'fr' o 'ro'.")
        sys.exit(1)

    try:
        # Importación dinámica de los scripts numerados
        modulo_procesamiento = importlib.import_module(f"01_procesar_texto_{idioma}")
        modulo_traduccion = importlib.import_module(f"02_traductor_core_{idioma}")
        
        # Enrutamiento de las funciones específicas por idioma
        if idioma == 'en':
            tokens = modulo_procesamiento.procesar_texto_ingles(texto)
            traduccion = modulo_traduccion.motor_traduccion_ingles(tokens, master_dict)
            
        elif idioma == 'fr':
            tokens = modulo_procesamiento.procesar_texto_frances(texto)
            traduccion = modulo_traduccion.motor_traduccion_frances(tokens, master_dict)
            
        elif idioma == 'ro':
            tokens = modulo_procesamiento.procesar_texto_rumano(texto)
            traduccion = modulo_traduccion.motor_traduccion_rumano(tokens, master_dict)
            
        return traduccion
        
    except ImportError as e:
        print(f"❌ Error al cargar los módulos para '{idioma}': {e}")
        print("Asegúrate de que los scripts 01 y 02 existen en el mismo directorio.")
        sys.exit(1)

def main():
    # Configurar los argumentos de la terminal
    parser = argparse.ArgumentParser(description="Traductor Híbrido por Reglas y Coloquialismos")
    
    # Grupo principal: traducir texto directamente
    parser.add_argument('-t', '--texto', type=str, help="Texto original a traducir")
    parser.add_argument('-i', '--idioma', type=str, choices=['en', 'fr', 'ro'], help="Idioma de origen (en, fr, ro)")
    
    # Grupo secundario: ejecutar la evaluación general
    parser.add_argument('--evaluar', action='store_true', help="Ejecuta el script de evaluación de métricas")
    
    args = parser.parse_args()

    # MODO 1: Ejecutar la evaluación de prueba (Llama al script 03)
    if args.evaluar:
        print("🚀 Iniciando modo de evaluación de métricas...")
        try:
            modulo_evaluacion = importlib.import_module("03_evaluacion_metricas")
            # Aquí podrías cargar un JSON de prueba real y pasárselo, 
            # por ahora corremos el bloque interno de prueba de ese script
            if hasattr(modulo_evaluacion, 'datos_prueba'):
                modulo_evaluacion.evaluar_dataset(modulo_evaluacion.datos_prueba)
            else:
                print("El módulo de evaluación fue cargado pero ejecuta su propia prueba en el bloque main.")
        except ImportError:
            print("❌ No se encontró el script '03_evaluacion_metricas.py'")
        sys.exit(0)

    # Validación para el modo traducción
    if not args.texto or not args.idioma:
        parser.print_help()
        print("\n⚠️  Debes proveer un texto (-t) y un idioma (-i).")
        sys.exit(1)

    # MODO 2: Traducción estándar
    print(f"Cargando base de conocimiento...")
    diccionario_maestro = cargar_diccionario()
    
    print("-" * 50)
    print(f"🗣️  Original [{args.idioma.upper()}]: {args.texto}")
    print("-" * 50)
    
    resultado = traducir_texto(args.texto, args.idioma, diccionario_maestro)
    
    print(f"🎯 Traducción [ES]: {resultado}")
    print("-" * 50)

if __name__ == "__main__":
    main()