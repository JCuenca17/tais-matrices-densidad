"""Métricas para comparar la versión por módulos con la de una sola pieza."""
from __future__ import annotations

from qiskit import QuantumCircuit, transpile
from qiskit.primitives import StatevectorSampler
from qiskit.providers.fake_provider import GenericBackendV2


def metricas_compilado(qc: QuantumCircuit, backend=None, nivel: int = 3, semilla: int = 7) -> dict:
    """Profundidad y compuertas de dos qubits tras compilar para un equipo.

    Sin backend se usa un equipo genérico de 5 qubits, para comparar sin conexión.
    """
    backend = backend or GenericBackendV2(num_qubits=5, seed=semilla)
    isa = transpile(qc, backend=backend, optimization_level=nivel, seed_transpiler=semilla)
    dos_qubits = sum(1 for inst in isa.data if inst.operation.num_qubits == 2)
    return {"profundidad": isa.depth(), "compuertas_2q": dos_qubits,
            "operaciones": dict(isa.count_ops()), "circuito": isa}


def cuentas_aer(qc: QuantumCircuit, ruido_de=None, shots: int = 4096, semilla: int = 7, nivel: int = 3) -> dict:
    """Cuentas en AerSimulator: ideal si ruido_de es None, o con el modelo de ruido
    de ese equipo (p. ej. FakeTorino()). Admite medición a mitad de circuito e if_test. El nivel 3 elige qubits físicos
    según su ruido (con nivel 1 puede caer en un qubit con mucho error de lectura)."""
    from qiskit_aer import AerSimulator

    sim = AerSimulator.from_backend(ruido_de, seed_simulator=semilla) if ruido_de else AerSimulator(seed_simulator=semilla)
    isa = transpile(qc, backend=ruido_de or sim, optimization_level=nivel, seed_transpiler=semilla)
    return sim.run(isa, shots=shots).result().get_counts()


def prob_acierto_simulador(qc: QuantumCircuit, objetivo: str, shots: int = 4096, semilla: int = 7) -> float:
    resultado = StatevectorSampler(seed=semilla).run([qc], shots=shots).result()[0]
    cuentas = resultado.data.c.get_counts()
    return cuentas.get(objetivo, 0) / shots
