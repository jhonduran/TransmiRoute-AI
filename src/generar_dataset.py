"""
Generador del dataset simulado de congestión de TransmiRoute AI.

Crea 500 registros sintéticos: cada fila describe una estación en un momento
dado (hora, día, clima, eventos) y el nivel de congestión observado
(Bajo, Medio, Alto). Los datos NO son oficiales: se generan con reglas
plausibles más ruido aleatorio, con semilla fija para ser reproducibles.

Ejecutar desde la raíz:
    python src/generar_dataset.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

from conocimiento import TIPO_ESTACION, listar_estaciones

RAIZ = Path(__file__).resolve().parents[1]
RUTA_DATASET = RAIZ / "datos" / "dataset_congestion.csv"
SEMILLA = 42
N_REGISTROS = 500

COLUMNAS = [
    "id", "estacion", "tipo_estacion", "hora", "dia_semana",
    "es_festivo", "lluvia", "evento_masivo", "nivel_congestion",
]


def _puntaje_demanda(hora, dia_semana, es_festivo, tipo, lluvia, evento, ruido):
    """Puntaje latente de demanda; luego se discretiza en tres niveles."""
    laboral = dia_semana < 5 and not es_festivo
    if laboral:
        if hora in (6, 7, 8) or hora in (17, 18, 19):
            puntaje = 3.0          # hora pico
        elif 9 <= hora <= 16:
            puntaje = 1.2          # horas valle
        else:
            puntaje = 0.4          # madrugada / noche
    else:
        puntaje = 0.2 if hora < 10 or hora > 20 else 0.8

    puntaje += {"Portal": 1.5, "Intercambio": 1.0, "Regular": 0.0}[tipo]
    puntaje += 0.8 * lluvia + 1.2 * evento
    return puntaje + ruido


def _nivel(puntaje):
    if puntaje < 2.0:
        return "Bajo"
    if puntaje < 3.5:
        return "Medio"
    return "Alto"


def generar_dataset(n=N_REGISTROS, semilla=SEMILLA):
    rng = np.random.default_rng(semilla)
    estaciones = listar_estaciones()
    filas = []
    for i in range(1, n + 1):
        estacion = str(rng.choice(estaciones))
        tipo = TIPO_ESTACION[estacion]
        hora = int(rng.integers(5, 23))
        dia = int(rng.integers(0, 7))
        festivo = int(dia < 5 and rng.random() < 0.08)
        lluvia = int(rng.random() < 0.30)
        evento = int(rng.random() < 0.07)
        ruido = float(rng.normal(0, 0.6))
        puntaje = _puntaje_demanda(hora, dia, festivo, tipo, lluvia, evento, ruido)
        filas.append([i, estacion, tipo, hora, dia, festivo, lluvia, evento,
                      _nivel(puntaje)])
    return pd.DataFrame(filas, columns=COLUMNAS)


def guardar_dataset(ruta=RUTA_DATASET):
    df = generar_dataset()
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(ruta, index=False, encoding="utf-8")
    return df


if __name__ == "__main__":
    datos = guardar_dataset()
    print(f"Dataset generado: {RUTA_DATASET} ({len(datos)} registros)")
    print(datos["nivel_congestion"].value_counts().to_string())
