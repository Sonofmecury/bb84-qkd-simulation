---
title: "A Reproducible BB84 Quantum Key Distribution Simulator: Validation under Eavesdropping and Channel Noise"
author: "Abdulrazaq Mukhtar Muhammad"
date: "June 2026"
abstract: |
  This is a validation and reproducibility study, not a claim of new physics. We
  build an open BB84 quantum-key-distribution simulator with an intercept-resend
  eavesdropper and a noisy channel, and confirm that it reproduces the protocol's
  well-known analytic behaviour to within statistical error: full interception
  raises the quantum bit error rate (QBER) to 25%, channel noise of probability p
  produces a QBER of p, and sifting retains half of the transmitted qubits. Single
  qubit measurement statistics are computed with Qiskit and a vectorised Monte
  Carlo runs the protocol over long keys; we are explicit that the single-qubit
  table is analytically trivial (four values) and that Qiskit serves as an
  independent check on the hand-derived model rather than as the computational
  engine. Treating the ~11% Shor-Preskill QBER threshold as the abort criterion,
  we operationalise eavesdropper detectability: an intercept-resend adversary
  becomes detectable once it taps more than ~44% of the qubits, where the secure
  key rate falls to zero. The contribution is a clean, tested, reproducible
  artefact and a teaching-grade demonstration of QKD's core security mechanism;
  it is included as a supporting foundations piece connecting the portfolio's
  post-quantum work (which defends key exchange with quantum-resistant
  mathematics) to QKD (which defends it with physics). All code, tests, and
  benchmarks are released.
---

# 1. Introduction

The same quantum computing that threatens classical public-key cryptography also
enables a fundamentally different defence: quantum key distribution (QKD). In QKD,
two parties exchange information encoded in quantum states whose measurement
disturbs them, so any eavesdropper necessarily introduces detectable errors. The
foundational protocol, BB84 (Bennett and Brassard, 1984), encodes random bits in
one of two conjugate bases and detects interception through an elevated quantum
bit error rate (QBER).

This is deliberately a validation/reproducibility study rather than a research
contribution of new results: BB84's QBER signatures and security threshold are
analytically known, and we reproduce them. What we offer is:

1. A clean, tested, open BB84 simulator (intercept-resend eavesdropper + noisy
   channel) that reproduces the analytic behaviour to within statistical error,
   suitable as a teaching and experimentation artefact.
2. An explicit, independent cross-check: the single-qubit measurement statistics
   are recomputed with Qiskit and shown to match the hand-derived four-value
   table, with a vectorised Monte Carlo providing scale. We do not overstate this
   -- the table is analytically trivial and Qiskit is a verification aid, not the
   engine.
3. An operationalisation of eavesdropper detectability against the ~11% security
   threshold (Eve detectable above a ~44% tap fraction).

We are upfront that the interesting refinements -- decoy states, finite-key
corrections, photon-number-splitting, calibrated hardware noise -- are out of
scope and listed as future work; this piece's role in the portfolio is the
foundations/teaching counterpart to the post-quantum-cryptography studies, not a
standalone novel result.

# 2. Background

## 2.1 BB84

Alice encodes each random bit in a randomly chosen basis: the rectilinear (Z)
basis maps bit 0,1 to states |0>,|1>, and the diagonal (X) basis maps them to
|+>,|->. Bob measures each qubit in a randomly chosen basis. After transmission
they publicly compare bases and keep only the positions where their bases matched
(sifting), which on average retains half the qubits. The shared sifted bits form
the raw key; a sample is sacrificed to estimate the QBER.

## 2.2 Intercept-resend and the QBER signature

An eavesdropper (Eve) who measures each qubit in a random basis and resends her
result cannot avoid disturbing the states she measured in the wrong basis. On the
sifted bits this yields an error whenever Eve's basis differed from Alice's (half
the time) and her resent qubit then gives Bob the wrong bit (half of those),
i.e. a QBER of 0.25 under full interception. The QBER is therefore a direct,
physical signature of eavesdropping.

## 2.3 Security threshold and secure key rate

