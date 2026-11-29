"""
Motor de reglas lógicas de TransmiRoute AI.
"""

from conocimiento import BASE_CONOCIMIENTO


def es_estacion_valida(estacion):
    """Regla: una estación es válida si está en la base de conocimiento."""
    return estacion in BASE_CONOCIMIENTO


def estaciones_conectadas(origen, destino):
    """Regla: existe conexión directa si destino figura entre los vecinos."""
    if not es_estacion_valida(origen):
        return False
    return destino in BASE_CONOCIMIENTO[origen]


def obtener_vecinos(estacion):
    """Retorna las conexiones directas de una estación."""
    if not es_estacion_valida(estacion):
        return {}
    return BASE_CONOCIMIENTO[estacion]


def obtener_costo(origen, destino):
    """Retorna el costo de una conexión directa o None si no existe."""
    if estaciones_conectadas(origen, destino):
        return BASE_CONOCIMIENTO[origen][destino]
    return None
