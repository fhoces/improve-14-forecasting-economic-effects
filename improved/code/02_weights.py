"""Step 2: raking weights for economists (Appendix G.1, Table 58).

Iterative proportional fitting on two margins: years of experience (0 to 10, 11 to 20, 21 and
over) and continent (North America, Europe, other). Targets: the sampling frame shares printed in
Table 58 (default) or shares computed from a frame file (--frame). Weights sum to one. Other groups
get weight one (the paper reweights economists only).
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from common import read_input, mark

# Table 58 (PAPER lines 15485 to 15565): frame shares of the bins, collapsed as its notes say.
PRINTED_TARGETS = {
    "exp_bin": {"0-10": 0.04 + 0.11, "11-20": 0.17 + 0.11, "21+": 0.57},
    "cont_bin": {"north_america": 0.55, "europe": 0.41, "other": 0.03 + 0.02},
}


def exp_bin(y):
    y = float(y)
    return "0-10" if y <= 10 else ("11-20" if y <= 20 else "21+")


def cont_bin(c):
    c = str(c).strip().lower().replace(" ", "_")
    return c if c in ("north_america", "europe") else "other"


def rake(df, targets, tol=1e-10, max_iter=1000):
    w = np.ones(len(df))
    for it in range(1, max_iter + 1):
        for var, tgt in targets.items():
            for cat, share in tgt.items():
                m = (df[var] == cat).to_numpy()
                cur = w[m].sum() / w.sum()
                if share > 0 and m.sum() == 0:
                    raise SystemExit(f"raking: no respondent in {var}={cat}, target share {share}")
                if m.sum():
                    w[m] *= share / cur
        gap = max(abs(w[(df[v] == c).to_numpy()].sum() / w.sum() - s)
                  for v, t in targets.items() for c, s in t.items())
        if gap < tol:
            return w / w.sum(), it, gap
    raise SystemExit(f"raking did not converge in {max_iter} iterations (gap {gap})")


ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="indir", required=True, help="output folder of step 1")
ap.add_argument("--out", dest="outdir", required=True)
ap.add_argument("--frame", default=None, help="CSV of the sampling frame (experience_years, continent)")
a = ap.parse_args()
out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)

resp, made_up = read_input(Path(a.indir) / "respondents_kept.csv")
econ = resp[resp["group"] == "economist"].copy()
if econ[["experience_years", "continent"]].isna().any().any():
    raise SystemExit("raking: an economist lacks experience or continent")
econ["exp_bin"] = econ["experience_years"].map(exp_bin)
econ["cont_bin"] = econ["continent"].map(cont_bin)

if a.frame:
    fr, _ = read_input(a.frame)
    fr["exp_bin"] = fr["experience_years"].map(exp_bin)
    fr["cont_bin"] = fr["continent"].map(cont_bin)
    targets = {v: fr[v].value_counts(normalize=True).to_dict() for v in ("exp_bin", "cont_bin")}
else:
    targets = PRINTED_TARGETS
for v, t in targets.items():
    s = sum(t.values())
    targets[v] = {k: x / s for k, x in t.items()}

w, iters, gap = rake(econ, targets)
econ["weight"] = w
resp = resp.merge(econ[["participant_id", "weight"]], on="participant_id", how="left")
resp["weight"] = resp["weight"].fillna(1.0)
resp.to_csv(out / "respondents_weighted.csv", index=False); mark(out / "respondents_weighted.csv", made_up)
print(f"raking: converged in {iters} iterations; largest margin gap below tolerance: {gap < 1e-6}")
