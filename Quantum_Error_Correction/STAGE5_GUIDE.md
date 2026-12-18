# Stage 5: Nine-Qubit Shor Code

## 1. Mathematical Construction

The Shor code is formed by outer phase protection and inner bit protection:

\[
|0_L\rangle =
\frac{(|000\rangle+|111\rangle)^{\otimes3}}{\sqrt{8}},
\]

\[
|1_L\rangle =
\frac{(|000\rangle-|111\rangle)^{\otimes3}}{\sqrt{8}}.
\]

An arbitrary logical state is therefore

\[
|\psi_L\rangle=\alpha|0_L\rangle+\beta|1_L\rangle.
\]

The nine data qubits are grouped into:

```text
block 0: q0, q1, q2
block 1: q3, q4, q5
block 2: q6, q7, q8
```

## 2. Encoding Steps

The implementation:

1. prepares an arbitrary state on q0;
2. copies it to q3 and q6 with CNOT gates;
3. applies Hadamard gates to all nine data qubits;
4. creates three inner bit-flip blocks with CNOT gates.

The outer CNOT and inner CNOT operations create the alternating sign
structure that protects against phase errors, while the inner blocks protect
against bit-flip errors.

## 3. Single-Pauli Correction

The project currently verifies direct recovery for 27 one-error cases:

- nine positions for one \(X\) error;
- nine positions for one \(Z\) error;
- nine positions for one \(Y\) error.

The recovery table is:

| Input error | Recovery |
|---|---|
| \(X\) on qn | \(X\) on qn |
| \(Z\) on qn | \(Z\) on qn |
| \(Y\) on qn | \(Y\) on qn |

Because \(Y=iXZ\), the code can be understood as combining the bit and phase
parts, although the direct inverse of a unitary \(Y\) applied to the same
qubit is also \(Y\).

## 4. Syndrome Extraction

`qec_shor.py` constructs 17 qubits:

- nine data qubits;
- eight ancillary qubits.

The six first ancillas extract intra-block parity for bit-flip detection.
The last two ancillas extract inter-block parity for phase-flip detection.

This implementation demonstrates the syndrome circuit, but the Stage 5
demonstration verifies recovery directly instead of claiming every possible
eight-ancilla string has been decoded dynamically. A later stage should add
a complete syndrome-to-Pauli decoder and condition the recovery operations on
those measured strings.

## 5. Verification

The statevector test:

1. encodes an arbitrary state;
2. injects one controlled Pauli operator;
3. applies direct recovery;
4. traces out the eight ancillas;
5. compares data-qubit fidelity with the encoded target.

All 27 tests return fidelity `1.000000000000` within numerical precision.

## 6. Run

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage5_demo.py
```

## 7. Scope and Limitation

The Shor code test demonstrates the correction of one controlled
single-qubit Pauli error on one data qubit. It does not demonstrate:

- simultaneous or correlated errors;
- imperfect syndrome extraction;
- fault-tolerant gate implementation;
- error correction with imperfect physical gates;
- a universal threshold;
- performance on real hardware.
