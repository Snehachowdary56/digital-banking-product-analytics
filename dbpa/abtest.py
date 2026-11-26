"""A/B test analysis: two-proportion z-test, confidence interval, sample size, SRM and guardrails."""
from __future__ import annotations

import math

import pandas as pd
from scipy import stats


def two_proportion(conv_a: int, n_a: int, conv_b: int, n_b: int, alpha: float = 0.05) -> dict:
    p_a, p_b = conv_a / n_a, conv_b / n_b
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se_pooled = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (p_b - p_a) / se_pooled
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    se = math.sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
    zc = stats.norm.ppf(1 - alpha / 2)
    diff = p_b - p_a
    return {
        "rate_a": p_a, "rate_b": p_b, "abs_lift": diff, "rel_lift": diff / p_a,
        "ci_low": diff - zc * se, "ci_high": diff + zc * se, "z": z, "p_value": p_value,
        "significant": p_value < alpha,
    }


def sample_size_per_arm(base_rate: float, min_rel_lift: float, alpha: float = 0.05, power: float = 0.80) -> int:
    """Sessions needed in each arm to detect a relative lift with the given power."""
    p1 = base_rate
    p2 = base_rate * (1 + min_rel_lift)
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    pbar = (p1 + p2) / 2
    n = (za * math.sqrt(2 * pbar * (1 - pbar)) + zb * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
    return math.ceil(n)


def srm_check(n_a: int, n_b: int) -> dict:
    """Sample ratio mismatch: is the 50/50 split really 50/50? A low p-value means the test is broken."""
    chi2, p = stats.chisquare([n_a, n_b])
    return {"n_a": n_a, "n_b": n_b, "chi2": float(chi2), "p_value": float(p), "ok": p >= 0.001}


def analyze(df: pd.DataFrame) -> dict:
    exp = df[df["period"] == "experiment"]
    a, b = exp[exp["variant"] == "A"], exp[exp["variant"] == "B"]
    # Primary metric: account opened per session that started an application
    sa, sb = a[a["step_index"] >= 1], b[b["step_index"] >= 1]
    primary = two_proportion(int(sa["account_opened"].sum()), len(sa), int(sb["account_opened"].sum()), len(sb))
    # Secondary metrics
    id_a = a[a["step_index"] >= 3]
    id_b = b[b["step_index"] >= 3]
    reached_id_a = a[a["step_index"] >= 2]
    reached_id_b = b[b["step_index"] >= 2]
    id_step = two_proportion(len(id_a), len(reached_id_a), len(id_b), len(reached_id_b))
    oa, ob = a[a["account_opened"]], b[b["account_opened"]]
    csat_a, csat_b = oa["csat"].dropna(), ob["csat"].dropna()
    csat_t = stats.ttest_ind(csat_b, csat_a, equal_var=False)
    adoption = two_proportion(int(oa["savings_goal_set"].sum()), len(oa), int(ob["savings_goal_set"].sum()), len(ob))
    # Guardrail: customers who open but never fund later would show here; we use time to open
    guard = {"median_minutes_a": float(oa["minutes_to_open"].median()), "median_minutes_b": float(ob["minutes_to_open"].median())}
    by_channel = []
    for ch, g in exp.groupby("channel"):
        ga, gb = g[(g["variant"] == "A") & (g["step_index"] >= 1)], g[(g["variant"] == "B") & (g["step_index"] >= 1)]
        r = two_proportion(int(ga["account_opened"].sum()), len(ga), int(gb["account_opened"].sum()), len(gb))
        by_channel.append({"channel": ch, **{k: r[k] for k in ("rate_a", "rate_b", "rel_lift", "p_value")}})
    return {
        "primary": primary,
        "id_step": id_step,
        "csat": {"mean_a": float(csat_a.mean()), "mean_b": float(csat_b.mean()),
                 "satisfied_a": float((csat_a >= 4).mean()), "satisfied_b": float((csat_b >= 4).mean()),
                 "p_value": float(csat_t.pvalue), "responses": int(len(csat_a) + len(csat_b))},
        "adoption": adoption,
        "guardrail": guard,
        "srm": srm_check(len(a), len(b)),
        "by_channel": pd.DataFrame(by_channel),
        "sample_size_per_arm": sample_size_per_arm(primary["rate_a"], 0.10),
        "starters_per_arm": (len(sa), len(sb)),
    }
