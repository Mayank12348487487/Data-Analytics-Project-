-- =====================================================================
-- 01_schema_and_cleaning.sql | Custom Telecom Churn Analytics Rebuild
-- Author: MY DATA ANALYTICS PORTFOLIO
-- Dialect: SQLite 3
-- =====================================================================

-- 1. Expanded Data Quality Audit on Raw Staging Tables
-- name: dq_audit_summary
SELECT 'duplicate_customer_ids' AS check_name,
       COUNT(*) - COUNT(DISTINCT customer_id) AS affected_rows,
       'Deduplicated via ROW_NUMBER() OVER (PARTITION BY customer_id)' AS resolution
FROM stg_customers
UNION ALL
SELECT 'blank_total_charges_tenure_zero',
       COUNT(*),
       'Imputed to 0.0 (verified 100% have tenure_months = 0)'
FROM stg_customers
WHERE total_charges IS NULL AND tenure_months = 0
UNION ALL
SELECT 'blank_total_charges_tenure_gt_zero',
       COUNT(*),
       'Checked for anomalous missing billing on tenured accounts'
FROM stg_customers
WHERE total_charges IS NULL AND tenure_months > 0
UNION ALL
SELECT 'inconsistent_no_internet_labels',
       COUNT(*),
       'Normalized "No internet service" to "No internet" across add-on columns'
FROM stg_customers
WHERE online_security = 'No internet service'
   OR tech_support = 'No internet service'
   OR streaming_tv = 'No internet service'
UNION ALL
SELECT 'orphan_support_tickets',
       COUNT(*),
       'Verified referential integrity against stg_customers'
FROM stg_support_tickets t
LEFT JOIN stg_customers c ON c.customer_id = t.customer_id
WHERE c.customer_id IS NULL
UNION ALL
SELECT 'duplicate_ticket_ids',
       COUNT(*) - COUNT(DISTINCT ticket_id),
       'Verified primary key uniqueness on tickets'
FROM stg_support_tickets;

-- 2. Clean Normalized Tables
DROP TABLE IF EXISTS fact_tickets;
DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers (
    customer_id          TEXT PRIMARY KEY,
    gender               TEXT NOT NULL,
    senior_citizen       INTEGER NOT NULL CHECK (senior_citizen IN (0, 1)),
    partner              TEXT NOT NULL,
    dependents           TEXT NOT NULL,
    tenure_months        INTEGER NOT NULL CHECK (tenure_months >= 0),
    tenure_band          TEXT NOT NULL,
    phone_service        TEXT NOT NULL,
    internet_service     TEXT NOT NULL,
    online_security      TEXT NOT NULL,
    tech_support         TEXT NOT NULL,
    streaming_tv         TEXT NOT NULL,
    addon_count          INTEGER NOT NULL,
    contract             TEXT NOT NULL,
    paperless_billing    TEXT NOT NULL,
    payment_method       TEXT NOT NULL,
    is_autopay           INTEGER NOT NULL CHECK (is_autopay IN (0, 1)),
    monthly_charges      REAL NOT NULL CHECK (monthly_charges >= 0),
    charge_band          TEXT NOT NULL,
    total_charges        REAL NOT NULL CHECK (total_charges >= 0),
    total_charges_imputed INTEGER NOT NULL CHECK (total_charges_imputed IN (0, 1)),
    churned              INTEGER NOT NULL CHECK (churned IN (0, 1))
);

CREATE TABLE fact_tickets (
    ticket_id          TEXT PRIMARY KEY,
    customer_id        TEXT NOT NULL REFERENCES dim_customers(customer_id),
    created_date       DATE NOT NULL,
    category           TEXT NOT NULL,
    resolution_hours   REAL NOT NULL CHECK (resolution_hours >= 0),
    sla_breach_48h     INTEGER NOT NULL CHECK (sla_breach_48h IN (0, 1)),
    satisfaction_score INTEGER NOT NULL CHECK (satisfaction_score BETWEEN 1 AND 5)
);

