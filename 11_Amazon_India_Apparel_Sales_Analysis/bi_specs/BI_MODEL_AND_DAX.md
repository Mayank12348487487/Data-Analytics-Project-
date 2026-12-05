# Amazon India — BI Data Dictionary, Schema, DAX & Tableau Specs
- **Table:** `amazon_india_clean` (`128,976` rows; currency `INR`).
- **DAX:** `Fulfilled Revenue = CALCULATE(SUM(amazon_india_clean[Amount]), NOT(CONTAINSSTRING(amazon_india_clean[Status], "Cancel")))`, `Cancellation Rate % = DIVIDE(CALCULATE(COUNTROWS(amazon_india_clean), CONTAINSSTRING(amazon_india_clean[Status], "Cancel")), COUNTROWS(amazon_india_clean), 0)`.
- **Tableau:** `Active Revenue = IF NOT CONTAINS([Status], "Cancel") THEN [Amount] ELSE 0 END`, `Cancel Flag = IIF(CONTAINS([Status], "Cancel"), 1, 0)`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
