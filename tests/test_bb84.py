"""BB84 correctness: simulated QBER matches analytic predictions; sifting ~50%;
secure-key-rate behaves at the security threshold."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import bb84
import pytest


def test_no_eve_no_noise_zero_qber():
    assert bb84.run_bb84(20000, 0.0, 0.0, seed=2)["qber"] < 0.01


def test_full_eve_quarter_qber():
    q = bb84.run_bb84(40000, 1.0, 0.0, seed=2)["qber"]
    assert abs(q - 0.25) < 0.02  # classic intercept-resend result


def test_noise_matches_theory():
    q = bb84.run_bb84(40000, 0.0, 0.10, seed=2)["qber"]
    assert abs(q - 0.10) < 0.02


def test_sifting_rate_half():
    r = bb84.run_bb84(40000, 0.0, 0.0, seed=2)["sifted_rate"]
    assert abs(r - 0.5) < 0.02


@pytest.mark.parametrize("f,p", [(0.0, 0.0), (0.5, 0.0), (1.0, 0.0), (0.0, 0.05), (0.5, 0.05)])
def test_matches_theory_grid(f, p):
    q = bb84.run_bb84(40000, f, p, seed=3)["qber"]
    assert abs(q - bb84.theory_qber(f, p)) < 0.02


def test_secure_key_rate_threshold():
    assert bb84.secure_key_rate(0.0) == pytest.approx(1.0)
    assert bb84.secure_key_rate(0.12) == 0.0   # above ~11% threshold
    assert bb84.secure_key_rate(0.05) > 0.0
