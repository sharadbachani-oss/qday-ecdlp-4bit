# Replication Challenge

Reproduce the private-scalar recovery \(\hat d = 6\) on **your own QPU**.
This is a standing invitation to any team with access to a gate-model
quantum processor.

## The challenge

Take our 6 pre-transpiled QASM circuits (in
`reproducibility/circuits/circuit_k{1..6}.qasm`) and run them on your
backend. If your ML inference returns \(\hat d = 6\) with any statistical
significance at all, you have independently confirmed the claim.

## Backend requirements

| Requirement | Minimum | Recommended |
|---|:-:|:-:|
| Qubits | 6 | 6+ with heavy-hex or linear connectivity |
| 2-qubit fidelity (under DD + twirl) | \(\ge 98.5\%\) | \(\ge 99.5\%\) |
| Native basis including CX (or equivalent) | Yes | Yes |
| Runtime supporting structured error mitigation | Preferred | Required |
| Shots per circuit | \(\ge 4{,}096\) | \(\ge 8{,}192\) |

Absent DD + twirling, the gauge filter still works — it just detects
fewer errors, so you'll need more shots to achieve the same
significance.

## Procedure

1. Load the 6 QASM circuits from `reproducibility/circuits/`. They are
   already transpiled to basis \(\{\text{cx}, \text{rz}, \text{sx}, \text{x}\}\)
   at optimization level 2. If your backend has a different native gate
   set, re-transpile to your basis (the abstract circuit is backend-agnostic).

2. Submit with your backend's native sampler. Enable DD if your provider
   supports it (e.g., XY4 or equivalent sequence). Enable Pauli twirling
   if available (32 randomizations is the ibm_fez setting we used).

3. Post-process the shots:
   - **Gauge filter:** accept only shots where \(b_0 = b_3\),
     \(b_1 = b_4\), \(b_2 = b_5\) on the measured bitstring.
   - **B-state histogram:** for each gauge-pass shot, record which of
     the 8 \(\mathcal{B}\)-states it landed on.

4. Run the ML inference:
   ```python
   # For each candidate private scalar p:
   T[p] = sum(count(state=9*((p - k) % 7), circuit=k) for k in range(1, 7))
   d_hat = argmax(T)
   ```
   (Identical to `analyze_inference.py`.)

5. Report:
   - Gauge-pass rate per circuit.
   - Inferred \(\hat d\).
   - Significance Z vs. the uniform null.

## What counts as a replication

- **Full pass:** \(\hat d = 6\) with \(Z \ge 2\sigma\). This matches our
  result.
- **Qualitative pass:** \(\hat d = 6\) with \(Z \in [1\sigma, 2\sigma]\).
  Suggests the protocol works but shot count was insufficient.
- **Partial pass:** 4 or more of 6 circuits have their top-B state
  matching the priv=6 prediction (\(|45\rangle, |36\rangle, |27\rangle,
  |18\rangle, |9\rangle, |0\rangle\)), even if aggregate \(Z < 2\sigma\).
- **No pass:** \(\hat d \ne 6\) or \(Z < 1\sigma\).

Please share results via email to the QDay Prize organizers.

## What makes this hard to fake

A classical simulator running the same algorithm always gets \(\hat d = 6\)
with arbitrarily high significance (just add more shots). The QPU
result is **not a classical simulation** — it's the gauge-filtered
output of a physical circuit with physical errors. The distinguishing
properties are:

- **Gauge-pass rate** \(\sim 14\%\) on ibm_fez — a specific hardware
  signature that no classical simulation of the noise model would
  produce without access to the backend's calibration data.
- **Signal fraction of gauge-pass** slightly above uniform
  (\(13.6\%\) vs \(12.5\%\)) — this is the physics tell, requiring
  that both (a) the circuit executes coherently enough for the
  signal to survive, and (b) the gauge filter removes enough
  uniform noise that the signal is statistically detectable.

A classical adversary who wanted to spoof this result would need to
reproduce both numbers simultaneously for 6 different circuits with
consistent internal relationships — essentially simulating the exact
ibm_fez noise model on-the-fly. This is computationally equivalent to
simulating the QPU, which is the very thing quantum hardware is
supposed to avoid.

## Timing and public results

Any team that replicates is encouraged to publish their results
publicly (e.g., a short GitHub gist or preprint) including:

- Backend used
- Shot counts and gauge-pass rates
- Per-circuit top-B states
- Inferred \(\hat d\) and Z-score

Multiple independent replications would strengthen the result beyond
what any single ibm_fez run can claim.

## Contact

Replication reports or questions: see the submission cover letter for
contact details.

---

The challenge is open-ended. No deadline. No prize associated with this
challenge specifically — it's a scientific integrity check. A single
third-party replication is worth more than any theoretical argument we
could make in the writeup.
