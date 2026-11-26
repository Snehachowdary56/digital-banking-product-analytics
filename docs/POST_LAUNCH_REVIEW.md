# Post-launch review: redesigned ID verification

Generated sample data. Figures come from `python -m dbpa` (see `output/summary.md` and the Excel report).

## What we shipped

A one-screen ID check with photo tips, blur detection and save-and-continue, tested as variant B against the
current flow for 28 days, then shipped to all customers.

## Did it work?

| Metric | Before (control) | After | Result |
|---|---|---|---|
| Conversion, application started → account opened | 36.3% | 42.5% after launch (43.5% in the test) | Win: +7.2 pts in the test, 95% CI +5.5 to +8.8, p < 0.001 |
| ID verification pass rate | 58.2% | 68.1% | Win |
| Customer satisfaction (ratings 4-5) | 74.8% | 81.6% in the test | Win, p = 0.004 |
| Savings goal adoption | 38.5% | 40.7% in the test | **Not significant** (p = 0.11): we do not claim this |
| Median minutes to open (guardrail) | 11.0 | 8.8 | No worse |
| ID verification support contacts (28 days) | 209 | 100 | −52% |
| ID verification share of app reviews | 29.8% | 13.8% | Down |

The lift held on iOS (+21.0%), Android (+18.5%) and web (+19.1%), so it was not one channel carrying the result.

## Customer impact

About 5,500 accounts opened in the 28 days after launch, against roughly 4,700 expected at the old conversion rate
for the same number of applications. Fewer ID contacts means Customer Service time moves to other reasons.

## Learnings

1. Three sources agreeing (funnel, reviews, support contacts) made the problem easy to prioritize and explain.
2. Checking the sample ratio first matters: a broken 50/50 split would make every other number unreliable.
3. Not every metric moves. Adoption did not change significantly, so it stays out of the success story.
4. After launch, login and transfers are now a larger share of complaints: they are the next candidates (see the RICE table).

## Next steps

- Share the results with Product, Engineering, Design and Customer Service in the weekly update.
- Keep the ID pass rate in the daily KPI report for 4 more weeks to confirm the lift holds.
- Start discovery on login codes, the next highest RICE score.
