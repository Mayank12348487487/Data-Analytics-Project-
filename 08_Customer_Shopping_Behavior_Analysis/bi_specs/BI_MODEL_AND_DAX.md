# Customer Behavior — BI Data Dictionary, Schema, DAX & Tableau Specs
- **Table:** `customer_shopping_clean` (3,900 rows, USD).
- **DAX:** `Total Revenue = SUM(customer_shopping_clean[purchase_amount])`, `Avg Purchase = AVERAGE(customer_shopping_clean[purchase_amount])`, `Subscription % = DIVIDE(CALCULATE(COUNTROWS(customer_shopping_clean), customer_shopping_clean[subscription_status]="Yes"), COUNTROWS(customer_shopping_clean), 0)`.
- **Tableau:** `Loyalty Segment = IF [previous_purchases]=1 THEN "New" ELSEIF [previous_purchases]<=10 THEN "Returning" ELSE "Loyal" END`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
