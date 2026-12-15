"""Corre los tres circuitos en el simulador y guarda los resultados.

    python -m circuitos.simulador

Para cada caso y cada versión (modular y de una pieza) anota:
- acierto ideal (AerSimulator sin ruido),
- acierto con el ruido de un equipo IBM (FakeTorino, copia sin conexión del equipo real),
- profundidad y compuertas de dos qubits tras compilar para ese equipo.
Escribe resultados/simulador.json y los dibujos de los circuitos en resultados/figuras/.
"""
from __future__ import annotations

import json
from pathlib import Path

from qiskit_ibm_runtime.fake_provider import FakeTorino

from circuitos import deutsch, grover, teleportacion
from circuitos.metricas import cuentas_aer, metricas_compilado

SHOTS = 4096
RAIZ = Path(__file__).resolve().parent.parent / "resultados"


def _acierto(caso: str, cuentas: dict, esperado: str | None = None) -> float:
    total = sum(cuentas.values())
    if caso == "teleportacion":
        return teleportacion.prob_llego_psi(cuentas)
    return cuentas.get(esperado, 0) / total


def _circuitos():
    """(caso, variante, versión, circuito, resultado esperado)."""
    for nombre, (_, esperado) in deutsch.FUNCIONES.items():
        yield "deutsch", nombre, "modular", deutsch.version_modular(nombre), esperado
        yield "deutsch", nombre, "una_pieza", deutsch.version_una_pieza(nombre), esperado
    yield "grover", "objetivo_11", "modular", grover.version_modular(), grover.OBJETIVO
    yield "grover", "objetivo_11", "una_pieza", grover.version_una_pieza(), grover.OBJETIVO
    yield "teleportacion", "psi", "modular", teleportacion.version_modular(), None
    yield "teleportacion", "psi", "una_pieza", teleportacion.version_una_pieza(), None


def ejecutar(shots: int = SHOTS) -> list[dict]:
    equipo = FakeTorino()
    filas = []
    for caso, variante, version, qc, esperado in _circuitos():
        ideal = cuentas_aer(qc, shots=shots)
        ruido = cuentas_aer(qc, ruido_de=equipo, shots=shots)
        m = metricas_compilado(qc, backend=equipo)
        filas.append({
            "caso": caso, "variante": variante, "version": version,
            "acierto_ideal": round(_acierto(caso, ideal, esperado), 4),
            "acierto_ruido": round(_acierto(caso, ruido, esperado), 4),
            "profundidad": m["profundidad"], "compuertas_2q": m["compuertas_2q"],
            "cuentas_ruido": ruido,
        })
    return filas


def dibujar() -> None:
    carpeta = RAIZ / "figuras"
    carpeta.mkdir(parents=True, exist_ok=True)
    dibujos = {
        "deutsch_modular": deutsch.version_modular(),
        "deutsch_una_pieza": deutsch.version_una_pieza(),
        "grover_modular": grover.version_modular(),
        "grover_una_pieza": grover.version_una_pieza(),
        "teleportacion_modular": teleportacion.version_modular(),
        "teleportacion_una_pieza": teleportacion.version_una_pieza(),
    }
    for nombre, qc in dibujos.items():
        fig = qc.draw("mpl", fold=-1)
        fig.savefig(carpeta / f"{nombre}.png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    RAIZ.mkdir(exist_ok=True)
    filas = ejecutar()
    (RAIZ / "simulador.json").write_text(json.dumps({"equipo_ruido": "FakeTorino", "shots": SHOTS, "filas": filas},
                                                    ensure_ascii=False, indent=2), encoding="utf-8")
    dibujar()
    for f in filas:
        print(f"{f['caso']:14} {f['variante']:22} {f['version']:9} ideal={f['acierto_ideal']:.3f} "
              f"ruido={f['acierto_ruido']:.3f} prof={f['profundidad']:3} 2q={f['compuertas_2q']}")
