# IBM HR Attrition — BI Data Dictionary, Schema, DAX & Tableau Specs
- **Table:** `hr_employees_clean` (1,470 rows × 31 cols including `Attrition_Flag` 0/1, `Age Bracket`, `Salary Band`, USD `MonthlyIncome`).
- **Power BI DAX:** `Headcount = COUNTROWS(hr_employees_clean)`, `Attrited = SUM(hr_employees_clean[Attrition_Flag])`, `Attrition Rate % = DIVIDE([Attrited], [Headcount], 0)`, `OverTime Attrition % = CALCULATE([Attrition Rate %], hr_employees_clean[OverTime]="Yes")`.
- **Tableau Fields:** `Attrition Rate = AVG([Attrition_Flag])`, `Income Gap = MEDIAN(IF [Attrition_Flag]=0 THEN [MonthlyIncome] END) - MEDIAN(IF [Attrition_Flag]=1 THEN [MonthlyIncome] END)`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
