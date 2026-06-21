#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def traducir_coloquialismos(tokens, dict_coloquialismos):
    """
    Busca frases completas (coloquialismos rumanos) usando una ventana deslizante.
    Mantiene la arquitectura central para consistencia del pipeline.
    """
    if not dict_coloquialismos:
        return tokens

    # Ordenar por longitud de palabras de mayor a menor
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
        
        if tokens[i]["es_puntuacion"]:
            tokens_resultantes.append(tokens[i])
            i += 1
            continue

        for coloq in coloquialismos_ordenados:
            palabras_coloq = coloq.split()
            longitud = len(palabras_coloq)
            
            if i + longitud <= n_tokens:
                ventana_tokens = [t for t in tokens[i : i + longitud] if not t["es_puntuacion"]]
                ventana_texto = " ".join([t["busqueda"] for t in ventana_tokens])
                
                if ventana_texto == coloq:
                    tokens_resultantes.append({
                        "original": " ".join([t["original"] for t in tokens[i : i + longitud]]),
                        "busqueda": coloq,
                        "es_puntuacion": False,
                        "traduccion": dict_coloquialismos[coloq],
                        "es_coloquialismo": True
                    })
                    i += longitud
                    coincidencia_encontrada = True
                    break
        
        if not coincidencia_encontrada:
            tokens_resultantes.append(tokens[i])
            i += 1
            
    return tokens_resultantes

def traducir_vocabulario(tokens, dict_vocabulario):
    """
    Traduce palabras individuales integrando una heurística morfológica
    para extraer artículos enclíticos rumanos (sufijos).
    """
    for token in tokens:
        if token.get("es_coloquialismo") or token.get("es_puntuacion"):
            if token.get("es_puntuacion"):
                token["traduccion"] = token["original"]
            continue
            
        palabra = token["busqueda"]
        
        # 1. Búsqueda directa (Prioridad)
        if palabra in dict_vocabulario:
            token["traduccion"] = dict_vocabulario[palabra]
            
        # 2. Heurística de Artículo Enclítico Masculino Singular (-ul)
        elif palabra.endswith("ul") and palabra[:-2] in dict_vocabulario:
            token["traduccion"] = "el " + dict_vocabulario[palabra[:-2]]
            
        # 3. Heurística de Artículo Enclítico Femenino Singular (-a)
        # Nota: En rumano, a veces la 'ă' final cambia a 'a', por lo que esto es una aproximación rápida
        elif palabra.endswith("a") and palabra[:-1] + "ă" in dict_vocabulario:
            token["traduccion"] = "la " + dict_vocabulario[palabra[:-1] + "ă"]
            
        # 4. Heurística de Artículo Plural (-le / -i)
        elif palabra.endswith("le") and palabra[:-2] in dict_vocabulario:
            token["traduccion"] = "las " + dict_vocabulario[palabra[:-2]]
            
        # Fallback: Palabra desconocida
        else:
            token["traduccion"] = f"*{token['original']}*"
            
    return tokens

def aplicar_gramatica_ro(tokens):
    """
    Heurística específica para rumano. 
    A nivel de sintaxis básica, el orden de adjetivos y sustantivos 
    es muy similar al español, por lo que esta capa actúa como un 
    filtro de limpieza final de espacios o dobles preposiciones.
    """
    # En este prototipo rápido, pasamos los tokens intactos, 
    # pero dejamos la estructura lista por si el equipo descubre 
    # alguna regla de reordenamiento necesaria durante las pruebas.
    return tokens

def motor_traduccion_rumano(tokens_procesados, master_dict):
    """
    Orquesta el flujo de traducción exclusivo para rumano.
    """
    dict_ro = master_dict.get("ro", {"coloquialismos": {}, "vocabulario": {}})
    
    # 1. Resolver coloquialismos (Ej: "A face din țânțar armăsar" -> "Ahogarse en un vaso de agua")
    tokens_fase_1 = traducir_coloquialismos(tokens_procesados, dict_ro["coloquialismos"])
    
    # 2. Traducir vocabulario base con heurística de sufijos
    tokens_fase_2 = traducir_vocabulario(tokens_fase_1, dict_ro["vocabulario"])
    
    # 3. Aplicar reglas gramaticales 
    tokens_fase_3 = aplicar_gramatica_ro(tokens_fase_2)
    
    # 4. Ensamblar string
    resultado = ""
    for token in tokens_fase_3:
        if token["es_puntuacion"] and token["busqueda"] in {".", ",", "!", "?", ":", ";"}:
            resultado = resultado.rstrip() + token["traduccion"] + " "
        else:
            resultado += token["traduccion"] + " "
            
    resultado = resultado.strip()
    if resultado:
        resultado = resultado[0].upper() + resultado[1:]
        
    return resultado

# =====================================================================
# Bloque de prueba local
# =====================================================================
if __name__ == "__main__":
    # Simulación usando la salida del script 01_procesar_texto_ro.py
    # Frase: "Băiatul are o carte. A face din țânțar armăsar!"
    # (El chico tiene un libro. ¡Ahogarse en un vaso de agua!)
    tokens_simulados = [
        {"original": "Băiatul", "busqueda": "băiatul", "es_puntuacion": False},
        {"original": "are", "busqueda": "are", "es_puntuacion": False},
        {"original": "o", "busqueda": "o", "es_puntuacion": False},
        {"original": "carte", "busqueda": "carte", "es_puntuacion": False},
        {"original": ".", "busqueda": ".", "es_puntuacion": True},
        {"original": "A", "busqueda": "a", "es_puntuacion": False},
        {"original": "face", "busqueda": "face", "es_puntuacion": False},
        {"original": "din", "busqueda": "din", "es_puntuacion": False},
        {"original": "țânțar", "busqueda": "țânțar", "es_puntuacion": False},
        {"original": "armăsar", "busqueda": "armăsar", "es_puntuacion": False},
        {"original": "!", "busqueda": "!", "es_puntuacion": True}
    ]
    
    # Nota cómo "băiatul" no está en el diccionario, solo está la raíz "băiat"
    diccionario_simulado = {
        "ro": {
            "coloquialismos": {
                "a face din țânțar armăsar": "hacer una tormenta en un vaso de agua"
            },
            "vocabulario": {
                "băiat": "chico", "are": "tiene", "o": "un", "carte": "libro"
            }
        }
    }
    
    print("Iniciando motor de traducción RO -> ES...\n")
    traduccion_final = motor_traduccion_rumano(tokens_simulados, diccionario_simulado)
    
    print(f"Resultado final: {traduccion_final}")
    # Salida esperada: "El chico tiene un libro. Hacer una tormenta en un vaso de agua!"