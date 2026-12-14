"""Pruebas de integración A* + árbol de decisión. Ejecutar desde la raíz:
python -m unittest discover -s pruebas -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from busqueda import buscar_ruta_a_estrella

HORA_PICO = {"hora": 18, "dia_semana": 1, "lluvia": 1}
DOMINGO_VALLE = {"hora": 13, "dia_semana": 6}


class PruebasIntegracion(unittest.TestCase):

    def test_sin_contexto_se_mantiene_el_resultado_original(self):
        r = buscar_ruta_a_estrella("Banderas", "Ricaurte")
        self.assertEqual(r["costo_total"], 13)
        self.assertNotIn("congestion", r)

    def test_con_contexto_el_costo_no_disminuye(self):
        base = buscar_ruta_a_estrella("Calle 100", "Ricaurte")
        for ctx in (HORA_PICO, DOMINGO_VALLE):
            r = buscar_ruta_a_estrella("Calle 100", "Ricaurte", ctx)
            self.assertGreaterEqual(r["costo_total"], base["costo_total"])

    def test_hora_pico_cuesta_mas_que_domingo_en_valle(self):
        pico = buscar_ruta_a_estrella("Calle 100", "Ricaurte", HORA_PICO)
        valle = buscar_ruta_a_estrella("Calle 100", "Ricaurte",
                                       DOMINGO_VALLE)
        self.assertGreater(pico["costo_total"], valle["costo_total"])

    def test_resultado_incluye_congestion_de_la_ruta(self):
        r = buscar_ruta_a_estrella("Banderas", "Ricaurte", HORA_PICO)
        self.assertEqual(set(r["congestion"]), set(r["ruta"][1:]))
        self.assertTrue(set(r["congestion"].values())
                        <= {"Bajo", "Medio", "Alto"})

    def test_origen_igual_destino_con_contexto(self):
        r = buscar_ruta_a_estrella("Ricaurte", "Ricaurte", HORA_PICO)
        self.assertEqual(r["costo_total"], 0)

    def test_estacion_inexistente_con_contexto(self):
        self.assertIsNone(
            buscar_ruta_a_estrella("Banderas", "Inventada", HORA_PICO))


if __name__ == "__main__":
    unittest.main()
