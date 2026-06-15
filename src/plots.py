"""Figures for the BB84 simulation.
  fig1_qber_vs_eve.png    QBER vs eavesdropping fraction (sim+theory, threshold)
  fig2_qber_vs_noise.png  QBER vs channel noise (sim vs theory, validation)
  fig3_keyrate.png        secure key rate vs eavesdropping fraction
"""
import csv, json, os
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

RES = os.path.join(os.path.dirname(__file__), "..", "results"); FIG = os.path.join(RES, "figures")
TH = 0.110

def load(n):
    with open(os.path.join(RES, n)) as f:
        return list(csv.DictReader(f))

def fig1():
    r = load("exp_eve.csv")
    x=[float(z["eve_fraction"]) for z in r]; y=[float(z["qber_mean"]) for z in r]
    e=[float(z["qber_std"]) for z in r]; th=[float(z["qber_theory"]) for z in r]
    fig,ax=plt.subplots(figsize=(8,5))
    ax.errorbar(x,y,yerr=e,fmt="o",capsize=3,color="#2b8cbe",label="simulated (Qiskit + Monte Carlo)")
    ax.plot(x,th,"--",color="#33a02c",label="theory  Q = 0.25 f")
    ax.axhline(TH,color="#d7301f",ls=":",label="security threshold (~11%)")
    ax.set_xlabel("Eavesdropping fraction f (intercept-resend)"); ax.set_ylabel("QBER")
    ax.set_title("Figure 1. QBER vs eavesdropping; full interception gives 25%")
    ax.grid(True,ls=":",alpha=0.4); ax.legend()
    fig.tight_layout(); o=os.path.join(FIG,"fig1_qber_vs_eve.png"); fig.savefig(o,dpi=150); plt.close(fig); return o

def fig2():
    r = load("exp_noise.csv")
    x=[float(z["noise"]) for z in r]; y=[float(z["qber_mean"]) for z in r]
    e=[float(z["qber_std"]) for z in r]; th=[float(z["qber_theory"]) for z in r]
    fig,ax=plt.subplots(figsize=(8,5))
    ax.errorbar(x,y,yerr=e,fmt="o",capsize=3,color="#2b8cbe",label="simulated")
    ax.plot(x,th,"--",color="#33a02c",label="theory  Q = p")
    ax.set_xlabel("Channel bit-flip probability p"); ax.set_ylabel("QBER")
    ax.set_title("Figure 2. QBER vs channel noise (no eavesdropper): validation")
    ax.grid(True,ls=":",alpha=0.4); ax.legend()
    fig.tight_layout(); o=os.path.join(FIG,"fig2_qber_vs_noise.png"); fig.savefig(o,dpi=150); plt.close(fig); return o

def fig3():
    r = load("exp_keyrate.csv")
    x=[float(z["eve_fraction"]) for z in r]; sec=[float(z["secure_rate_per_pulse"]) for z in r]
    sift=[float(z["sifted_rate_per_pulse"]) for z in r]
    fig,ax=plt.subplots(figsize=(8,5))
    ax.plot(x,sift,"s-",color="#999",label="sifted key rate (0.5/pulse)")
    ax.plot(x,sec,"o-",color="#2b8cbe",label="secure key rate (Shor-Preskill)")
    ax.axvline(0.44,color="#d7301f",ls=":",label="Eve detectable (QBER>11%) at f>0.44")
    ax.set_xlabel("Eavesdropping fraction f"); ax.set_ylabel("Key rate per pulse")
    ax.set_title("Figure 3. Secure key rate collapses as eavesdropping rises")
    ax.grid(True,ls=":",alpha=0.4); ax.legend()
    fig.tight_layout(); o=os.path.join(FIG,"fig3_keyrate.png"); fig.savefig(o,dpi=150); plt.close(fig); return o

def main():
    os.makedirs(FIG,exist_ok=True)
    for o in (fig1(),fig2(),fig3()): print("Wrote",o)

if __name__=="__main__": main()
