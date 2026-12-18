import unittest

from qiskit import QuantumCircuit

from recovery import RecoveryAction, apply_recovery
from syndrome_decoder import (
    BitFlipSyndromeDecoder,
    decode_bit_flip_syndrome,
)
from syndrome_shor import shor_recovery_action
from qiskit.quantum_info import Statevector
from qec_shor import build_shor_circuit
from qiskit_aer import AerSimulator
from syndrome_shor import ShorSyndromeDecoder


class SyndromeDecoderTests(unittest.TestCase):
    def test_shared_three_qubit_decoder(self) -> None:
        decoder = BitFlipSyndromeDecoder()
        expected = {
            "00": RecoveryAction("I"),
            "01": RecoveryAction("X", (0,)),
            "11": RecoveryAction("X", (1,)),
            "10": RecoveryAction("X", (2,)),
        }
        for syndrome, action in expected.items():
            self.assertEqual(decoder.decode(syndrome), action)

    def test_malformed_syndromes_are_rejected(self) -> None:
        decoder = BitFlipSyndromeDecoder()
        for syndrome in ("", "0", "000", "02", "xx", None):
            with self.assertRaises(ValueError):
                decoder.decode(syndrome)  # type: ignore[arg-type]

    def test_apply_recovery_is_validated(self) -> None:
        circuit = QuantumCircuit(3)
        apply_recovery(circuit, RecoveryAction("X", (1,)))
        self.assertEqual(circuit.count_ops()["x"], 1)

        with self.assertRaises(ValueError):
            apply_recovery(circuit, RecoveryAction("X", (3,)))
        with self.assertRaises(ValueError):
            apply_recovery(circuit, RecoveryAction("I", (0,)))

    def test_legacy_and_shared_actions_agree(self) -> None:
        legacy = decode_bit_flip_syndrome("11")
        shared = BitFlipSyndromeDecoder().decode("11")
        self.assertEqual(legacy.data_qubit, shared.qubits[0])
        self.assertEqual(legacy.pauli, shared.pauli)

    def test_shor_shared_action(self) -> None:
        for pauli in ("X", "Y", "Z"):
            action = shor_recovery_action(4, pauli)
            self.assertEqual(action.pauli, pauli)
            self.assertEqual(action.qubits, (4,))

    def test_shor_x_syndromes_cover_all_qubits(self) -> None:
        decoder = ShorSyndromeDecoder()
        observed = {}
        for qubit in range(9):
            circuit, _, _, _ = build_shor_circuit(
                theta=1.1,
                phi=0.7,
                error_qubit=qubit,
                error_pauli="X",
            )
            counts = (
                AerSimulator(method="statevector")
                .run(circuit, shots=100)
                .result()
                .get_counts()
            )
            syndrome = next(iter(counts))
            action = decoder.decode(syndrome)
            observed[qubit] = action
            self.assertEqual(action.pauli, "X")
            self.assertEqual(action.qubits, (qubit,))

    def test_shor_z_and_y_syndromes_cover_all_qubits(self) -> None:
        decoder = ShorSyndromeDecoder()
        for pauli in ("Z", "Y"):
            for qubit in range(9):
                circuit, _, _, _ = build_shor_circuit(
                    theta=1.1,
                    phi=0.7,
                    error_qubit=qubit,
                    error_pauli=pauli,
                )
                counts = (
                    AerSimulator(method="statevector")
                    .run(circuit, shots=100)
                    .result()
                    .get_counts()
                )
                syndrome = next(iter(counts))
                action = decoder.decode(syndrome)
                self.assertEqual(action.pauli, pauli)
                if pauli == "Z":
                    expected_qubit = (qubit // 3) * 3
                    self.assertEqual(action.qubits, (expected_qubit,))
                else:
                    self.assertEqual(action.qubits, (qubit,))


if __name__ == "__main__":
    unittest.main()
