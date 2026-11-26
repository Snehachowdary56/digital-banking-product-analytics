"""Voice of the customer: tag app reviews by theme with keyword rules, and rank pain points."""
from __future__ import annotations

import re

import pandas as pd

RULES = [  # first match wins, so the more specific themes come first
    ("id_verification", r"\b(id check|identity|verif\w*|licence|passport|photo)\b"),
    ("login", r"\b(log(ged)? ?(in|out)|sign in|face id|two-step|code)\b"),
    ("transfers", r"\b(e-?transfer|transfer\w*|moving money)\b"),
    ("support", r"\b(support|waited|answered|chat)\b"),
    ("rates_fees", r"\b(rate|fees?)\b"),
    ("app_design", r"\b(design|easy to use|dark mode|screens?|clean app|find everything)\b"),
]
_COMPILED = [(t, re.compile(p, re.I)) for t, p in RULES]


def tag(text: str) -> str:
    for theme, rx in _COMPILED:
        if rx.search(text):
            return theme
    return "other"


def tag_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    out = reviews.copy()
    out["theme"] = out["text"].map(tag)
    return out


def accuracy(tagged: pd.DataFrame) -> float:
    return float((tagged["theme"] == tagged["true_theme"]).mean())


def pain_points(tagged: pd.DataFrame, period: str = "experiment") -> pd.DataFrame:
    """Themes ranked by how many low-rated (1-2 star) reviews they cause."""
    g = tagged[tagged["period"] == period]
    t = g.groupby("theme").agg(reviews=("rating", "size"), avg_rating=("rating", "mean"),
                               low_rated=("rating", lambda s: int((s <= 2).sum())))
    t["share_of_reviews"] = t["reviews"] / t["reviews"].sum()
    t["share_of_low_rated"] = t["low_rated"] / t["low_rated"].sum()
    return t.sort_values("low_rated", ascending=False).reset_index()


def theme_shift(tagged: pd.DataFrame) -> pd.DataFrame:
    """Share of reviews per theme before and after the launch."""
    s = tagged.groupby(["theme", "period"]).size().unstack(fill_value=0)
    s = s / s.sum()
    s["change_pts"] = (s["post_launch"] - s["experiment"]) * 100
    return s.reset_index().sort_values("change_pts")


def contact_summary(contacts: pd.DataFrame) -> pd.DataFrame:
    s = contacts.groupby(["reason", "period"]).size().unstack(fill_value=0)
    s["change"] = s["post_launch"] - s["experiment"]
    fcr = contacts.groupby("reason")["resolved_first_contact"].mean().rename("first_contact_resolution")
    return s.join(fcr).reset_index().sort_values("experiment", ascending=False)
