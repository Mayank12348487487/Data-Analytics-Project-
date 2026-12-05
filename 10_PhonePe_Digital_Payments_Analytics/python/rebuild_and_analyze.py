"""
Custom ETL, SQLite Validation & Executive Dashboard — PhonePe Transactions
Independently rebuilt in CUSTOM_VERSION; extracts clean CSVs from .xlsx,
builds SQLite analytical layer, and renders Slate & Teal Executive Dashboard.
"""
import sqlite3
from pathlib import Path
import openpyxl
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ORIG_XLSX = ROOT.parent / "Phonepe-Final-Dataset.xlsx"
SQL_PATH = ROOT / "sql" / "custom_analysis.sql"
CLEAN_DIR, QOUT_DIR, IMPORT_DIR, DASH_DIR = ROOT/"data/clean", ROOT/"data/query_outputs", ROOT/"data/powerbi_tableau_import", ROOT/"dashboards"
for d in (CLEAN_DIR, QOUT_DIR, IMPORT_DIR, DASH_DIR):
    d.mkdir(parents=True, exist_ok=True)

NAVY, TEAL, AMBER, CRIMSON, SLATE = "#0F2942", "#0D9488", "#D97706", "#DC2626", "#64748B"
BG_CANVAS, CARD_BG, CARD_BORDER, TEXT_DARK, TEXT_MUTED = "#F8FAFC", "#FFFFFF", "#CBD5E1", "#0F172A", "#475569"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": CARD_BORDER, "axes.spines.top": False, "axes.spines.right": False, "axes.facecolor": CARD_BG, "figure.facecolor": BG_CANVAS})


def draw_kpi(ax, t, v, s, c=NAVY):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.90, boxstyle="round,pad=0.02,rounding_size=0.06", facecolor=CARD_BG, edgecolor=CARD_BORDER, lw=1))
    ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.028, 0.90, boxstyle="round,pad=0.0,rounding_size=0.02", facecolor=c, edgecolor=c, lw=0))
    ax.text(0.09, 0.74, t, fontsize=9, fontweight="bold", color=TEXT_MUTED, va="center")
    ax.text(0.09, 0.44, v, fontsize=16, fontweight="bold", color=NAVY, va="center")
    ax.text(0.09, 0.17, s, fontsize=7.8, color=SLATE, va="center")


def read_sheet_fast(xlsx_path: Path, sheet_name: str) -> pd.DataFrame:
    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    ws = wb[sheet_name]
    rows = ws.iter_rows(values_only=True)
    header = list(next(rows))
    data = list(rows)
    wb.close()
    return pd.DataFrame(data, columns=header)


