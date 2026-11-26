-- Onboarding funnel by variant during the A/B test (SQLite).
-- A session that reached step N also passed every earlier step.
SELECT variant,
       COUNT(*)                                        AS sessions,
       SUM(step_index >= 1)                            AS started,
       SUM(step_index >= 2)                            AS personal_details,
       SUM(step_index >= 3)                            AS id_verified,
       SUM(step_index >= 4)                            AS funded,
       SUM(account_opened)                             AS opened,
       ROUND(1.0 * SUM(account_opened) / SUM(step_index >= 1), 4) AS conversion
FROM sessions
WHERE period = 'experiment'
GROUP BY variant
ORDER BY variant;
