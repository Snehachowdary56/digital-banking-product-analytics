"""Onboarding funnel: how many customers reach each step, and where they drop off."""
from __future__ import annotations

import pandas as pd

from .data import STEPS


def funnel(df: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    """Customers reaching each step, step conversion and drop-off.

    A session that reached step i also passed every step before it.
    """
    groups = [(None, df)] if by is None else list(df.groupby(by))
    out = []
    for key, g in groups:
        total = len(g)
        prev = total
        for i, step in enumerate(STEPS):
            reached = int((g["step_index"] >= i).sum())
            row = {
                "step": step,
                "reached": reached,
                "share_of_start": reached / total if total else 0.0,
                "step_conversion": reached / prev if prev else 0.0,
                "drop_off": prev - reached,
            }
            if by is not None:
                row = {by: key, **row}
            out.append(row)
            prev = reached
    return pd.DataFrame(out)


def biggest_drop(f: pd.DataFrame) -> pd.Series:
    """The step (after landing) that loses the most customers who started an application."""
    rest = f[f["step"].isin(STEPS[2:])]
    return rest.loc[rest["drop_off"].idxmax()]
