"""Comprobación común: la usan las pruebas de cada caso."""
import numpy as np

from conftest import CASOS
from modularidad import (cargar_caso, matriz_densidad, modulos, mismos_modulos,
                         numero_modulos_espectral)


def comprobar_caso(archivo: str) -> None:
    caso = cargar_caso(CASOS / archivo)
    rho = matriz_densidad(caso)
    assert np.allclose(rho, rho.T), "rho debe ser simétrica"
    assert np.isclose(np.trace(rho), 1), "rho debe tener traza 1"
    assert np.all(np.linalg.eigvalsh(rho) > -1e-12), "rho no debe tener autovalores negativos"
    obtenidos = modulos(caso)
    assert len(obtenidos) == numero_modulos_espectral(caso), "Proyectores y autovalores no coinciden"
    assert caso.modulos_esperados, f"Falta 'modulos_esperados' en {archivo}"
    assert mismos_modulos(obtenidos, caso.modulos_esperados), (
        f"El programa dio {obtenidos} y se esperaba {caso.modulos_esperados}")
