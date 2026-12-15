"""Protocolo de teleportación armado con las 4 cajas del libro (fig. 7.19).

Qubits: 0 = |psi> de Alice, 1 = mitad del par EPR en A, 2 = mitad del par EPR en B.
Init: par EPR común (H y CNot) entre los qubits 1 y 2.
Decoding: Alice junta |psi> con su mitad del par (CNot y H).
Measurement: Alice mide sus dos qubits en dos bits clásicos (M1, M2).
Encoding: Bob aplica X^M2 y Z^M1 a su qubit, que queda en |psi>.

Para comprobar que llegó |psi>, el estado se prepara con Ry(theta) Rz(phi) antes
de Init y, al final, Bob aplica la inversa y mide: si la teleportación funcionó,
ese tercer bit sale 0 siempre. La preparación y la comprobación no son cajas
del libro; solo sirven para medir el resultado.

La transmisión de los dos bits no es una caja: el libro aclara que es
comunicación, no cómputo.
"""
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

THETA = 1.1  # ángulos cualesquiera para que |psi> no sea un estado de la base
PHI = 0.7


def caja_init() -> QuantumCircuit:
    qc = QuantumCircuit(3, name="Init")
    qc.h(1)
    qc.cx(1, 2)
    return qc


def caja_decoding() -> QuantumCircuit:
    qc = QuantumCircuit(3, name="Decoding")
    qc.cx(0, 1)
    qc.h(0)
    return qc


def _registros():
    q = QuantumRegister(3, "q")
    m = ClassicalRegister(2, "m")  # m[0] = M1 (qubit 0), m[1] = M2 (qubit 1)
    b = ClassicalRegister(1, "bob")
    return q, m, b


def _preparar(qc: QuantumCircuit, q) -> None:
    qc.ry(THETA, q[0])
    qc.rz(PHI, q[0])


def _measurement_y_encoding(qc: QuantumCircuit, q, m, etiquetas: bool = False) -> None:
    if etiquetas:
        qc.barrier(label="Measurement")
    qc.measure(q[0], m[0])  # caja Measurement
    qc.measure(q[1], m[1])
    if etiquetas:
        qc.barrier(label="Encoding")
    with qc.if_test((m[1], 1)):  # caja Encoding: X^M2
        qc.x(q[2])
    with qc.if_test((m[0], 1)):  # Z^M1
        qc.z(q[2])


def _comprobar(qc: QuantumCircuit, q, b) -> None:
    qc.rz(-PHI, q[2])
    qc.ry(-THETA, q[2])
    qc.measure(q[2], b[0])


def version_modular() -> QuantumCircuit:
    q, m, b = _registros()
    qc = QuantumCircuit(q, m, b, name="teleportacion_modular")
    _preparar(qc, q)
    for caja in (caja_init(), caja_decoding()):
        qc.append(caja.to_gate(label=caja.name), q)
    _measurement_y_encoding(qc, q, m, etiquetas=True)
    _comprobar(qc, q, b)
    return qc


def version_una_pieza() -> QuantumCircuit:
    q, m, b = _registros()
    qc = QuantumCircuit(q, m, b, name="teleportacion_una_pieza")
    _preparar(qc, q)
    for caja in (caja_init(), caja_decoding()):
        qc.compose(caja, qubits=q, inplace=True)
    _measurement_y_encoding(qc, q, m)
    _comprobar(qc, q, b)
    return qc


def prob_llego_psi(cuentas: dict) -> float:
    """Fracción de disparos en que el bit de Bob salió 0 (|psi> llegó bien).

    Las claves vienen como 'bob m1m0' (registros separados por espacio).
    """
    total = sum(cuentas.values())
    bien = sum(v for k, v in cuentas.items() if k.split()[0] == "0")
    return bien / total
