"""Diseño modular mediante la matriz de densidad (Exman y Shmilovich, 2022, cap. 7)."""
from .densidad import (Caso, cargar_caso, laplaciana, matriz_densidad, proyectores,
                       modulos, numero_modulos_espectral, dividir_fiedler, mismos_modulos)

__all__ = ["Caso", "cargar_caso", "laplaciana", "matriz_densidad", "proyectores",
           "modulos", "numero_modulos_espectral", "dividir_fiedler", "mismos_modulos"]
