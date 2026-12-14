# Pruebas realizadas — componente de aprendizaje supervisado

Cómo reproducir todo desde la raíz del repositorio:

```bash
pip install -r requirements.txt
python src/generar_dataset.py      # genera datos/dataset_congestion.csv
python src/modelo.py               # entrena, evalúa y guarda el modelo
python -m unittest discover -s pruebas -v
```

## 1. Evaluación del modelo

Modelo: `DecisionTreeClassifier` (criterio gini, `max_depth=6`,
`min_samples_leaf=5`, `random_state=42`) dentro de un `Pipeline` con
codificación one-hot del tipo de estación. División estratificada 80/20
(400 registros de entrenamiento, 100 de prueba).

| Métrica | Valor |
|---|---|
| Exactitud en entrenamiento | 0.785 |
| Exactitud en prueba | 0.750 |
| F1 macro en prueba | 0.722 |
| Validación cruzada estratificada (5 pliegues) | 0.734 ± 0.049 |
| Referencia: clasificador que siempre predice «Bajo» | ~0.530 |

**Reporte por clase (conjunto de prueba)**

| Clase | Precisión | Exhaustividad | F1 | Soporte |
|---|---|---|---|---|
| Bajo | 0.85 | 0.85 | 0.85 | 53 |
| Medio | 0.60 | 0.58 | 0.59 | 31 |
| Alto | 0.71 | 0.75 | 0.73 | 16 |

**Matriz de confusión** (filas = real, columnas = predicho)

| | Bajo | Medio | Alto |
|---|---|---|---|
| **Bajo** | 45 | 8 | 0 |
| **Medio** | 8 | 18 | 5 |
| **Alto** | 0 | 4 | 12 |

Los errores se concentran entre clases vecinas (Bajo↔Medio, Medio↔Alto);
nunca se confundió Bajo con Alto. La clase `Medio` es la más difícil
(F1 0.59), algo esperable al estar entre dos umbrales
con ruido.

![Matriz de confusión](img/matriz_confusion.png)

**Importancia de atributos**

| Atributo | Importancia |
|---|---|
| `tipo_estacion_Regular` | 0.333 |
| `es_hora_pico` | 0.235 |
| `dia_semana` | 0.189 |
| `lluvia` | 0.093 |
| `evento_masivo` | 0.056 |
| `hora` | 0.052 |
| `es_festivo` | 0.030 |
| `tipo_estacion_Intercambio` | 0.012 |
| `tipo_estacion_Portal` | 0.000 |
| `es_fin_de_semana` | 0.000 |

**Elección de la profundidad.** Con validación cruzada (5 pliegues) la
exactitud pasó de 0.71 con profundidad 3 a 0.73 con profundidad 6 y se
estabilizó después; se eligió 6 como árbol simple con buen desempeño. La
tabla siguiente usa una sola división, por lo que sus variaciones entre
profundidades 4 y 10 son ruido de muestreo con solo 100 registros de prueba.

| Profundidad | Exactitud entrenamiento | Exactitud prueba |
|---|---|---|
| 1 | 0.580 | 0.620 |
| 2 | 0.677 | 0.660 |
| 3 | 0.743 | 0.740 |
| 4 | 0.772 | 0.770 |
| 5 | 0.782 | 0.780 |
| 6 | 0.785 | 0.750 |
| 7 | 0.802 | 0.760 |
| 8 | 0.805 | 0.800 |
| 9 | 0.810 | 0.770 |
| 10 | 0.810 | 0.750 |

![Exactitud según profundidad](img/exactitud_profundidad.png)

Las reglas completas del árbol están en `documentacion/reglas_arbol.txt` y
una vista gráfica (hasta profundidad 4) en `documentacion/img/arbol_decision.png`.

## 2. Pruebas automatizadas

Se mantuvieron las 8 pruebas originales (actividad 2) y se añadieron 30:

| Archivo | Pruebas | Qué verifican |
|---|---|---|
| `test_transmiroute.py` | 8 | Reglas lógicas y A* originales (sin cambios) |
| `test_dataset.py` | 9 | 500 registros, columnas, sin nulos, rangos, clases presentes y no dominantes, reproducibilidad, CSV igual al generador |
| `test_modelo.py` | 15 | División 80/20 estratificada, exactitud mínima y superior al clasificador trivial, entrenamiento reproducible, matriz de confusión, importancias, reglas legibles, predicciones válidas, casos esperados y errores de entrada |
| `test_integracion.py` | 6 | A* sin contexto idéntico al original; con contexto el costo no baja, la hora pico cuesta más que un domingo en valle, la ruta informa su congestión y se manejan origen = destino y estaciones inexistentes |

Resultado de la ejecución:

