"""
Custom ETL & SQL Pipeline — Retail Sales & Profitability Analytics
Independently rebuilt in CUSTOM_VERSION; reads original raw CSVs without modifying them.
Outputs:
  - data/retail_analytics_custom.db
  - data/clean/*.csv (star schema + RFM/CLV for Power BI & Tableau)
  - data/query_outputs/*.csv (all SQL query results)
  - data/powerbi_tableau_import/Retail_Sales_Clean_Model.xlsx
"""
import sqlite3
import sys
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

CUSTOM_ROOT = Path(__file__).resolve().parents[1]
ORIG_RAW = CUSTOM_ROOT.parent / "data" / "raw"
SQL_DIR = CUSTOM_ROOT / "sql"
DATA_DIR = CUSTOM_ROOT / "data"
CLEAN_DIR = DATA_DIR / "clean"
QOUT_DIR = DATA_DIR / "query_outputs"
IMPORT_DIR = DATA_DIR / "powerbi_tableau_import"

for d in (DATA_DIR, CLEAN_DIR, QOUT_DIR, IMPORT_DIR):
    d.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "retail_analytics_custom.db"


def build_dim_date(start_date: str, end_date: str) -> pd.DataFrame:
    """Create calendar + Indian Fiscal Year (Apr-Mar) date dimension."""
    dates = pd.date_range(start_date, end_date, freq="D")
    df = pd.DataFrame({"date_key": dates})
    df["calendar_year"] = df["date_key"].dt.year
    df["quarter_label"] = "Q" + df["date_key"].dt.quarter.astype(str)
    df["month_num"] = df["date_key"].dt.month
    df["month_name"] = df["date_key"].dt.strftime("%b")
    df["year_month"] = df["date_key"].dt.strftime("%Y-%m")
    df["weekday_name"] = df["date_key"].dt.day_name()

    # Indian Fiscal Year runs April 1 to March 31
    fy_start = df["date_key"].dt.year.where(df["month_num"] >= 4, df["date_key"].dt.year - 1)
    df["fy_india"] = "FY" + (fy_start % 100).astype(str).str.zfill(2) + "-" + ((fy_start + 1) % 100).astype(str).str.zfill(2)
    fy_q_map = {
        4: "Q1-FY", 5: "Q1-FY", 6: "Q1-FY",
        7: "Q2-FY", 8: "Q2-FY", 9: "Q2-FY",
        10: "Q3-FY", 11: "Q3-FY", 12: "Q3-FY",
        1: "Q4-FY", 2: "Q4-FY", 3: "Q4-FY",
    }
    df["fy_quarter"] = df["month_num"].map(fy_q_map)
    df["is_festive_q4"] = df["month_num"].isin([10, 11, 12]).astype(int)
    df["date_key"] = df["date_key"].dt.strftime("%Y-%m-%d")
    return df


def execute_sql_script(con: sqlite3.Connection, sql_path: Path, export_results: bool = True) -> dict[str, pd.DataFrame]:
    """Execute SQL statements sequentially; export '-- name: <id>' SELECT/WITH blocks."""
    results = {}
    current_name = None
    buf = []

    for line in sql_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("-- name:"):
            current_name = stripped.split(":", 1)[1].strip()
            continue
        buf.append(line)
        stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body:
                first_kw = body.split()[0].upper()
                if current_name and first_kw in ("SELECT", "WITH"):
                    df = pd.read_sql_query(body, con)
                    results[current_name] = df
                    if export_results:
                        df.to_csv(QOUT_DIR / f"{current_name}.csv", index=False)
                    print(f"  [{sql_path.name}] {current_name:36s} -> {len(df):>5} rows")
                else:
                    con.execute(body)
            buf = []
            current_name = None
    con.commit()
    return results


def style_and_export_excel(tables: dict[str, pd.DataFrame], out_path: Path) -> None:
    """Write clean Excel workbook formatted for Power BI / Tableau import."""
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for sheet_name, df in tables.items():
            df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    wb = openpyxl.load_workbook(out_path)
    header_fill = PatternFill(start_color="0F2942", end_color="0F2942", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for col in ws.columns:
            col_letter = col[0].column_letter
            max_len = max(len(str(c.value or "")) for c in col[:200])
            ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 34)
    wb.save(out_path)


def main() -> int:
    if DB_PATH.exists():
        DB_PATH.unlink()

    con = sqlite3.connect(DB_PATH)
    print("1) Loading original raw CSVs into SQLite staging tables...")
    for tbl in ("customers", "products", "orders", "order_items"):
        df_raw = pd.read_csv(ORIG_RAW / f"{tbl}.csv")
        df_raw.to_sql(f"stg_{tbl}", con, index=False)
        print(f"   Loaded stg_{tbl}: {len(df_raw)} rows")

    print("2) Running schema creation, DQ audit, and cleaning...")
    dq_res = execute_sql_script(con, SQL_DIR / "01_schema_and_cleaning.sql")

    print("3) Populating dim_date with Indian Fiscal Year attributes...")
    min_max = pd.read_sql_query("SELECT MIN(order_date) AS mn, MAX(order_date) AS mx FROM fact_orders", con)
    dim_date_df = build_dim_date(min_max.loc[0, "mn"], min_max.loc[0, "mx"])
    dim_date_df.to_sql("dim_date", con, if_exists="append", index=False)
    print(f"   Populated dim_date: {len(dim_date_df)} calendar days")

    print("4) Running custom business analysis queries...")
    q_res = execute_sql_script(con, SQL_DIR / "02_custom_business_queries.sql")

    print("5) Exporting clean star-schema CSVs & Excel import workbook...")
    dim_customer = pd.read_sql_query("SELECT * FROM dim_customer", con)
    dim_product = pd.read_sql_query("SELECT * FROM dim_product", con)
    fact_sales = pd.read_sql_query("SELECT * FROM fact_sales", con)
    rfm_clv = q_res["cq08_customer_rfm_clv"]

    dim_customer.to_csv(CLEAN_DIR / "dim_customer.csv", index=False)
    dim_product.to_csv(CLEAN_DIR / "dim_product.csv", index=False)
    dim_date_df.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    fact_sales.to_csv(CLEAN_DIR / "fact_sales.csv", index=False)
    rfm_clv.to_csv(CLEAN_DIR / "customer_rfm_clv.csv", index=False)

    excel_tables = {
        "fact_sales": fact_sales,
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_date": dim_date_df,
        "customer_rfm_clv": rfm_clv,
        "dq_audit_summary": dq_res["dq_audit_summary"],
        "executive_kpis": q_res["cq01_executive_kpis"],
    }
    style_and_export_excel(excel_tables, IMPORT_DIR / "Retail_Sales_Clean_Model.xlsx")

    con.close()
    print("Pipeline completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
