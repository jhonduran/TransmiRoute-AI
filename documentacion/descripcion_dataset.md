# Descripción del dataset — Congestión en estaciones

## 1. Fuentes de datos identificadas

Para un modelo de congestión de transporte masivo en Bogotá las fuentes
reales de referencia serían:

| Fuente | Qué aportaría | Limitación para este proyecto |
|---|---|---|
| TransMilenio S.A. (datos abiertos y reportes de operación) | Validaciones de tarjeta por estación y hora, frecuencias | Requiere solicitud y procesamiento; no se consume en tiempo real en este prototipo |
| Datos Abiertos Bogotá (datosabiertos.bogota.gov.co) | Movilidad, calendario de eventos, indicadores de la ciudad | Granularidad por estación y hora no garantizada |
| IDEAM | Precipitación por hora | Hay que cruzarla con la estación más cercana |
| Calendario de festivos de Colombia | Días festivos | Público y sencillo de integrar |

No se dispuso de un conjunto de validaciones por estación y hora listo para
usar. Siguiendo la indicación de la actividad, **se desarrolló un dataset
simulado de 500 registros**. No son datos oficiales ni reflejan la operación
real de TransMilenio.

## 2. Cómo se genera

El script `src/generar_dataset.py` crea el archivo
`datos/dataset_congestion.csv` con semilla fija (`42`), por lo que el
resultado es idéntico en cada ejecución.

1. Para cada registro se sortea una estación de la red de
   `src/conocimiento.py`, una hora entre 5 y 22, un día de la semana, y
   banderas de festivo, lluvia y evento masivo.
2. Se calcula un puntaje latente de demanda: más alto en hora pico laboral
   (6–8 y 17–19), en estaciones tipo Portal e Intercambio, con lluvia y con
   eventos masivos; más bajo en fines de semana y festivos.
3. Se suma ruido aleatorio normal (σ = 0,6) para que la relación no sea
   perfecta, como ocurre con datos reales.
4. El puntaje se convierte en la clase: **Bajo** (< 2,0), **Medio**
   (< 3,5) y **Alto** (≥ 3,5).

## 3. Variables

| Columna | Tipo | Descripción |
|---|---|---|
| `id` | entero | Identificador del registro (no se usa para entrenar) |
| `estacion` | texto | Una de las 12 estaciones de la red (no se usa para entrenar; se usa su tipo) |
| `tipo_estacion` | categórica | `Portal`, `Intercambio` o `Regular` (clasificación ilustrativa) |
| `hora` | entero 5–22 | Hora del día |
| `dia_semana` | entero 0–6 | 0 = lunes, 6 = domingo |
| `es_festivo` | 0/1 | Festivo entre semana |
| `lluvia` | 0/1 | Lluvia en el momento |
| `evento_masivo` | 0/1 | Evento masivo cercano |
| `nivel_congestion` | clase | **Variable objetivo:** `Bajo`, `Medio`, `Alto` |

Atributos derivados en código (`agregar_atributos` en `src/modelo.py`, no
están en el CSV): `es_hora_pico` (hora en 6, 7, 8, 17, 18, 19) y
`es_fin_de_semana` (día ≥ 5).

## 4. Distribución de clases

| Clase | Registros |
|---|---|
| Bajo | 265 |
| Medio | 157 |
| Alto | 78 |

Hay desbalance moderado hacia `Bajo`. Para evaluar se usa una división
estratificada, de modo que entrenamiento y prueba mantengan estas
proporciones, y se reporta F1 macro además de la exactitud.

## 5. Limitaciones

- Los datos salen de reglas que definimos nosotros: el modelo aprende esas
  reglas más el ruido, no el comportamiento real de los usuarios.
- El techo de exactitud (~75 %) lo marca el ruido introducido; no es un
  indicador de desempeño en producción.
- Para usar datos reales bastaría reemplazar el CSV conservando las columnas
  y volver a ejecutar `python src/modelo.py`.
