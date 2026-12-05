# Power BI DAX & Tableau Calculated Fields — Telecom Churn Analytics

**Theme:** Executive Slate & Teal (`#0F2942`, `#0D9488`, `#D97706`, `#DC2626`)  
**Required Watermark:** Add `MY DATA ANALYTICS PORTFOLIO` footer/badge to every report page.

## Power BI DAX (`_Measures`)
```dax
Total Subscribers = COUNTROWS ( customer_360_clean )
Churned Subscribers = SUM ( customer_360_clean[churned] )
Churn Rate % = DIVIDE ( [Churned Subscribers], [Total Subscribers], 0 )
Monthly Revenue Lost = CALCULATE ( SUM ( customer_360_clean[monthly_charges] ), customer_360_clean[churned] = 1 )
Annualized Revenue Lost = [Monthly Revenue Lost] * 12
SLA Breach Rate % = DIVIDE ( SUM ( fact_tickets_clean[sla_breach_48h] ), COUNTROWS ( fact_tickets_clean ), 0 )
High-Risk Active Count = CALCULATE ( COUNTROWS ( churn_scores_custom ), churn_scores_custom[risk_tier] = "High (>50%)", churn_scores_custom[churned] = 0 )
Expected MRR at Risk = SUMX ( FILTER ( churn_scores_custom, churn_scores_custom[churned] = 0 ), churn_scores_custom[churn_probability] * churn_scores_custom[monthly_charges] )
```

## Tableau Calculated Fields
```tableau
// Churn Rate %
AVG([churned])

// Monthly Revenue Lost
SUM(IF [churned] = 1 THEN [monthly_charges] ELSE 0 END)

// SLA Breach 48h %
AVG([sla_breach_48h])

// Customer Ticket Count (FIXED LOD)
{ FIXED [customer_id] : COUNT([ticket_id]) }

// Expected MRR at Risk (Active Only)
SUM(IF [churned] = 0 THEN [churn_probability] * [monthly_charges] ELSE 0 END)
```
