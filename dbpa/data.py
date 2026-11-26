"""Generated sample data for a fictional digital bank ("Northlake Digital").

Nothing here is real customer data. The numbers are made up, with known effects built in,
so the analysis can be checked: the A/B test should find the effect we planted, and the
theme tagger should recover the themes we wrote.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STEPS = ["landing", "start_application", "personal_details", "id_verification", "fund_account", "account_opened"]
CHANNELS = {"iOS": 0.45, "Android": 0.35, "Web": 0.20}

# Chance of moving from one step to the next. Index i = chance of reaching STEPS[i + 1].
# The planted problem: identity verification loses many customers. Variant B is the
# redesigned one-screen ID check with photo tips and "save and continue later".
PASS = {
    "A": [0.55, 0.82, 0.60, 0.80, 0.95],
    "B": [0.55, 0.82, 0.70, 0.80, 0.95],
}
CHANNEL_FACTOR = {"iOS": 1.00, "Android": 0.98, "Web": 0.93}  # applied to the ID step only

START = pd.Timestamp("2026-09-07")  # a Monday
EXPERIMENT_DAYS = 28                # A/B test: 50/50 split
POST_LAUNCH_DAYS = 28               # B shipped to everyone
SESSIONS_PER_DAY = 900


def sessions(seed: int = 7) -> pd.DataFrame:
    """One row per onboarding session with the furthest funnel step reached."""
    rng = np.random.default_rng(seed)
    rows = []
    total_days = EXPERIMENT_DAYS + POST_LAUNCH_DAYS
    sid = 0
    for d in range(total_days):
        day = START + pd.Timedelta(days=d)
        weekend = day.dayofweek >= 5
        n = int(rng.poisson(SESSIONS_PER_DAY * (0.8 if weekend else 1.0)))
        channels = rng.choice(list(CHANNELS), size=n, p=list(CHANNELS.values()))
        if d < EXPERIMENT_DAYS:
            variants = rng.choice(["A", "B"], size=n)
            period = "experiment"
        else:
            variants = np.array(["B"] * n)
            period = "post_launch"
        for ch, v in zip(channels, variants):
            reached = 0
            for i, p in enumerate(PASS[v]):
                if i == 2:
                    p = p * CHANNEL_FACTOR[ch]
                if rng.random() < p:
                    reached = i + 1
                else:
                    break
            opened = reached == len(STEPS) - 1
            csat = np.nan
            if opened and rng.random() < 0.30:  # 30% answer the survey
                probs = [0.04, 0.06, 0.15, 0.40, 0.35] if v == "A" else [0.03, 0.04, 0.12, 0.41, 0.40]
                csat = float(rng.choice([1, 2, 3, 4, 5], p=probs))
            adopted = bool(opened and rng.random() < (0.38 if v == "A" else 0.41))
            minutes = float(np.round(rng.gamma(4.0, 3.0 if v == "A" else 2.4), 1)) if opened else np.nan
            rows.append((f"s{sid:06d}", day.date().isoformat(), period, ch, v, STEPS[reached], reached, opened, csat, adopted, minutes))
            sid += 1
    return pd.DataFrame(rows, columns=["session_id", "date", "period", "channel", "variant", "furthest_step",
                                       "step_index", "account_opened", "csat", "savings_goal_set", "minutes_to_open"])


THEMES = {
    "id_verification": [
        "The ID check keeps failing, I took my licence photo five times",
        "Stuck on verifying my identity, it says the photo is blurry",
        "Could not get past identity verification, gave up",
        "ID verification rejected my passport for no reason",
    ],
    "login": [
        "I get logged out every time I switch apps",
        "Face ID login stopped working after the update",
        "Two-step code takes forever to arrive so I can't sign in",
    ],
    "transfers": [
        "e-Transfer took two days to show up",
        "Moving money to my other bank is slow",
        "Transfer limit is too low for paying rent",
    ],
    "rates_fees": [
        "Great interest rate and no monthly fees",
        "Love that there are no fees, rate is good",
        "The savings rate dropped again, thinking of leaving",
    ],
    "app_design": [
        "Clean app and easy to use",
        "Simple design, I can find everything quickly",
        "Dark mode would be nice, the screens are very bright",
    ],
    "support": [
        "Waited 40 minutes on the phone for support",
        "Chat support solved my issue in five minutes",
        "Nobody answered my email for a week",
    ],
}
THEME_RATING = {"id_verification": 1.8, "login": 2.2, "transfers": 2.6, "rates_fees": 4.4, "app_design": 4.2, "support": 2.9}
THEME_SHARE = {  # before launch, after launch (ID complaints should fall after B ships)
    "experiment": {"id_verification": 0.26, "login": 0.16, "transfers": 0.16, "rates_fees": 0.18, "app_design": 0.14, "support": 0.10},
    "post_launch": {"id_verification": 0.13, "login": 0.18, "transfers": 0.18, "rates_fees": 0.21, "app_design": 0.17, "support": 0.13},
}


def app_reviews(seed: int = 11, per_period: int = 400) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for period, offset in (("experiment", 0), ("post_launch", EXPERIMENT_DAYS)):
        share = THEME_SHARE[period]
        themes = rng.choice(list(share), size=per_period, p=list(share.values()))
        for t in themes:
            text = rng.choice(THEMES[t])
            rating = int(np.clip(np.round(rng.normal(THEME_RATING[t], 0.8)), 1, 5))
            day = START + pd.Timedelta(days=int(offset + rng.integers(0, 28)))
            store = rng.choice(["App Store", "Google Play"], p=[0.55, 0.45])
            rows.append((day.date().isoformat(), period, store, rating, text, t))
    return pd.DataFrame(rows, columns=["date", "period", "store", "rating", "text", "true_theme"])


CONTACT_REASONS = {
    "experiment": {"id_verification": 0.30, "login": 0.20, "transfers": 0.22, "account_info": 0.18, "fees_rates": 0.10},
    "post_launch": {"id_verification": 0.16, "login": 0.24, "transfers": 0.26, "account_info": 0.22, "fees_rates": 0.12},
}


def support_contacts(seed: int = 13, per_period: int = 700) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for period, offset, n in (("experiment", 0, per_period), ("post_launch", EXPERIMENT_DAYS, int(per_period * 0.88))):
        share = CONTACT_REASONS[period]
        reasons = rng.choice(list(share), size=n, p=list(share.values()))
        for reason in reasons:
            channel = rng.choice(["Phone", "Chat", "Email"], p=[0.45, 0.40, 0.15])
            resolved_first = rng.random() < (0.62 if reason == "id_verification" else 0.78)
            day = START + pd.Timedelta(days=int(offset + rng.integers(0, 28)))
            rows.append((day.date().isoformat(), period, channel, reason, resolved_first))
    return pd.DataFrame(rows, columns=["date", "period", "channel", "reason", "resolved_first_contact"])
