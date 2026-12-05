-- =====================================================================
-- custom_analysis.sql | PhonePe Digital Payments Analytics (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'all_users_rows' AS check_name, COUNT(*) AS row_count, 'Registered PhonePe users' AS notes FROM users
UNION ALL
SELECT 'all_transactions_rows', COUNT(*), 'Total payment transactions' FROM transactions
UNION ALL
SELECT 'orphan_transactions', COUNT(*), 'Transactions without matching User_ID' FROM transactions t LEFT JOIN users u ON u.User_ID = t.User_ID WHERE u.User_ID IS NULL;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_transactions,
       COUNT(DISTINCT User_ID) AS transacting_users,
       (SELECT COUNT(*) FROM users) AS registered_users,
       ROUND(SUM(Amount), 2) AS total_tpv_inr,
       ROUND(AVG(Amount), 2) AS avg_ticket_size_inr,
       ROUND(100.0 * AVG(CASE WHEN Payment_Status = 'Successful' THEN 1.0 ELSE 0.0 END), 2) AS success_rate_pct
FROM transactions;

-- name: service_performance
SELECT Service,
       COUNT(*) AS transactions,
       ROUND(SUM(Amount), 2) AS tpv_inr,
       ROUND(100.0 * SUM(Amount) / (SELECT SUM(Amount) FROM transactions), 2) AS tpv_share_pct,
       ROUND(AVG(Amount), 2) AS avg_ticket_inr,
       ROUND(100.0 * AVG(CASE WHEN Payment_Status = 'Successful' THEN 1.0 ELSE 0.0 END), 2) AS success_rate_pct
FROM transactions
GROUP BY Service
ORDER BY tpv_inr DESC;

-- name: failure_reasons_breakdown
SELECT Reason,
       COUNT(*) AS failed_tx_count,
       ROUND(SUM(Amount), 2) AS failed_tpv_inr
FROM transactions
WHERE Payment_Status <> 'Successful'
GROUP BY Reason
ORDER BY failed_tx_count DESC;

-- name: user_age_cohort_activity
SELECT CASE
           WHEN u.Age < 26 THEN 'Gen Z (<26)'
           WHEN u.Age <= 41 THEN 'Millennials (26-41)'
           WHEN u.Age <= 57 THEN 'Gen X (42-57)'
           ELSE 'Boomers (58+)'
       END AS age_cohort,
       COUNT(*) AS transactions,
       COUNT(DISTINCT t.User_ID) AS active_users,
       ROUND(SUM(t.Amount), 2) AS tpv_inr
FROM transactions t
JOIN users u ON u.User_ID = t.User_ID
GROUP BY age_cohort
ORDER BY tpv_inr DESC;
