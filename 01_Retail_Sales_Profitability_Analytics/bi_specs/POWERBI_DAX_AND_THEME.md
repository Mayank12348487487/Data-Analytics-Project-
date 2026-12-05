# Power BI DAX Measures & Design Specification

Create an empty table `_Measures` (`Home -> Enter Data -> Load`) and add the following measures.  
Theme file: `custom_theme.json` (**Executive Slate & Teal Portfolio**).  
**Required Watermark:** Add a subtle footer/header text box (`Segoe UI`, 9 pt, `#64748B`) reading **`MY DATA ANALYTICS PORTFOLIO`** on all 3 dashboard pages.

```dax
-- ============================================================
-- 1. Core Financial & Order KPIs
-- ============================================================
Gross Revenue = SUM ( fact_sales[gross_revenue] )
Discount Leakage = SUM ( fact_sales[discount_amount] )
Net Revenue = SUM ( fact_sales[net_revenue] )
Total Cost = SUM ( fact_sales[total_cost] )
Net Profit = SUM ( fact_sales[net_profit] )

Net Margin % = DIVIDE ( [Net Profit], [Net Revenue], 0 )
Effective Discount % = DIVIDE ( [Discount Leakage], [Gross Revenue], 0 )

Total Orders = DISTINCTCOUNT ( fact_sales[order_id] )
Total Units = SUM ( fact_sales[quantity] )
Active Buyers = DISTINCTCOUNT ( fact_sales[customer_id] )
Avg Order Value = DIVIDE ( [Net Revenue], [Total Orders], 0 )
Avg Basket Size = DIVIDE ( [Total Units], [Total Orders], 0 )

-- ============================================================
-- 2. Discount Erosion & Loss Diagnostics
-- ============================================================
Loss-Making Lines =
CALCULATE (
    COUNTROWS ( fact_sales ),
    fact_sales[is_loss_making] = 1
)

% Lines at a Loss =
DIVIDE ( [Loss-Making Lines], COUNTROWS ( fact_sales ), 0 )

Profit Eroded on Loss Lines =
ABS (
    CALCULATE (
        [Net Profit],
        fact_sales[is_loss_making] = 1
    )
)

Revenue at >10% Discount =
CALCULATE (
    [Net Revenue],
    fact_sales[discount_rate] > 0.10
)

% Revenue Over-Discounted =
DIVIDE ( [Revenue at >10% Discount], [Net Revenue], 0 )

-- What-If Simulation Parameter: Discount Cap (create numeric parameter 0.00 to 0.40, default 0.10)
Simulated Profit @ Discount Cap =
SUMX (
    fact_sales,
    VAR CappedDisc = MIN ( fact_sales[discount_rate], 'Discount Cap'[Discount Cap Value] )
    VAR SimRev = fact_sales[gross_revenue] * ( 1 - CappedDisc )
    RETURN SimRev - fact_sales[total_cost]
)

Profit Uplift vs Actual = [Simulated Profit @ Discount Cap] - [Net Profit]
Profit Uplift % = DIVIDE ( [Profit Uplift vs Actual], [Net Profit], 0 )

-- ============================================================
-- 3. Time Intelligence & Indian Fiscal Year (Apr-Mar)
-- ============================================================
Net Revenue LY =
CALCULATE (
    [Net Revenue],
    SAMEPERIODLASTYEAR ( dim_date[date_key] )
)

Net Revenue YoY % =
DIVIDE ( [Net Revenue] - [Net Revenue LY], [Net Revenue LY] )

Net Revenue 3M Rolling Avg =
AVERAGEX (
    DATESINPERIOD ( dim_date[date_key], LASTDATE ( dim_date[date_key] ), -3, MONTH ),
    [Net Revenue]
)

Festive Q4 Revenue Share % =
VAR FestiveRev =
    CALCULATE ( [Net Revenue], dim_date[is_festive_q4] = 1 )
RETURN
DIVIDE ( FestiveRev, [Net Revenue], 0 )

-- ============================================================
-- 4. Customer RFM & Win-Back Measures
-- ============================================================
At-Risk Customers =
CALCULATE (
    COUNTROWS ( customer_rfm_clv ),
    customer_rfm_clv[rfm_segment] = "At Risk (Win-Back Priority)"
)

At-Risk Historical Revenue =
CALCULATE (
    SUM ( customer_rfm_clv[monetary_revenue] ),
    customer_rfm_clv[rfm_segment] = "At Risk (Win-Back Priority)"
)

Avg Customer Lifetime Value =
AVERAGE ( customer_rfm_clv[monetary_revenue] )

-- ============================================================
-- 5. Dynamic Formatting & Narrative Callouts
-- ============================================================
Margin Status Color =
SWITCH (
    TRUE (),
    [Net Margin %] < 0, "#DC2626",
    [Net Margin %] < 0.08, "#D97706",
    "#0D9488"
)

Executive Headline =
"Net Revenue: ₹" & FORMAT ( [Net Revenue] / 1000000, "0.0" ) & "M | "
& "Net Margin: " & FORMAT ( [Net Margin %], "0.0%" ) & " | "
& "Discount Leakage: ₹" & FORMAT ( [Discount Leakage] / 1000000, "0.0" ) & "M"
```