After error correction and privacy amplification, the asymptotic Shor-Preskill
secure-key fraction of the sifted key is r = 1 - 2 H2(Q), where H2 is binary
entropy and Q the QBER; r reaches zero at Q ~ 11%. Above this threshold no secure
key can be distilled and the protocol aborts.

# 3. Methodology

## 3.1 Qubit physics from Qiskit

For every combination of prepared bit, preparation basis, and measurement basis we
construct the corresponding single-qubit circuit (an X gate for bit 1, a Hadamard
for X-basis preparation, and a Hadamard before measurement for X-basis
measurement) and read the exact outcome probability from the Qiskit statevector.
These probabilities populate a small table; for example a qubit prepared in the Z
basis and measured in the X basis yields outcome 1 with probability 0.5, while
matched bases yield the deterministic bit. A vectorised numpy Monte Carlo then
samples qubit outcomes from this Qiskit-derived table, so the simulation is
quantum-mechanically exact at the single-qubit level while scaling to keys of tens
of thousands of qubits.

## 3.2 Eavesdropper and channel

With probability f per qubit (the eavesdropping fraction), Eve performs
intercept-resend: she measures in a random basis using the Qiskit table and
resends her measured bit in that basis, so the qubit Bob receives is the one Eve
prepared. The channel applies an independent bit-flip with probability p to each
delivered bit, modelling depolarising-style noise on the sifted outcomes.

## 3.3 Metrics

We report the QBER on the sifted key, the sifting rate, and the secure key rate
per pulse (0.5 x [1 - 2 H2(Q)]). We compare every QBER measurement against the
analytic prediction Q = 0.25 f (1 - p) + p (1 - 0.25 f), the probability that an
odd number of the eavesdropper- and noise-induced flips occurs. Each data point is
averaged over eight independent runs of 20,000 qubits.

# 4. Results

## 4.1 Validation against theory

The simulator reproduces the analytic QBER across the full parameter range. With
no eavesdropper, the measured QBER equals the channel noise probability to within
statistical error (Figure 2): p = 0.10 yields QBER 0.099, p = 0.20 yields 0.199.
The sifting rate is 0.50 as expected. This agreement validates the Qiskit-derived
probability model and the Monte Carlo.

![Figure 2. QBER vs channel noise with no eavesdropper: simulation matches the theoretical Q = p line.](../results/figures/fig2_qber_vs_noise.png)

## 4.2 Eavesdropping signature

Figure 1 shows the QBER as a function of the eavesdropping fraction f at zero
channel noise. The measured QBER rises linearly from 0 to 0.248 at full
interception, matching the theoretical Q = 0.25 f line and confirming the
classic 25% intercept-resend signature. The error bars (eight runs) are small,
reflecting the 20,000-qubit key length.

![Figure 1. QBER vs eavesdropping fraction; full interception yields the textbook 25%, and the security threshold is crossed at f ~ 0.44.](../results/figures/fig1_qber_vs_eve.png)

## 4.3 Detectability and secure key rate

Treating the ~11% Shor-Preskill threshold as the abort criterion, the QBER
exceeds it once Eve intercepts more than 44% of the qubits (0.11 / 0.25). Below
that, partial eavesdropping is tolerated but erodes the secure key rate; above it,
no secure key can be distilled. Figure 3 plots the sifted and secure key rates
against f: the sifted rate is a constant 0.5 per pulse, while the secure rate
falls from 0.5 at f = 0 to zero as the QBER approaches the threshold. The two
views together express the BB84 security guarantee operationally: an eavesdropper
must either stay below a tap fraction that yields little information, or reveal
herself through the QBER.

![Figure 3. Sifted vs secure key rate as eavesdropping rises; the secure rate collapses to zero at the detectability threshold.](../results/figures/fig3_keyrate.png)

# 5. Discussion

## 5.1 What the simulation demonstrates

The results recover, from first-principles qubit simulation, the property that
makes QKD attractive: eavesdropping is not merely discouraged but physically
detectable, because measurement in the wrong basis irreversibly disturbs the
state. The 25% full-interception QBER and the 11% security threshold are not
assumed but emerge from the simulated statistics, and the secure-key-rate curve
shows the continuous trade-off an adversary faces.

