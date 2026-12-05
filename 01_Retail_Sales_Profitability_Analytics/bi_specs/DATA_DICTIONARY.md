# Data Dictionary — Retail Sales & Profitability Analytics (Custom Rebuild)

> **Files Location:** `CUSTOM_VERSION/data/clean/` and `CUSTOM_VERSION/data/powerbi_tableau_import/Retail_Sales_Clean_Model.xlsx`.

---

## 1. `fact_sales` (Grain: 1 row per order line item — 16,758 rows)
| Column | Data Type | Nullable | Description & Business Rule |
|---|---|---|---|
| `order_item_id` | Integer (PK) | No | Unique line-item identifier |
| `order_id` | Text | No | Order identifier (9,000 unique orders after deduplication) |
| `order_date` | Date (FK) | No | Transaction date (`YYYY-MM-DD`, 2022-01-01 to 2024-12-31) |
| `customer_id` | Text (FK) | No | Purchasing customer foreign key -> `dim_customer[customer_id]` |
| `product_id` | Text (FK) | No | Product foreign key -> `dim_product[product_id]` |
| `ship_mode` | Text | No | Delivery mode (`Standard`, `Express`, `Same Day`) |
| `quantity` | Integer | No | Units ordered (`>= 1`) |
| `discount_rate` | Decimal | No | Discount proportion (`0.00` to `0.40`); 35 raw NULLs imputed to `0.00` |
| `discount_imputed_flag` | Integer (0/1) | No | `1` if raw discount was NULL and imputed to `0.00` |
| `discount_band` | Text | No | `0% (No Discount)`, `1-10% (Safe)`, `11-20% (Erosive)`, `21%+ (Severe Loss)` |
| `gross_revenue` | Decimal (INR) | No | `quantity * unit_price` before discount |
| `discount_amount` | Decimal (INR) | No | `quantity * unit_price * discount_rate` (discount leakage) |
| `net_revenue` | Decimal (INR) | No | `gross_revenue - discount_amount` |
| `total_cost` | Decimal (INR) | No | `quantity * unit_cost` |
| `net_profit` | Decimal (INR) | No | `net_revenue - total_cost` |
| `line_margin_pct` | Decimal (%) | No | `100 * net_profit / net_revenue` |
| `is_loss_making` | Integer (0/1) | No | `1` if `net_profit < 0`, else `0` |
| `pre_signup_anomaly` | Integer (0/1) | No | `1` if `order_date < raw_signup_date` (audit transparency flag) |

---

## 2. `dim_customer` (Grain: 1 row per registered customer — 1,500 rows)
| Column | Data Type | Nullable | Description & Business Rule |
|---|---|---|---|
| `customer_id` | Text (PK) | No | Unique customer ID (`C00001`–`C01500`) |
| `customer_name` | Text | No | Customer label |
| `segment` | Text | No | `Consumer`, `Corporate`, `Home Office` |
| `region` | Text | No | Standardized Indian region (`North`, `South`, `East`, `West`) |
| `city` | Text | No | Standardized city (10 Indian cities) |
| `raw_signup_date` | Date | No | Original signup date from source CSV |
| `first_order_date` | Date | Yes | Earliest observed `order_date` (`NULL` for zero-order customers) |
| `effective_signup_date` | Date | No | `MIN(raw_signup_date, first_order_date)` reconciled date |
| `pre_signup_order_flag` | Integer (0/1) | No | `1` if customer placed any order prior to `raw_signup_date` |
| `is_active_buyer` | Integer (0/1) | No | `1` if `>= 1` order placed; `0` for non-purchasing registrants |

---

## 3. `dim_product` (Grain: 1 row per SKU — 60 rows)
| Column | Data Type | Nullable | Description & Business Rule |
|---|---|---|---|
| `product_id` | Text (PK) | No | Unique SKU (`P0001`–`P0060`) |
| `product_name` | Text | No | Product name |
| `category` | Text | No | `Technology`, `Furniture`, `Office Supplies` |
| `sub_category` | Text | No | 12 sub-categories across 3 categories |
| `unit_cost` | Decimal (INR) | No | Unit cost |
| `unit_price` | Decimal (INR) | No | List price before discount |
| `unit_margin` | Decimal (INR) | No | `unit_price - unit_cost` |
| `gross_margin_pct` | Decimal (%) | No | Undiscounted margin `%` |
| `price_tier` | Text | No | `Budget (<1.5K)`, `Mid-Range (1.5K-15K)`, `Premium (15K+)` |

---

## 4. `dim_date` (Grain: 1 row per calendar day — 1,096 rows, 2022–2024)
| Column | Data Type | Nullable | Description & Business Rule |
|---|---|---|---|
| `date_key` | Date (PK) | No | Calendar date (`YYYY-MM-DD`) |
| `calendar_year` | Integer | No | Calendar year (`2022`, `2023`, `2024`) |
| `quarter_label` | Text | No | Calendar quarter (`Q1`–`Q4`) |
| `month_num` | Integer | No | Month number (`1`–`12`) |
| `month_name` | Text | No | Short month (`Jan`–`Dec`) |
| `year_month` | Text | No | `YYYY-MM` |
| `weekday_name` | Text | No | Day of week |
| `fy_india` | Text | No | Indian Fiscal Year (`FY21-22` to `FY24-25`, Apr–Mar) |
| `fy_quarter` | Text | No | Indian FY Quarter (`Q1-FY` Apr–Jun through `Q4-FY` Jan–Mar) |
| `is_festive_q4` | Integer (0/1) | No | `1` for Oct–Dec festive shopping quarter |

---

## 5. `customer_rfm_clv` (Grain: 1 row per customer — 1,500 rows)
| Column | Data Type | Nullable | Description & Business Rule |
|---|---|---|---|
| `customer_id` | Text (PK/FK) | No | Customer foreign key -> `dim_customer[customer_id]` |
| `recency_days` | Integer | Yes | Days since last order as of `2024-12-31` |
| `lifespan_days` | Integer | Yes | Days between first and last order |
| `frequency` | Integer | No | Distinct orders placed |
| `monetary_revenue` | Decimal (INR) | No | Historical net revenue |
| `lifetime_profit` | Decimal (INR) | No | Historical net profit |
| `avg_discount_pct` | Decimal (%) | No | Average line-item discount `%` received |
| `r_score`, `f_score`, `m_score` | Integer (0–5) | No | Quintile RFM scores (`0` for inactive buyers) |
| `rfm_total_score` | Integer (0–15) | No | Sum of `r_score + f_score + m_score` |
| `rfm_segment` | Text | No | Actionable segment (`Champions`, `Loyalists`, `At Risk (Win-Back Priority)`, etc.) |
