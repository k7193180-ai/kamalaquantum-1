"""Stage 2 demonstration: classical three-bit repetition code."""

from classical_repetition import (
    analytical_failure_probability,
    apply_bit_flip,
    encode,
    majority_decode,
    simulate_independent_errors,
)


def main() -> None:
    print("=== Classical Three-Bit Repetition Code ===")

    for original in (0, 1):
        codeword = encode(original)
        print(f"\nOriginal: {original}; encoded: {codeword}")

        for positions in ((), (0,), (1,), (2,), (0, 2), (0, 1, 2)):
            noisy = apply_bit_flip(codeword, positions)
            recovered = majority_decode(noisy)
            status = "correct" if recovered == original else "FAILED"
            positions_text = "none" if not positions else str(positions)
            print(
                f"  flipped={positions_text:>8} "
                f"received={noisy} recovered={recovered} [{status}]"
            )

    probability = 0.10
    result = simulate_independent_errors(probability, trials=100_000, seed=2026)
    print("\nIndependent bit-flip Monte Carlo test:")
    print(f"  physical bit-flip probability: {probability:.3f}")
    print(f"  trials: {result.trials:,}")
    print(f"  failures: {result.failures:,}")
    print(
        "  simulated failure probability:"
        f" {result.simulated_failure_probability:.6f}"
    )
    print(
        "  analytical failure probability:"
        f" {result.analytical_failure_probability:.6f}"
    )
    print(
        "  absolute difference:"
        f" {result.absolute_difference:.6f}"
    )

    print(
        "\nWhy it works: with one flip, the majority remains unchanged."
        "\nWhy it fails: with two or three flips, the majority is wrong."
    )


if __name__ == "__main__":
    main()
