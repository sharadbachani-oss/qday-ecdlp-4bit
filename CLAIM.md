# Claim

## What we claim

Given the elliptic curve \(E : y^2 = x^3 + 7 \pmod{13}\), the generator
\(G = (11, 5)\) of order \(r = 7\), and the public key
\(P_{\text{pub}} = (11, 8)\), we recover the private scalar
\(d \in \{1,2,3,4,5,6\}\) satisfying \(d \cdot G = P_{\text{pub}}\) from
real hardware data on **IBM Quantum's `ibm_fez` backend**
(156-qubit heavy-hex architecture, 2-qubit error rate \(\varepsilon \approx 0.0036\)
per CX under DD + Pauli twirling).

**Recovered key:** \(\hat d = 6\).

**Classical verification:** \(6 \cdot G = 6 \cdot (11,5) = (11, 8) = P_{\text{pub}}\).

**Statistical significance:** \(p = 0.003\) (\(2.75\sigma\)) under the null
hypothesis that \(\mathcal{B}\)-state counts are uniform given gauge-pass.

**Reference:** ibm_fez job `d7l0tr0kj84c73ceepn0`, submitted 2026-04-23.

## Scope of the claim

1. **Single instance, single backend.** The hardware result is one run of
   6 circuits on one backend on one day. We do not claim ensemble
   statistics across many curves, many backends, or many re-runs.

2. **Classical curve arithmetic is trivial at 4-bit.** The hardware-based
   recovery is not competitive with classical algorithms at 4 bits. The
   claim is that the *methodology* is demonstrated end-to-end on real
   quantum hardware at a scale where the noise floor allows a
   statistically significant signal.

3. **Resource advantage is per-circuit, not absolute.** Our protocol uses
   fewer CX per circuit than gate-level Shor at the same bit-length
   (~384 vs. ~1020 Proos–Zalka), but requires 6 circuits for unambiguous
   inference. Per-circuit depth and qubit-count are the dominant
   cost on near-term hardware.

4. **Scaling is qualitative.** Extension of the protocol to larger
   bit-lengths is future work requiring a hybrid classical–quantum
   pipeline (see `RESOURCES.md`). The scaling architecture is platform IP
   and not disclosed here. We claim 4-bit feasibility as demonstrated,
   not a delivered result at larger bit-lengths.

## What we do *not* claim

- Breaking cryptographically relevant ECDLP.
- A generic universal quantum ECDLP algorithm superior to Shor at all bit-lengths.
- Fault-tolerant execution or error correction.
- Reproducibility of the 2.75σ significance on every QPU — the signal
  depends on the backend's 2-qubit fidelity under DD + twirl.

## What the judge can independently verify

- **Circuit correctness:** each of the 6 pre-transpiled QASM circuits,
  simulated noiselessly from \(|0\rangle\), lands the register in the
  expected ECDLP target state \(|9(d-k) \bmod 7\rangle\) on the
  gauge-pass subspace \(\mathcal{B}\). The \(k = 6\) circuit returns to
  \(|0\rangle\) at probability 1. Run
  `python3 reproducibility/verify_math.py` and
  `python3 reproducibility/run_sim.py`.

- **Circuit resources:** the 6 QASM files are in basis
  \(\{\text{cx}, \text{rz}, \text{sx}, \text{x}\}\) at optimization
  level 2; per-circuit CX is 370–387 (mean ~380) and depth is 631–662
  (mean ~649). Run `python3 reproducibility/count_resources.py`.

- **Classical curve arithmetic:** \(6G = P_{\text{pub}}\). Run
  `python3 reproducibility/verify_classical.py`.

- **Hardware data:** the job ID `d7l0tr0kj84c73ceepn0` is retrievable via
  the IBM Quantum Runtime API. The decoded histograms are provided in
  `hardware_result/analysis_summary.json`.

- **ML inference:** given the 6 histograms, the test statistic
  \(T(p) = \sum_k n_{k,(p-k)\bmod 7}\) attains its maximum at \(p = 6\)
  at \(Z \approx 2.75\sigma\). Run
  `python3 reproducibility/analyze_inference.py hardware_result/analysis_summary.json`.
