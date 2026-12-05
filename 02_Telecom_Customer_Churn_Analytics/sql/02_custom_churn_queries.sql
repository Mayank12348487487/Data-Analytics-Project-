-- =====================================================================
-- 02_custom_churn_queries.sql | Custom Telecom Churn Analytics
-- Author: MY DATA ANALYTICS PORTFOLIO
-- Description: Original KPI, SLA breach, Ticket Category, Autopay vs Manual,
--   Service Add-on protection, and High-Risk Action List queries.
-- =====================================================================

-- name: cq01_executive_churn_kpis
SELECT COUNT(*) AS total_customers,
       SUM(churned) AS churned_customers,
       SUM(CASE WHEN churned = 0 THEN 1 ELSE 0 END) AS active_customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(SUM(CASE WHEN churned = 1 THEN monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost_usd,
       ROUND(SUM(CASE WHEN churned = 1 THEN monthly_charges * 12 ELSE 0 END), 2) AS annualized_revenue_lost_usd,
       ROUND(SUM(CASE WHEN churned = 0 THEN monthly_charges ELSE 0 END), 2) AS active_monthly_revenue_usd,
       ROUND(AVG(monthly_charges), 2) AS avg_arpu_usd,
       ROUND(AVG(tenure_months), 2) AS avg_tenure_months,
       (SELECT COUNT(*) FROM fact_tickets) AS total_tickets,
       (SELECT ROUND(100.0 * AVG(sla_breach_48h), 2) FROM fact_tickets) AS sla_breach_48h_pct
FROM vw_customer_360_custom;

-- name: cq02_contract_and_tenure_risk_matrix
SELECT contract,
       tenure_band,
       COUNT(*) AS customers,
       SUM(churned) AS churned_customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(SUM(CASE WHEN churned = 1 THEN monthly_charges ELSE 0 END), 0) AS monthly_rev_lost_usd,
       ROUND(SUM(CASE WHEN churned = 0 THEN monthly_charges ELSE 0 END), 0) AS active_monthly_rev_usd
FROM vw_customer_360_custom
GROUP BY contract, tenure_band
ORDER BY churn_rate_pct DESC;

-- name: cq03_internet_techsupport_security_matrix
SELECT internet_service,
       tech_support,
       online_security,
       COUNT(*) AS customers,
       SUM(churned) AS churned_customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(AVG(monthly_charges), 2) AS avg_arpu_usd
FROM vw_customer_360_custom
GROUP BY internet_service, tech_support, online_security
ORDER BY internet_service, churn_rate_pct DESC;

-- name: cq04_ticket_category_and_sla_breach
SELECT t.category,
       COUNT(*) AS total_tickets,
       COUNT(DISTINCT t.customer_id) AS affected_customers,
       ROUND(AVG(t.resolution_hours), 2) AS avg_resolution_hours,
       ROUND(100.0 * AVG(t.sla_breach_48h), 2) AS sla_breach_48h_pct,
       ROUND(AVG(t.satisfaction_score), 2) AS avg_satisfaction_score,
       ROUND(100.0 * AVG(c.churned), 2) AS ticket_customer_churn_pct
FROM fact_tickets t
JOIN dim_customers c ON c.customer_id = t.customer_id
GROUP BY t.category
ORDER BY ticket_customer_churn_pct DESC;

-- name: cq05_sla_breach_impact_on_churn
SELECT CASE
           WHEN ticket_count = 0 THEN '0 Tickets'
           WHEN sla_breach_count = 0 THEN 'Tickets (All <=48h SLA)'
           ELSE 'Tickets with >48h SLA Breach'
       END AS support_experience,
       COUNT(*) AS customers,
       SUM(churned) AS churned_customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(AVG(avg_satisfaction), 2) AS avg_satisfaction
FROM vw_customer_360_custom
GROUP BY support_experience
ORDER BY churn_rate_pct ASC;

-- name: cq06_autopay_vs_manual_payment
SELECT payment_method,
       CASE WHEN is_autopay = 1 THEN 'Auto-Pay' ELSE 'Manual Payment' END AS billing_mode,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(100.0 * AVG(churned) / (SELECT AVG(churned) FROM dim_customers), 2) AS churn_index_vs_avg,
       ROUND(SUM(CASE WHEN churned = 1 THEN monthly_charges ELSE 0 END), 0) AS monthly_rev_lost_usd
FROM vw_customer_360_custom
GROUP BY payment_method, billing_mode
ORDER BY churn_rate_pct DESC;

-- name: cq07_addon_stickiness_effect
SELECT internet_service,
       addon_count,
       COUNT(*) AS customers,
       ROUND(100.0 * AVG(churned), 2) AS churn_rate_pct,
       ROUND(AVG(tenure_months), 1) AS avg_tenure_months
FROM vw_customer_360_custom
WHERE internet_service <> 'No internet'
GROUP BY internet_service, addon_count
ORDER BY internet_service, addon_count;

-- name: cq08_rule_based_active_watchlist
SELECT customer_id,
       contract,
       internet_service,
       tenure_months,
       tech_support,
       payment_method,
       monthly_charges,
       ticket_count,
       sla_breach_count,
       avg_satisfaction
FROM vw_customer_360_custom
WHERE churned = 0
  AND contract = 'Month-to-month'
  AND internet_service = 'Fiber optic'
  AND tenure_months <= 12
  AND tech_support <> 'Yes'
ORDER BY monthly_charges DESC, ticket_count DESC;
