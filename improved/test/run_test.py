"""Execution test on made-up files. Writes only "passed" or "failed" lines to test/RESULT.txt.
All intermediate outputs go to a temporary folder that is deleted at the end."""
import subprocess, sys, shutil, tempfile
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code"
sys.path.insert(0, str(CODE)); sys.path.insert(0, str(HERE))
from common import read_input, weighted_quantile
import make_madeup

results = []
def check(name, ok):
    results.append(f"{name}: {'passed' if ok else 'failed'}")

tmp = Path(tempfile.mkdtemp())
try:
    inp = tmp / "inputs"; make_madeup.main(inp)
    def run(script, *args):
        p = subprocess.run([sys.executable, str(CODE / script), *args], capture_output=True, text=True)
        return p.returncode == 0
    ok1 = run("01_flag2.py", "--in", str(inp), "--out", str(tmp / "s1"))
    ok2 = run("02_weights.py", "--in", str(tmp / "s1"), "--out", str(tmp / "s2"))
    ok3 = run("03_table19.py", "--flag2", str(tmp / "s1"), "--weights", str(tmp / "s2"), "--out", str(tmp / "s3"),
              "--resamples", "300")
    check("01 to 03 finish with default switches", ok1 and ok2 and ok3)
    ok4 = run("03_table19.py", "--flag2", str(tmp / "s1"), "--weights", str(tmp / "s2"), "--out", str(tmp / "s3b"),
              "--rule", "midpoint", "--total", "econ_weighted", "--resamples", "100")
    ok5 = run("02_weights.py", "--in", str(tmp / "s1"), "--out", str(tmp / "s2f"), "--frame", str(inp / "frame.csv"))
    ok6 = run("01_flag2.py", "--in", str(inp), "--out", str(tmp / "s1d"), "--incomplete", "drop", "--invalid", "drop")
    check("switches (midpoint rule, weighted Total, frame file, drop options) finish", ok4 and ok5 and ok6)

    st, _ = read_input(tmp / "s1" / "flag2_status.csv")
    kept, _ = read_input(tmp / "s1" / "forecasts_kept.csv")
    dropped = st[st["dropped"]]
    check("Flag 2: only the planted cell is dropped",
          len(dropped) == 1 and dropped.iloc[0]["participant_id"] == make_madeup.FLAGGED
          and dropped.iloc[0]["outcome"] == "gdp" and int(dropped.iloc[0]["year"]) == 2030)
    f = make_madeup.FLAGGED
    check("Flag 2: the planted participant keeps the other year and the other outcome",
          kept[(kept.participant_id == f) & (kept.outcome == "gdp") & (kept.year == 2030)].empty
          and not kept[(kept.participant_id == f) & (kept.outcome == "gdp") & (kept.year == 2050)].empty
          and not kept[(kept.participant_id == f) & (kept.outcome == "lfpr") & (kept.year == 2030)].empty)
    check("population filter: respondents outside the population are absent",
          not kept["participant_id"].isin(["x0", "x1", "x2", "ai_policy0"]).any())

    rw, _ = read_input(tmp / "s2" / "respondents_weighted.csv")
    e = rw[rw.group == "economist"].copy()
    eb = np.where(e.experience_years <= 10, "0-10", np.where(e.experience_years <= 20, "11-20", "21+"))
    cb = e.continent.str.lower().str.replace(" ", "_").where(lambda s: s.isin(["north_america", "europe"]), "other")
    tgt_e = {"0-10": 0.15, "11-20": 0.28, "21+": 0.57}
    tgt_c = {"north_america": 0.55 / 1.01, "europe": 0.41 / 1.01, "other": 0.05 / 1.01}
    gap = max([abs(e.weight[eb == k].sum() - v) for k, v in tgt_e.items()]
              + [abs(e.weight[cb == k].sum() - v) for k, v in tgt_c.items()])
    check("raking reaches the Table 58 margins (within 1e-6)", gap < 1e-6)
    check("economist weights sum to one; other groups weigh one",
          abs(e.weight.sum() - 1) < 1e-9 and (rw[rw.group != "economist"].weight == 1).all())
    rwf, _ = read_input(tmp / "s2f" / "respondents_weighted.csv")
    check("frame-file targets equal to the printed shares give the same weights",
          np.allclose(rwf.sort_values("participant_id").weight.values, rw.sort_values("participant_id").weight.values, atol=1e-9))

    tab, _ = read_input(tmp / "s3" / "table_gdp_2030.csv")
    row = tab[(tab.scenario == "unconditional") & (tab.percentile == 50) & (tab.group == "Economists")].iloc[0]
    check("planted economists' weighted median comes back", row["median"] == make_madeup.A)
    vals = kept[(kept.outcome == "gdp") & (kept.year == 2030) & (kept.condition == "unconditional")
                & (kept.percentile == 50) & kept.participant_id.str.startswith("e")]["value"]
    check("the same answers unweighted give the other planted value (weights matter)",
          weighted_quantile(vals.values, np.ones(len(vals)), 0.5) == make_madeup.B)
    check("n of the economists' cell equals the in-population economists minus the planted Flag 2 case",
          int(row["n"]) == 29)
    check("bootstrap interval contains the median in every cell",
          bool(((tab.ci_low <= tab["median"]) & (tab["median"] <= tab.ci_high)).all()))
    check("weighted quantile rules on a toy list (lower, midpoint)",
          weighted_quantile([1, 2, 3, 4], [1, 1, 1, 1], 0.5, "lower") == 2
          and weighted_quantile([1, 2, 3, 4], [1, 1, 1, 1], 0.5, "midpoint") == 2.5)
    txt = (tmp / "s3" / "table_gdp_2030.txt").read_text()
    check("outputs from made-up inputs carry the made-up marker", txt.startswith("MADE UP, FOR EXECUTION ONLY"))
finally:
    shutil.rmtree(tmp)

(HERE / "RESULT.txt").write_text("Execution test on made-up files (outputs deleted after the checks)\n" + "\n".join(results) + "\n")
print("\n".join(results))
