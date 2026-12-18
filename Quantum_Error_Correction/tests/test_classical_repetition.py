import unittest

from classical_repetition import (
    analytical_failure_probability,
    apply_bit_flip,
    encode,
    majority_decode,
    simulate_independent_errors,
)


class ClassicalRepetitionTests(unittest.TestCase):
    def test_encoding(self) -> None:
        self.assertEqual(encode(0), (0, 0, 0))
        self.assertEqual(encode(1), (1, 1, 1))

    def test_one_flip_is_corrected(self) -> None:
        for original in (0, 1):
            codeword = encode(original)
            for position in (0, 1, 2):
                noisy = apply_bit_flip(codeword, (position,))
                self.assertEqual(majority_decode(noisy), original)

    def test_two_flips_cause_wrong_majority(self) -> None:
        for original in (0, 1):
            codeword = encode(original)
            noisy = apply_bit_flip(codeword, (0, 2))
            self.assertEqual(majority_decode(noisy), 1 - original)

    def test_three_flips_cause_wrong_majority(self) -> None:
        noisy = apply_bit_flip(encode(0), (0, 1, 2))
        self.assertEqual(majority_decode(noisy), 1)

    def test_analytical_probability(self) -> None:
        self.assertEqual(analytical_failure_probability(0.0), 0.0)
        self.assertEqual(analytical_failure_probability(1.0), 1.0)
        self.assertAlmostEqual(
            analytical_failure_probability(0.10),
            0.028,
            places=12,
        )

    def test_monte_carlo_matches_formula_with_large_sample(self) -> None:
        result = simulate_independent_errors(0.10, 100_000, seed=2026)
        self.assertLess(result.absolute_difference, 0.002)

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            encode(2)
        with self.assertRaises(ValueError):
            majority_decode((0, 1))
        with self.assertRaises(ValueError):
            apply_bit_flip((0, 0, 0), (3,))
        with self.assertRaises(ValueError):
            analytical_failure_probability(-0.1)
        with self.assertRaises(ValueError):
            simulate_independent_errors(0.1, 0)


if __name__ == "__main__":
    unittest.main()
