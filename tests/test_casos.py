"""Revisa todos los archivos de casos/: los módulos calculados deben ser los esperados."""
import pytest

from ayuda import comprobar_caso
from conftest import CASOS

ARCHIVOS = sorted(p.name for p in CASOS.glob("*.json") if p.name != "plantilla.json")


@pytest.mark.parametrize("archivo", ARCHIVOS)
def test_modulos(archivo):
    comprobar_caso(archivo)
