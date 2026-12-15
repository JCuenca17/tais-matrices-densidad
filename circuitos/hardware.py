"""Corre los 12 circuitos en un equipo real de IBM en un solo trabajo.

    python -m circuitos.hardware enviar [equipo]   # compila, envía y guarda el id
    python -m circuitos.hardware recoger           # espera y guarda los resultados

Usa la cuenta guardada con QiskitRuntimeService.save_account (fuera del repositorio).
Escribe resultados/hardware_trabajo.json y resultados/hardware.json.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from qiskit import transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

from circuitos.simulador import _circuitos

SHOTS = 4096
SEMILLA = 7
RAIZ = Path(__file__).resolve().parent.parent / "resultados"
TRABAJO = RAIZ / "hardware_trabajo.json"


def enviar(nombre_equipo: str = "ibm_kingston") -> str:
    servicio = QiskitRuntimeService()
    equipo = servicio.backend(nombre_equipo)
    filas, isas = [], []
    for caso, variante, version, qc, esperado in _circuitos():
        isa = transpile(qc, backend=equipo, optimization_level=3, seed_transpiler=SEMILLA)
        isas.append(isa)
        filas.append({"caso": caso, "variante": variante, "version": version, "esperado": esperado,
                      "profundidad": isa.depth(),
                      "compuertas_2q": sum(1 for i in isa.data if i.operation.num_qubits == 2),
                      "qubits_fisicos": isa.layout.initial_index_layout(filter_ancillas=True)})
    trabajo = SamplerV2(mode=equipo).run(isas, shots=SHOTS)
    RAIZ.mkdir(exist_ok=True)
    TRABAJO.write_text(json.dumps({"id": trabajo.job_id(), "equipo": nombre_equipo, "shots": SHOTS,
                                   "enviado": datetime.now(timezone.utc).isoformat(), "filas": filas},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
    return trabajo.job_id()


def recoger() -> list[dict]:
    datos = json.loads(TRABAJO.read_text(encoding="utf-8"))
    trabajo = QiskitRuntimeService().job(datos["id"])
    resultado = trabajo.result()
    filas = []
    for fila, pub in zip(datos["filas"], resultado):
        if fila["caso"] == "teleportacion":
            cuentas = pub.data.bob.get_counts()
            acierto = cuentas.get("0", 0) / SHOTS
            cuentas = {"bob=" + k: v for k, v in cuentas.items()}
        else:
            cuentas = pub.data.c.get_counts()
            acierto = cuentas.get(fila["esperado"], 0) / SHOTS
        filas.append({**fila, "acierto_hardware": round(acierto, 4), "cuentas": cuentas})
    uso = trabajo.usage_estimation if hasattr(trabajo, "usage_estimation") else None
    salida = {"id": datos["id"], "equipo": datos["equipo"], "shots": SHOTS, "enviado": datos["enviado"],
              "uso_segundos": trabajo.usage(), "estimacion": uso, "filas": filas}
    (RAIZ / "hardware.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    return filas


if __name__ == "__main__":
    if sys.argv[1:2] == ["enviar"]:
        print("trabajo", enviar(*sys.argv[2:3]))
    else:
        for f in recoger():
            print(f"{f['caso']:14} {f['variante']:22} {f['version']:9} hardware={f['acierto_hardware']:.3f} "
                  f"prof={f['profundidad']} 2q={f['compuertas_2q']} qubits={f['qubits_fisicos']}")
