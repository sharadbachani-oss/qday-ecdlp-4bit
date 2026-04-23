#!/usr/bin/env python3
"""
analyze_inference.py — Run the ML inference on a saved histogram file.

Input format (JSON):
{
  "circuits": {
    "1": { "gauge_pass": 1150, "total": 8192, "B_histogram": {"0": N0, "9": N1, ...} },
    "2": ...,
    ...
    "6": ...
  }
}

where B_histogram maps B-state index (as string) → count.

Usage:
    python3 analyze_inference.py <histograms.json>
"""
import json
import sys
from math import sqrt
from pathlib import Path


R = 7
B_STATES = [9 * j for j in range(8)]    # {0, 9, 18, 27, 36, 45, 54, 63}
PRIV_EXPECTED = 6                        # our claimed answer


def analyze(data):
    circuits = data['circuits']

    # Compute T(p) for each candidate private scalar p
    scores = {}
    diagnostics = {}
    total_gauge = 0

    for p in range(R):
        T = 0
        circuit_matches = 0
        per_circuit_expected = {}
        for k in range(1, R):
            rec = circuits[str(k)] if str(k) in circuits else circuits[k]
            hist = rec.get('B_histogram', rec.get('histogram', {}))
            # Normalize keys to int
            hist = {int(s): int(c) for s, c in hist.items()}
            expected_state = 9 * ((p - k) % R)
            count_at = hist.get(expected_state, 0)
            T += count_at
            per_circuit_expected[k] = {'expected': expected_state, 'count': count_at}
            # Does the hardware's top-B state match our expectation?
            if hist:
                top = max(hist, key=hist.get)
                if top == expected_state:
                    circuit_matches += 1
        scores[p] = T
        diagnostics[p] = {
            'T': T,
            'circuits_top_match': circuit_matches,
            'per_circuit': per_circuit_expected,
        }

    # Gauge-pass total
    for k in range(1, R):
        rec = circuits[str(k)] if str(k) in circuits else circuits[k]
        total_gauge += rec.get('gauge_pass', 0)

    d_hat = max(scores, key=lambda p: (diagnostics[p]['circuits_top_match'], scores[p]))

    # Null-distribution significance
    # Under H0: counts at any specific B state per circuit ~ Bin(gauge, 1/8)
    # T = Σ of 6 such independents → N(6·gauge·(1/8), sqrt(6·gauge·(1/8)(7/8)))
    mu_0 = total_gauge / 8.0
    sigma_0 = sqrt(total_gauge * (1/8) * (7/8))
    Z = (scores[d_hat] - mu_0) / sigma_0 if sigma_0 > 0 else 0.0

    return {
        'd_hat': d_hat,
        'scores': scores,
        'diagnostics': diagnostics,
        'total_gauge_pass': total_gauge,
        'null_mu': mu_0,
        'null_sigma': sigma_0,
        'Z_score': Z,
    }


def main(path):
    with open(path) as f:
        data = json.load(f)

    result = analyze(data)
    print("=" * 65)
    print("Inverse-Protocol ML Inference")
    print("=" * 65)
    print()
    print(f"Total gauge-pass shots: {result['total_gauge_pass']}")
    print(f"Null distribution: μ₀ = {result['null_mu']:.1f},  σ₀ = {result['null_sigma']:.2f}")
    print()
    print(f"Scores T(p) by candidate private scalar p:")
    for p in range(R):
        T = result['scores'][p]
        match = result['diagnostics'][p]['circuits_top_match']
        excess = (T - result['null_mu']) / result['null_sigma']
        print(f"  p={p}: T={T:5d}  (+{excess:+5.2f}σ, {match}/6 circuits top-match)")
    print()
    d_hat = result['d_hat']
    Z = result['Z_score']
    print(f"Inferred private scalar:  d̂ = {d_hat}")
    print(f"Significance:             Z = {Z:.2f}σ  (vs uniform-null)")
    print()
    if d_hat == PRIV_EXPECTED:
        print(f"[PASS] Recovered d = {d_hat}, matches the claim.")
    else:
        print(f"[WARN] Recovered d = {d_hat}, claim is d = {PRIV_EXPECTED}.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: analyze_inference.py <histograms.json>")
        sys.exit(1)
    sys.exit(main(sys.argv[1]))
