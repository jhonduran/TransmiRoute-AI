"""
Algoritmo A* (A estrella) para encontrar una ruta de costo mínimo.
"""

import heapq
from conocimiento import BASE_CONOCIMIENTO, COORDENADAS
from reglas import es_estacion_valida


def heuristica(estacion, destino):
    """
    Estimación del costo restante mediante distancia Manhattan.
    Las coordenadas son esquemáticas y la escala se ha elegido para que
    la estimación no supere el costo real mínimo en esta red de ejemplo.
    """
    x1, y1 = COORDENADAS[estacion]
    x2, y2 = COORDENADAS[destino]
    return 0.5 * (abs(x1 - x2) + abs(y1 - y2))


def buscar_ruta_a_estrella(origen, destino):
    """
    Busca una ruta de costo mínimo.

    Retorna un diccionario con:
      - ruta: lista de estaciones
      - costo_total: suma de los costos de las conexiones
      - visitadas: cantidad de estaciones expandidas

    Si no hay ruta o alguna estación no existe, retorna None.
    """
    if not es_estacion_valida(origen) or not es_estacion_valida(destino):
        return None

    if origen == destino:
        return {"ruta": [origen], "costo_total": 0, "visitadas": 0}

    frontera = []
    contador = 0
    heapq.heappush(frontera, (heuristica(origen, destino), 0, contador, origen))

    costos = {origen: 0}
    anteriores = {}
    visitadas = set()

    while frontera:
        _, costo_actual, _, actual = heapq.heappop(frontera)

        # Ignora entradas antiguas de la cola de prioridad.
        if costo_actual != costos.get(actual):
            continue

        if actual in visitadas:
            continue
        visitadas.add(actual)

        if actual == destino:
            ruta = [destino]
            while ruta[-1] != origen:
                ruta.append(anteriores[ruta[-1]])
            ruta.reverse()

            return {
                "ruta": ruta,
                "costo_total": costo_actual,
                "visitadas": len(visitadas),
            }

        for vecino, costo_conexion in BASE_CONOCIMIENTO[actual].items():
            nuevo_costo = costo_actual + costo_conexion

            if nuevo_costo < costos.get(vecino, float("inf")):
                costos[vecino] = nuevo_costo
                anteriores[vecino] = actual
                contador += 1
                prioridad = nuevo_costo + heuristica(vecino, destino)
                heapq.heappush(
                    frontera,
                    (prioridad, nuevo_costo, contador, vecino)
                )

    return None
