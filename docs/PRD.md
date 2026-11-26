# Product brief: faster identity verification in account opening

Fictional digital bank ("Northlake Digital"). All numbers come from the generated sample data in this repo.

## 1. Problem statement

New customers who start opening a savings account on our app often give up at the identity verification step.
In the control group, only **58.2%** of customers who reach the ID check get past it, the biggest drop-off in the
funnel (2,241 sessions lost in 28 days). We know this is a problem because three sources agree:

| Source | What it shows |
|---|---|
| Funnel (product metrics) | ID verification step conversion 58.2%; every other step is 80% or higher |
| App reviews (App Store, Google Play) | ID verification causes 54.6% of all 1-2 star reviews |
| Support contacts (phone, chat, email) | ID verification is the top contact reason: 209 of 700, with the lowest first contact resolution (62%) |

**Customer pain points** (from reviews and contacts): photos rejected as blurry with no tips, having to start
over after leaving the app, and no clear reason when a document is rejected.

## 2. Who it is for

- New customers opening their first account on a phone, often in a few spare minutes.
- Customer Service agents, who spend time on ID contacts that the app could prevent.

## 3. User stories

| # | As a... | I want to... | So that... | Acceptance criteria |
|---|---|---|---|---|
| 1 | new customer | see tips before I take my ID photo | my photo is accepted the first time | tips shown before the camera opens; blur detected before upload |
| 2 | new customer | save my application and continue later | I do not lose my progress if I am interrupted | progress kept for 7 days; resume link by email |
| 3 | new customer | see why my document was rejected | I know what to fix | every rejection shows one of 5 plain-language reasons |
| 4 | Customer Service agent | see where a customer stopped in onboarding | I can help without asking them to repeat everything | last step and rejection reason visible in the agent view |

## 4. Success metrics

| Type | Metric | Target |
|---|---|---|
| Primary | Conversion: application started → account opened | +10% relative or more |
| Secondary | ID verification step pass rate | up |
| Secondary | Customer satisfaction: share of survey ratings 4-5 | up |
| Secondary | Adoption: new accounts that set a savings goal in 7 days | not lower |
| Guardrail | Median minutes to open an account | not higher |
| Guardrail | Sample ratio between A and B | 50/50 (p ≥ 0.001) |
| After launch | ID verification support contacts and share of ID reviews | down |

## 5. Prioritization (RICE)

Options came from the pain points above. Reach = customers per quarter affected; Impact 0.5 to 3; Confidence %;
Effort = person-weeks. Reach, impact, confidence and effort are estimates for this exercise. Score = Reach × Impact × Confidence ÷ Effort.

| Option | Reach | Impact | Confidence | Effort | RICE |
|---|---|---|---|---|---|
| Redesigned one-screen ID check with photo tips and save-and-continue | 9,000 | 2 | 80% | 6 | 2,400 |
| Faster two-step login codes | 6,000 | 1 | 60% | 3 | 1,200 |
| Dark mode | 8,000 | 0.5 | 50% | 5 | 400 |
| Higher e-Transfer limits | 2,500 | 1 | 50% | 4 | 313 |

The ID check redesign comes first: it touches the most customers, and the funnel, reviews and contacts all point to it.

## 6. Experiment design

- 50/50 random split of onboarding sessions for 28 days, every channel (iOS, Android, web).
- Sample size: 2,807 applications per arm detect a 10% relative lift at 80% power; we expect about 6,500 per arm.
- Decision rule: ship B if the primary metric is significant (p < 0.05) and no guardrail is worse.

Results are in [`output/summary.md`](../output/summary.md) and the post-launch review in [POST_LAUNCH_REVIEW.md](POST_LAUNCH_REVIEW.md).