```text
test_clases_validas_y_presentes (test_dataset.PruebasDataset.test_clases_validas_y_presentes) ... ok
test_columnas_esperadas (test_dataset.PruebasDataset.test_columnas_esperadas) ... ok
test_csv_coincide_con_el_generador (test_dataset.PruebasDataset.test_csv_coincide_con_el_generador) ... ok
test_estaciones_y_tipos_validos (test_dataset.PruebasDataset.test_estaciones_y_tipos_validos) ... ok
test_generacion_reproducible (test_dataset.PruebasDataset.test_generacion_reproducible) ... ok
test_ninguna_clase_domina_en_exceso (test_dataset.PruebasDataset.test_ninguna_clase_domina_en_exceso) ... ok
test_rangos_de_valores (test_dataset.PruebasDataset.test_rangos_de_valores) ... ok
test_sin_valores_nulos (test_dataset.PruebasDataset.test_sin_valores_nulos) ... ok
test_tiene_500_registros (test_dataset.PruebasDataset.test_tiene_500_registros) ... ok
test_con_contexto_el_costo_no_disminuye (test_integracion.PruebasIntegracion.test_con_contexto_el_costo_no_disminuye) ... ok
test_estacion_inexistente_con_contexto (test_integracion.PruebasIntegracion.test_estacion_inexistente_con_contexto) ... ok
test_hora_pico_cuesta_mas_que_domingo_en_valle (test_integracion.PruebasIntegracion.test_hora_pico_cuesta_mas_que_domingo_en_valle) ... ok
test_origen_igual_destino_con_contexto (test_integracion.PruebasIntegracion.test_origen_igual_destino_con_contexto) ... ok
test_resultado_incluye_congestion_de_la_ruta (test_integracion.PruebasIntegracion.test_resultado_incluye_congestion_de_la_ruta) ... ok
test_sin_contexto_se_mantiene_el_resultado_original (test_integracion.PruebasIntegracion.test_sin_contexto_se_mantiene_el_resultado_original) ... ok
test_atributos_usados (test_modelo.PruebasModelo.test_atributos_usados) ... ok
test_division_80_20 (test_modelo.PruebasModelo.test_division_80_20) ... ok
test_division_conserva_proporcion_de_clases (test_modelo.PruebasModelo.test_division_conserva_proporcion_de_clases) ... ok
test_domingo_valle_en_estacion_regular_es_baja (test_modelo.PruebasModelo.test_domingo_valle_en_estacion_regular_es_baja) ... ok
test_entrenamiento_reproducible (test_modelo.PruebasModelo.test_entrenamiento_reproducible) ... ok
test_estacion_invalida_lanza_error (test_modelo.PruebasModelo.test_estacion_invalida_lanza_error) ... ok
test_exactitud_minima (test_modelo.PruebasModelo.test_exactitud_minima) ... ok
test_hora_o_dia_fuera_de_rango_lanza_error (test_modelo.PruebasModelo.test_hora_o_dia_fuera_de_rango_lanza_error) ... ok
test_hora_pico_lluviosa_en_intercambio_es_alta (test_modelo.PruebasModelo.test_hora_pico_lluviosa_en_intercambio_es_alta) ... ok
test_importancias_suman_uno (test_modelo.PruebasModelo.test_importancias_suman_uno) ... ok
test_matriz_de_confusion_suma_el_conjunto_de_prueba (test_modelo.PruebasModelo.test_matriz_de_confusion_suma_el_conjunto_de_prueba) ... ok
test_penalizaciones_crecen_con_el_nivel (test_modelo.PruebasModelo.test_penalizaciones_crecen_con_el_nivel) ... ok
test_prediccion_devuelve_clase_valida (test_modelo.PruebasModelo.test_prediccion_devuelve_clase_valida) ... ok
test_reglas_del_arbol_legibles (test_modelo.PruebasModelo.test_reglas_del_arbol_legibles) ... ok
test_supera_al_clasificador_trivial (test_modelo.PruebasModelo.test_supera_al_clasificador_trivial) ... ok
test_busqueda_ruta (test_transmiroute.PruebasTransmiRoute.test_busqueda_ruta) ... ok
test_conexion_directa (test_transmiroute.PruebasTransmiRoute.test_conexion_directa) ... ok
test_costo_conexion (test_transmiroute.PruebasTransmiRoute.test_costo_conexion) ... ok
test_estacion_existente (test_transmiroute.PruebasTransmiRoute.test_estacion_existente) ... ok
test_estacion_inexistente (test_transmiroute.PruebasTransmiRoute.test_estacion_inexistente) ... ok
test_estacion_no_registrada (test_transmiroute.PruebasTransmiRoute.test_estacion_no_registrada) ... ok
test_origen_igual_destino (test_transmiroute.PruebasTransmiRoute.test_origen_igual_destino) ... ok
test_sin_conexion_directa (test_transmiroute.PruebasTransmiRoute.test_sin_conexion_directa) ... ok

----------------------------------------------------------------------
Ran 38 tests in 0.638s

OK
```
