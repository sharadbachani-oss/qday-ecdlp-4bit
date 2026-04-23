#!/usr/bin/env python3
"""
verify_classical.py — Independent classical verification that 6·G = P_pub.

This is the "ground truth" check — no quantum hardware, no Hamiltonians,
no Trotter. Just elliptic curve arithmetic.

Curve: y² = x³ + 7 mod 13
G     = (11, 5)
P_pub = (11, 8)

Claim: 6·G = P_pub, so the private scalar d = 6.

Usage:
    python3 verify_classical.py
"""
import sys

# Curve parameters
p = 13
a = 0  # coefficient of x in y² = x³ + ax + b
b = 7
G = (11, 5)
P_pub_expected = (11, 8)
CLAIMED_PRIV = 6


def ec_add(P, Q):
    """Point addition on E: y² = x³ + ax + b mod p."""
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None  # P + (-P) = O
    if P == Q:
        if y1 == 0:
            return None
        m = ((3 * x1 * x1 + a) * pow(2 * y1 % p, -1, p)) % p
    else:
        m = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (m * m - x1 - x2) % p
    y3 = (m * (x1 - x3) - y1) % p
    return (x3, y3)


def ec_scalar(k, P):
    """Scalar multiplication k·P via double-and-add."""
    R = None
    Q = P
    while k:
        if k & 1:
            R = ec_add(R, Q)
        Q = ec_add(Q, Q)
        k >>= 1
    return R


def main():
    # Sanity: point on curve
    xG, yG = G
    lhs = (yG * yG) % p
    rhs = (xG * xG * xG + a * xG + b) % p
    assert lhs == rhs, f"G={G} is not on the curve!"

    # Compute all multiples
    print(f"Curve: y² = x³ + {a}x + {b} mod {p}")
    print(f"G = {G}")
    print()
    print(f"{'k':>3} | {'k·G':>10}")
    print(f"{'-'*4}+{'-'*12}")
    for k in range(0, 8):
        Q = ec_scalar(k, G)
        label = "O (identity)" if Q is None else str(Q)
        print(f"{k:>3} | {label:>10}")

    # Order of G
    order = None
    for k in range(1, 20):
        if ec_scalar(k, G) is None:
            order = k
            break
    print(f"\nOrder of G: {order}")
    assert order == 7, f"Expected order 7, got {order}"

    # Check claimed private scalar
    P_computed = ec_scalar(CLAIMED_PRIV, G)
    print(f"\n{CLAIMED_PRIV}·G = {P_computed}")
    print(f"P_pub   = {P_pub_expected}")

    if P_computed == P_pub_expected:
        print(f"\n[PASS] {CLAIMED_PRIV}·G = P_pub.  Private scalar d = {CLAIMED_PRIV} is correct.")
        return 0
    else:
        print(f"\n[FAIL] {CLAIMED_PRIV}·G ≠ P_pub.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
