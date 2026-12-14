"""Pruebas del dataset simulado. Ejecutar desde la raíz:
python -m unittest discover -s pruebas -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from conocimiento import BASE_CONOCIMIENTO, TIPO_ESTACION
from generar_dataset import COLUMNAS, RUTA_DATASET, generar_dataset


class PruebasDataset(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(RUTA_DATASET)

    def test_tiene_500_registros(self):
        self.assertEqual(len(self.df), 500)

    def test_columnas_esperadas(self):
        self.assertEqual(list(self.df.columns), COLUMNAS)

    def test_sin_valores_nulos(self):
        self.assertEqual(int(self.df.isnull().sum().sum()), 0)

    def test_estaciones_y_tipos_validos(self):
        self.assertTrue(set(self.df["estacion"]) <= set(BASE_CONOCIMIENTO))
        for _, fila in self.df.iterrows():
            self.assertEqual(fila["tipo_estacion"],
                             TIPO_ESTACION[fila["estacion"]])

    def test_rangos_de_valores(self):
        self.assertTrue(self.df["hora"].between(5, 22).all())
        self.assertTrue(self.df["dia_semana"].between(0, 6).all())
        for col in ("es_festivo", "lluvia", "evento_masivo"):
            self.assertTrue(self.df[col].isin([0, 1]).all())

    def test_clases_validas_y_presentes(self):
        self.assertEqual(set(self.df["nivel_congestion"]),
                         {"Bajo", "Medio", "Alto"})

    def test_ninguna_clase_domina_en_exceso(self):
        proporcion = self.df["nivel_congestion"].value_counts(normalize=True)
        self.assertLess(proporcion.max(), 0.70)
        self.assertGreater(proporcion.min(), 0.05)

    def test_generacion_reproducible(self):
        pd.testing.assert_frame_equal(generar_dataset(), generar_dataset())

    def test_csv_coincide_con_el_generador(self):
        pd.testing.assert_frame_equal(self.df, generar_dataset())


if __name__ == "__main__":
    unittest.main()
