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

El resultado esperado es que las ocho pruebas finalicen con `OK`.

## 7. Ejemplo de ejecución manual

Origen: Banderas  
Destino: Ricaurte

Una ruta de costo mínimo esperada es:

`Banderas → Puente Aranda → Ricaurte`

Costo estimado: `7 + 6 = 13 minutos`.

También existe otra ruta con el mismo costo:

`Banderas → Mandalay → Marsella → Pradera → Ricaurte`

Costo estimado: `4 + 4 + 4 + 8 = 20 minutos`.

Por tanto, el algoritmo debe seleccionar la primera ruta en esta red de ejemplo.

## 8. Conclusión

El prototipo demuestra cómo una base de conocimiento representada mediante
hechos y reglas puede combinarse con una estrategia de búsqueda heurística.
A* utiliza el costo acumulado y una estimación del costo restante para
priorizar la exploración de rutas.
