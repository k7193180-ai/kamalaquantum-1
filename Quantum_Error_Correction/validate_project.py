"""Final implementation validation and concise project summary."""

from __future__ import annotations

import subprocess
import sys


def main() -> int:
    print("Running complete unittest suite...")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-v",
        ],
        check=False,
    )
    if result.returncode != 0:
        print("Validation FAILED.")
        return result.returncode

    print("\nValidation passed.")
    print("Implemented stages:")
    print("  2: Classical repetition code")
    print("  3: Quantum bit-flip code")
    print("  4: Quantum phase-flip code")
    print("  5: Nine-qubit Shor code")
    print("  6: Modular decoder and recovery")
    print("  7: Noise benchmark and plotting")
    print("  8: Advanced automatic correction, dashboard, ML, and recommendation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
