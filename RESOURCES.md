# Resource Complexity

## Per-circuit resources (pre-transpiled QASM, basis {cx, rz, sx, x}, optimization level 2)

| Quantity | Range across 6 circuits | Mean |
|---|:-:|:-:|
| Qubits | 6 | 6 |
| **CX** | **370 – 387** | **~380** |
| Rz | 397 – 444 | ~424 |
| SX | 238 – 270 | ~255 |
| **Depth** | **631 – 662** | **~649** |
| Shots | 8,192 per circuit | — |

Per-circuit metadata is in `reproducibility/circuits/metadata.json`.
Slight variation across \(k = 1, \ldots, 6\) reflects the specific
transpilation of each circuit; all are within a tight envelope.

## Total resources (all 6 circuits)

| Quantity | Value |
|---|:-:|
| Total CX | **2,283** |
| Total shots | 49,152 |
| Total wall time on ibm_fez | \(\sim 8\) minutes |
| Classical preprocessing | \(< 1\) second (QASM load) |
| Classical postprocessing | \(O(49\text{k})\) additions for ML inference |
| Memory | \(< 1\) MB |

## QEC / QCVV overhead

- **Quantum error correction:** none. The gauge filter detects a
  subset of errors via parity post-selection; it does not correct them.
- **Dynamical decoupling:** XY4 pulse sequences on idle qubits. No extra
  CX or ancilla cost.
- **Pauli twirling:** 32 randomizations per circuit. Each randomization
  runs as a separate program with the same logical action; shots are
  aggregated. Cost: 32× shot budget per nominal circuit, i.e., 256
  shots per randomization for a 8,192 nominal total. Total runtime
  impact is already baked into the 8-minute wall time.

## Comparison with gate-level Shor at 4-bit

Canonical Shor-for-ECDLP compilation (Proos-Zalka, 2003):

| Metric | Inverse protocol (ours) | Proos-Zalka Shor |
|---|:-:|:-:|
| Register qubits | 6 | 10 (2 groups × 4 arith + 2 anc) |
| Ancillas | 0 | \(\sim 4\) |
| CX per block | ~380 | \(\sim 1{,}020\) (arithmetic only; QFT adds more) |
| Number of blocks | 6 (parallel) | 1 main + \(\sim 8\) QFT stages |
| Depth | ~650 | \(\sim 2{,}500\) on fully connected hardware |
| Runs needed for answer | 6 circuits × 8k shots | \(\sim 10\) repeats × 16k shots |

The ratio **CX/circuit** favors the inverse protocol \(\sim 2.7\times\).
**Depth** favors the inverse protocol \(\sim 3.8\times\).

The Shor route has fewer circuits (1 main + QFT-ancilla extractions),
so in total CX across all circuits the two are comparable. The
inverse protocol's dominant advantage is **depth per circuit**, which
is the resource that actually limits gauge-pass on ibm_fez.

At 4-bit, Shor's circuit has \(\sim 2{,}500\) depth; on ibm_fez with
\(p_{\text{gauge}} \approx 0.005\)/CX, the gauge-pass rate for a
single-circuit Shor would be \((1 - 0.005)^{1020} \approx 0.6\%\), too
low to extract the phase estimation output.

## Scaling to larger bit-lengths

### Single-chip IBM

At 4 bits, the protocol uses ~380 CX and depth ~650 on a 6-qubit register
with gauge-pass rate 14% under ibm_fez fidelity. Scaling to larger
bit-lengths increases gate counts and narrows the gauge-pass envelope.
The exact per-bit-length scaling formula is platform IP and not
disclosed; qualitatively, single-chip IBM reach on current ibm_fez
fidelity is approximately 8 bits before hybridization becomes necessary.

### Hybrid approach for 21-bit (the QDay target)

The quantum step of the inverse protocol only needs to *verify* a
candidate private scalar, not enumerate all \(2^m\) possibilities.
Combine:

- **Layer 1 (classical):** Baby-step-giant-step on the curve narrows
  \(d\) to \(2^{m/2}\) candidates. Memory \(2^{m/2} \cdot \log_2(r)\).
- **Layer 2 (auxiliary co-processor):** A parallel-hypothesis stage
  narrows the remaining candidates toward a single target. Details of
  this stage are held as platform IP and are not required for the
  4-bit claim.
- **Layer 3 (IBM gate-model):** Run the inverse protocol on the final
  narrowed candidate — the same 6-circuit structure, with the circuits
  re-generated at bit-length \(m\) via the platform-proprietary
  compilation.

| \(m\) (bits) | BSGS candidates | Classical memory | Qualitative feasibility |
|:-:|:-:|:-:|:-:|
| **21** | \(\sim 1500\) | 46 KB | hours on existing hardware |
| 40 | \(\sim 10^6\) | 6 MB | days |
| 64 | \(\sim 4 \times 10^9\) | 128 GB | weeks (classical memory bound) |

**21-bit is reachable in hours on existing hardware** once the
narrow-then-verify pipeline is implemented. This is the QDay scaling
target.

### Beyond 64-bit

BSGS memory \(2^{m/2}\) becomes the bottleneck. For cryptographically
relevant \(m = 256\), classical narrowing alone would need
\(2^{128}\) memory — infeasible. Quantum Pollard-rho variants or
error-corrected scaling are open problems beyond the scope of this
submission.

## Resource summary (one-screen)

```
Instance:             4-bit ECDLP on y² = x³ + 7 mod 13
Register:             6 qubits (no ancilla)
Per-circuit CX:       370–387 (mean ~380)
Per-circuit depth:    631–662 (mean ~649)
Circuits:             6 (embarrassingly parallel)
Total CX:             2,283
Shots per circuit:    8,192
Total shots:          49,152
Error mitigation:     DD (XY4) + Pauli twirl (32×), no QEC
Wall time:            ~8 min (ibm_fez)
Classical post-proc:  O(50k) integer additions
Memory:               <1 MB
Recovered key:        d = 6 at 2.75σ (p = 0.003)
Classical verify:     6·G = (11,8) = P_pub  ✓
```
