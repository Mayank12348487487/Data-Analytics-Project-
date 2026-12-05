# PhonePe Analytics — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `phonepe_transactions_clean` (`300,000` rows) `*:1` `phonepe_users_clean` (`110,002` rows) on `User_ID`.
- **DAX:** `Total TPV INR = SUM(phonepe_transactions_clean[Amount])`, `Success Rate % = DIVIDE(CALCULATE(COUNTROWS(phonepe_transactions_clean), phonepe_transactions_clean[Payment_Status]="Successful"), COUNTROWS(phonepe_transactions_clean), 0)`, `Avg Ticket Size = DIVIDE([Total TPV INR], COUNTROWS(phonepe_transactions_clean), 0)`.
- **Tableau:** `TPV Share = SUM([Amount]) / SUM({ FIXED : SUM([Amount]) })`, `Success Flag = IIF([Payment_Status]="Successful", 1, 0)`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
