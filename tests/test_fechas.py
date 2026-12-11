import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fechas import etiqueta, fecha_de_notas, fechas_recientes, poner_fecha  # noqa: E402

HOY = date(2026, 12, 10)   # jueves


class FechaDeNotas(unittest.TestCase):
    def test_dia_y_mes_sueltos(self):
        self.assertEqual(fecha_de_notas("9/12", HOY), date(2026, 12, 9))
        self.assertEqual(fecha_de_notas("son del 09/12", HOY), date(2026, 12, 9))

    def test_con_anio(self):
        self.assertEqual(fecha_de_notas("09/12/2026", HOY), date(2026, 12, 9))
        self.assertEqual(fecha_de_notas("9/12/26", HOY), date(2026, 12, 9))

    def test_junto_a_las_notas_de_camaras(self):
        self.assertEqual(fecha_de_notas("SC2026185010 2 camaras\n9/12", HOY), date(2026, 12, 9))

    def test_sin_fecha(self):
        for notas in ("", None, "2 camaras", "inviable", "SC2026185010 inviable", "a las 10:30"):
            self.assertIsNone(fecha_de_notas(notas, HOY))

    def test_enero_mira_a_diciembre_del_anio_anterior(self):
        self.assertEqual(fecha_de_notas("30/12", date(2027, 1, 2)), date(2026, 12, 30))

    def test_fecha_imposible_futura_o_vieja_no_se_usa(self):
        self.assertIsNone(fecha_de_notas("31/11", HOY))
        self.assertIsNone(fecha_de_notas("15/12", HOY))        # futura; hace un año es vieja
        self.assertIsNone(fecha_de_notas("9/12/2025", HOY))
        self.assertIsNone(fecha_de_notas("1/9", HOY))          # más de 60 días atrás

    def test_un_dia_de_margen_por_el_reloj_en_utc(self):
        self.assertEqual(fecha_de_notas("11/12", HOY), date(2026, 12, 11))


class Botones(unittest.TestCase):
    def test_hoy_y_los_seis_dias_anteriores(self):
        fechas = fechas_recientes(HOY)
        self.assertEqual(fechas[0], HOY)
        self.assertEqual(fechas[1], date(2026, 12, 9))
        self.assertEqual(len(fechas), 7)
        self.assertEqual(fechas[-1], date(2026, 12, 4))

    def test_cruza_el_cambio_de_mes(self):
        self.assertEqual(fechas_recientes(date(2026, 12, 2))[3], date(2026, 11, 29))

    def test_etiqueta(self):
        self.assertEqual(etiqueta(date(2026, 12, 9)), "mie 09/12")
        self.assertEqual(etiqueta(HOY), "jue 10/12")

    def test_poner_fecha_a_todas_las_ordenes(self):
        ordenes = [{"orden": "OT1", "fecha": "10/12/2026"}, {"orden": "LS2", "fecha": "10/12/2026"}]
        poner_fecha(ordenes, date(2026, 12, 9))
        self.assertEqual([o["fecha"] for o in ordenes], ["09/12/2026", "09/12/2026"])


if __name__ == "__main__":
    unittest.main()
