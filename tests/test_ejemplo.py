"""Prueba del ejemplo inventado (biblioteca)."""
import numpy as np

from conftest import CASOS
from modularidad import cargar_caso, matriz_densidad


def test_diagonal_calculada_a_mano():
    # Grados (F1..F3, S1..S3) = 1 2 1 1 1 2; suman 8
    rho = matriz_densidad(cargar_caso(CASOS / "ejemplo.json"))
    assert np.allclose(np.diag(rho), np.array([1, 2, 1, 1, 1, 2]) / 8)
