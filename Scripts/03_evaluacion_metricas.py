#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

def limpiar_para_evaluacion(texto):
    """
    Limpia el texto eliminando puntuación y pasándolo a minúsculas.
    En NLP, a menudo evaluamos el contenido léxico ignorando si faltó una coma.
    """
    texto = str(texto).lower()
    # Eliminar cualquier caracter que no sea letra o número
    texto = re.sub(r'[^\w\s]', '', texto)
    return texto.strip()

def calcular_similitud_jaccard(generada, esperada):
    """
    Calcula el Índice de Jaccard (Intersección sobre Unión).
    Devuelve un valor entre 0.0 (completamente distintas) y 1.0 (idénticas).
    """
    str1_limpio = limpiar_para_evaluacion(generada)
    str2_limpio = limpiar_para_evaluacion(esperada)
    
    set1 = set(str1_limpio.split())
    set2 = set(str2_limpio.split())
    
    # Evitar división por cero si ambas frases están vacías
    if not set1 and not set2:
        return 1.0
        
    interseccion = set1.intersection(set2)
    union = set1.union(set2)
    
    return len(interseccion) / len(union)

def evaluar_dataset(resultados_traduccion):
    """
    Recibe una lista de diccionarios con la estructura:
    {"idioma": "en", "original": "...", "generada": "...", "esperada": "..."}
    y devuelve un reporte estadístico.
    """
    total = len(resultados_traduccion)
    if total == 0:
        return "No hay datos para evaluar."

    perfectas = 0
    aceptables = 0
    fallidas = 0
    similitud_acumulada = 0.0

    print("\n" + "="*50)
    print("📊 REPORTE DE EVALUACIÓN DEL MODELO HEURÍSTICO")
    print("="*50)

    for item in resultados_traduccion:
        idioma = item.get("idioma", "Desconocido").upper()
        generada = item.get("generada", "")
        esperada = item.get("esperada", "")
        
        similitud = calcular_similitud_jaccard(generada, esperada)
        similitud_acumulada += similitud
        
        # Clasificación basada en umbrales empíricos de NLP
        if similitud == 1.0:
            clasificacion = "✅ PERFECTA"
            perfectas += 1
        elif similitud >= 0.6:
            # 60% de superposición suele mantener el sentido de la frase
            clasificacion = "⚠️ ACEPTABLE"
            aceptables += 1
        else:
            clasificacion = "❌ FALLIDA"
            fallidas += 1
            
        print(f"[{idioma}] Original : {item.get('original')}")
        print(f"      Generada : {generada}")
        print(f"      Esperada : {esperada}")
        print(f"      Score    : {similitud:.2f} -> {clasificacion}\n")

    # Cálculos globales
    precision_exacta = (perfectas / total) * 100
    precision_aceptable = ((perfectas + aceptables) / total) * 100
    similitud_media = (similitud_acumulada / total) * 100

    print("="*50)
    print("📈 MÉTRICAS FINALES (MACHINE LEARNING)")
    print("="*50)
    print(f"Total de frases evaluadas: {total}")
    print(f"Similitud Jaccard Promedio: {similitud_media:.1f}%")
    print(f"Precisión Exacta (Exact Match): {precision_exacta:.1f}%")
    print(f"Precisión Funcional (Aceptable+): {precision_aceptable:.1f}%")
    print("-" * 50)
    print(f"Desglose: {perfectas} Perfectas | {aceptables} Aceptables | {fallidas} Fallidas")
    print("="*50)
    
    return {
        "jaccard_medio": similitud_media,
        "exact_match": precision_exacta,
        "functional_accuracy": precision_aceptable
    }

# =====================================================================
# Bloque de prueba local
# =====================================================================
if __name__ == "__main__":
    # Simulación de los datos que le pasaría 'main.py' después de correr
    # el texto por todos los pipelines de los idiomas.
    datos_prueba = [
        {
            "idioma": "en",
            "original": "It's a piece of cake.",
            "generada": "Es pan comido.",
            "esperada": "Es pan comido."
        },
        {
            "idioma": "fr",
            "original": "Je ne sais pas, mon ami.",
            "generada": "Yo no sé, mi amigo.",
            "esperada": "No lo sé mi amigo." 
            # Nota: Jaccard penalizará un poco por "Yo" vs "lo", pero será "Aceptable"
        },
        {
            "idioma": "ro",
            "original": "A face din țânțar armăsar.",
            "generada": "Hacer una tormenta en un vaso de agua.",
            "esperada": "Hacer una tormenta en un vaso de agua."
        },
        {
            "idioma": "en",
            "original": "The blue car is very fast.",
            "generada": "El azul coche es muy rápido.", 
            # Fallo simulado donde la gramática no funcionó
            "esperada": "El coche azul es muy rápido."
        }
    ]
    
    evaluar_dataset(datos_prueba)