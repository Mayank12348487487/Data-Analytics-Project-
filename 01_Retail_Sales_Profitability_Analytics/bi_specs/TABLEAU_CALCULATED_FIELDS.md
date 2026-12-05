# Tableau Calculated Fields & Dashboard Guide

> **Source Data:** Connect Tableau Desktop / Tableau Public to `CUSTOM_VERSION/data/powerbi_tableau_import/Retail_Sales_Clean_Model.xlsx` (or `CUSTOM_VERSION/data/clean/*.csv`).

---

## 1. Tableau Parameters
- **`p_Discount_Cap`**: Float parameter | Current Value: `0.10` | Display Format: Percentage (`0%`) | Range: `0.00` to `0.40`, step `0.05`.

---

## 2. Tableau Calculated Fields

### Core Financial KPIs
```tableau
// Net Margin %
SUM([net_profit]) / SUM([net_revenue])

// Effective Discount %
SUM([discount_amount]) / SUM([gross_revenue])

// Avg Order Value (AOV)
SUM([net_revenue]) / COUNTD([order_id])

// Avg Basket Size (Units per Order)
SUM([quantity]) / COUNTD([order_id])
```

### Discount Leakage & What-If Simulation
```tableau
// % Loss-Making Line Items
SUM([is_loss_making]) / COUNT([order_item_id])

// Profit Eroded on Loss Lines
ABS(SUM(IF [is_loss_making] = 1 THEN [net_profit] ELSE 0 END))

// What-If Simulated Net Profit (using p_Discount_Cap parameter)
SUM(
    ([gross_revenue] * (1 - MIN([discount_rate], [p_Discount_Cap]))) - [total_cost]
)

// What-If Profit Uplift %
([Simulated Net Profit] - SUM([net_profit])) / SUM([net_profit])
```

### Level-of-Detail (LOD) Expressions (Interview Favorites)
```tableau
// Customer Lifetime Net Revenue (Fixed LOD)
{ FIXED [customer_id] : SUM([net_revenue]) }

// Customer Order Frequency (Fixed LOD)
{ FIXED [customer_id] : COUNTD([order_id]) }

// Customer First Order Date (Cohort Anchor)
{ FIXED [customer_id] : MIN([order_date]) }

// Share of Total Revenue (Table-Independent)
SUM([net_revenue]) / SUM({ FIXED : SUM([net_revenue]) })
```

### Margin Status Color Pill
```tableau
IF [Net Margin %] < 0 THEN "Loss-Making (<0%)"
ELSEIF [Net Margin %] < 0.08 THEN "Thin Margin (0-8%)"
ELSE "Healthy Margin (8%+)"
END
```

---

## 3. Recommended Tableau Story / 3-Dashboard Layout
1. **Dashboard 1 — Executive Sales & Fiscal Growth**: KPI Banner (Gross Rev, Discount Leakage, Net Rev, Net Profit, Margin %, AOV), Monthly Revenue + 3M Moving Average (`WINDOW_AVG(SUM([net_revenue]), -2, 0)`), Indian FY comparison (`fy_india`), City performance bar chart.
2. **Dashboard 2 — Discount Leakage & Margin Diagnostics**: Waterfall/Bar of Net Margin % by `discount_band`, Category/Sub-category Margin vs Revenue Scatter, SKU ABC Profit Class table, Interactive `p_Discount_Cap` What-If KPI card.
3. **Dashboard 3 — Customer RFM & Retention**: RFM Segment distribution, At-Risk High-Value Win-Back table, Customer Pareto curve, Cohort retention heatmap.
4. **Watermark:** Place a Floating Text object in the bottom-right / header of every dashboard reading **`MY DATA ANALYTICS PORTFOLIO`**.
