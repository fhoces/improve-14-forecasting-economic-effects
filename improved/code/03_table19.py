"""Step 3: Table 19 (or any outcome and year in its layout).

Per group, condition and percentile: weighted median of the respondents' answers, a 95 percent
percentile bootstrap interval for it (3,000 resamples), the weighted first and third quartiles,
and n. Economists use their raking weights; the other groups weight one. AI experts pool AI
industry and AI policy professionals.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from common import read_input, mark, weighted_quantile

COLS = [("Economists", ["economist"]), ("AI Experts", ["ai_industry", "ai_policy"]),
        ("Superforecasters", ["superforecaster"]), ("General Public", ["public"]),
        ("Total", ["economist", "ai_industry", "ai_policy", "superforecaster", "public"])]

ap = argparse.ArgumentParser()
ap.add_argument("--flag2", required=True, help="output folder of step 1")
ap.add_argument("--weights", required=True, help="output folder of step 2")
ap.add_argument("--out", dest="outdir", required=True)
ap.add_argument("--outcome", default="gdp")
ap.add_argument("--year", type=int, default=2030)
ap.add_argument("--rule", choices=["lower", "midpoint"], default="lower")
ap.add_argument("--total", choices=["unweighted", "econ_weighted"], default="unweighted",
                help="Total column: one vote each, or economists' weights rescaled to mean one")
ap.add_argument("--resamples", type=int, default=3000)
ap.add_argument("--seed", type=int, default=20261210)
a = ap.parse_args()
out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)

fc, mu1 = read_input(Path(a.flag2) / "forecasts_kept.csv")
resp, mu2 = read_input(Path(a.weights) / "respondents_weighted.csv")
made_up = mu1 or mu2
fc = fc[(fc["outcome"] == a.outcome) & (fc["year"] == a.year)]
fc = fc.drop(columns=["group"], errors="ignore").merge(resp[["participant_id", "group", "weight"]],
                                                       on="participant_id", how="inner")
rng = np.random.default_rng(a.seed)
rows = []
for cond in ["unconditional", "slow", "moderate", "rapid"]:
    for pct in [10, 50, 90]:
        cell = fc[(fc["condition"] == cond) & (fc["percentile"] == pct)]
        if cell.empty:
            continue
        for label, groups in COLS:
            g = cell[cell["group"].isin(groups)]
            if g.empty:
                continue
            v = g["value"].to_numpy(float)
            if label == "Economists":
                w = g["weight"].to_numpy(float)
            elif label == "Total" and a.total == "econ_weighted":
                w = g["weight"].to_numpy(float).copy()
                e = (g["group"] == "economist").to_numpy()
                if e.any():
                    w[e] = w[e] / w[e].mean()
            else:
                w = np.ones(len(g))
            med = weighted_quantile(v, w, 0.5, a.rule)
            q1 = weighted_quantile(v, w, 0.25, "lower")
            q3 = weighted_quantile(v, w, 0.75, "lower")
            boot = np.empty(a.resamples)
            for b in range(a.resamples):
                idx = rng.integers(0, len(v), len(v))
                boot[b] = weighted_quantile(v[idx], w[idx], 0.5, a.rule)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            rows.append(dict(scenario=cond, percentile=pct, group=label, median=med, ci_low=lo,
                             ci_high=hi, q1=q1, q3=q3, n=len(g)))
tab = pd.DataFrame(rows)
stem = f"table_{a.outcome}_{a.year}"
tab.to_csv(out / f"{stem}.csv", index=False); mark(out / f"{stem}.csv", made_up)
lines = []
for (cond, pct), g in tab.groupby(["scenario", "percentile"], sort=False):
    cells = [f"{r.group}: {r.median:.1f} CI: ({r.ci_low:.1f}, {r.ci_high:.1f}) IQR: [{r.q1:.1f}, {r.q3:.1f}] n = {r.n}"
             for r in g.itertuples()]
    lines.append(f"{cond.capitalize()} {pct}\n  " + "\n  ".join(cells))
lines.append(f"Note: Median / CI: (95 % CI for median) / IQR: [Q1, Q3] / n = N. CI: percentile bootstrap, {a.resamples:,} resamples.")
(out / f"{stem}.txt").write_text("\n".join(lines) + "\n"); mark(out / f"{stem}.txt", made_up)
print("table: written", out / f"{stem}.csv")
