-- Weekly product KPIs for the recurring report (weeks start Monday).
SELECT DATE(date, '-' || ((CAST(STRFTIME('%w', date) AS INTEGER) + 6) % 7) || ' days') AS week_starting,
       COUNT(*)                                                    AS sessions,
       SUM(account_opened)                                         AS accounts_opened,
       ROUND(1.0 * SUM(account_opened) / SUM(step_index >= 1), 4)  AS conversion,
       ROUND(AVG(CASE WHEN csat IS NOT NULL THEN csat >= 4 END), 4) AS csat_satisfied
FROM sessions
GROUP BY week_starting
ORDER BY week_starting;
