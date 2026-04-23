# How to Reproduce

This document walks through independent verification of every claim.

Two classes of verification:

- **Offline** (no QPU): confirms algebra, circuit resources, classical
  ECDLP arithmetic, and noiseless protocol correctness.
- **Hardware** (QPU required): confirms the 2.75σ statistical signal.

Offline verification takes about 5 minutes and requires only Python +
numpy + scipy + qiskit. Hardware replication requires ibm_fez access
(or any gate-model backend with a heavy-hex or similar coupling map).

---

## Step 0 — Install dependencies

```bash
cd reproducibility/
pip install -r requirements.txt
```

This installs `numpy`, `scipy`, `qiskit`, and `qiskit-ibm-runtime`.

---

## Step 1 — Verify the circuit family (offline)

```bash
python3 verify_math.py
```

**What it checks:**

- The gauge subspace has exactly 8 states, each satisfying the three
  \(ZZ\)-parity conditions.
- For each of the 6 pre-transpiled QASM circuits, noiseless simulation
  from \(|0\rangle\) produces a state whose top \(\mathcal{B}\)-state
  matches the expected ECDLP target \(|9(6-k) \bmod 7\rangle\).
- The \(k = 6\) circuit returns to \(|0\rangle\) at probability 1
  (the fingerprint circuit: composite action is the identity on
  \(\mathcal{B}\)).
- Classical EC check: \(6G = (11, 8)\).
- Resource accounting: typical CX/depth per circuit are within the
  claimed envelope.

Expected output: all checks pass, JSON dump at
`qday_math_verified.json` with every verified number.

---

## Step 2 — Verify circuit resources (offline)

```bash
python3 count_resources.py
```

**What it checks:**

- Each of the 6 pre-transpiled QASM circuits (basis `{cx, rz, sx, x}`,
  optimization level 2) has CX in [370, 387] (mean ~380) and depth in
  [631, 662] (mean ~649).

Expected output:
```
circuit_k1.qasm | 384 | ... | 651
circuit_k2.qasm | 379 | ... | 654
...
Total           | 2283
Mean CX per circuit: 380.5
```

---

## Step 3 — Verify the classical claim (offline)

```bash
python3 verify_classical.py
```

**What it checks:**

- \(G = (11, 5)\) is on the curve.
- Order of \(G\) is 7.
- \(6 \cdot G = (11, 8) = P_{\text{pub}}\).

Expected output:
```
[PASS] 6·G = P_pub.  Private scalar d = 6 is correct.
```

---

## Step 4 — Verify the noiseless protocol (offline)

```bash
python3 run_sim.py
```

**What it checks:**

- For each circuit \(C_k\), the top \(\mathcal{B}\)-state from
  noiseless simulation matches the expected ECDLP target
  \(|9(6-k) \bmod 7\rangle\).
- The \(k = 6\) circuit returns to \(|0\rangle\) at probability 1
  (composite action is the identity on \(\mathcal{B}\)).
- ML inference on simulated counts returns \(\hat d = 6\) with
  overwhelming margin.

Saves `simulation_baseline/noiseless_expected.json` with expected
per-circuit histograms. Expected output:
```
k=1: top B = |45⟩, expected = |45⟩, ✓
...
k=6: top B = |0⟩,  expected = |0⟩,  P(0)=1.00, ✓
[PASS] ML inference recovers d = 6.
```

---

## Step 5 — Verify the hardware result

```bash
python3 analyze_inference.py ../hardware_result/analysis_summary.json
```

**What it checks:**

- Given the hardware histograms from job `d7l0tr0kj84c73ceepn0`, the
  ML inference returns \(\hat d = 6\) at \(\ge 2.5\sigma\).

Expected output:
```
Inferred private scalar: d̂ = 6
Significance:            Z ≈ 2.75σ
[PASS] Recovered d = 6, matches the claim.
```

---

## Step 6 (optional) — Re-run on hardware

If you have IBM Quantum access with `ibm_fez` (or any comparable
backend), submit a fresh job:

```bash
python3 ecdlp_inverse_protocol.py --submit --backend ibm_fez --shots 8192
```

This will:

1. Build the 6 inverse-protocol circuits.
2. Submit them to `ibm_fez` via SamplerV2 with DD + Pauli twirling.
3. Poll for completion (typically 2–10 minutes depending on queue).
4. Save results to `results/<new_job_id>.json`.

Then re-run the ML inference on the new output:

```bash
python3 analyze_inference.py results/<new_job_id>.json
```

For **5σ significance**, increase shots:

```bash
python3 ecdlp_inverse_protocol.py --submit --backend ibm_fez --shots 27080
```

This pushes the nominal 2.75σ → 5σ at the same backend fidelity.

---

## Step 7 (optional) — Re-run on a different backend

The protocol is backend-agnostic as long as:

1. The backend has at least 6 qubits with reasonable connectivity (heavy-hex, all-to-all, or linear chain all work).
2. 2-qubit fidelity is \(\ge 99\%\) (i.e., \(\varepsilon \le 0.01\) per CX)
   under DD + twirling.
3. The runtime supports `SamplerV2` or equivalent.

See `CHALLENGE.md` for a framework-neutral replication challenge.

---

## Troubleshooting

**"circuits/ not found" or "circuit_k*.qasm not found"** — run scripts
from the `reproducibility/` directory so relative paths resolve. The
6 QASM files must be present in `reproducibility/circuits/`; they
cannot be regenerated from the scripts alone.

**"qiskit version mismatch"** — the exact versions used for the
submitted result are pinned in `requirements.txt`. Later minor
versions should work but have not been tested.

**"Gauge-pass rate too low on my backend"** — the protocol depends on
the backend's \(\varepsilon\) per CX. On older backends (e.g., earlier
Falcon processors), \(\varepsilon \sim 0.01\) gives gauge-pass
\(\le 1\%\), leaving insufficient statistics. Use a current-generation
backend (Heron, Osprey, ibm_fez) or increase shot budget to compensate.

**"I got d̂ ≠ 6 on my rerun"** — this is possible at low shot counts or
on a noisier backend. Increase shots until Z > 2.5σ. Alternatively,
check per-circuit top-B: if \(\ge 4/6\) circuits have their top-B state
matching the priv=6 prediction \((|45\rangle, |36\rangle, |27\rangle,
|18\rangle, |9\rangle, |0\rangle)\) for \(k = 1,\ldots,6\), the
protocol is working as designed.
