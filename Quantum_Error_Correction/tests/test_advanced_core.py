import unittest

from advanced_core import run_controlled_correction


class AdvancedCorrectionCoreTests(unittest.TestCase):
    def test_automatic_bit_flip_correction(self) -> None:
        for qubit in range(3):
            result = run_controlled_correction(
                code="bit-flip",
                pauli="X",
                qubit=qubit,
                shots=100,
                seed=2026,
            )
            self.assertTrue(result.successful)
            self.assertEqual(result.detected_qubit, qubit)
            self.assertEqual(result.correction.pauli, "X")

    def test_manual_mode_does_not_correct(self) -> None:
        result = run_controlled_correction(
            code="bit-flip",
            pauli="X",
            qubit=1,
            mode="manual",
        )
        self.assertFalse(result.successful)
        self.assertEqual(result.fidelity_after, 0.0)

    def test_phase_flip_correction(self) -> None:
        for qubit in range(3):
            result = run_controlled_correction(
                code="phase-flip",
                pauli="Z",
                qubit=qubit,
            )
            self.assertTrue(result.successful)
            self.assertEqual(result.detected_qubit, qubit)

    def test_shor_single_pauli_correction(self) -> None:
        for pauli in ("X", "Y", "Z"):
            for qubit in range(9):
                result = run_controlled_correction(
                    code="shor",
                    pauli=pauli,
                    qubit=qubit,
                    shots=100,
                )
                self.assertTrue(result.successful)
                if pauli == "Z":
                    expected_block_qubit = (0, 3, 6)[qubit // 3]
                    self.assertEqual(result.detected_qubit, expected_block_qubit)
                else:
                    self.assertEqual(result.detected_qubit, qubit)

    def test_invalid_code_error_combinations(self) -> None:
        with self.assertRaises(ValueError):
            run_controlled_correction(code="bit-flip", pauli="Z", qubit=0)
        with self.assertRaises(ValueError):
            run_controlled_correction(code="phase-flip", pauli="X", qubit=0)


if __name__ == "__main__":
    unittest.main()
