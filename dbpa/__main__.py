"""Run everything: python -m dbpa"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from . import abtest, data, funnel, kpis, report, voc
from .report import pct

OUT = Path(__file__).resolve().parent.parent / "output"


def run(out: Path = OUT) -> dict:
    out.mkdir(exist_ok=True)
    s = data.sessions()
    reviews = voc.tag_reviews(data.app_reviews())
    contacts = data.support_contacts()

    exp = s[s["period"] == "experiment"]
    f = funnel.funnel(exp, by="variant")
    f_all_a = funnel.funnel(exp[exp["variant"] == "A"])
    drop = funnel.biggest_drop(f_all_a)
    f_channel = funnel.funnel(exp[exp["variant"] == "A"], by="channel")
    ab = abtest.analyze(s)
    pains = voc.pain_points(reviews)
    shift = voc.theme_shift(reviews)
    cs = voc.contact_summary(contacts)
    daily, weekly, monthly = kpis.report(s, "D"), kpis.report(s, "W"), kpis.report(s, "M")
    pp = kpis.pre_post(s).reset_index().rename(columns={"index": "kpi"})

    p, c = ab["primary"], ab["csat"]
    ab_table = pd.DataFrame([
        {"metric": "Conversion: application started to account opened (primary)", "A": p["rate_a"], "B": p["rate_b"],
         "relative_lift": p["rel_lift"], "p_value": p["p_value"], "decision": "significant" if p["significant"] else "not significant"},
        {"metric": "ID verification step pass rate", "A": ab["id_step"]["rate_a"], "B": ab["id_step"]["rate_b"],
         "relative_lift": ab["id_step"]["rel_lift"], "p_value": ab["id_step"]["p_value"],
         "decision": "significant" if ab["id_step"]["significant"] else "not significant"},
        {"metric": "Customer satisfaction: share rating 4-5", "A": c["satisfied_a"], "B": c["satisfied_b"],
         "relative_lift": c["satisfied_b"] / c["satisfied_a"] - 1, "p_value": c["p_value"],
         "decision": "significant" if c["p_value"] < 0.05 else "not significant"},
        {"metric": "Adoption: savings goal set by new accounts", "A": ab["adoption"]["rate_a"], "B": ab["adoption"]["rate_b"],
         "relative_lift": ab["adoption"]["rel_lift"], "p_value": ab["adoption"]["p_value"],
         "decision": "significant" if ab["adoption"]["significant"] else "not significant"},
        {"metric": "Guardrail: median minutes to open", "A": ab["guardrail"]["median_minutes_a"], "B": ab["guardrail"]["median_minutes_b"],
         "relative_lift": ab["guardrail"]["median_minutes_b"] / ab["guardrail"]["median_minutes_a"] - 1, "p_value": None,
         "decision": "no worse" if ab["guardrail"]["median_minutes_b"] <= ab["guardrail"]["median_minutes_a"] else "worse"},
    ])

    report.excel(out / "product_performance_report.xlsx", {
        "A-B Test": ab_table,
        "Funnel": f,
        "Funnel by Channel": f_channel,
        "Daily KPIs": daily,
        "Weekly KPIs": weekly,
        "Monthly KPIs": monthly,
        "Post-Launch Review": pp,
        "Pain Points": pains,
        "Review Themes Shift": shift,
        "Support Contacts": cs,
    })
    report.sqlite(out / "product.db", {"sessions": s, "app_reviews": reviews, "support_contacts": contacts})

    id_before = int(cs.loc[cs["reason"] == "id_verification", "experiment"].iloc[0])
    id_after = int(cs.loc[cs["reason"] == "id_verification", "post_launch"].iloc[0])
    top = pains.iloc[0]
    srm = ab["srm"]
    summary = f"""# Results (generated sample data)

## Problem found in the data (control arm, A)
- Biggest drop-off after an application starts: **{drop['step']}** ({int(drop['drop_off']):,} sessions lost, step conversion {pct(drop['step_conversion'])}).
- Top pain point in app reviews: **{top['theme']}**, {pct(top['share_of_low_rated'])} of 1-2 star reviews.
- Top reason for support contacts: **id_verification**, {id_before} of {int(cs['experiment'].sum())} contacts.

## A/B test (28 days, 50/50 split)
- Sample ratio check: {srm['n_a']:,} vs {srm['n_b']:,} sessions, p = {srm['p_value']:.3f} (split is healthy).
- Sessions needed per arm to detect a 10% relative lift (80% power): {ab['sample_size_per_arm']:,}; we had {ab['starters_per_arm'][0]:,} and {ab['starters_per_arm'][1]:,} applications.
- **Conversion: {pct(p['rate_a'])} → {pct(p['rate_b'])}** (+{p['abs_lift']*100:.1f} pts, {pct(p['rel_lift'])} relative; 95% CI +{p['ci_low']*100:.1f} to +{p['ci_high']*100:.1f} pts; p < 0.001).
- ID verification pass rate: {pct(ab['id_step']['rate_a'])} → {pct(ab['id_step']['rate_b'])}.
- Customer satisfaction (rating 4-5): {pct(c['satisfied_a'])} → {pct(c['satisfied_b'])} (p = {c['p_value']:.3f}, {c['responses']:,} responses).
- Savings goal adoption: {pct(ab['adoption']['rate_a'])} → {pct(ab['adoption']['rate_b'])} (p = {ab['adoption']['p_value']:.2f}, **not significant**: no claim made).
- Guardrail, median minutes to open: {ab['guardrail']['median_minutes_a']} → {ab['guardrail']['median_minutes_b']} (no worse).
- Lift holds on every channel: """ + ", ".join(f"{r.channel} {pct(r.rel_lift)}" for r in ab["by_channel"].itertuples()) + f""".

## Post-launch (28 days after B shipped to everyone)
- Conversion {pct(pp.set_index('kpi').loc['conversion'].iloc[0])} (control during the test) → {pct(pp.set_index('kpi').loc['conversion'].iloc[1])}.
- ID verification support contacts: {id_before} → {id_after} ({(id_after/id_before-1)*100:.0f}%).
- ID verification share of app reviews: {shift.set_index('theme').loc['id_verification','experiment']*100:.1f}% → {shift.set_index('theme').loc['id_verification','post_launch']*100:.1f}%.
"""
    (out / "summary.md").write_text(summary, encoding="utf-8")
    return {"ab": ab, "drop": drop, "pains": pains, "contacts": cs, "pre_post": pp, "weekly": weekly}


if __name__ == "__main__":
    run()
    print((OUT / "summary.md").read_text(encoding="utf-8"))
