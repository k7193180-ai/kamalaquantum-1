import unittest
import sys
from unittest.mock import patch

import main

from adaptive_recommendation import apply_recommendation, recommend_code
from code_comparison import compare_codes
from ml_assisted_decoder import evaluate_ml_decoder
from performance_analysis import evaluate_performance


class AdvancedModuleTests(unittest.TestCase):
    def test_full_console_run_excludes_blocking_dashboard(self) -> None:
        with patch.object(sys, "argv", ["main.py"]):
            with patch.object(main, "run_stage") as run_stage:
                main.main()
        self.assertEqual(
            [call.args[0] for call in run_stage.call_args_list],
            [2, 3, 4, 5, 6, 7],
        )
    def test_performance_bounds(self) -> None:
        row = evaluate_performance(
            code="bit-flip",
            pauli="X",
            probability=0.10,
            runs=5,
            seed=2026,
        )
        self.assertGreaterEqual(row.success_rate, 0.0)
        self.assertLessEqual(row.success_rate, 1.0)
        self.assertGreaterEqual(row.fidelity_after, 0.0)
        self.assertLessEqual(row.fidelity_after, 1.0)

    def test_code_comparison_is_measured(self) -> None:
        rows = compare_codes(pauli="X", probability=0.10, runs=3)
        self.assertEqual({row.code for row in rows}, {"bit-flip", "shor"})
        for row in rows:
            self.assertGreaterEqual(row.result.success_rate, 0.0)
            self.assertLessEqual(row.result.success_rate, 1.0)

    def test_adaptive_recommendation(self) -> None:
        recommendation, rows = recommend_code(
            pauli="Z",
            probability=0.10,
            runs=3,
        )
        self.assertIn(recommendation.recommended_code, {"phase-flip", "shor"})
        self.assertEqual(len(rows), 2)

    def test_manual_override_recomputes_metrics(self) -> None:
        recommendation, _ = recommend_code(
            pauli="X",
            probability=0.10,
            runs=3,
        )
        override = apply_recommendation(
            recommendation=recommendation,
            override_code="shor",
            runs=3,
        )
        self.assertEqual(override.recommended_code, "shor")
        self.assertGreaterEqual(override.success_rate, 0.0)
        self.assertLessEqual(override.success_rate, 1.0)

    def test_ml_decoder_uses_heldout_split(self) -> None:
        result = evaluate_ml_decoder(test_size=0.30, seed=2026)
        self.assertGreater(result.train_patterns, 0)
        self.assertGreater(result.test_patterns, 0)
        self.assertGreaterEqual(result.model_accuracy, 0.0)
        self.assertLessEqual(result.model_accuracy, 1.0)
        self.assertGreaterEqual(result.traditional_accuracy, 0.0)
        self.assertLessEqual(result.traditional_accuracy, 1.0)
        self.assertEqual(len(result.confusion), len(result.labels))


if __name__ == "__main__":
    unittest.main()
