-- Support contacts by reason, before and after the launch, with first contact resolution.
SELECT reason,
       SUM(period = 'experiment')               AS before_launch,
       SUM(period = 'post_launch')              AS after_launch,
       ROUND(AVG(resolved_first_contact), 3)    AS first_contact_resolution
FROM support_contacts
GROUP BY reason
ORDER BY before_launch DESC;
