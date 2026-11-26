# Results (generated sample data)

## Problem found in the data (control arm, A)
- Biggest drop-off after an application starts: **id_verification** (2,241 sessions lost, step conversion 58.2%).
- Top pain point in app reviews: **id_verification**, 54.6% of 1-2 star reviews.
- Top reason for support contacts: **id_verification**, 209 of 700 contacts.

## A/B test (28 days, 50/50 split)
- Sample ratio check: 11,857 vs 11,858 sessions, p = 0.995 (split is healthy).
- Sessions needed per arm to detect a 10% relative lift (80% power): 2,807; we had 6,518 and 6,586 applications.
- **Conversion: 36.3% → 43.5%** (+7.2 pts, 19.7% relative; 95% CI +5.5 to +8.8 pts; p < 0.001).
- ID verification pass rate: 58.2% → 68.8%.
- Customer satisfaction (rating 4-5): 74.8% → 81.6% (p = 0.004, 1,556 responses).
- Savings goal adoption: 38.5% → 40.7% (p = 0.11, **not significant**: no claim made).
- Guardrail, median minutes to open: 11.0 → 8.8 (no worse).
- Lift holds on every channel: Android 18.5%, Web 19.1%, iOS 21.0%.

## Post-launch (28 days after B shipped to everyone)
- Conversion 36.3% (control during the test) → 42.5%.
- ID verification support contacts: 209 → 100 (-52%).
- ID verification share of app reviews: 29.8% → 13.8%.
