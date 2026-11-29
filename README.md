# TransmiRoute AI

Sistema académico de búsqueda de rutas en una red simplificada inspirada en
estaciones de TransMilenio. El proyecto representa estaciones y conexiones
como un grafo, consulta reglas lógicas y aplica el algoritmo A*.

## Aviso sobre los datos

Las estaciones se utilizan como ejemplo educativo. Las conexiones, pesos y
tiempos son ilustrativos y no representan necesariamente rutas, servicios,
transbordos ni tiempos oficiales vigentes de TransMilenio. El programa no
consulta datos en tiempo real.

## Requisitos

- Python 3.9 o superior (recomendado).
- Visual Studio Code u otro editor.
- No requiere instalar librerías externas.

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

## Ejecutar las pruebas

Desde la carpeta raíz:

```bash
python -m unittest discover -s pruebas -v
```

Las pruebas validan estaciones, conexiones, costos y búsqueda de rutas.

## Estructura

```text
TransmiRoute-AI/
├── src/
│   ├── main.py
│   ├── conocimiento.py
│   ├── reglas.py
│   └── busqueda.py
├── pruebas/
│   └── test_transmiroute.py
├── documentacion/
│   └── guia_tecnica.md
├── requirements.txt
└── README.md
```

## Componentes de inteligencia artificial

- **Representación del conocimiento:** grafo de estaciones y conexiones.
- **Reglas lógicas:** validación de estaciones y conexiones directas.
- **Búsqueda heurística:** algoritmo A*.
- **Función de evaluación:** `f(n) = g(n) + h(n)`, donde `g(n)` es el costo
  acumulado y `h(n)` estima el costo restante.

## Limitaciones

El prototipo no modela horarios, frecuencias, rutas de buses, cierres,
transbordos reales ni congestión. Para un sistema de uso real se necesitarían
datos oficiales actualizados y una definición más completa del costo del viaje.
