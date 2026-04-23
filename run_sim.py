#!/usr/bin/env python3
"""
run_sim.py — Noiseless simulation of the inverse protocol from pre-transpiled
QASM circuits. Confirms that each circuit C_k lands the register in state
|9(d-k) mod 7⟩ (with d = 6), and that the ML inference across all 6 circuits
returns d = 6.

Writes simulation_baseline/noiseless_expected.json.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from qiskit.qasm2 import load as _qasm_load, LEGACY_CUSTOM_INSTRUCTIONS
def qasm_load(path):
    return _qasm_load(path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
from qiskit.quantum_info import Statevector

N_REG = 6
B = [9 * j for j in range(8)]
R = 7
PRIV = 6


def main():
    circ_dir = Path(__file__).resolve().parent / "circuits"
    if not circ_dir.exists():
        print(f"[FAIL] Circuit directory {circ_dir} not found.")
        return 1

    print(f"Noiseless inverse protocol simulation for priv = {PRIV}\n")
    print(f"{'k':>3} | {'top B':>12} | {'expected':>12} | {'P(expected)':>12} | match")
    print("-" * 65)

    expected_records = {}
    hist_per_k = {}
    all_pass = True

    for k in range(1, 7):
        qc = qasm_load(str(circ_dir / f"circuit_k{k}.qasm"))
        qc_nomeas = qc.remove_final_measurements(inplace=False)
        sv = Statevector.from_instruction(qc_nomeas)
        probs = np.abs(sv.data) ** 2
        probs_B = {s: float(probs[s]) for s in B}
        top_B = max(probs_B, key=probs_B.get)
        expected = 9 * ((PRIV - k) % 7)
        match = top_B == expected
        if not match:
            all_pass = False
        p_expected = probs_B[expected]
        mark = "✓" if match else "✗"
        print(f"{k:>3} | |{top_B:4d}⟩       | |{expected:4d}⟩       | "
              f"{p_expected:12.6f} | {mark}")

        expected_records[k] = {
            'top_B_state': int(top_B),
            'expected_state': int(expected),
            'match': bool(match),
            'P_at_expected': float(p_expected),
            'probs_B': {str(s): round(float(v), 8) for s, v in probs_B.items()},
        }

        # Synthesize counts at 8192 shots for the ML inference test
        counts = {int(s): int(round(8192 * float(v))) for s, v in probs_B.items()}
        hist_per_k[k] = counts

    # ML inference on simulated counts
    print()
    print("ML inference on simulated noiseless counts (8192 shots per circuit):")
    scores = {}
    for p in range(R):
        T = 0
        for k in range(1, R):
            expected_state = 9 * ((p - k) % R)
            T += hist_per_k[k].get(expected_state, 0)
        scores[p] = T
        print(f"  T(p={p}) = {T}")

    d_hat = max(scores, key=scores.get)
    print(f"\nargmax_p T(p) = {d_hat}")
    if d_hat == PRIV:
        print(f"[PASS] ML inference recovers d = {PRIV}.")
    else:
        print(f"[FAIL] ML inference returned {d_hat}, expected {PRIV}.")
        all_pass = False

    # Save baseline
    outdir = Path(__file__).resolve().parent.parent / "simulation_baseline"
    outdir.mkdir(parents=True, exist_ok=True)
    baseline = {
        'priv': PRIV,
        'circuits': expected_records,
        'ml_scores': {str(p): s for p, s in scores.items()},
        'recovered_d': int(d_hat),
    }
    with open(outdir / "noiseless_expected.json", "w") as f:
        json.dump(baseline, f, indent=2)
    print(f"\nSaved {outdir / 'noiseless_expected.json'}")

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
