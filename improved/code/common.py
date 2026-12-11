"""Shared helpers: reading inputs, the weighted median and quantiles."""
from pathlib import Path
import io
import numpy as np
import pandas as pd

MADE_UP = "MADE UP, FOR EXECUTION ONLY"
GROUPS = ["economist", "ai_industry", "ai_policy", "superforecaster", "public"]
CONDITIONS = ["unconditional", "slow", "moderate", "rapid"]
COLUMNS = {
    "respondents.csv": ["participant_id", "group", "in_population", "experience_years", "continent"],
    "forecasts.csv": ["participant_id", "outcome", "year", "condition", "percentile", "value"],
}


def read_input(path):
    """Read a CSV; a first line equal to the made-up marker is skipped and reported."""
    path = Path(path)
    text = path.read_text()
    made_up = text.startswith(MADE_UP)
    if made_up:
        text = text.split("\n", 1)[1]
    df = pd.read_csv(io.StringIO(text))
    need = COLUMNS.get(path.name)
    if need and list(df.columns[: len(need)]) != need:
        raise SystemExit(f"{path.name}: expected columns {need}, found {list(df.columns)}")
    return df, made_up


def mark(path, made_up):
    """Write the made-up marker as the first line of an output when the input was made up."""
    if made_up:
        p = Path(path)
        p.write_text(MADE_UP + "\n" + p.read_text())


def weighted_quantile(values, weights, q, rule="lower"):
    """Weighted quantile.

    rule "lower": the smallest value whose cumulative weight reaches q of the total
    (for q = 0.5 this is the lower median at an exact half-weight tie, the convention of
    aggregate() in eeai/human.py of the Forecasting Research Institute's dashboard).
    rule "midpoint": as "lower", but at an exact tie the mean of that value and the next.
    """
    v = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    keep = ~np.isnan(v)
    v, w = v[keep], w[keep]
    if v.size == 0:
        return np.nan
    order = np.argsort(v, kind="mergesort")
    v, w = v[order], w[order]
    cum = np.cumsum(w)
    total = cum[-1]
    target = q * total
    tol = 1e-12 * total
    k = int(np.searchsorted(cum, target - tol, side="left"))
    k = min(k, v.size - 1)
    if rule == "midpoint" and abs(cum[k] - target) <= tol and k + 1 < v.size:
        return (v[k] + v[k + 1]) / 2
    return v[k]
