"""Pruebas del árbol de decisión. Ejecutar desde la raíz:
python -m unittest discover -s pruebas -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from congestion import PENALIZACION_MINUTOS, penalizacion, predecir_congestion
from modelo import (ATRIBUTOS, CLASES, OBJETIVO, cargar_dataset,
                    dividir_datos, entrenar_y_evaluar, texto_reglas)


class PruebasModelo(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.modelo, cls.metricas = entrenar_y_evaluar()

    def test_division_80_20(self):
        self.assertEqual(self.metricas["entrenamiento"], 400)
        self.assertEqual(self.metricas["prueba"], 100)

    def test_division_conserva_proporcion_de_clases(self):
        df = cargar_dataset()
        _, _, y_ent, y_pru = dividir_datos(df)
        for clase in CLASES:
            self.assertAlmostEqual(
                (y_ent == clase).mean(), (df[OBJETIVO] == clase).mean(),
                delta=0.02)
            self.assertAlmostEqual(
                (y_pru == clase).mean(), (df[OBJETIVO] == clase).mean(),
                delta=0.02)

    def test_exactitud_minima(self):
        self.assertGreaterEqual(self.metricas["exactitud_prueba"], 0.70)
        self.assertGreaterEqual(
            self.metricas["validacion_cruzada_5"]["media"], 0.65)

    def test_supera_al_clasificador_trivial(self):
        mayoritaria = cargar_dataset()[OBJETIVO].value_counts(
            normalize=True).max()
        self.assertGreater(self.metricas["exactitud_prueba"], mayoritaria)

    def test_entrenamiento_reproducible(self):
        _, otra = entrenar_y_evaluar()
        self.assertEqual(otra["exactitud_prueba"],
                         self.metricas["exactitud_prueba"])
        self.assertEqual(otra["matriz_confusion"],
                         self.metricas["matriz_confusion"])

    def test_matriz_de_confusion_suma_el_conjunto_de_prueba(self):
        total = sum(sum(f) for f in self.metricas["matriz_confusion"])
        self.assertEqual(total, self.metricas["prueba"])

    def test_importancias_suman_uno(self):
        self.assertAlmostEqual(
            sum(self.metricas["importancia_atributos"].values()), 1.0,
            places=3)

    def test_reglas_del_arbol_legibles(self):
        reglas = texto_reglas(self.modelo)
        self.assertIn("class:", reglas)
        self.assertIn("es_hora_pico", reglas)

    def test_prediccion_devuelve_clase_valida(self):
        nivel = predecir_congestion("Banderas", 18, 1, modelo=self.modelo)
        self.assertIn(nivel, CLASES)

    def test_hora_pico_lluviosa_en_intercambio_es_alta(self):
        nivel = predecir_congestion("Banderas", 18, 1, lluvia=1,
                                    modelo=self.modelo)
        self.assertEqual(nivel, "Alto")

    def test_domingo_valle_en_estacion_regular_es_baja(self):
        nivel = predecir_congestion("Mandalay", 13, 6, modelo=self.modelo)
        self.assertEqual(nivel, "Bajo")

    def test_estacion_invalida_lanza_error(self):
        with self.assertRaises(ValueError):
            predecir_congestion("Estacion Inventada", 8, 1,
                                modelo=self.modelo)

    def test_hora_o_dia_fuera_de_rango_lanza_error(self):
        with self.assertRaises(ValueError):
            predecir_congestion("Banderas", 25, 1, modelo=self.modelo)
        with self.assertRaises(ValueError):
            predecir_congestion("Banderas", 8, 9, modelo=self.modelo)

    def test_penalizaciones_crecen_con_el_nivel(self):
        self.assertEqual(set(PENALIZACION_MINUTOS), set(CLASES))
        self.assertLess(penalizacion("Bajo"), penalizacion("Medio"))
        self.assertLess(penalizacion("Medio"), penalizacion("Alto"))

    def test_atributos_usados(self):
        self.assertEqual(len(ATRIBUTOS), 8)  # 1 categórico + 7 numéricos


if __name__ == "__main__":
    unittest.main()
