"""Step 1: the population filter (as given) and the Flag 2 exclusion (Appendix F.1 and F.3).

Flag 2: for a participant, outcome and year, the unconditional 50th percentile forecast must lie in
the closed range of the three scenario-conditional 50th percentile forecasts. A flagged cell drops
every condition and percentile of that outcome and year for that participant. Other outcomes and
the other year are kept. Forecasts are the ones after the participants' revisions.
"""
import argparse
from pathlib import Path
import pandas as pd
from common import read_input, mark, CONDITIONS

ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="indir", required=True)
ap.add_argument("--out", dest="outdir", required=True)
ap.add_argument("--incomplete", choices=["keep", "drop"], default="keep",
                help="a cell lacking one of the four 50th percentile answers cannot be checked: keep or drop it")
ap.add_argument("--invalid", choices=["keep", "drop"], default="keep",
                help="answers of -100 (question invalid, H.4.1): keep as values or drop that answer")
a = ap.parse_args()
out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)

resp, mu1 = read_input(Path(a.indir) / "respondents.csv")
fc, mu2 = read_input(Path(a.indir) / "forecasts.csv")
made_up = mu1 or mu2

resp["in_population"] = resp["in_population"].astype(str).str.lower().isin(["1", "true", "yes"])
kept_ids = set(resp.loc[resp["in_population"], "participant_id"])
fc = fc[fc["participant_id"].isin(kept_ids)].copy()
fc = fc.merge(resp[["participant_id", "group"]], on="participant_id", how="left")

if a.invalid == "drop":
    fc = fc[fc["value"] != -100]

p50 = fc[fc["percentile"] == 50].pivot_table(index=["participant_id", "outcome", "year"],
                                              columns="condition", values="value", aggfunc="first")
for c in CONDITIONS:
    if c not in p50.columns:
        p50[c] = float("nan")
complete = p50[CONDITIONS].notna().all(axis=1)
qmin = p50[["slow", "moderate", "rapid"]].min(axis=1)
qmax = p50[["slow", "moderate", "rapid"]].max(axis=1)
flag2 = complete & ((p50["unconditional"] < qmin) | (p50["unconditional"] > qmax))
drop = flag2 | (~complete if a.incomplete == "drop" else False)

status = pd.DataFrame({"complete": complete, "flag2": flag2, "dropped": drop}).reset_index()
dropped_keys = status.loc[status["dropped"], ["participant_id", "outcome", "year"]]
fc = fc.merge(dropped_keys.assign(_d=1), on=["participant_id", "outcome", "year"], how="left")
fc = fc[fc["_d"].isna()].drop(columns="_d")

fc.to_csv(out / "forecasts_kept.csv", index=False); mark(out / "forecasts_kept.csv", made_up)
status = status.merge(resp[["participant_id", "group"]], on="participant_id", how="left")
status.to_csv(out / "flag2_status.csv", index=False); mark(out / "flag2_status.csv", made_up)
resp[resp["in_population"]].to_csv(out / "respondents_kept.csv", index=False)
mark(out / "respondents_kept.csv", made_up)
print("flag2: done; rows of status by group, flagged and dropped written to", out / "flag2_status.csv")
