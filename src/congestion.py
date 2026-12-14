"""
Predicción de congestión con el árbol de decisión entrenado y su uso como
penalización de costo en el algoritmo A*.
"""

import pandas as pd

from conocimiento import TIPO_ESTACION
from reglas import es_estacion_valida

# Minutos adicionales que se suman al costo de llegar a una estación
# según el nivel de congestión predicho (valores ilustrativos).
PENALIZACION_MINUTOS = {"Bajo": 0, "Medio": 2, "Alto": 5}

_modelo = None


def _obtener_modelo():
    global _modelo
    if _modelo is None:
        from modelo import cargar_modelo
        _modelo = cargar_modelo()
    return _modelo


def predecir_congestion(estacion, hora, dia_semana, es_festivo=0, lluvia=0,
                        evento_masivo=0, modelo=None):
    """
    Devuelve 'Bajo', 'Medio' o 'Alto' para una estación en un momento dado.
    Lanza ValueError si la estación o los valores no son válidos.
    """
    if not es_estacion_valida(estacion):
        raise ValueError(f"Estación no registrada: {estacion}")
    if not 0 <= int(hora) <= 23:
        raise ValueError("La hora debe estar entre 0 y 23.")
    if not 0 <= int(dia_semana) <= 6:
        raise ValueError("El día debe estar entre 0 (lunes) y 6 (domingo).")

    from modelo import ATRIBUTOS, agregar_atributos
    registro = agregar_atributos(pd.DataFrame([{
        "tipo_estacion": TIPO_ESTACION[estacion],
        "hora": int(hora),
        "dia_semana": int(dia_semana),
        "es_festivo": int(es_festivo),
        "lluvia": int(lluvia),
        "evento_masivo": int(evento_masivo),
    }]))
    modelo = modelo or _obtener_modelo()
    return str(modelo.predict(registro[ATRIBUTOS])[0])


def penalizacion(nivel):
    """Minutos extra asociados a un nivel de congestión."""
    return PENALIZACION_MINUTOS[nivel]
