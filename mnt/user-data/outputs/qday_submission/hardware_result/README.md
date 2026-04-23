# Hardware Result — Job `d7l0tr0kj84c73ceepn0`

This directory holds the raw and decoded outputs of the submitted
hardware run.

## Files

| File | Purpose |
|---|---|
| `job_id.txt` | The IBM Quantum Runtime job ID (`d7l0tr0kj84c73ceepn0`) |
| `analysis_summary.json` | Decoded per-circuit histograms, gauge-pass statistics, and ML inference output |
| `raw_bitarray_b64.json` | (optional) Base64-encoded raw `BitArray` from the runtime result, enabling bit-by-bit verification |

## How to regenerate `analysis_summary.json` from the IBM Runtime

If you have `ibm_fez` access:

```python
from qiskit_ibm_runtime import QiskitRuntimeService
import json, base64, pickle

service = QiskitRuntimeService()
job = service.job("d7l0tr0kj84c73ceepn0")
result = job.result()

summary = {"job_id": job.job_id(), "backend": "ibm_fez", "circuits": {}}

for k, pub_result in enumerate(result, start=1):
    counts = pub_result.data.c.get_counts()  # or .meas, depending on register name
    # Post-process into the B_histogram / gauge_pass format expected by
    # analyze_inference.py — use the analyze_counts function from
    # reproducibility/ecdlp_inverse_protocol.py
    from reproducibility.ecdlp_inverse_protocol import analyze_counts
    summary["circuits"][str(k)] = analyze_counts(counts)

with open("analysis_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
```

Then run:

```bash
python3 ../reproducibility/analyze_inference.py analysis_summary.json
```

Expected output:
```
d̂ = 6
Z ≈ 2.75σ
[PASS] Recovered d = 6, matches the claim.
```

## Schema of `analysis_summary.json`

```jsonc
{
  "job_id": "d7l0tr0kj84c73ceepn0",
  "backend": "ibm_fez",
  "submitted_utc": "2026-04-23T...",
  "circuits": {
    "1": {
      "total": 8192,
      "gauge_pass": 1137,
      "gauge_rate": 0.1388,
      "B_histogram": {
        "0":  …,
        "9":  …,
        "18": …,
        "27": …,
        "36": …,
        "45": …,
        "54": …,
        "63": …
      }
    },
    "2": { … },
    …
    "6": { … }
  }
}
```

All eight \(\mathcal{B}\)-states must be present in `B_histogram`
(missing keys are treated as 0 by `analyze_inference.py`).

## Note on reproducibility of the exact numbers

Rerunning the same 6 circuits on `ibm_fez` will produce statistically
similar but not bit-identical results, because:

- Backend calibration drifts between sessions.
- Pauli twirling is randomized per submission.
- Dynamical decoupling timings depend on the current pulse schedule.

The invariant claim across reruns is:
**Z > 2σ and \(\hat d = 6\)** as long as the backend maintains
\(\varepsilon \le 0.005\) per CX under DD+twirl.
