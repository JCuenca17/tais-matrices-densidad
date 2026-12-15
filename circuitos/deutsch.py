"""Algoritmo de Deutsch armado con las 4 cajas del libro (fig. 7.3).

Init: el qubit 1 entra como |1> y se aplica H a los dos qubits.
Uf: el oráculo de la función desconocida f: {0,1} -> {0,1}.
GlobalProperty: H sobre el qubit 0, que junta f(0) y f(1) por interferencia.
Measurement: se mide solo el qubit 0; 0 = constante, 1 = balanceada.

Las cuatro funciones posibles están en FUNCIONES; con una sola evaluación de Uf
el algoritmo distingue las constantes de las balanceadas.
"""
from qiskit import QuantumCircuit

# nombre -> (tipo esperado, resultado que debe medirse en el qubit 0)
FUNCIONES = {
    "constante_0": ("constante", "0"),
    "constante_1": ("constante", "0"),
    "balanceada_identidad": ("balanceada", "1"),
    "balanceada_negacion": ("balanceada", "1"),
}


def caja_init() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="Init")
    qc.x(1)  # el qubit auxiliar entra como |1>
    qc.h([0, 1])
    return qc


def caja_uf(funcion: str) -> QuantumCircuit:
    qc = QuantumCircuit(2, name="Uf")
    if funcion == "constante_0":
        pass  # f(x) = 0: no cambia nada
    elif funcion == "constante_1":
        qc.x(1)  # f(x) = 1
    elif funcion == "balanceada_identidad":
        qc.cx(0, 1)  # f(x) = x
    elif funcion == "balanceada_negacion":
        qc.cx(0, 1)
        qc.x(1)  # f(x) = 1 - x
    else:
        raise ValueError(f"Función desconocida: {funcion}")
    return qc


def caja_global_property() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="GlobalProperty")
    qc.h(0)
    return qc


def _cajas(funcion: str) -> list[QuantumCircuit]:
    return [caja_init(), caja_uf(funcion), caja_global_property()]


def version_modular(funcion: str = "balanceada_identidad") -> QuantumCircuit:
    qc = QuantumCircuit(2, 1, name=f"deutsch_modular_{funcion}")
    for caja in _cajas(funcion):
        qc.append(caja.to_gate(label=caja.name), [0, 1])
    qc.measure(0, 0)  # caja Measurement
    return qc


def version_una_pieza(funcion: str = "balanceada_identidad") -> QuantumCircuit:
    qc = QuantumCircuit(2, 1, name=f"deutsch_una_pieza_{funcion}")
    for caja in _cajas(funcion):
        qc.compose(caja, inplace=True)
    qc.measure(0, 0)
    return qc
