"""Grover de 2 qubits que busca |11>, armado con las 4 cajas del libro (fig. 7.7).

- version_modular(): cada caja entra al circuito como un bloque con nombre.
- version_una_pieza(): las mismas compuertas, puestas una tras otra sin bloques.
Con N = 4 elementos basta una iteración de Grover para acertar con probabilidad 1.
"""
from qiskit import QuantumCircuit

OBJETIVO = "11"


def caja_init() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="Init")
    qc.h([0, 1])
    return qc


def caja_oracle() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="Oracle")
    qc.cz(0, 1)  # cambia el signo de |11>
    return qc


def caja_amplification() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="Amplification")
    qc.h([0, 1])
    qc.x([0, 1])
    qc.cz(0, 1)
    qc.x([0, 1])
    qc.h([0, 1])
    return qc


def version_modular() -> QuantumCircuit:
    qc = QuantumCircuit(2, 2, name="grover_modular")
    for caja in (caja_init(), caja_oracle(), caja_amplification()):
        qc.append(caja.to_gate(label=caja.name), [0, 1])
    qc.measure([0, 1], [0, 1])  # caja Measurement
    return qc


def version_una_pieza() -> QuantumCircuit:
    qc = QuantumCircuit(2, 2, name="grover_una_pieza")
    for caja in (caja_init(), caja_oracle(), caja_amplification()):
        qc.compose(caja, inplace=True)
    qc.measure([0, 1], [0, 1])
    return qc
