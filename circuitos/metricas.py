"""Métricas para comparar la versión por módulos con la de una sola pieza."""
from __future__ import annotations

from qiskit import QuantumCircuit, transpile
from qiskit.primitives import StatevectorSampler
from qiskit.providers.fake_provider import GenericBackendV2


def metricas_compilado(qc: QuantumCircuit, backend=None, nivel: int = 1, semilla: int = 7) -> dict:
    """Profundidad y compuertas de dos qubits tras compilar para un equipo.

    Sin backend se usa un equipo genérico de 5 qubits, para comparar sin conexión.
    """
    backend = backend or GenericBackendV2(num_qubits=5, seed=semilla)
    isa = transpile(qc, backend=backend, optimization_level=nivel, seed_transpiler=semilla)
    dos_qubits = sum(1 for inst in isa.data if inst.operation.num_qubits == 2)
    return {"profundidad": isa.depth(), "compuertas_2q": dos_qubits,
            "operaciones": dict(isa.count_ops()), "circuito": isa}


def prob_acierto_simulador(qc: QuantumCircuit, objetivo: str, shots: int = 4096, semilla: int = 7) -> float:
    resultado = StatevectorSampler(seed=semilla).run([qc], shots=shots).result()[0]
    cuentas = resultado.data.c.get_counts()
    return cuentas.get(objetivo, 0) / shots
