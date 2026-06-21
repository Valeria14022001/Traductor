#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

# Diccionario de elisiones comunes en francés
# Mapea la consonante cortada a su palabra original teórica para búsqueda en diccionario
ELISIONES_FR = {
    "j": "je",       # j'aime -> je aime
    "m": "me",       # m'appelle -> me appelle
    "t": "te",       # t'aime -> te aime
    "s": "se",       # s'il -> se il
    "n": "ne",       # n'est -> ne est
    "l": "le",       # l'arbre -> le arbre (usamos 'le' como base genérica para artículos elididos)
    "d": "de",       # d'accord -> de accord
    "c": "ce",       # c'est -> ce est
    "ç": "ça",       # ç'a -> ça a
    "qu": "que",     # qu'il -> que il
    "jusqu": "jusque",
    "lorsqu": "lorsque",
    "puisqu": "puisque",
    "quelqu": "quelque"
}

def expandir_elisiones(texto):
    """
    Busca los apóstrofes de elisión y separa las palabras restaurando
    la palabra base. Ignora palabras que llevan apóstrofe por naturaleza
    como "aujourd'hui".
    """
    # 1. Normalizar comillas tipográficas francesas (’) al apóstrofe estándar (')
    texto = texto.replace("’", "'")
    
    # 2. Crear patrón regex dinámico basado en las llaves del diccionario
    # Busca la elisión (ej. "j"), seguida de un apóstrofe, y captura el resto de la palabra
    prefijos = '|'.join(ELISIONES_FR.keys())
    patron = re.compile(r'\b(' + prefijos + r')\'([a-zA-Zàâäéèêëîïôöùûüÿçœæ]+)', flags=re.IGNORECASE)
    
    def reemplazar(match):
        prefijo_original = match.group(1)
        palabra_conectada = match.group(2)
        expansion = ELISIONES_FR[prefijo_original.lower()]
        
        # Respetar la mayúscula inicial si es el principio de una frase (Ej: C'est -> Ce est)
        if prefijo_original[0].isupper():
            expansion = expansion.capitalize()
            
        return f"{expansion} {palabra_conectada}"

    return patron.sub(reemplazar, texto)

def separar_puntuacion(texto):
    """
    Aísla la puntuación añadiendo espacios. En francés es común que
    existan espacios antes de signos de exclamación o interrogación, 
    esta función lo normaliza.
    """
    # Insertar un espacio antes y después de los signos de puntuación comunes
    texto = re.sub(r'([?.!,¿¡:;()"\'])', r' \1 ', texto)
    # Eliminar espacios múltiples que se hayan generado (ej. por doble espaciado francés)
    texto = re.sub(r'\s+', ' ', texto)
    return texto.strip()

def procesar_texto_frances(texto_original):
    """
    Función principal que será llamada por `02_traductor_core.py`.
    Devuelve una lista estructurada (tokens) rica en contexto, 
    compatible con el motor central.
    """
    if not texto_original:
        return []
    
    # 1. Separar y expandir elisiones (l'homme -> le homme)
    texto_expandido = expandir_elisiones(texto_original)
    
    # 2. Separar la puntuación de las letras
    texto_limpio = separar_puntuacion(texto_expandido)
    
    # 3. Dividir en una lista de palabras
    tokens_crudos = texto_limpio.split(' ')
    
    # 4. Crear un objeto por cada palabra con su metadata (Mismo estándar que EN)
    tokens_procesados = []
    for token in tokens_crudos:
        if token == "":
            continue
            
        tokens_procesados.append({
            "original": token,                
            "busqueda": token.lower(),        
            "es_puntuacion": bool(re.match(r'^[?.!,¿¡:;()"\']+$', token))
        })
        
    return tokens_procesados

# =====================================================================
# Bloque de prueba local: Esto solo corre si ejecutas este script directamente.
# =====================================================================
if __name__ == "__main__":
    # Frase que prueba mayúsculas, elisiones múltiples y puntuación francesa
    frase_prueba = "C'est la vie! Je t'aime jusqu'à la lune, d'accord?"
    
    print("-" * 50)
    print(f"Frase original: {frase_prueba}")
    print("-" * 50)
    
    resultado = procesar_texto_frances(frase_prueba)
    
    print("Estructura de Tokens generada:")
    for token in resultado:
        print(f"{token}")