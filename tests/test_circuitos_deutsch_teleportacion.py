from circuitos import deutsch, teleportacion
from circuitos.metricas import cuentas_aer


def test_deutsch_distingue_las_cuatro_funciones():
    for nombre, (_, esperado) in deutsch.FUNCIONES.items():
        for qc in (deutsch.version_modular(nombre), deutsch.version_una_pieza(nombre)):
            assert cuentas_aer(qc, shots=1024) == {esperado: 1024}, nombre


def test_teleportacion_entrega_psi_en_simulador_ideal():
    for qc in (teleportacion.version_modular(), teleportacion.version_una_pieza()):
        assert teleportacion.prob_llego_psi(cuentas_aer(qc, shots=2048)) == 1.0


def test_teleportacion_sin_encoding_falla():
    """Control: si Bob no aplica Encoding, |psi> no llega siempre."""
    from qiskit import QuantumCircuit

    q, m, b = teleportacion._registros()
    qc = QuantumCircuit(q, m, b)
    teleportacion._preparar(qc, q)
    qc.compose(teleportacion.caja_init(), qubits=q, inplace=True)
    qc.compose(teleportacion.caja_decoding(), qubits=q, inplace=True)
    qc.measure(q[0], m[0])
    qc.measure(q[1], m[1])
    teleportacion._comprobar(qc, q, b)
    assert teleportacion.prob_llego_psi(cuentas_aer(qc, shots=2048)) < 0.9
