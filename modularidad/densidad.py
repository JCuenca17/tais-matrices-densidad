"""Procedimiento 1 del capítulo 7: de las piezas de un sistema a sus módulos.

Pasos (Exman y Shmilovich, 2022, p. 126):
  1-2. Cajas (Structors) y funciones (Functionals) -> grafo bipartito.
  3.   Matriz laplaciana L = D - A.
  4.   Matriz de densidad rho = L / d(G), con d(G) la suma de grados.
  5-6. Proyectores: rho aplicada a cada ket de la base; su suma es rho.
  7-9. Partición de los proyectores en conjuntos disjuntos = módulos.

El orden de filas y columnas sigue al libro: primero las funciones (F) y luego las cajas (S).
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class Caso:
    nombre: str
    cajas: list[str]
    funciones: list[str]
    relaciones: list[tuple[str, str]]
    modulos_esperados: list[list[str]] | None = None

    @property
    def etiquetas(self) -> list[str]:
        return self.funciones + self.cajas


def cargar_caso(ruta: str | Path) -> Caso:
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    caso = Caso(nombre=datos["caso"], cajas=datos["piezas"], funciones=datos["funciones"],
                relaciones=[tuple(r) for r in datos["relaciones"]],
                modulos_esperados=datos.get("modulos_esperados"))
    _validar(caso)
    return caso


def _validar(caso: Caso) -> None:
    repetidas = set(caso.cajas) & set(caso.funciones)
    if repetidas:
        raise ValueError(f"Nombres usados como pieza y como función a la vez: {sorted(repetidas)}")
    for caja, funcion in caso.relaciones:
        if caja not in caso.cajas:
            raise ValueError(f"La relación usa la pieza '{caja}', que no está en 'piezas'")
        if funcion not in caso.funciones:
            raise ValueError(f"La relación usa la función '{funcion}', que no está en 'funciones'")


def adyacencia(caso: Caso) -> np.ndarray:
    idx = {e: i for i, e in enumerate(caso.etiquetas)}
    n = len(idx)
    a = np.zeros((n, n))
    for caja, funcion in caso.relaciones:
        i, j = idx[caja], idx[funcion]
        a[i, j] = a[j, i] = 1
    return a


def laplaciana(caso: Caso) -> np.ndarray:
    a = adyacencia(caso)
    return np.diag(a.sum(axis=1)) - a


def matriz_densidad(caso: Caso) -> np.ndarray:
    l = laplaciana(caso)
    traza = np.trace(l)
    if traza == 0:
        raise ValueError("El caso no tiene relaciones: la suma de grados es 0")
    return l / traza


def proyectores(rho: np.ndarray) -> list[np.ndarray]:
    """P_k = rho |k><k| para cada ket |k> de la base computacional (paso 5)."""
    n = rho.shape[0]
    base = np.eye(n)
    return [np.outer(rho @ base[k], base[k]) for k in range(n)]


def modulos(caso: Caso, tol: float = 1e-12) -> list[list[str]]:
    """Pasos 7-9: dos kets van al mismo módulo si comparten algún proyector no nulo."""
    rho = matriz_densidad(caso)
    proys = proyectores(rho)
    assert np.allclose(sum(proys), rho), "La suma de los proyectores debe ser rho (paso 6)"
    n = rho.shape[0]
    padre = list(range(n))

    def raiz(i: int) -> int:
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i

    for k, p in enumerate(proys):
        for j in np.nonzero(np.abs(p[:, k]) > tol)[0]:
            padre[raiz(int(j))] = raiz(k)
    grupos: dict[int, list[str]] = {}
    for i, etiqueta in enumerate(caso.etiquetas):
        grupos.setdefault(raiz(i), []).append(etiqueta)
    return list(grupos.values())


def numero_modulos_espectral(caso: Caso, tol: float = 1e-9) -> int:
    """Teorema 1 visto desde la laplaciana: cantidad de autovalores nulos."""
    return int(np.sum(np.abs(np.linalg.eigvalsh(laplaciana(caso))) < tol))


def dividir_fiedler(caso: Caso, modulo: list[str]) -> tuple[list[str], list[str]]:
    """Extensión: parte un módulo grande en dos con el vector de Fiedler.

    Se toma la laplaciana del módulo, el autovector del segundo autovalor más pequeño
    y se separan las piezas según el signo de su componente.
    """
    if len(modulo) < 3:
        raise ValueError("Un módulo de menos de 3 piezas no se divide")
    idx = [caso.etiquetas.index(e) for e in modulo]
    sub = laplaciana(caso)[np.ix_(idx, idx)]
    sub = sub - np.diag(np.diag(sub))
    sub = np.diag(-sub.sum(axis=1)) + sub
    _, vectores = np.linalg.eigh(sub)
    fiedler = vectores[:, 1]
    a = [e for e, v in zip(modulo, fiedler) if v < 0]
    b = [e for e, v in zip(modulo, fiedler) if v >= 0]
    return a, b


def mismos_modulos(obtenidos: list[list[str]], esperados: list[list[str]]) -> bool:
    return {frozenset(m) for m in obtenidos} == {frozenset(m) for m in esperados}
