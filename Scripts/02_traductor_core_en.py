#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Una lista heurística de adjetivos comunes en inglés para demostrar la regla gramatical.
# En un proyecto real, esto podría venir etiquetado desde el JSON.
ADJETIVOS_EN = {
    "red", "blue", "green", "yellow", "black", "white", "big", "small", 
    "tall", "short", "good", "bad", "beautiful", "ugly", "fast", "slow",
    "hot", "cold", "new", "old", "happy", "sad", "great", "awesome"
}

def traducir_coloquialismos(tokens, dict_coloquialismos):
    """
    Busca frases completas (coloquialismos) usando una ventana deslizante.
    Si encuentra una coincidencia, fusiona los tokens involucrados en uno solo traducido.
    """
    if not dict_coloquialismos:
        return tokens

    # Ordenar los coloquialismos por cantidad de palabras (de mayor a menor)
    # para que "it is raining cats and dogs" se detecte antes que "cats and dogs"
    coloquialismos_ordenados = sorted(
        dict_coloquialismos.keys(), 
        key=lambda x: len(x.split()), 
        reverse=True
    )
    
    tokens_resultantes = []
    i = 0
    n_tokens = len(tokens)

    while i < n_tokens:
        coincidencia_encontrada = False
        
        # Ignorar puntuación como inicio de un coloquialismo
        if tokens[i]["es_puntuacion"]:
            tokens_resultantes.append(tokens[i])
            i += 1
            continue

        # Intentar encajar los coloquialismos desde la posición actual 'i'
        for coloq in coloquialismos_ordenados:
            palabras_coloq = coloq.split()
            longitud = len(palabras_coloq)
            
            # Verificar si tenemos suficientes tokens por delante para esta frase
            if i + longitud <= n_tokens:
                # Extraer las palabras de búsqueda de los siguientes N tokens, ignorando puntuación interna si la hubiera
                ventana_tokens = [t for t in tokens[i : i + longitud] if not t["es_puntuacion"]]
                ventana_texto = " ".join([t["busqueda"] for t in ventana_tokens])
                
                if ventana_texto == coloq:
                    # ¡Bingo! Encontramos un coloquialismo. 
                    # Lo empaquetamos como un solo token ya traducido.
                    tokens_resultantes.append({
                        "original": " ".join([t["original"] for t in tokens[i : i + longitud]]),
                        "busqueda": coloq,
                        "es_puntuacion": False,
                        "traduccion": dict_coloquialismos[coloq],
                        "es_coloquialismo": True,
                        "es_adjetivo": False
                    })
                    # Saltamos todos los tokens que formaban parte de esta frase
                    i += longitud
                    coincidencia_encontrada = True
                    break
        
        if not coincidencia_encontrada:
            # Si no hubo coincidencia con ninguna frase larga, pasa el token intacto a la siguiente fase
            tokens_resultantes.append(tokens[i])
            i += 1
            
    return tokens_resultantes

def traducir_vocabulario(tokens, dict_vocabulario):
    """
    Traduce las palabras individuales que no fueron parte de un coloquialismo.
    """
    for token in tokens:
        # Si ya fue traducido por la función anterior o es puntuación, lo saltamos
        if token.get("es_coloquialismo") or token.get("es_puntuacion"):
            # Si es puntuación, su "traducción" es el mismo signo
            if token.get("es_puntuacion"):
                token["traduccion"] = token["original"]
            continue
            
        palabra_busqueda = token["busqueda"]
        
        # Traducir. Si no está en el diccionario, marcamos la original entre asteriscos para depuración.
        if palabra_busqueda in dict_vocabulario:
            token["traduccion"] = dict_vocabulario[palabra_busqueda]
        else:
            token["traduccion"] = f"*{token['original']}*"
            
        # Etiquetar si es un adjetivo conocido para la siguiente fase
        token["es_adjetivo"] = palabra_busqueda in ADJETIVOS_EN
        
    return tokens

