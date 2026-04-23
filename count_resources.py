#!/usr/bin/env python3
"""
count_resources.py — Confirm the gate count and depth of each pre-transpiled
QASM circuit in circuits/. No Qiskit transpile needed — the QASM files are
already in target basis {cx, rz, sx, x} at optimization level 2.
"""
import json
from pathlib import Path

from qiskit.qasm2 import load as _qasm_load, LEGACY_CUSTOM_INSTRUCTIONS
def qasm_load(path):
    return _qasm_load(path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)


def main():
    circ_dir = Path(__file__).resolve().parent / "circuits"
    with open(circ_dir / "metadata.json") as f:
        meta = json.load(f)

    print("Pre-transpiled QASM resources (basis: cx, id, rz, sx, x; opt=2)")
    print()
    print(f"{'circuit':>15} | {'CX':>5} | {'Rz':>5} | {'SX':>5} | {'X':>5} | {'depth':>6}")
    print("-" * 55)

    total_cx = 0
    for k in range(1, 7):
        qc = qasm_load(str(circ_dir / f"circuit_k{k}.qasm"))
        ops = qc.count_ops()
        cx = ops.get('cx', 0)
        rz = ops.get('rz', 0)
        sx = ops.get('sx', 0)
        x = ops.get('x', 0)
        depth = qc.depth()
        total_cx += cx
        print(f"circuit_k{k}.qasm | {cx:>5} | {rz:>5} | {sx:>5} | {x:>5} | {depth:>6}")

    print("-" * 55)
    print(f"{'Total':>15} | {total_cx:>5}")
    print()

    mean_cx = total_cx / 6
    print(f"Mean CX per circuit: {mean_cx:.1f}")
    print(f"Mean depth: {sum(meta['circuits'][str(k)]['depth'] for k in range(1,7))/6:.1f}")


if __name__ == "__main__":
    main()