## 5.2 Relation to post-quantum cryptography

QKD and post-quantum cryptography (PQC) are complementary answers to the quantum
threat. QKD defends key establishment with physics and offers
information-theoretic security, but needs specialised hardware and trusted nodes
or repeaters. PQC defends the same task with quantum-resistant mathematics and
runs on existing infrastructure, at the cost of larger keys and signatures
(quantified elsewhere in this portfolio). A realistic post-quantum transition is
likely to use PQC broadly and QKD in niches; understanding both is the point of
including this study alongside the lattice- and hash-based work.

# 6. Threats to Validity

The model is idealised. It simulates intercept-resend, the canonical but not the
optimal individual attack; collective and coherent attacks, and photon-number-
splitting against weak coherent pulses, are not modelled, and a real deployment
would use decoy states. We use the asymptotic Shor-Preskill key rate and do not
model finite-key statistical corrections, which reduce achievable rates at
realistic block sizes. Channel noise is a simple symmetric bit-flip rather than a
calibrated hardware error model, and we assume ideal single-photon sources and
detectors with no loss or dark counts. These are the natural next refinements
rather than flaws in the core demonstration.

# 7. Conclusion and Future Work

We built and validated a Qiskit-based BB84 simulation that reproduces the textbook
eavesdropping signature (25% QBER under full interception), the noise relation
(QBER = p), and the ~11% security threshold, and showed that an intercept-resend
adversary is detectable once it taps more than ~44% of the qubits. Future work
includes decoy-state BB84 and photon-number-splitting attacks, finite-key
security analysis, calibrated hardware noise and channel loss, and other attack
strategies (collective and coherent). All code, tests, and benchmarks are
released for reproduction.

# Data and Code Availability

The simulator, experiment sweeps, correctness tests, and figure scripts are
released with a one-command runner; results are reproducible from fixed seeds.

# References

1. C. H. Bennett and G. Brassard. "Quantum Cryptography: Public Key Distribution and Coin Tossing." *Int. Conf. Computers, Systems and Signal Processing*, 1984.
2. P. W. Shor and J. Preskill. "Simple Proof of Security of the BB84 Quantum Key Distribution Protocol." *Phys. Rev. Lett.* 85, 441, 2000.
3. N. Gisin, G. Ribordy, W. Tittel, H. Zbinden. "Quantum Cryptography." *Rev. Mod. Phys.* 74, 145, 2002.
4. V. Scarani et al. "The Security of Practical Quantum Key Distribution." *Rev. Mod. Phys.* 81, 1301, 2009.
5. H.-K. Lo, X. Ma, K. Chen. "Decoy State Quantum Key Distribution." *Phys. Rev. Lett.* 94, 230504, 2005.
6. Qiskit contributors. *Qiskit: An Open-source Framework for Quantum Computing.* 2024.
7. C. E. Shannon. "A Mathematical Theory of Communication." *Bell System Technical Journal*, 1948.
8. R. Renner. "Security of Quantum Key Distribution." *PhD thesis, ETH Zurich*, 2005.
9. S. Pirandola et al. "Advances in Quantum Cryptography." *Advances in Optics and Photonics* 12(4):1012-1236, 2020.
10. F. Xu, X. Ma, Q. Zhang, H.-K. Lo, J.-W. Pan. "Secure Quantum Key Distribution with Realistic Devices." *Rev. Mod. Phys.* 92, 025002, 2020.
11. M. Minder et al. / M. Lucamarini et al. "Overcoming the rate-distance limit of QKD without quantum repeaters (Twin-Field QKD) and experimental advances." *Nature*, 2018-2023.
12. Y.-A. Chen et al. "An integrated space-to-ground quantum communication network over 4,600 kilometres." *Nature* 589, 214-219, 2021.
13. C. Portmann and R. Renner. "Security in Quantum Cryptography." *Rev. Mod. Phys.* 94, 025008, 2022.
