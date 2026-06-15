"""Run BB84 sweeps and write CSVs for the figures.
  exp_eve.csv     QBER vs eavesdropping fraction (zero noise) + theory
  exp_noise.csv   QBER vs channel noise (no eavesdropper) + theory
  exp_keyrate.csv secure & sifted key rate vs eavesdropping fraction; threshold crossing
"""
import csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import bb84

RES = os.path.join(os.path.dirname(__file__), "..", "results")
N = 20000
SEEDS = range(8)


def sweep(var, values, fixed):
    rows = []
    for v in values:
        qs = []
        for s in SEEDS:
            kw = dict(fixed); kw[var] = v
            qs.append(bb84.run_bb84(N, seed=s, **kw)["qber"])
        rows.append((v, float(np.mean(qs)), float(np.std(qs))))
    return rows


def main():
    os.makedirs(RES, exist_ok=True)
    # 1. QBER vs eavesdropping fraction (noise=0)
    eve = sweep("eve_fraction", [round(0.1*i, 2) for i in range(11)], {"noise": 0.0})
    with open(os.path.join(RES, "exp_eve.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["eve_fraction", "qber_mean", "qber_std", "qber_theory"])
        for v, m, sd in eve:
            w.writerow([v, round(m, 4), round(sd, 4), round(bb84.theory_qber(v, 0.0), 4)])

    # 2. QBER vs channel noise (no eve)
    noise = sweep("noise", [round(0.02*i, 2) for i in range(11)], {"eve_fraction": 0.0})
    with open(os.path.join(RES, "exp_noise.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["noise", "qber_mean", "qber_std", "qber_theory"])
        for v, m, sd in noise:
            w.writerow([v, round(m, 4), round(sd, 4), round(bb84.theory_qber(0.0, v), 4)])

    # 3. secure & sifted key rate vs eavesdropping fraction (noise=0)
    with open(os.path.join(RES, "exp_keyrate.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["eve_fraction", "qber", "sifted_rate_per_pulse",
                                       "secure_rate_per_pulse", "secure"])
        for v, m, sd in eve:
            secure_frac = bb84.secure_key_rate(m)
            w.writerow([v, round(m, 4), 0.5, round(0.5 * secure_frac, 4),
                        bool(m < bb84.SECURITY_THRESHOLD)])

    # threshold crossing: eve fraction where QBER exceeds 11% (key must abort)
    f_thresh = bb84.SECURITY_THRESHOLD / 0.25
    meta = {"key_length": N, "seeds": len(list(SEEDS)),
            "security_threshold_qber": bb84.SECURITY_THRESHOLD,
            "eve_fraction_detectable_above": round(f_thresh, 3),
            "qiskit_used": True,
            "note": "QBER from Qiskit-derived single-qubit probabilities; Monte Carlo over key length N."}
    json.dump(meta, open(os.path.join(RES, "run_meta.json"), "w"), indent=2)
    print("eve sweep:", [(v, round(m,3)) for v,m,_ in eve])
    print("noise sweep:", [(v, round(m,3)) for v,m,_ in noise])
    print(f"Eve detectable (QBER>{bb84.SECURITY_THRESHOLD}) when intercepting > {f_thresh:.0%} of qubits")
    print("wrote exp_eve.csv, exp_noise.csv, exp_keyrate.csv, run_meta.json")


if __name__ == "__main__":
    main()
