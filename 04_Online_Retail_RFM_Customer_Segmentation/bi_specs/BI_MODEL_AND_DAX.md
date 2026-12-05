# Online Retail II RFM — BI Data Dictionary, Schema, DAX & Tableau Specs
- **Model:** `cleaned_transactions.csv` (`805,549` rows) `*:1` `customer_segments_clean.csv` (`5,878` customers) on `CustomerID`.
- **Power BI DAX:** `Total Revenue GBP = SUM(transactions[TotalPrice])`, `Customers = COUNTROWS(customer_segments_clean)`, `Champions Revenue = CALCULATE(SUM(customer_segments_clean[Monetary]), customer_segments_clean[Segment]="Champions")`, `Champions Share % = DIVIDE([Champions Revenue], SUM(customer_segments_clean[Monetary]), 0)`.
- **Tableau Fields:** `Customer LTV = { FIXED [CustomerID] : SUM([TotalPrice]) }`, `Avg Basket GBP = SUM([TotalPrice]) / COUNTD([InvoiceNo])`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
