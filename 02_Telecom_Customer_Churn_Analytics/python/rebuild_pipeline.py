"""
Custom ETL & SQL Pipeline — Telecom Churn Analytics
Independently rebuilt in CUSTOM_VERSION; reads original raw CSVs without modifying them.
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

DB_PATH = DATA_DIR / "telecom_churn_custom.db"


def execute_sql_script(con: sqlite3.Connection, sql_path: Path, export_results: bool = True) -> dict[str, pd.DataFrame]:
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
                    print(f"  [{sql_path.name}] {current_name:38s} -> {len(df):>5} rows")
                else:
                    con.execute(body)
            buf = []
            current_name = None
    con.commit()
    return results


def style_and_export_excel(tables: dict[str, pd.DataFrame], out_path: Path) -> None:
    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for name, df in tables.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)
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
    print("1) Loading raw CSVs into staging tables...")
    for fname, tbl in [("customers.csv", "stg_customers"), ("support_tickets.csv", "stg_support_tickets")]:
        df = pd.read_csv(ORIG_RAW / fname)
        df.to_sql(tbl, con, index=False)
        print(f"   Loaded {tbl}: {len(df)} rows")

    print("2) Running schema, DQ audit, and cleaning...")
    dq = execute_sql_script(con, SQL_DIR / "01_schema_and_cleaning.sql")

    print("3) Running custom churn analysis queries...")
    q_res = execute_sql_script(con, SQL_DIR / "02_custom_churn_queries.sql")

    print("4) Exporting clean tables and Excel import workbook...")
    c360 = pd.read_sql_query("SELECT * FROM vw_customer_360_custom", con)
    tickets = pd.read_sql_query("SELECT * FROM fact_tickets", con)
    c360.to_csv(CLEAN_DIR / "customer_360_clean.csv", index=False)
    tickets.to_csv(CLEAN_DIR / "fact_tickets_clean.csv", index=False)

    style_and_export_excel(
        {
            "customer_360": c360,
            "fact_tickets": tickets,
            "dq_audit_summary": dq["dq_audit_summary"],
            "executive_kpis": q_res["cq01_executive_churn_kpis"],
            "active_watchlist": q_res["cq08_rule_based_active_watchlist"],
        },
        IMPORT_DIR / "Telecom_Churn_Clean_Model.xlsx",
    )
    con.close()
    print("Pipeline completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
