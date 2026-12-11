"""Fecha de las ordenes de alarmas cuando el screenshot no es de hoy.

Sin dependencias externas a proposito: se prueba con `python -m unittest discover -s tests`.
"""
import re
from datetime import date, datetime, timedelta

FORMATO = "%d/%m/%Y"
_DIAS = ["lun", "mar", "mie", "jue", "vie", "sab", "dom"]
# "9/12", "09/12/2026" o "9/12/26" sueltos en el mensaje; no casa con codigos ni con horas.
_FECHA_EN_NOTAS = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}|\d{2}))?(?![\d/])")
# Una fecha escrita a mano solo vale si es reciente: mas atras o en el futuro es un error
# de tecleo, y es mejor no usarla (el resumen ensena la fecha y se puede cambiar).
_MAX_DIAS_ATRAS = 60


def _hoy(hoy: date | None = None) -> date:
    return hoy or datetime.now().date()


def fecha_de_notas(notas: str, hoy: date | None = None) -> date | None:
    """La fecha que el usuario escribio junto al screenshot ("9/12"), o None.

    Sin anio se toma la mas reciente que no sea futura. Se admite un dia de margen hacia
    delante porque el reloj del servidor va en UTC.
    """
    hoy = _hoy(hoy)
    m = _FECHA_EN_NOTAS.search(notas or "")
    if not m:
        return None
    dia, mes = int(m.group(1)), int(m.group(2))
    limite = hoy + timedelta(days=1)
    if m.group(3):
        anio = int(m.group(3))
        candidatos = [anio + 2000 if anio < 100 else anio]
    else:
        candidatos = [hoy.year, hoy.year - 1]
    for anio in candidatos:
        try:
            fecha = date(anio, mes, dia)
        except ValueError:
            return None
        if fecha <= limite:
            return fecha if (hoy - fecha).days <= _MAX_DIAS_ATRAS else None
    return None


def fechas_recientes(hoy: date | None = None, dias: int = 7) -> list[date]:
    """Hoy y los dias anteriores, para elegir con un boton de que dia es el screenshot."""
    hoy = _hoy(hoy)
    return [hoy - timedelta(days=i) for i in range(dias)]


def etiqueta(fecha: date) -> str:
    return f"{_DIAS[fecha.weekday()]} {fecha.strftime('%d/%m')}"


def poner_fecha(ordenes: list[dict], fecha: date) -> None:
    """Todas las ordenes de un screenshot son del mismo dia: se les pone esa fecha."""
    for o in ordenes:
        o["fecha"] = fecha.strftime(FORMATO)
