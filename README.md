# Simulating BB84 Quantum Key Distribution under Eavesdropping and Channel Noise

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20703651.svg)](https://doi.org/10.5281/zenodo.20703651)

**Paper 4 of the "Secure Systems in the Quantum Era" portfolio** (the quantum-
cryptography foundations piece). A Qiskit-based BB84 simulation with an
intercept-resend eavesdropper and channel noise.

## Status
- Implementation complete, tested (10 tests), validated against theory.
- Manuscript: `paper/BB84_QKD_Simulation_Preprint.pdf` (6 pp).

## Approach
Qiskit computes the exact single-qubit measurement probabilities for each
(prep bit, prep basis, measure basis); a vectorised numpy Monte Carlo runs the
protocol over 20,000-qubit keys -- physically faithful and fast.

## Headline findings (all match theory)
- **Full interception -> QBER = 25%** (0.248 simulated); the eavesdropping signature.
- **Channel noise p -> QBER = p** (validation); sifting retains 50%.
- **Eve is detectable** (QBER > the ~11% Shor-Preskill threshold) once she taps
  **more than ~44%** of qubits; the secure key rate collapses to zero there.

## Run
```bash
pip install -r requirements.txt   # qiskit, numpy, matplotlib, pytest
python3 src/experiments.py
python3 src/plots.py
pytest -q
```
Outputs: `results/exp_eve.csv`, `exp_noise.csv`, `exp_keyrate.csv`, `results/figures/`.

## License
MIT.
