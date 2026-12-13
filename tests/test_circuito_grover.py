from circuitos.grover import OBJETIVO, version_modular, version_una_pieza
from circuitos.metricas import metricas_compilado, prob_acierto_simulador


def test_grover_acierta_en_simulador():
    for qc in (version_modular(), version_una_pieza()):
        assert prob_acierto_simulador(qc, OBJETIVO) > 0.99


def test_metricas_se_calculan():
    m = metricas_compilado(version_modular())
    assert m["profundidad"] > 0 and m["compuertas_2q"] >= 2
