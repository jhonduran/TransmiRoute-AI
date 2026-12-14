# Guía técnica y de pruebas — TransmiRoute AI

## 1. Objetivo

Construir un prototipo educativo que encuentre una ruta de costo mínimo entre
dos estaciones de una red simplificada inspirada en TransMilenio.

## 2. Representación del conocimiento

La variable `BASE_CONOCIMIENTO` es un diccionario de Python. Cada clave es
una estación y su valor contiene estaciones vecinas con el costo ilustrativo
de desplazamiento en minutos.

## 3. Reglas lógicas

- Una estación es válida si aparece como clave en la base de conocimiento.
- Dos estaciones tienen conexión directa si el destino aparece en los vecinos
  del origen.
- El costo de una conexión se obtiene consultando la base de conocimiento.

## 4. Algoritmo A*

A* ordena los caminos candidatos mediante `f(n) = g(n) + h(n)`:

- `g(n)`: costo acumulado desde el origen.
- `h(n)`: estimación del costo desde el nodo actual hasta el destino.
- `f(n)`: estimación del costo total de la solución pasando por ese nodo.

En este prototipo, `h(n)` utiliza distancia Manhattan sobre coordenadas
esquemáticas. Estas coordenadas no son geográficas.

## 5. Casos de prueba

| Caso | Entrada | Resultado esperado |
|---|---|---|
| Estación válida | Banderas | Verdadero |
| Estación inválida | Estacion Inventada | Falso |
| Conexión directa | Banderas → Mandalay | Verdadero |
| Sin conexión directa | Banderas → Ricaurte | Falso |
| Costo directo | Banderas → Mandalay | 4 |
| Búsqueda de ruta | Banderas → Ricaurte | Ruta con costo 13 |
| Mismo origen y destino | Ricaurte → Ricaurte | Costo 0 |
| Destino inexistente | Banderas → Estacion Inventada | Sin resultado |

## 6. Ejecución de pruebas

Desde la carpeta raíz:

```bash
python -m unittest discover -s pruebas -v
```

El resultado esperado es que las 38 pruebas (8 de la actividad 2 y 30 de la actividad 5) finalicen con `OK`.

## 7. Ejemplo de ejecución manual

Origen: Banderas  
Destino: Ricaurte

Una ruta de costo mínimo esperada es:

`Banderas → Puente Aranda → Ricaurte`

Costo estimado: `7 + 6 = 13 minutos`.

También existe una ruta alternativa, más costosa:

`Banderas → Mandalay → Marsella → Pradera → Ricaurte`

Costo estimado: `4 + 4 + 4 + 8 = 20 minutos`.

Por tanto, el algoritmo selecciona la primera ruta (13 minutos) en esta red
de ejemplo.

## 8. Aprendizaje supervisado: árbol de decisión (Actividad 5)

### 8.1 Problema

Clasificar el nivel de congestión de una estación (`Bajo`, `Medio`, `Alto`)
a partir de la hora, el día, el tipo de estación, la lluvia, los festivos y
los eventos masivos. Es un problema de **clasificación supervisada**.

### 8.2 Datos

Dataset simulado de 500 registros (`datos/dataset_congestion.csv`),
generado con `src/generar_dataset.py`. Fuentes, variables, distribución y
limitaciones en `documentacion/descripcion_dataset.md`.

### 8.3 Modelo

`src/modelo.py` construye un `Pipeline` de scikit-learn:

1. `OneHotEncoder` para `tipo_estacion`; los demás atributos pasan directos.
2. `DecisionTreeClassifier(criterion="gini", max_depth=6, min_samples_leaf=5,
   random_state=42)`.

Se agregan dos atributos derivados (`es_hora_pico`, `es_fin_de_semana`).
La división es 80/20 estratificada y además se reporta validación cruzada de
5 pliegues. `max_depth` y `min_samples_leaf` limitan el sobreajuste; el
árbol es interpretable y sus reglas se exportan a
`documentacion/reglas_arbol.txt`.

Resultados: exactitud en prueba 0.75, F1 macro 0.72, validación cruzada
0.73 ± 0.05 (detalle en `documentacion/pruebas_aprendizaje_supervisado.md`).

### 8.4 Integración con A*

`src/congestion.py` expone `predecir_congestion(...)`. Si se llama a
`buscar_ruta_a_estrella(origen, destino, contexto)` con un contexto
(hora, día, clima...), el costo de llegar a cada estación aumenta según la
congestión predicha: Bajo +0, Medio +2, Alto +5 minutos (valores
ilustrativos). Como las penalizaciones nunca son negativas, la heurística
sigue siendo admisible. Sin contexto, A* funciona exactamente como antes.

### 8.5 Flujo de ejecución

```bash
python src/generar_dataset.py   # datos
python src/modelo.py            # entrenamiento, evaluación y artefactos
python src/main.py              # consulta interactiva (con o sin congestión)
```

## 9. Conclusión

El prototipo demuestra cómo una base de conocimiento representada mediante
hechos y reglas puede combinarse con una estrategia de búsqueda heurística,
y cómo un modelo supervisado (árbol de decisión) puede aportar información
aprendida de datos para ajustar el costo de las rutas. A* utiliza el costo
acumulado y una estimación del costo restante para priorizar la exploración;
el árbol añade una estimación de la congestión según el contexto del viaje.
Al ser los datos simulados, las métricas del modelo validan el
procedimiento, no el desempeño sobre la operación real.
