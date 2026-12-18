"""Single entry point for the quantum error-correction project."""

from __future__ import annotations

import argparse


def run_stage(stage: int) -> None:
    if stage == 2:
        import stage2_demo

        stage2_demo.main()
    elif stage == 3:
        import stage3_demo

        stage3_demo.main()
    elif stage == 4:
        import stage4_demo

        stage4_demo.main()
    elif stage == 5:
        import stage5_demo

        stage5_demo.main()
    elif stage == 6:
        from syndrome_decoder import BitFlipSyndromeDecoder

        print("=== Stage 6: Modular Syndrome Decoder ===")
        for syndrome in ("00", "01", "11", "10"):
            print(syndrome, "->", BitFlipSyndromeDecoder().decode(syndrome))
    elif stage == 7:
        import stage7_demo

        stage7_demo.main()
    elif stage == 8:
        import advanced_dashboard

        advanced_dashboard.main()
    else:
        raise ValueError("stage must be 2 through 8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Quantum error-correction educational simulator",
    )
    parser.add_argument(
        "stage",
        nargs="?",
        type=int,
        choices=range(2, 9),
        help="stage number to run (2-8)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.stage is not None:
        run_stage(args.stage)
        return

    for stage in range(2, 8):
        print(f"\n{'=' * 20} Running Stage {stage} {'=' * 20}")
        run_stage(stage)


if __name__ == "__main__":
    main()
