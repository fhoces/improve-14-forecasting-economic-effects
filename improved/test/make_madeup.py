"""Write tiny made-up input files for an execution test. Every file starts with the made-up marker."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

MADE_UP = "MADE UP, FOR EXECUTION ONLY"
A, B = 1.5, 3.0          # planted answers: economists with 21+ years answer A, the others B
FLAGGED = "e05"          # planted Flag 2 case (gdp 2030 only)


def write(df, path):
    path.write_text(MADE_UP + "\n" + df.to_csv(index=False))


def main(outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)
    conts = ["North America", "Europe", "Europe", "Other", "Europe", "North America"]
    resp = []
    for i in range(30):
        exp = 25 if i < 8 else (5 if i % 2 else 15)
        resp.append(dict(participant_id=f"e{i:02d}", group="economist", in_population=True,
                         experience_years=exp, continent=conts[i % len(conts)]))
    for i in range(3):
        resp.append(dict(participant_id=f"x{i}", group="economist", in_population=False,
                         experience_years=30, continent="Europe"))
    for g, k in [("ai_industry", 5), ("ai_policy", 5), ("superforecaster", 7), ("public", 15)]:
        for i in range(k):
            resp.append(dict(participant_id=f"{g}{i}", group=g, in_population=not (g == "ai_policy" and i == 0),
                             experience_years="", continent=""))
    resp = pd.DataFrame(resp)
    fc = []
    for r in resp.itertuples():
        for outcome in ["gdp", "lfpr"]:
            for year in [2030, 2050]:
                if r.group == "economist":
                    base = 50.0 if not r.in_population else (A if r.experience_years > 20 else B)
                else:
                    base = round(float(rng.uniform(1, 4)), 1)
                if outcome == "lfpr":
                    base = 60.0
                unc = base
                if r.participant_id == FLAGGED and outcome == "gdp" and year == 2030:
                    unc = base + 6.0
                vals = {"unconditional": unc, "slow": base - 0.5, "moderate": base, "rapid": base + 1.0}
                for cond, v in vals.items():
                    fc.append(dict(participant_id=r.participant_id, outcome=outcome, year=year,
                                   condition=cond, percentile=50, value=v))
                    if cond in ("unconditional", "rapid"):
                        fc.append(dict(participant_id=r.participant_id, outcome=outcome, year=year,
                                       condition=cond, percentile=10, value=v - 1))
                        fc.append(dict(participant_id=r.participant_id, outcome=outcome, year=year,
                                       condition=cond, percentile=90, value=v + 1))
    write(resp, out / "respondents.csv")
    write(pd.DataFrame(fc), out / "forecasts.csv")
    # a frame file whose shares equal the printed Table 58 shares (for the --frame switch)
    frame = []
    for exp, n in [(5, 15), (15, 28), (25, 57)]:
        frame += [exp] * n
    conts_f = ["North America"] * 55 + ["Europe"] * 41 + ["Other"] * 5
    exps = [e for e in frame for _ in conts_f]
    cs = [c for _ in frame for c in conts_f]
    write(pd.DataFrame({"experience_years": exps, "continent": cs}), out / "frame.csv")


if __name__ == "__main__":
    main(sys.argv[1])
