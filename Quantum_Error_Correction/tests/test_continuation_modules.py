import json
import tempfile
import unittest
from pathlib import Path

from advanced_visualisation import plot_code_comparison
from code_comparison import compare_codes
from combined_noise import evaluate_combined_noise
from simulation_history import append_history, load_history


class ContinuationModuleTests(unittest.TestCase):
    def test_combined_noise_bounds(self) -> None:
        for code in ("bit-flip", "phase-flip", "shor"):
            row = evaluate_combined_noise(
                code=code,
                probability=0.10,
                runs=5,
                seed=2026,
            )
            self.assertGreaterEqual(row.success_rate, 0.0)
            self.assertLessEqual(row.success_rate, 1.0)
            self.assertGreaterEqual(row.mean_fidelity_after, 0.0)
            self.assertLessEqual(row.mean_fidelity_after, 1.0)

    def test_shor_supports_combined_noise_better_than_limited_codes(self) -> None:
        shor = evaluate_combined_noise(code="shor", probability=0.10, runs=10)
        bit_flip = evaluate_combined_noise(code="bit-flip", probability=0.10, runs=10)
        self.assertGreaterEqual(shor.success_rate, bit_flip.success_rate)

    def test_combined_noise_corrected_runs_excludes_no_error(self) -> None:
        row = evaluate_combined_noise(
            code="shor",
            probability=0.0,
            runs=5,
            seed=2026,
        )
        self.assertEqual(row.corrected_runs, 0)

    def test_history_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            append_history({"module": "test", "value": 1}, path=path)
            append_history({"module": "test", "value": 2}, path=path)
            history = load_history(path=path)
            self.assertEqual(len(history), 2)
            self.assertEqual(history[-1]["value"], 2)

    def test_code_comparison_plot(self) -> None:
        rows = compare_codes(pauli="X", probability=0.10, runs=3)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "comparison.png"
            result = plot_code_comparison(rows, output_path=path)
            self.assertTrue(result.exists())
            self.assertGreater(result.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
