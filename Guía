Aquí tienen la hoja de ruta estructurada para las próximas 24 horas.

Infraestructura Base

Antes de arrancar el reloj, configuren su entorno:

* Repositorio central: GitHub Codespaces para el desarrollo inicial paralelo. Nadie programa en local sin hacer *commit*.
* Entorno de ejecución: Google Colab para la ejecución de los scripts pesados (entrenamiento) usando la GPU.
* Almacenamiento intermedio: Todo el procesamiento de datos debe guardar sus resultados en archivos CSV. Esto sirve como puente
  seguro entre el trabajo de los diferentes miembros del equipo.

---

Fase 1: Extracción y Limpieza (Horas 1 - 6)

* Objetivo: Tener un dataset limpio, balanceado y enriquecido con coloquialismos.
* Equipo: Miembros 1 y 2 (Datos), Miembro 3 (Preprocesamiento).

1. 00_extraccion.py: Los miembros 1 y 2 construyen el corpus. Objetivo de 3,000 - 5,000 frases por idioma.
* Inyectar manualmente al menos 100 coloquialismos por idioma (ej. Francés: *"Revenons à nos moutons"* -> Español: *"Volvamos al tema"*).
* Guardar el resultado en `corpus_bruto.csv`.


2. 01_limpieza.py: El miembro 3 toma ese CSV y estandariza el texto.
* Convertir a minúsculas, eliminar puntuación extraña, y manejar acentos.
* Crucial: Añadir los tokens de inicio y fin para el Decoder en las frases en español. (ej. <START> volvamos al tema <END>).
* Guardar el resultado en corpus_limpio.csv.

---

Fase 2: Vectorización y Arquitectura (Horas 7 - 12)

* Objetivo: Convertir el texto en tensores numéricos y dejar el modelo listo para compilar.
* Equipo: Miembro 3 (Preprocesamiento), Miembro 4 (Arquitectura).

1. 02_vectorizacion.py: El miembro 3 utiliza `Tokenizer` de Keras para crear los diccionarios (índices de palabras) y convierte 
las oraciones a secuencias de números.
* Aplicar padding (rellenado con ceros) para que todas las secuencias tengan la misma longitud máxima.
* Guardar las matrices generadas (Numpy arrays) y los objetos Tokenizer (pueden usar `pickle`) para no tener que re-tokenizar 
en la inferencia.


2. Arquitectura (Simultáneo): El miembro 4 toma la plantilla de Keras (el código que vimos antes) y la encapsula en una función 
limpia. Verifica que las dimensiones del vocabulario y del *embedding* coincidan con lo que está exportando el miembro 3.

---

Fase 3: Entrenamiento y Depuración (Horas 13 - 18)

* Objetivo: Ajustar los pesos del modelo y monitorear la pérdida.
* Equipo: Miembro 4 (Arquitectura), Miembro 5 (Infraestructura).

1. 03_entrenamiento.py: Migren el código a Google Colab. El miembro 5 conecta Colab con Google Drive para cargar los tensores 
generados en la Fase 2 y guardar los checkpoints del modelo.
2. Entrenamiento: Ejecuten el método .fit() del modelo.
* Configuren `ModelCheckpoint` de Keras para guardar los pesos del modelo (archivos `.h5` o `.keras`) al final de cada época. 
Si la conexión de Colab se cae en la hora 17, no pierden el progreso.
* Empiecen con un subconjunto pequeño de datos (unas 500 frases) para verificar que el modelo compila y la pérdida disminuye. 
Una vez validado, lancen el entrenamiento con el dataset completo.

---

Fase 4: Inferencia y Evaluación (Horas 19 - 24)

* Objetivo: Hacer que el modelo traduzca frases nuevas y empaquetar el proyecto.
* Equipo: Todo el equipo.

1. **`04_inferencia_y_evaluacion.py`:** El modelo Seq2Seq entrenado no predice mágicamente frases completas de un golpe. 
Necesitan desarmarlo:
* Crear un modelo Encoder que devuelva los estados internos.
* Crear un modelo Decoder que acepte esos estados y genere la traducción en un bucle (palabra por palabra) hasta que escupa el 
token `<END>`.


2. Generación de Resultados: Pasen un lote de frases de prueba y coloquialismos por el modelo. Guarden las predicciones en un 
archivo final, por ejemplo, `resultados_traduccion.csv`, con columnas: `Frase_Original`, `Traduccion_Real`, `Traduccion_Modelo`.
3. Documentación: Asegúrense de que el código esté comentado y preparen la demostración para el profesor, destacando cómo el 
modelo resolvió los coloquialismos sin usar APIs externas.

---

Resumen de la Jornada

| Fase              | Horas   | Scripts Clave                        | Entregable Interno                |
| ----------------- | ------- | ------------------------------------ | --------------------------------- |
| **1. Datos**      | 1 - 6   | `00_extraccion.py`, `01_limpieza.py` | `corpus_limpio.csv`               |
| **2. Prep & Arq** | 7 - 12  | `02_vectorizacion.py`                | Tensores y Tokenizers exportados  |
| **3. Train**      | 13 - 18 | `03_entrenamiento.py`                | Archivo de pesos `.keras` / `.h5` |
| **4. Inferencia** | 19 - 24 | `04_inferencia_y_evaluacion.py`      | CSV de resultados y presentación  |



