# Data Dictionary & Schema — Telecom Churn Analytics (Custom Rebuild)

## 1. `customer_360_clean.csv` (6,000 unique subscribers)
| Column | Type | Description |
|---|---|---|
| `customer_id` | Text (PK) | Unique subscriber ID |
| `gender`, `senior_citizen`, `partner`, `dependents` | Text / Int | Subscriber demographics |
| `tenure_months` | Int | Months subscribed (`0`–`72`) |
| `tenure_band` | Text | `0-12m (Year 1)`, `13-24m (Year 2)`, `25-48m (Established)`, `49+m (Loyal)` |
| `internet_service`, `online_security`, `tech_support`, `streaming_tv` | Text | Normalized (`"No internet service"` standardized to `"No internet"`) |
| `addon_count` | Int | Count of active value-add services (`0`–`3`) |
| `contract`, `payment_method`, `is_autopay` | Text / Int | Billing & contract attributes (`1` = Bank transfer/Credit card) |
| `monthly_charges`, `total_charges`, `total_charges_imputed` | Decimal / Int | Monthly & cumulative billing (`total_charges` NULL for 16 `tenure=0` accounts set to `0.0`) |
| `churned` | Int (0/1) | `1` = Churned, `0` = Active |
| `ticket_count`, `sla_breach_count`, `outage_ticket_count`, `avg_resolution_hours`, `avg_satisfaction` | Numeric | Aggregated support metrics per customer |

## 2. `fact_tickets_clean.csv` (7,178 support tickets)
`ticket_id` (PK), `customer_id` (FK -> `customer_360_clean`), `created_date`, `category` (`Device`, `Network outage`, `Plan change`, `Slow speed`, `Billing`), `resolution_hours`, `sla_breach_48h` (0/1), `satisfaction_score` (1–5).

## 3. `churn_scores_custom.csv` (6,000 OOF scores)
`customer_id` (1:1 -> `customer_360_clean`), `churn_probability` (5-fold Stratified OOF Logistic Regression), `risk_tier` (`Low (<20%)`, `Medium (20-50%)`, `High (>50%)`).

## Relationships (Power BI & Tableau)
- `customer_360_clean[customer_id]` `1:1` `churn_scores_custom[customer_id]` (Bidirectional or Single from `customer_360_clean`)
- `fact_tickets_clean[customer_id]` `*:1` `customer_360_clean[customer_id]` (Single)
