# TransmiRoute AI

Sistema académico de búsqueda de rutas en una red simplificada inspirada en
estaciones de TransMilenio. El proyecto representa estaciones y conexiones
como un grafo, consulta reglas lógicas, aplica el algoritmo A* y, desde la
Actividad 5, incorpora un **árbol de decisión (aprendizaje supervisado)** que
predice la congestión de las estaciones y ajusta el costo de las rutas.

## Aviso sobre los datos

Las estaciones se utilizan como ejemplo educativo. Las conexiones, pesos y
tiempos son ilustrativos y no representan necesariamente rutas, servicios,
transbordos ni tiempos oficiales vigentes de TransMilenio. El programa no
consulta datos en tiempo real.

## Requisitos

- Python 3.9 o superior (recomendado).
- Visual Studio Code u otro editor.
- Librerías: `pip install -r requirements.txt` (pandas, scikit-learn,
  numpy, joblib, matplotlib).

## Abrir y ejecutar

1. Descarga o clona el repositorio.
2. Abre la carpeta `TransmiRoute-AI` en Visual Studio Code.
3. Abre una terminal en la carpeta raíz.
4. Ejecuta:

   ```bash
   python src/main.py
   ```

5. Escribe el nombre de la estación de origen y luego el destino. Usa los
   nombres tal como aparecen en la lista.
6. El programa pregunta si se desea considerar la congestión predicha. Si
   respondes `s`, indica hora, día, festivo, lluvia y evento masivo; el
   costo de la ruta incluirá la penalización por congestión.

## Aprendizaje supervisado (Actividad 5)

```bash
pip install -r requirements.txt
python src/generar_dataset.py   # crea datos/dataset_congestion.csv (500 registros)
python src/modelo.py            # entrena el árbol, evalúa y guarda artefactos
```

- **Problema:** clasificar la congestión de una estación en Bajo, Medio o Alto.
- **Datos:** 500 registros simulados (no oficiales). Ver
  `documentacion/descripcion_dataset.md`.
- **Modelo:** `DecisionTreeClassifier` (profundidad máxima 6), división 80/20
  estratificada y validación cruzada de 5 pliegues.
- **Resultados (semilla 42):** exactitud en prueba 0.75, F1 macro 0.72,
  validación cruzada 0.73 ± 0.05. Detalle y gráficos en
  `documentacion/pruebas_aprendizaje_supervisado.md`.
- **Salidas:** `models/modelo_congestion.joblib`,
  `documentacion/metricas.json`, `documentacion/reglas_arbol.txt` y las
  imágenes de `documentacion/img/`.

Enlaces de entrega: repositorio (este) · video: _pendiente de agregar_.

## Ejecutar las pruebas

Desde la carpeta raíz:

```bash
python -m unittest discover -s pruebas -v
```

Son 38 pruebas: reglas y A* (8), dataset (9), modelo (15) e integración
A* + árbol (6).

## Estructura

```text
TransmiRoute-AI/
├── src/
│   ├── main.py
│   ├── conocimiento.py
│   ├── reglas.py
│   ├── busqueda.py
│   ├── generar_dataset.py
│   ├── modelo.py
│   └── congestion.py
├── datos/
│   └── dataset_congestion.csv
├── models/
│   └── modelo_congestion.joblib
├── pruebas/
│   ├── test_transmiroute.py
│   ├── test_dataset.py
│   ├── test_modelo.py
│   └── test_integracion.py
├── documentacion/
│   ├── guia_tecnica.md
│   ├── descripcion_dataset.md
│   ├── pruebas_aprendizaje_supervisado.md
│   ├── reglas_arbol.txt
│   ├── metricas.json
│   └── img/
├── requirements.txt
├── .gitignore
└── README.md
```

## Componentes de inteligencia artificial

- **Representación del conocimiento:** grafo de estaciones y conexiones.
- **Reglas lógicas:** validación de estaciones y conexiones directas.
- **Búsqueda heurística:** algoritmo A*.
- **Función de evaluación:** `f(n) = g(n) + h(n)`, donde `g(n)` es el costo
  acumulado y `h(n)` estima el costo restante.
- **Aprendizaje supervisado:** árbol de decisión que predice la congestión y
  la suma como penalización al costo de A*.

## Limitaciones

El modelo se entrena con datos simulados, por lo que sus métricas no
representan la operación real. El prototipo no modela horarios, frecuencias, rutas de buses, cierres,
transbordos reales ni congestión. Para un sistema de uso real se necesitarían
datos oficiales actualizados y una definición más completa del costo del viaje.
