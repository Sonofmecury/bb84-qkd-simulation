"""
bb84.py -- BB84 quantum key distribution simulation with an intercept-resend
eavesdropper and channel bit-flip noise.

Qubit physics is computed with Qiskit: for each (prep_bit, prep_basis,
measure_basis) we build the prepare+measure circuit and read the exact outcome
probability from the statevector. Those Qiskit-derived probabilities populate a
small table from which a vectorised numpy Monte Carlo samples, so the simulation
is physically faithful AND fast at large key lengths.

Bases: 0 = Z (rectilinear, |0>/|1>), 1 = X (diagonal, |+>/|->).
Eve (intercept-resend): with probability `eve_fraction` per qubit, Eve measures
in a random basis and resends her measured bit in that basis.
Channel noise: each delivered bit flips with probability `noise`.
"""
from __future__ import annotations
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


def prob_one(prep_bit, prep_basis, meas_basis):
    """Qiskit: P(measure==1) for a qubit prepared (prep_bit, prep_basis) and
    measured in meas_basis."""
    qc = QuantumCircuit(1)
    if prep_bit:
        qc.x(0)
    if prep_basis:        # prepare in X basis
        qc.h(0)
    if meas_basis:        # rotate X-basis measurement into Z
        qc.h(0)
    p = Statevector.from_instruction(qc).probabilities()
    return float(p[1])


def build_table():
    """table[prep_bit, prep_basis, meas_basis] = P(outcome==1)."""
    t = np.zeros((2, 2, 2))
    for b in (0, 1):
        for pb in (0, 1):
            for mb in (0, 1):
                t[b, pb, mb] = prob_one(b, pb, mb)
    return t


_TABLE = None
def table():
    global _TABLE
    if _TABLE is None:
        _TABLE = build_table()
    return _TABLE


def _measure(bits, prep_bases, meas_bases, rng):
    """Vectorised: sample outcomes for qubits prepared (bits, prep_bases),
    measured in meas_bases, using the Qiskit-derived probability table."""
    p1 = table()[bits, prep_bases, meas_bases]
    return (rng.random(len(bits)) < p1).astype(np.int8)


def run_bb84(n=20000, eve_fraction=0.0, noise=0.0, seed=None):
    rng = np.random.default_rng(seed)
    a_bits = rng.integers(0, 2, n).astype(np.int8)
    a_bases = rng.integers(0, 2, n).astype(np.int8)   # Alice prep bases
    b_bases = rng.integers(0, 2, n).astype(np.int8)   # Bob measure bases

    # qubit state delivered to Bob: (deliver_bit, deliver_basis)
    deliver_bit = a_bits.copy()
    deliver_basis = a_bases.copy()

    # Eve intercept-resend on a random subset
    eve_mask = rng.random(n) < eve_fraction
    if eve_mask.any():
        idx = np.where(eve_mask)[0]
        e_bases = rng.integers(0, 2, idx.size).astype(np.int8)
        e_out = _measure(a_bits[idx], a_bases[idx], e_bases, rng)  # Eve's measurement
        deliver_bit[idx] = e_out         # Eve resends her measured bit
        deliver_basis[idx] = e_bases     # ... in her basis

    # Bob measures the delivered qubit in his basis
    b_out = _measure(deliver_bit, deliver_basis, b_bases, rng)

    # channel bit-flip noise on delivered bits
    if noise > 0:
        flips = rng.random(n) < noise
        b_out = np.where(flips, 1 - b_out, b_out).astype(np.int8)

    # sifting: keep positions where Alice and Bob used the same basis
    sift = a_bases == b_bases
    a_key = a_bits[sift]; b_key = b_out[sift]
    n_sift = int(sift.sum())
    qber = float(np.mean(a_key != b_key)) if n_sift else 0.0
    return {"n": n, "eve_fraction": eve_fraction, "noise": noise,
            "n_sifted": n_sift, "sifted_rate": n_sift / n, "qber": qber}


def theory_qber(eve_fraction, noise):
    """Analytic QBER: Eve induces error with prob eve_fraction*0.25 on sifted
    bits; noise flips with prob `noise`; an error is an odd number of flips."""
    a = eve_fraction * 0.25
    return a * (1 - noise) + noise * (1 - a)


def _h2(x):
    if x <= 0 or x >= 1:
        return 0.0
    return -x * np.log2(x) - (1 - x) * np.log2(1 - x)


def secure_key_rate(qber):
    """Shor-Preskill asymptotic secure-key fraction of the SIFTED key:
    r = 1 - 2 H2(qber), zero above the ~11% threshold. Per-pulse rate = 0.5*r."""
    return max(0.0, 1.0 - 2.0 * _h2(qber))


SECURITY_THRESHOLD = 0.110  # BB84 Shor-Preskill QBER threshold (1 - 2 H2(Q) = 0)
