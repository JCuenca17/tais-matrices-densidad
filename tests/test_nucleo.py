"""Pruebas del cálculo con ejemplos pequeños."""
import pytest

from modularidad import Caso, dividir_fiedler, modulos, mismos_modulos


def test_cadena_se_divide_con_fiedler():
    # A-f1-B-f2-C-f3-D: todo conectado (1 módulo), Fiedler lo parte por la mitad.
    caso = Caso("cadena", ["A", "B", "C", "D"], ["f1", "f2", "f3"],
                [("A", "f1"), ("B", "f1"), ("B", "f2"), ("C", "f2"), ("C", "f3"), ("D", "f3")])
    (unico,) = modulos(caso)
    a, b = dividir_fiedler(caso, unico)
    assert {frozenset(a), frozenset(b)} in (
        {frozenset({"A", "f1", "B"}), frozenset({"f2", "C", "f3", "D"})},
        {frozenset({"A", "f1", "B", "f2"}), frozenset({"C", "f3", "D"})})


def test_relacion_con_caja_inexistente():
    from modularidad.densidad import _validar
    with pytest.raises(ValueError):
        _validar(Caso("malo", ["A"], ["f"], [("Z", "f")]))


def test_mismos_modulos_ignora_el_orden():
    assert mismos_modulos([["a", "b"], ["c"]], [["c"], ["b", "a"]])
