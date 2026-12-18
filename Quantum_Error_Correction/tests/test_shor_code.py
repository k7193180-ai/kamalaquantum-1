import unittest

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, state_fidelity

from qec_shor import encode_shor
from syndrome_shor import shor_recovery


class ShorCodeTests(unittest.TestCase):
    def test_shor_encoding_has_three_equal_blocks(self) -> None:
        circuit = encode_shor(1.1, 0.7)
        self.assertEqual(circuit.num_qubits, 9)
        self.assertIn("cx", circuit.count_ops())
        self.assertIn("h", circuit.count_ops())

    def test_single_pauli_recovery_for_all_qubits(self) -> None:
        theta = 1.1
        phi = 0.7
        target = Statevector(encode_shor(theta, phi))

        for pauli in ("X", "Y", "Z"):
            for qubit in range(9):
                circuit = QuantumCircuit(17)
                source = encode_shor(theta, phi)
                circuit.compose(
                    source,
                    qubits=range(9),
                    front=True,
                    inplace=True,
                )

                if pauli == "X":
                    circuit.x(qubit)
                elif pauli == "Z":
                    circuit.z(qubit)
                else:
                    circuit.y(qubit)

                recovery = shor_recovery(qubit, pauli)
                for recovery_qubit in recovery.qubits:
                    if recovery.pauli == "X":
                        circuit.x(recovery_qubit)
                    elif recovery.pauli == "Z":
                        circuit.z(recovery_qubit)
                    else:
                        circuit.y(recovery_qubit)

                recovered_data = partial_trace(
                    Statevector(circuit),
                    list(range(9, 17)),
                )
                fidelity = state_fidelity(recovered_data, target)
                self.assertGreater(
                    fidelity,
                    1.0 - 1e-12,
                    f"{pauli} error on q{qubit} fidelity={fidelity}",
                )

    def test_recovery_validation(self) -> None:
        with self.assertRaises(ValueError):
            shor_recovery(9, "X")
        with self.assertRaises(ValueError):
            shor_recovery(0, "A")


if __name__ == "__main__":
    unittest.main()
