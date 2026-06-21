#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

# Diccionario de prefijos comunes unidos por guion (cratima) en rumano
# Mapea la contracción a su forma base completa para buscar en el JSON
CRATIMAS_RO = {
    "n": "nu",         # n-am -> nu am
    "s": "se",         # s-a -> se a
    "m": "mă",         # m-a -> mă a (o îmi, pero 'mă' es una base funcional para el diccionario)
    "t": "te",         # te-ai -> te ai (normalmente 'te' ya está completo, pero t- se usa)
    "l": "îl",         # l-am -> îl am
    "i": "îi",         # i-a -> îi a
    "v": "vă",         # v-a -> vă a
    "c": "că",         # c-o -> că o
    "dintr": "dintre", # dintr-un -> dintre un
    "printr": "printre",# printr-o -> printre o
    "într": "în"       # într-un -> în un
}

def expandir_cratima(texto):
    """
    Busca los guiones que unen palabras en rumano y las separa restaurando
    la palabra base del primer bloque.
    """
    # Crear patrón regex dinámico. Incluye caracteres especiales rumanos (ăâîșț)
    prefijos = '|'.join(CRATIMAS_RO.keys())
    # Busca el prefijo, un guion, y captura la segunda palabra
    patron = re.compile(r'\b(' + prefijos + r')-([a-zA-ZăâîșțĂÂÎȘȚ]+)', flags=re.IGNORECASE)
    
    def reemplazar(match):
        prefijo_original = match.group(1)
        palabra_conectada = match.group(2)
        expansion = CRATIMAS_RO[prefijo_original.lower()]
        
        # Respetar la mayúscula inicial si es el principio de una frase
        if prefijo_original[0].isupper():
            expansion = expansion.capitalize()
            
        return f"{expansion} {palabra_conectada}"

    return patron.sub(reemplazar, texto)

def separar_puntuacion(texto):
    """
    Aísla la puntuación añadiendo espacios. Maneja la puntuación estándar.
    """
    # Insertar un espacio antes y después de los signos de puntuación comunes
    # Se añade explícitamente el guion (-) por si quedaron palabras compuestas
    # que no eran cratimas comunes, para que se analicen por separado.
    texto = re.sub(r'([?.!,¿¡:;()"\'-])', r' \1 ', texto)
    # Eliminar espacios múltiples
    texto = re.sub(r'\s+', ' ', texto)
    return texto.strip()

def procesar_texto_rumano(texto_original):
    """
    Función principal que será llamada por `02_traductor_core.py`.
    Devuelve una lista estructurada (tokens) rica en contexto, 
    compatible con el motor central.
    """
    if not texto_original:
        return []
    
    # 1. Expandir las cratimas (n-am -> nu am)
    texto_expandido = expandir_cratima(texto_original)
    
    # 2. Separar la puntuación de las letras
    texto_limpio = separar_puntuacion(texto_expandido)
    
    # 3. Dividir en una lista de palabras
    tokens_crudos = texto_limpio.split(' ')
    
    # 4. Crear un objeto por cada palabra con su metadata
    tokens_procesados = []
    for token in tokens_crudos:
        if token == "":
            continue
            
        # Regex estricto para detectar si el token es pura puntuación
        # Se verifica que no contenga letras (útil para detectar guiones sueltos)
        es_puntuacion = bool(re.match(r'^[^a-zA-ZăâîșțĂÂÎȘȚ0-9]+$', token))
            
        tokens_procesados.append({
            "original": token,                
            "busqueda": token.lower(),        
            "es_puntuacion": es_puntuacion
        })
        
    return tokens_procesados

# =====================================================================
# Bloque de prueba local: Esto solo corre si ejecutas este script directamente.
# =====================================================================
if __name__ == "__main__":
    # Frase que prueba mayúsculas, diacríticas rumanas y la cratima
    frase_prueba = "Dintr-o dată, el mi-a spus că n-are timp! Ce băiat..."
    
    print("-" * 50)
    print(f"Frase original: {frase_prueba}")
    print("-" * 50)
    
    resultado = procesar_texto_rumano(frase_prueba)
    
    print("Estructura de Tokens generada:")
    for token in resultado:
        print(f"{token}")