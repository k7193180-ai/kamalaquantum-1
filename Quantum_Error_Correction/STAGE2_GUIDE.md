# Stage 2: Classical Three-Bit Repetition Code

## 1. Concept

A classical repetition code stores the same bit three times:

\[
0 \rightarrow 000,\qquad 1 \rightarrow 111.
\]

The decoder uses majority voting:

- one or two received 1s means logical 1;
- one or two received 0s means logical 0.

## 2. Why Majority Voting Works

If only one of three bits flips, the majority still represents the original bit.

Example:

\[
000 \rightarrow 100 \rightarrow \text{majority }0.
\]

With two or three independent flips, the majority represents the wrong bit:

\[
000 \rightarrow 101 \rightarrow \text{majority }1.
\]

## 3. Failure Probability

For independent bit-flip probability \(p\), the code fails when two or three bits flip:

\[
P_{\text{failure}}
= \binom{3}{2}p^2(1-p)+\binom{3}{3}p^3
= 3p^2(1-p)+p^3.
\]

The result assumes each bit flips independently. It is not a quantum circuit and does not represent quantum information; it establishes the intuition of redundancy and majority decoding.

## 4. Implementation

`classical_repetition.py` provides:

- `encode(bit)` - creates a three-bit codeword;
- `apply_bit_flip(codeword, positions)` - flips selected positions;
- `majority_decode(received)` - applies majority voting;
- `analytical_failure_probability(p)` - evaluates the formula;
- `simulate_independent_errors(p, trials, seed)` - estimates failure with Monte Carlo sampling.

The Monte Carlo function uses a separate random trial for both original bits, for `trials * 2` total trials.

## 5. Run the Project

Activate or select the project virtual environment, install dependencies, run tests, and execute the demonstration:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage2_demo.py
```

## 6. Understanding the Output

For no flips or one flip, the recovered bit should equal the original. For two or three flips, majority voting produces the opposite bit.

At physical bit-flip probability \(p=0.10\):

\[
P_{\text{failure}}=3(0.1)^2(0.9)+(0.1)^3=0.028.
\]

The Monte Carlo result should be close to this value. It will not be exactly equal because random sampling introduces statistical variation.

## 7. Tests

The test suite verifies:

- encoding of 0 and 1;
- correction of every possible single flip;
- failure for two and three flips;
- the analytical probability;
- agreement between simulation and formula;
- invalid input handling.
