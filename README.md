# Digital Banking Product Analytics: onboarding funnel, A/B test and voice of the customer

A product management case study for a fictional digital bank. It follows one product improvement from
problem to post-launch review:

```
customer insights ─► problem statement ─► user stories + success metrics ─► A/B test ─► launch ─► KPI reporting ─► post-launch review
(funnel, app reviews,     (docs/PRD.md)        (prioritized with RICE)        (dbpa)                  (daily, weekly,     (docs/POST_LAUNCH_REVIEW.md)
 support contacts)                                                                                     monthly in Excel)
```

> **Data note:** all data is **generated sample data** with known effects built in, so the analysis can be checked
> (the A/B test must find the effect we planted). It is not data from any bank.

## Results

| Question | Answer |
|---|---|
| Where do new customers drop off? | Identity verification: 58.2% step conversion, the biggest drop-off |
| Do customers say the same thing? | Yes: ID verification causes 54.6% of 1-2 star app reviews and is the top support contact reason (209 of 700) |
| Did the redesigned ID check work? (A/B test, 28 days, 13,104 applications) | Conversion **36.3% → 43.5%** (+7.2 pts, 95% CI +5.5 to +8.8, p < 0.001) |
| Customer satisfaction (share rating 4-5) | 74.8% → 81.6% (p = 0.004) |
| Savings goal adoption | 38.5% → 40.7%, **not significant**, so not claimed |
| After launch | Conversion 42.5%; ID support contacts −52%; ID share of reviews 29.8% → 13.8% |

Full numbers: [`output/summary.md`](output/summary.md).

## What is in it

| Part | File | What it does |
|---|---|---|
| Funnel | `dbpa/funnel.py` | Customers reaching each onboarding step, step conversion and drop-off, by variant and channel |
| A/B test | `dbpa/abtest.py` | Two-proportion z-test, 95% confidence interval, sample size and power, sample ratio mismatch check, guardrails, results by channel |
| Voice of the customer | `dbpa/voc.py` | Tags app reviews by theme with keyword rules, ranks pain points by low-rated reviews, compares support contact reasons before and after launch |
| KPI reporting | `dbpa/kpis.py` | Daily, weekly and monthly KPIs: conversion, ID pass rate, customer satisfaction, adoption |
| Report | `output/product_performance_report.xlsx` | 10 sheets with charts: A/B test, funnel, KPIs, post-launch review, pain points, support contacts |
| SQL | `sql/` | Funnel, weekly KPIs and support contacts in SQLite (tests check SQL matches Python) |
| Product docs | `docs/PRD.md`, `docs/POST_LAUNCH_REVIEW.md` | Problem statement, user stories with acceptance criteria, success metrics, RICE prioritization, experiment design, launch results, learnings and next steps |

## Run it (Windows Command Prompt)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python -m dbpa
```

`pytest -q` should show **16 passed**. `python -m dbpa` writes the Excel report, `output/product.db` and `output/summary.md`.

To query the database: `sqlite3 output\product.db < sql\funnel.sql` (or open it in DB Browser for SQLite).

## Terms in plain language

- **Funnel**: the steps a customer goes through (start application → personal details → ID check → fund → open). Each step loses some people.
- **Conversion**: share of customers who started an application and ended with an open account.
- **A/B test**: half the customers see the current flow (A), half see the new one (B), chosen at random, so any difference is caused by the change.
- **p-value**: how surprising the difference would be if B were really no better. Below 0.05 we call it significant.
- **Confidence interval**: the range the true lift probably falls in.
- **Sample ratio mismatch**: if a 50/50 test does not come out close to 50/50, something is broken and results cannot be trusted.
- **Guardrail**: a metric that must not get worse (here, time to open an account).
- **RICE**: Reach × Impact × Confidence ÷ Effort, a way to rank ideas.
