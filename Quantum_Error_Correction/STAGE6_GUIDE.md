# Stage 6: Modular Syndrome Decoder and Recovery

## 1. Separation of Responsibility

Stage 6 separates two responsibilities:

1. **Decoding**: a syndrome string is validated and mapped to a
   `RecoveryAction`.
2. **Recovery**: the action is applied to a specific quantum circuit.

This separation prevents the circuit builder from silently handling malformed
syndrome values.

## 2. Shared Recovery Action

`recovery.py` defines:

```python
RecoveryAction(pauli="X", qubits=(0,))
```

Supported recovery operators are `I`, `X`, `Y`, and `Z`. The action validates
that:

- `I` does not target qubits;
- non-identity actions contain at least one qubit;
- target qubits exist in the circuit;
- the Pauli is supported.

`apply_recovery(circuit, action)` performs the actual gate operations.

## 3. Three-Qubit Decoder

`BitFlipSyndromeDecoder` maps:

| Syndrome | Action |
|---|---|
| `00` | Identity |
| `01` | `X` on q0 |
| `11` | `X` on q1 |
| `10` | `X` on q2 |

Malformed strings are rejected. Strings that are binary and two bits long but
not present in the table are also rejected explicitly.

The existing `decode_bit_flip_syndrome` and
`decode_phase_flip_syndrome` functions remain for compatibility with the
Stage 3 and Stage 4 demonstrations.

## 4. Shor Interface

`syndrome_shor.py` accepts a supported direct Pauli error and qubit position,
then converts it into the shared `RecoveryAction` interface.

The current implementation does not claim that every possible measured
eight-ancilla Shor string has been decoded. A later version should derive
that mapping from stabilizer measurement and test it with controlled
single-Pauli injections.

## 5. Run the Decoder Tests

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" -m unittest tests.test_syndrome_decoder -v
```

## 6. Stage 6 Limitations

- The physical circuit uses dynamic Qiskit control-flow for some recoveries.
- The shared helper applies recovery directly in unitary test circuits.
- Unsupported syndromes are rejected rather than silently guessed.
- Decoding the Shor code from a full measured eight-ancilla result remains a
  separate implementation task.
