"""Que pestañas pasan al Sheet del mes nuevo.

  python -m unittest tests.test_nuevo_mes_tabs -v

Solo mira las listas de src/nuevo_mes.py, sin importarlo (necesita gspread y credenciales).
"""
import ast
import unittest
from pathlib import Path

FUENTE = Path(__file__).resolve().parents[1] / "src" / "nuevo_mes.py"
RETIRADOS = ["ERCS", "LUIS E", "YOHAN", "CRISTIAN"]


def lista(nombre):
    for nodo in ast.parse(FUENTE.read_text()).body:
        if isinstance(nodo, ast.Assign) and nodo.targets[0].id == nombre:
            return ast.literal_eval(nodo.value)
    raise AssertionError(f"{nombre} no esta en {FUENTE.name}")


class PestanasDelMesNuevo(unittest.TestCase):

    def test_quien_ya_no_trabaja_no_pasa_al_mes_nuevo(self):
        # Una pestaña que no esta en ninguna lista se copia ENTERA: no basta con sacar a
        # alguien de TABS_TECNICOS, tiene que estar en TABS_OMITIR.
        for retirado in RETIRADOS:
            self.assertIn(retirado, lista("TABS_OMITIR"))
            self.assertNotIn(retirado, lista("TABS_TECNICOS"))

    def test_los_de_alarmas_tienen_pestana(self):
        for tecnico in lista("TECNICOS_ALARMAS"):
            self.assertIn(tecnico, lista("TABS_TECNICOS"))


if __name__ == "__main__":
    unittest.main()
