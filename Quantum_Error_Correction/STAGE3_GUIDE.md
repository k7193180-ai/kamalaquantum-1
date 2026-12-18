# Stage 3: Three-Qubit Quantum Bit-Flip Code

## 1. Logical Encoding

The code protects an arbitrary logical state

\[
|\psi\rangle=\alpha|0\rangle+\beta|1\rangle
\]

by encoding it as

\[
|\psi_L\rangle=\alpha|000\rangle+\beta|111\rangle.
\]

The first qubit is prepared with Qiskit's general single-qubit `U` operation.
Then CNOT gates copy the computational-basis information:

```text
q0 -> q1
q0 -> q2
```

This is a coherent entangling operation, not a copied classical bit.

## 2. Syndrome Extraction

Two ancillas measure the parity checks:

\[
Z_0Z_1,\qquad Z_1Z_2.
\]

The ancilla circuits are:

```text
CNOT q0 -> ancilla0
CNOT q1 -> ancilla0
CNOT q1 -> ancilla1
CNOT q2 -> ancilla1
```

The syndrome tells us which data qubit, if any, experienced an `X` error.
It does not directly measure the logical state in the computational basis.

## 3. Syndrome Mapping

This project prints classical register values as `(ancilla4, ancilla3)`:

| Error | Syndrome | Recovery |
|---|---|---|
| No error | `00` | Identity |
| `X` on q0 | `01` | `X` on q0 |
| `X` on q1 | `11` | `X` on q1 |
| `X` on q2 | `10` | `X` on q2 |

Qiskit and other implementations may display syndrome bits in the opposite
register order. The register convention is therefore defined explicitly in
`qec_encoders.py` and must be checked experimentally.

## 4. Recovery

After measuring the two ancillas, Qiskit dynamic control flow is used:

```python
with circuit.if_test((syndrome, 1)):
    circuit.x(0)
with circuit.if_test((syndrome, 3)):
    circuit.x(1)
with circuit.if_test((syndrome, 2)):
    circuit.x(2)
```

The integer values correspond to the two-bit classical register contents.
No recovery is applied for syndrome `00`.

## 5. Fidelity Test

For each of the four supported cases, the statevector circuit is tested by:

1. preparing an arbitrary state;
2. encoding it across three data qubits;
3. injecting one controlled `X` or none;
4. extracting the parity information;
5. applying the lookup recovery;
6. tracing out the two ancillas;
7. comparing the remaining three-qubit data state with the target state.

The state-fidelity result is `1.0` within numerical precision for no error and
single `X` errors on qubits 0, 1, and 2.

## 6. Run the Stage

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage3_demo.py
```

## 7. Interpretation and Limits

This code demonstrates correction of a single bit-flip error. It does not
correct an arbitrary single-qubit error:

- a `Z` error changes the relative phase and is not corrected;
- a `Y` error combines bit and phase changes;
- two or more bit flips can leave an incorrect syndrome or an undetectable
  logical corruption;
- the ideal statevector and Aer tests do not include imperfect gates,
  readout, or hardware noise.