WITH dedup_cust AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY customer_id) AS rn
    FROM stg_customers
)
INSERT INTO dim_customers
SELECT customer_id,
       TRIM(gender) AS gender,
       senior_citizen,
       TRIM(partner) AS partner,
       TRIM(dependents) AS dependents,
       tenure_months,
       CASE
           WHEN tenure_months <= 12 THEN '0-12m (Year 1)'
           WHEN tenure_months <= 24 THEN '13-24m (Year 2)'
           WHEN tenure_months <= 48 THEN '25-48m (Established)'
           ELSE '49+m (Loyal)'
       END AS tenure_band,
       TRIM(phone_service) AS phone_service,
       TRIM(internet_service) AS internet_service,
       CASE WHEN online_security = 'No internet service' THEN 'No internet' ELSE TRIM(online_security) END AS online_security,
       CASE WHEN tech_support = 'No internet service' THEN 'No internet' ELSE TRIM(tech_support) END AS tech_support,
       CASE WHEN streaming_tv = 'No internet service' THEN 'No internet' ELSE TRIM(streaming_tv) END AS streaming_tv,
       (CASE WHEN online_security = 'Yes' THEN 1 ELSE 0 END
        + CASE WHEN tech_support = 'Yes' THEN 1 ELSE 0 END
        + CASE WHEN streaming_tv = 'Yes' THEN 1 ELSE 0 END) AS addon_count,
       TRIM(contract) AS contract,
       TRIM(paperless_billing) AS paperless_billing,
       TRIM(payment_method) AS payment_method,
       CASE WHEN payment_method IN ('Bank transfer', 'Credit card') THEN 1 ELSE 0 END AS is_autopay,
       monthly_charges,
       CASE
           WHEN monthly_charges < 40 THEN 'Low (<$40)'
           WHEN monthly_charges < 80 THEN 'Medium ($40-$79)'
           ELSE 'High ($80+)'
       END AS charge_band,
       COALESCE(total_charges, 0.0) AS total_charges,
       CASE WHEN total_charges IS NULL THEN 1 ELSE 0 END AS total_charges_imputed,
       CASE WHEN TRIM(churn) = 'Yes' THEN 1 ELSE 0 END AS churned
FROM dedup_cust
WHERE rn = 1;

INSERT INTO fact_tickets
SELECT ticket_id,
       customer_id,
       created_date,
       TRIM(category) AS category,
       resolution_hours,
       CASE WHEN resolution_hours > 48.0 THEN 1 ELSE 0 END AS sla_breach_48h,
       satisfaction_score
FROM stg_support_tickets;

CREATE INDEX idx_dim_cust_contract ON dim_customers(contract);
CREATE INDEX idx_dim_cust_internet ON dim_customers(internet_service);
CREATE INDEX idx_fact_tickets_cust ON fact_tickets(customer_id);
CREATE INDEX idx_fact_tickets_cat  ON fact_tickets(category);

-- 3. Unified Customer 360 View
DROP VIEW IF EXISTS vw_customer_360_custom;
CREATE VIEW vw_customer_360_custom AS
SELECT c.*,
       COALESCE(t.ticket_count, 0) AS ticket_count,
       COALESCE(t.sla_breach_count, 0) AS sla_breach_count,
       COALESCE(t.outage_ticket_count, 0) AS outage_ticket_count,
       t.avg_resolution_hours,
       t.avg_satisfaction
FROM dim_customers c
LEFT JOIN (
    SELECT customer_id,
           COUNT(*) AS ticket_count,
           SUM(sla_breach_48h) AS sla_breach_count,
           SUM(CASE WHEN category = 'Network outage' THEN 1 ELSE 0 END) AS outage_ticket_count,
           ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours,
           ROUND(AVG(satisfaction_score), 2) AS avg_satisfaction
    FROM fact_tickets
    GROUP BY customer_id
) t ON t.customer_id = c.customer_id;
