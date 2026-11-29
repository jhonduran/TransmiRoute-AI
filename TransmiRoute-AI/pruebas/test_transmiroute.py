"""Pruebas automáticas del proyecto. Ejecutar desde la raíz:
python -m unittest discover -s pruebas -v
"""

import sys
import unittest
from pathlib import Path

# Permite importar los módulos ubicados en ../src
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reglas import (
    es_estacion_valida,
    estaciones_conectadas,
    obtener_costo,
)
from busqueda import buscar_ruta_a_estrella


class PruebasTransmiRoute(unittest.TestCase):

    def test_estacion_existente(self):
        self.assertTrue(es_estacion_valida("Banderas"))

    def test_estacion_inexistente(self):
        self.assertFalse(es_estacion_valida("Estacion Inventada"))

    def test_conexion_directa(self):
        self.assertTrue(estaciones_conectadas("Banderas", "Mandalay"))

    def test_sin_conexion_directa(self):
        self.assertFalse(estaciones_conectadas("Banderas", "Ricaurte"))

    def test_costo_conexion(self):
        self.assertEqual(obtener_costo("Banderas", "Mandalay"), 4)

    def test_busqueda_ruta(self):
        resultado = buscar_ruta_a_estrella("Banderas", "Ricaurte")
        self.assertIsNotNone(resultado)
        self.assertEqual(resultado["ruta"][0], "Banderas")
        self.assertEqual(resultado["ruta"][-1], "Ricaurte")
        self.assertEqual(resultado["costo_total"], 13)

    def test_origen_igual_destino(self):
        resultado = buscar_ruta_a_estrella("Ricaurte", "Ricaurte")
        self.assertEqual(resultado["ruta"], ["Ricaurte"])
        self.assertEqual(resultado["costo_total"], 0)

    def test_estacion_no_registrada(self):
        self.assertIsNone(
            buscar_ruta_a_estrella("Banderas", "Estacion Inventada")
        )


if __name__ == "__main__":
    unittest.main()
