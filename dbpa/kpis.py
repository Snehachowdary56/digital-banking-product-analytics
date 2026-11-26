"""Recurring KPI reporting: daily, weekly and monthly product performance."""
from __future__ import annotations

import pandas as pd


def _kpis(g: pd.DataFrame) -> pd.Series:
    starters = g[g["step_index"] >= 1]
    opened = g[g["account_opened"]]
    csat = opened["csat"].dropna()
    return pd.Series({
        "sessions": len(g),
        "applications_started": len(starters),
        "accounts_opened": len(opened),
        "conversion": len(opened) / len(starters) if len(starters) else 0.0,
        "id_step_pass_rate": (g["step_index"] >= 3).sum() / max((g["step_index"] >= 2).sum(), 1),
        "csat_satisfied": float((csat >= 4).mean()) if len(csat) else float("nan"),
        "savings_goal_adoption": float(opened["savings_goal_set"].mean()) if len(opened) else float("nan"),
    })


def report(df: pd.DataFrame, freq: str) -> pd.DataFrame:
    """freq: 'D' daily, 'W' weekly (weeks start Monday), 'M' monthly."""
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"])
    if freq == "D":
        key = d["date"].dt.date
    elif freq == "W":
        key = (d["date"] - pd.to_timedelta(d["date"].dt.dayofweek, unit="D")).dt.date
    elif freq == "M":
        key = d["date"].dt.to_period("M").astype(str)
    else:
        raise ValueError(freq)
    out = d.groupby(key).apply(_kpis, include_groups=False)
    out.index.name = {"D": "day", "W": "week_starting", "M": "month"}[freq]
    return out.reset_index()


def pre_post(df: pd.DataFrame) -> pd.DataFrame:
    """Post-launch review: control arm during the test vs everyone after launch."""
    before = df[(df["period"] == "experiment") & (df["variant"] == "A")]
    after = df[df["period"] == "post_launch"]
    return pd.DataFrame({"before_launch_(control)": _kpis(before), "after_launch": _kpis(after)})
