# Intellectual Property Notice

This document accompanies the LICENSE file and spells out the scope of
what is disclosed in this repository versus what is reserved as
platform intellectual property.

## What this repository is

A verification artifact for a specific claim: the recovery of the
private scalar \(d = 6\) for the 4-bit ECDLP instance
\(y^2 = x^3 + 7 \pmod{13}\), \(G = (11, 5)\),
\(P_{\text{pub}} = (11, 8)\), on IBM's ibm_fez quantum processor
(job ID `d7l0tr0kj84c73ceepn0`, 2026-04-23), submitted to the QDay
Prize competition.

## What is disclosed

The following are made readable for verification purposes:

- **6 pre-transpiled QASM2 circuits** in `reproducibility/circuits/`,
  fixing the specific gate sequence executed on ibm_fez.
- **Verification scripts** in Python, showing how to simulate the
  circuits classically, count resources, perform the ML inference,
  and compare against the hardware histograms.
- **Hardware result metadata** sufficient to retrieve the raw
  `BitArray` from IBM Quantum Runtime.
- **Documentation** describing the algorithm at a level sufficient
  for a competent reviewer to independently confirm the claim.

## What is expressly reserved as platform IP (not disclosed)

The following constitute trade secrets and/or patent-protected
intellectual property of the submitter. They are not released,
waived, or licensed by the publication of this repository. Publication
of the artifacts above is not, and shall not be construed as,
disclosure of any of the following:

1. **The compilation procedure** that produces the pre-transpiled QASM
   circuits shipped here from any target unitary on a gauge-protected
   subspace.
2. **The underlying Hamiltonian structure** from which the QASM
   circuits are derived, including its Pauli decomposition, algebraic
   properties, and any optimization criterion used in its construction.
3. **The general selection rules** that determine the gauge-parity
   pattern, the embedding multiplier, and the register dimension as
   functions of the target problem parameters (curve, prime, order).
4. **The circuit-synthesis optimizations** employed to reduce
   two-qubit gate count on heavy-hex and other topologies.
5. **The scaling architecture** for extending the protocol to
   bit-lengths beyond 4, including any hybrid classical–quantum
   narrow-then-verify pipeline.
6. **The cross-calibration methodology** linking per-CX 2-qubit error
   rates to gauge-violation rates across different backends.
7. **The domain-specific input-encoding schemes** — including but not
   limited to dose, bond-topology, and severity vocabularies — that
   adapt this gauge-protected architecture to applications in
   pharmacogenomics, catalyst design, cardiac disease stratification,
   biopharmaceutical protein surface formulation, and other domains.
8. **Any multi-cell composition rules** for protocols that exceed a
   single 6-qubit register.

## Patent coverage

Material in this repository is covered in part by:

- **US Patent Application 64/027,290** (pending), and
- **Other patent applications and trade-secret protections** held by
  the copyright holder, as they apply to the broader platform.

Publication of this repository is not a dedication to the public and
does not start any statutory disclosure clock beyond the jurisdiction
of the patent applications themselves.

## Third-party dependencies

Verification scripts import standard quantum-computing libraries
(Qiskit, NumPy, Qiskit IBM Runtime). Their respective open-source
licenses govern the use of those libraries. This NOTICE governs only
the artifacts authored by the copyright holder and stored in this
repository.

## Contact

For licensing inquiries, platform access, or commercial discussions:

> S. H. Bachani
> Merlin Digital
> Dubai, United Arab Emirates
