import unittest

from noise_models import depolarizing_noise_model
from qec_benchmark import (
    aer_bit_flip_success_rate,
    benchmark_x_error_rates,
    encoded_independent_x_error_rate,
    unencoded_x_error_rate,
)


class NoiseBenchmarkTests(unittest.TestCase):
    def test_unencoded_error_rate_boundaries(self) -> None:
        self.assertEqual(unencoded_x_error_rate(0.0, 100, seed=1), 0.0)
        self.assertEqual(unencoded_x_error_rate(1.0, 100, seed=1), 1.0)

    def test_encoded_error_rate_is_zero_at_zero_probability(self) -> None:
        self.assertEqual(encoded_independent_x_error_rate(0.0, 100), 0.0)
        self.assertEqual(encoded_independent_x_error_rate(1.0, 100), 1.0)

    def test_benchmark_bounds_and_advantage(self) -> None:
        rows = benchmark_x_error_rates((0.01, 0.10, 0.20), 100_000, seed=7)
        for row in rows:
            self.assertGreaterEqual(row.unencoded_error_rate, 0.0)
            self.assertLessEqual(row.unencoded_error_rate, 1.0)
            self.assertGreaterEqual(row.encoded_error_rate, 0.0)
            self.assertLessEqual(row.encoded_error_rate, 1.0)

    def test_encoded_simulation_is_better_at_small_probability(self) -> None:
        rows = benchmark_x_error_rates((0.01,), 200_000, seed=2026)
        self.assertLess(
            rows[0].encoded_error_rate,
            rows[0].unencoded_error_rate,
        )

    def test_depolarizing_noise_model(self) -> None:
        model = depolarizing_noise_model(0.05)
        self.assertGreater(len(model.to_dict()["errors"]), 0)
        with self.assertRaises(ValueError):
            depolarizing_noise_model(-0.1)
        with self.assertRaises(ValueError):
            depolarizing_noise_model(1.1)

    def test_aer_bit_flip_success_runs(self) -> None:
        for position in (None, 0, 1, 2):
            success = aer_bit_flip_success_rate(
                0.01,
                error_position=position,
                shots=500,
                seed=2026,
            )
            self.assertGreaterEqual(success, 0.0)
            self.assertLessEqual(success, 1.0)


if __name__ == "__main__":
    unittest.main()
