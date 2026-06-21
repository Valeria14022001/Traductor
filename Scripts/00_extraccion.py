import pandas as pd
import random
import os

def generar_corpus_base():
    """
    Genera un dataset estructurado combinando vocabulario de un dominio
    específico (aventuras/héroes) con coloquialismos mapeados a su 
    significado real en español.
    """
    
    # 1. Diccionarios de datos por idioma
    # Formato: ("Frase en idioma origen", "Traducción con sentido en español")
    
    datos_ingles = [
        # Frases de dominio (Aventuras)
        ("The hero drew his gleaming sword.", "El héroe desenvainó su espada brillante."),
        ("They walked into the dark forest.", "Ellos caminaron hacia el bosque oscuro."),
        ("The dragon protects the ancient treasure.", "El dragón protege el tesoro antiguo."),
        # Coloquialismos (Significado, no literalidad)
        ("He had to bite the bullet.", "Él tuvo que hacer de tripas corazón."), # No "morder la bala"
        ("It is raining cats and dogs.", "Está lloviendo a cántaros."),
        ("Break a leg on your quest.", "Mucha mierda en tu misión."),
        ("He kicked the bucket.", "Él estiró la pata.")
    ]
    
    datos_frances = [
        # Frases de dominio (Aventuras)
        ("Le chevalier a sauvé le village.", "El caballero salvó al pueblo."),
        ("La quête commence aujourd'hui.", "La misión comienza hoy."),
        ("Ils ont trouvé une carte secrète.", "Ellos encontraron un mapa secreto."),
        # Coloquialismos
        ("Revenons à nos moutons.", "Volvamos al tema principal."), # No "volvamos a nuestras ovejas"
        ("Il pleut des cordes.", "Llueve a cántaros."),
        ("Poser un lapin.", "Dejar plantado."), # No "poner un conejo"
        ("C'est la fin des haricots.", "Es el fin de todo.") # No "el fin de los frijoles"
    ]
    
    datos_rumano = [
        # Frases de dominio (Aventuras)
        ("Eroul a învins monstrul.", "El héroe derrotó al monstruo."),
        ("Castelul este pe munte.", "El castillo está en la montaña."),
        ("A găsit o sabie magică.", "Encontró una espada mágica."),
        # Coloquialismos
        ("A vinde gogoși.", "Decir mentiras."), # No "vender donas"
        ("A face din țânțar armăsar.", "Hacer una tormenta in un vaso de agua."), # No "hacer de un mosquito un semental"
        ("A o lua la sănătoasa.", "Salir corriendo."),
        ("I-a picat fisa.", "Le cayó el veinte.") # No "le cayó la ficha"
    ]

    # 2. Estructuración en formato tabular
    registros = []
    
    for frase, traduccion in datos_ingles:
        registros.append({"idioma_origen": "ENG", "frase_origen": frase, "frase_destino_espanol": traduccion})
        
    for frase, traduccion in datos_frances:
        registros.append({"idioma_origen": "FRA", "frase_origen": frase, "frase_destino_espanol": traduccion})
        
    for frase, traduccion in datos_rumano:
        registros.append({"idioma_origen": "ROM", "frase_origen": frase, "frase_destino_espanol": traduccion})

    # 3. Creación del DataFrame
    df_corpus = pd.DataFrame(registros)
    
    # Barajar los datos para que el modelo no aprenda en bloques de idiomas
    df_corpus = df_corpus.sample(frac=1).reset_index(drop=True)
    
    return df_corpus

if __name__ == "__main__":
    print("Iniciando extracción y generación de corpus...")
    
    # Generar el DataFrame
    df = generar_corpus_base()
    
    # Crear un directorio de datos si no existe
    output_dir = "data"
    os.makedirs(output_dir, exist_ok=True)
    
    # Guardar en CSV
    output_path = os.path.join(output_dir, "corpus_bruto.csv")
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"Éxito: Se generaron {len(df)} pares de oraciones.")
    print(f"Archivo guardado en: {output_path}")
    
    # Mostrar una muestra en la terminal para validación rápida
    print("\nMuestra de los datos:")
    print(df.head())