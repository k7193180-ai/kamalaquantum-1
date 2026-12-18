import unittest

from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, partial_trace, state_fidelity

from qec_encoders import build_bit_flip_circuit, extract_bit_flip_syndrome
from syndrome_decoder import (
    decode_bit_flip_syndrome,
    normalize_bit_flip_syndrome,
)


class BitFlipCodeTests(unittest.TestCase):
    def test_syndrome_lookup(self) -> None:
        expected = {
            "00": (None, "I"),
            "01": (0, "X"),
            "11": (1, "X"),
            "10": (2, "X"),
        }
        for syndrome, (qubit, pauli) in expected.items():
            action = decode_bit_flip_syndrome(syndrome)
            self.assertEqual(action.data_qubit, qubit)
            self.assertEqual(action.pauli, pauli)

    def test_invalid_syndrome(self) -> None:
        for syndrome in ("", "0", "000", "02", "xx"):
            with self.assertRaises(ValueError):
                normalize_bit_flip_syndrome(syndrome)

    def test_single_x_errors_restore_arbitrary_state(self) -> None:
        theta = 1.1
        phi = 0.7

        amplitudes = [
            __import__("cmath").cos(theta / 2),
            0,
            0,
            0,
            0,
            0,
            0,
            __import__("cmath").exp(1j * phi) * __import__("cmath").sin(theta / 2),
        ]
        target = DensityMatrix(amplitudes)

        for error_position in (None, 0, 1, 2):
            circuit = QuantumCircuit(5)
            circuit.u(theta, phi, 0.0, 0)
            circuit.cx(0, 1)
            circuit.cx(0, 2)
            if error_position is not None:
                circuit.x(error_position)
            extract_bit_flip_syndrome(circuit)
            if error_position is not None:
                circuit.x(error_position)

            recovered_data = partial_trace(Statevector(circuit), [3, 4])
            fidelity = state_fidelity(recovered_data, target)
            self.assertGreater(fidelity, 1.0 - 1e-12)

    def test_measured_syndrome_circuit_is_valid(self) -> None:
        for error_position in (None, 0, 1, 2):
            circuit, _, _ = build_bit_flip_circuit(
                theta=0.8,
                phi=0.3,
                error_position=error_position,
            )
            self.assertIn("measure", circuit.count_ops())
            self.assertIn("if_else", circuit.count_ops())


if __name__ == "__main__":
    unittest.main()