def aplicar_gramatica_en(tokens):
    """
    Aplica reglas heurísticas. Para el inglés, invierte Adjetivo + Sustantivo.
    Ej: "blue car" (azul coche) -> "coche azul"
    """
    n_tokens = len(tokens)
    i = 0
    
    while i < n_tokens - 1:
        token_actual = tokens[i]
        token_siguiente = tokens[i+1]
        
        # Si el actual es adjetivo, el siguiente no es adjetivo ni puntuación ni coloquialismo
        if (token_actual.get("es_adjetivo") and 
            not token_siguiente.get("es_adjetivo") and 
            not token_siguiente.get("es_puntuacion") and
            not token_siguiente.get("es_coloquialismo")):
            
            # Invertir las traducciones en los tokens
            temp = token_actual["traduccion"]
            token_actual["traduccion"] = token_siguiente["traduccion"]
            token_siguiente["traduccion"] = temp
            
            # Saltamos un paso porque ya procesamos el par
            i += 2
        else:
            i += 1
            
    return tokens

def motor_traduccion_ingles(tokens_procesados, master_dict):
    """
    Orquesta el flujo de traducción exclusivo para inglés.
    """
    dict_en = master_dict.get("en", {"coloquialismos": {}, "vocabulario": {}})
    
    # 1. Resolver el contexto (Prioridad Alta)
    tokens_fase_1 = traducir_coloquialismos(tokens_procesados, dict_en["coloquialismos"])
    
    # 2. Traducir el resto (Prioridad Media)
    tokens_fase_2 = traducir_vocabulario(tokens_fase_1, dict_en["vocabulario"])
    
    # 3. Ajustar la gramática (Prioridad Baja)
    tokens_fase_3 = aplicar_gramatica_en(tokens_fase_2)
    
    # 4. Ensamblar la frase final en español
    # Añadimos un pequeño control de espacios: no poner espacio antes de un signo de puntuación final
    resultado = ""
    for token in tokens_fase_3:
        if token["es_puntuacion"] and token["busqueda"] in {".", ",", "!", "?", ":", ";"}:
            resultado = resultado.rstrip() + token["traduccion"] + " "
        else:
            resultado += token["traduccion"] + " "
            
    # Mayúscula inicial y limpiar espacios extra
    resultado = resultado.strip()
    if resultado:
        resultado = resultado[0].upper() + resultado[1:]
        
    return resultado

# =====================================================================
# Bloque de prueba local
# =====================================================================
if __name__ == "__main__":
    # Simulamos la salida del script 01_procesar_texto_en.py
    tokens_simulados = [
        {"original": "It", "busqueda": "it", "es_puntuacion": False},
        {"original": "is", "busqueda": "is", "es_puntuacion": False},
        {"original": "raining", "busqueda": "raining", "es_puntuacion": False},
        {"original": "cats", "busqueda": "cats", "es_puntuacion": False},
        {"original": "and", "busqueda": "and", "es_puntuacion": False},
        {"original": "dogs", "busqueda": "dogs", "es_puntuacion": False},
        {"original": ",", "busqueda": ",", "es_puntuacion": True},
        {"original": "in", "busqueda": "in", "es_puntuacion": False},
        {"original": "the", "busqueda": "the", "es_puntuacion": False},
        {"original": "big", "busqueda": "big", "es_puntuacion": False},
        {"original": "city", "busqueda": "city", "es_puntuacion": False},
        {"original": ".", "busqueda": ".", "es_puntuacion": True}
    ]
    
    # Simulamos el diccionario maestro que generó el script 00
    diccionario_simulado = {
        "en": {
            "coloquialismos": {
                "raining cats and dogs": "lloviendo a cántaros",
                "piece of cake": "pan comido"
            },
            "vocabulario": {
                "it": "eso", "is": "es", "in": "en", "the": "la", 
                "big": "grande", "city": "ciudad"
            }
        }
    }
    
    print("Iniciando motor de traducción EN -> ES...\n")
    traduccion_final = motor_traduccion_ingles(tokens_simulados, diccionario_simulado)
    
    print(f"Resultado final: {traduccion_final}")
    # Salida esperada: "Eso es lloviendo a cántaros, en la ciudad grande."