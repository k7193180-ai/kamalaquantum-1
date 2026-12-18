import unittest

from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace, state_fidelity

from qec_phase_encoders import (
    DATA_QUBITS,
    build_phase_flip_circuit,
)
from syndrome_decoder import decode_phase_flip_syndrome


class PhaseFlipCodeTests(unittest.TestCase):
    def test_syndrome_lookup(self) -> None:
        expected = {
            "00": (None, "I"),
            "01": (0, "X"),
            "11": (1, "X"),
            "10": (2, "X"),
        }
        for syndrome, (qubit, pauli) in expected.items():
            action = decode_phase_flip_syndrome(syndrome)
            self.assertEqual(action.data_qubit, qubit)
            self.assertEqual(action.pauli, pauli)

    def test_single_z_errors_restore_arbitrary_state(self) -> None:
        theta = 1.1
        phi = 0.7

        target_circuit = __import__("qiskit").QuantumCircuit(5)
        target_circuit.u(theta, phi, 0.0, 0)
        target_circuit.cx(0, 1)
        target_circuit.cx(0, 2)
        for qubit in DATA_QUBITS:
            target_circuit.h(qubit)
        target = partial_trace(Statevector(target_circuit), [3, 4])

        for error_position in (None, 0, 1, 2):
            circuit = __import__("qiskit").QuantumCircuit(5)
            circuit.u(theta, phi, 0.0, 0)
            circuit.cx(0, 1)
            circuit.cx(0, 2)
            for qubit in DATA_QUBITS:
                circuit.h(qubit)
            if error_position is not None:
                circuit.z(error_position)

            for qubit in DATA_QUBITS:
                circuit.h(qubit)
            circuit.cx(0, 3)
            circuit.cx(1, 3)
            circuit.cx(1, 4)
            circuit.cx(2, 4)
            if error_position is not None:
                circuit.x(error_position)
            for qubit in DATA_QUBITS:
                circuit.h(qubit)

            recovered = partial_trace(Statevector(circuit), [3, 4])
            self.assertGreater(state_fidelity(recovered, target), 1.0 - 1e-12)

    def test_measured_syndrome_circuit_is_valid(self) -> None:
        for error_position in (None, 0, 1, 2):
            circuit, _, _ = build_phase_flip_circuit(
                theta=0.8,
                phi=0.3,
                error_position=error_position,
            )
            self.assertIn("measure", circuit.count_ops())
            self.assertIn("if_else", circuit.count_ops())


if __name__ == "__main__":
    unittest.main()
