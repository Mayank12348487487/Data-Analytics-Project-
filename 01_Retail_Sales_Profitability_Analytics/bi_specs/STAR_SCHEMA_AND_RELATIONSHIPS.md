# Star Schema & Data Relationships (Power BI Desktop & Tableau)

## Star Schema Architecture

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : "date_key (1) -> order_date (*)"
    dim_customer ||--o{ fact_sales : "customer_id (1) -> customer_id (*)"
    dim_product ||--o{ fact_sales : "product_id (1) -> product_id (*)"
    dim_customer ||--|| customer_rfm_clv : "customer_id (1) <-> customer_id (1)"
```

---

## Relationship Specifications

| From Table (Many / Child) | Column | To Table (One / Parent) | Column | Cardinality | Cross-Filter Direction | Notes |
|---|---|---|---|---|---|---|
| `fact_sales` | `order_date` | `dim_date` | `date_key` | Many-to-One (`*:1`) | Single | Mark `dim_date` as Date Table on `date_key` |
| `fact_sales` | `customer_id` | `dim_customer` | `customer_id` | Many-to-One (`*:1`) | Single | Hide `fact_sales[customer_id]` in Report View |
| `fact_sales` | `product_id` | `dim_product` | `product_id` | Many-to-One (`*:1`) | Single | Hide `fact_sales[product_id]` in Report View |
| `customer_rfm_clv` | `customer_id` | `dim_customer` | `customer_id` | One-to-One (`1:1`) | Single (`dim_customer` -> `customer_rfm_clv`) | Enables slicing RFM segments by `region`, `city`, `segment` |

---

## Power BI Desktop Setup Steps
1. Open **Power BI Desktop** -> **Get Data** -> **Excel Workbook** -> select `CUSTOM_VERSION/data/powerbi_tableau_import/Retail_Sales_Clean_Model.xlsx` (or import individual CSVs from `CUSTOM_VERSION/data/clean/`).
2. Load `fact_sales`, `dim_customer`, `dim_product`, `dim_date`, `customer_rfm_clv`.
3. In **Power Query**, verify types: `order_date` & `date_key` = Date; `gross_revenue`, `discount_amount`, `net_revenue`, `total_cost`, `net_profit` = Fixed Decimal Number; `discount_rate` = Decimal Number (formatted `%`).
4. In **Model View**, verify the 4 relationships above and **Mark `dim_date` as Date Table**.
5. Import `CUSTOM_VERSION/bi_specs/custom_theme.json` via **View -> Themes -> Browse for themes**.
6. Create a dedicated `_Measures` table and add all DAX measures from `POWERBI_DAX_AND_THEME.md`.
7. Add a persistent footer/header text box on every page reading: **`MY DATA ANALYTICS PORTFOLIO`**.

---

## Tableau Desktop / Public Setup Steps
1. Open **Tableau** -> **Connect to Microsoft Excel** -> `Retail_Sales_Clean_Model.xlsx` (or CSVs).
2. Drag `fact_sales` to the canvas first, then create logical relationships:
   - `fact_sales.order_date = dim_date.date_key`
   - `fact_sales.customer_id = dim_customer.customer_id`
   - `fact_sales.product_id = dim_product.product_id`
   - `dim_customer.customer_id = customer_rfm_clv.customer_id`
3. Create calculated fields listed in `TABLEAU_CALCULATED_FIELDS.md`.
4. Apply the Slate & Teal hex palette (`#0F2942`, `#0D9488`, `#D97706`, `#DC2626`) and add the `"MY DATA ANALYTICS PORTFOLIO"` watermark text object on each dashboard sheet.
