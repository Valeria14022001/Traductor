#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

# Diccionario estático de contracciones comunes en inglés
CONTRACCIONES_EN = {
    "won't": "will not",
    "can't": "cannot",
    "i'm": "i am",
    "isn't": "is not",
    "aren't": "are not",
    "wasn't": "was not",
    "weren't": "were not",
    "haven't": "have not",
    "hasn't": "has not",
    "hadn't": "had not",
    "don't": "do not",
    "doesn't": "does not",
    "didn't": "did not",
    "it's": "it is",
    "that's": "that is",
    "who's": "who is",
    "what's": "what is",
    "there's": "there is",
    "he's": "he is",
    "she's": "she is",
    "they're": "they are",
    "we're": "we are",
    "you're": "you are",
    "i've": "i have",
    "you've": "you have",
    "we've": "we have",
    "they've": "they have",
    "i'll": "i will",
    "you'll": "you will",
    "he'll": "he will",
    "she'll": "she will",
    "we'll": "we will",
    "they'll": "they will",
    "i'd": "i would",
    "you'd": "you would",
    "he'd": "he would",
    "she'd": "she would",
    "we'd": "we would",
    "they'd": "they would",
    "let's": "let us"
}

def expandir_contracciones(texto):
    """
    Busca y expande las contracciones del inglés.
    Ejemplo: "I don't know" -> "I do not know"
    """
    # Crear un patrón regex para buscar cualquiera de las llaves del diccionario
    patron = re.compile(r'\b(' + '|'.join(CONTRACCIONES_EN.keys()) + r')\b', flags=re.IGNORECASE)
    
    def reemplazar(match):
        palabra_original = match.group(0)
        expansion = CONTRACCIONES_EN[palabra_original.lower()]
        # Respetar si la palabra original empezaba con mayúscula
        if palabra_original[0].isupper():
            return expansion.capitalize()
        return expansion

    return patron.sub(reemplazar, texto)

def separar_puntuacion(texto):
    """
    Aísla la puntuación añadiendo espacios. Esto evita que una palabra
    como "Hello," no se encuentre en el diccionario por culpa de la coma.
    """
    # Insertar un espacio antes y después de los signos de puntuación comunes
    texto = re.sub(r'([?.!,¿¡:;()"\'])', r' \1 ', texto)
    # Eliminar espacios múltiples que se hayan generado
    texto = re.sub(r'\s+', ' ', texto)
    return texto.strip()

def procesar_texto_ingles(texto_original):
    """
    Función principal que será llamada por `02_traductor_core.py`.
    Devuelve una lista estructurada (tokens) rica en contexto.
    """
    if not texto_original:
        return []
    
    # 1. Expandir contracciones estructurales
    texto_expandido = expandir_contracciones(texto_original)
    
    # 2. Separar la puntuación de las letras
    texto_limpio = separar_puntuacion(texto_expandido)
    
    # 3. Dividir en una lista de palabras (tokenización básica)
    tokens_crudos = texto_limpio.split(' ')
    
    # 4. Crear un objeto por cada palabra con su metadata
    tokens_procesados = []
    for token in tokens_crudos:
        if token == "": # Ignorar posibles espacios vacíos residuales
            continue
            
        tokens_procesados.append({
            "original": token,                # Se usa para reconstruir la frase al final
            "busqueda": token.lower(),        # Se usa para buscar en los archivos JSON
            "es_puntuacion": bool(re.match(r'^[?.!,¿¡:;()"\']+$', token)) # Bandera de control
        })
        
    return tokens_procesados

# =====================================================================
# Bloque de prueba local: Esto solo corre si ejecutas este script directamente.
# Si otro script hace "import 01_procesar_texto_en", esto se ignora.
# =====================================================================
if __name__ == "__main__":
    frase_prueba = "I don't believe it! It's raining cats and dogs, isn't it?"
    
    print("-" * 50)
    print(f"Frase original: {frase_prueba}")
    print("-" * 50)
    
    resultado = procesar_texto_ingles(frase_prueba)
    
    print("Estructura de Tokens generada:")
    for token in resultado:
        print(f"{token}")