def main():
    users = read_sheet_fast(ORIG_XLSX, "All_Users")
    tx = read_sheet_fast(ORIG_XLSX, "All_Transactions")
    tx["Date"] = pd.to_datetime(tx["Date"], errors="coerce")
    tx["year_month"] = tx["Date"].dt.strftime("%Y-%m")
    tx["Date"] = tx["Date"].dt.strftime("%Y-%m-%d")
    users["Join_Date"] = pd.to_datetime(users["Join_Date"], errors="coerce").dt.strftime("%Y-%m-%d")

    users.to_csv(CLEAN_DIR / "phonepe_users_clean.csv", index=False)
    tx.to_csv(CLEAN_DIR / "phonepe_transactions_clean.csv", index=False)

    db = ROOT / "data" / "phonepe_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    users.to_sql("users", con, index=False, chunksize=50000)
    tx.to_sql("transactions", con, index=False, chunksize=50000)

    res, cur, buf = {}, None, []
    for line in SQL_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("-- name:"): cur = line.split(":", 1)[1].strip(); continue
        buf.append(line); stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur:
                qdf = pd.read_sql_query(body, con); res[cur] = qdf; qdf.to_csv(QOUT_DIR / f"{cur}.csv", index=False)
            buf, cur = [], None
    con.close()

    with pd.ExcelWriter(IMPORT_DIR / "PhonePe_Aggregated_BI_Model.xlsx", engine="openpyxl") as w:
        for k, qdf in res.items():
            qdf.to_excel(w, sheet_name=k[:31], index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    srv = res["service_performance"].sort_values("tpv_inr")
    fail = res["failure_reasons_breakdown"].sort_values("failed_tx_count")
    coh = res["user_age_cohort_activity"]
    m_df = tx.groupby("year_month", as_index=False)["Amount"].sum().sort_values("year_month")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.85, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "PhonePe Digital Payments: TPV, Payment Success & Service Mix", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_transactions']):,} Transactions | {int(kpi['transacting_users']):,} Transacting Users (of {int(kpi['registered_users']):,}) | Independent SQLite Audit", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "PhonePe Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("TOTAL TPV", f"₹{kpi['total_tpv_inr']/1e9:.2f} B", f"₹{kpi['total_tpv_inr']/1e7:,.1f} Cr", NAVY),
        ("TRANSACTIONS", f"{int(kpi['total_transactions'])/1e3:.0f}K", f"Avg Ticket: ₹{kpi['avg_ticket_size_inr']:,.0f}", TEAL),
        ("SUCCESS RATE", f"{kpi['success_rate_pct']:.2f}%", "Payment reliability", TEAL),
        ("TRANSACTING USERS", f"{int(kpi['transacting_users']):,}", f"of {int(kpi['registered_users']):,} registered", NAVY),
        ("TOP SERVICE", srv.iloc[-1]["Service"], f"{srv.iloc[-1]['tpv_share_pct']:.1f}% of TPV", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Total Payment Value (₹ Crores) by Service", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(srv["Service"], srv["tpv_inr"] / 1e7, color=NAVY, height=0.58)
    ax1.set_xlim(0, srv["tpv_inr"].max() / 1e7 * 1.35); ax1.set_xlabel("TPV (₹ Crores)")
    for b, (_, r) in zip(b1, srv.iterrows()):
        ax1.text(b.get_width() + 2, b.get_y() + b.get_height()/2, f"₹{r['tpv_inr']/1e7:.1f}Cr ({r['tpv_share_pct']:.1f}%)", va="center", fontsize=8)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Monthly Transaction Value Trend (₹ Crores)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.plot(range(len(m_df)), m_df["Amount"] / 1e7, marker="o", ms=4, lw=2.2, color=TEAL)
    ax2.set_xticks(range(0, len(m_df), max(1, len(m_df)//6)))
    ax2.set_xticklabels(m_df["year_month"].iloc[::max(1, len(m_df)//6)], rotation=30, ha="right", fontsize=8)
    ax2.set_ylabel("TPV (₹ Crores)"); ax2.grid(axis="y", ls="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Failed / Non-Successful Transactions by Reason", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(fail["Reason"], fail["failed_tx_count"], color=CRIMSON, height=0.55)
    ax3.set_xlim(0, fail["failed_tx_count"].max() * 1.25); ax3.set_xlabel("Failed Transactions")
    for b, v in zip(b3, fail["failed_tx_count"]):
        ax3.text(v + 40, b.get_y() + b.get_height()/2, f"{int(v):,}", va="center", fontsize=8.2)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("TPV by User Age Cohort (₹ Crores)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.bar(coh["age_cohort"], coh["tpv_inr"] / 1e7, color=[NAVY, TEAL, AMBER, SLATE][:len(coh)], width=0.5)
    ax4.set_ylim(0, coh["tpv_inr"].max() / 1e7 * 1.24); ax4.set_ylabel("TPV (₹ Crores)")
    for b, (_, r) in zip(b4, coh.iterrows()):
        ax4.text(b.get_x() + b.get_width()/2, r["tpv_inr"]/1e7 + 2, f"₹{r['tpv_inr']/1e7:.1f}Cr\n({int(r['active_users']):,} u)", ha="center", fontweight="bold", fontsize=8.2)

    fig.savefig(DASH_DIR / "PhonePe_Executive_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("PhonePe KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
