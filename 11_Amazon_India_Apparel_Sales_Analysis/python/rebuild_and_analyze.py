"""
Custom ETL, SQLite Validation & Executive Dashboard — Amazon India Sales
Independently rebuilt in CUSTOM_VERSION; fixes broken hardcoded path, empty
drop columns, non-mutating rename bug, and missing SQL/BI layer.
"""
import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT.parent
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


def main():
    df = pd.read_csv(ORIG / "Amazon_Dataset.csv", low_memory=False)
    df = df.drop(columns=[c for c in ["index", "New", "PendingS"] if c in df.columns])
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    df["ship_state"] = df["ship-state"].fillna("Unknown").astype(str).str.upper().str.strip()
    df["ship_city"] = df["ship-city"].fillna("Unknown").astype(str).str.upper().str.strip()
    df["B2B"] = df["B2B"].astype(bool).astype(int)
    df["order_dt"] = pd.to_datetime(df["Date"], format="%m-%d-%y", errors="coerce")
    df["year_month"] = df["order_dt"].dt.strftime("%Y-%m")
    df.to_csv(CLEAN_DIR / "amazon_india_clean.csv", index=False)

    db = ROOT / "data" / "amazon_india_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    df.to_sql("amazon_sales", con, index=False, chunksize=50000)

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

    with pd.ExcelWriter(IMPORT_DIR / "Amazon_India_Aggregated_BI.xlsx", engine="openpyxl") as w:
        for k, qdf in res.items():
            qdf.to_excel(w, sheet_name=k[:31], index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat = res["category_performance"].sort_values("net_revenue_inr")
    st = res["top_10_states"].sort_values("net_revenue_inr")
    ful = res["fulfilment_and_channel"]
    m_df = df[~df["Status"].str.contains("Cancel", na=False)].groupby("year_month", as_index=False)["Amount"].sum().sort_values("year_month")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=1.08, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Amazon.in India Apparel Sales, Cancellations & State Performance", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_lines']):,} Order Lines ({int(kpi['unique_orders']):,} Orders) | Active vs Cancelled Revenue Reconciliation", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Amazon India Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("NET REVENUE (ACTIVE)", f"₹{kpi['fulfilled_revenue_inr']/1e7:.2f} Cr", f"Gross listed: ₹{kpi['gross_listed_amount_inr']/1e7:.2f} Cr", NAVY),
        ("UNIQUE ORDERS", f"{int(kpi['unique_orders']):,}", f"{int(kpi['total_units']):,} units total", TEAL),
        ("CANCELLATION RATE", f"{kpi['cancellation_rate_pct']:.1f}%", "Significant leakage opportunity", CRIMSON),
        ("B2B SHARE", f"{kpi['b2b_share_pct']:.2f}%", "99.3% B2C retail base", AMBER),
        ("TOP STATE", st.iloc[-1]["ship_state"].title(), f"₹{st.iloc[-1]['net_revenue_inr']/1e7:.2f} Cr net rev", TEAL),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Net Revenue by Category (₹ Crores) & Cancel Rate", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat["Category"], cat["net_revenue_inr"] / 1e7, color=NAVY, height=0.6)
    ax1.set_xlim(0, cat["net_revenue_inr"].max() / 1e7 * 1.55); ax1.set_xlabel("Net Revenue (₹ Crores)")
    for b, (_, r) in zip(b1, cat.iterrows()):
        ax1.text(b.get_width() + 0.05, b.get_y() + b.get_height()/2, f"₹{r['net_revenue_inr']/1e7:.2f}Cr ({r['cancel_rate_pct']:.1f}% cancel)", va="center", fontsize=8)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Top 10 States by Net Revenue (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh([s.title() for s in st["ship_state"]], st["net_revenue_inr"] / 1e5, color=TEAL, height=0.6)
    ax2.set_xlim(0, st["net_revenue_inr"].max() / 1e5 * 1.25); ax2.set_xlabel("Net Revenue (₹ Lakhs)")
    for b, v in zip(b2, st["net_revenue_inr"] / 1e5):
        ax2.text(v + 1.5, b.get_y() + b.get_height()/2, f"₹{v:.1f}L", va="center", fontsize=8)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Monthly Active Revenue Trend (₹ Crores)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax3.plot(m_df["year_month"], m_df["Amount"] / 1e7, marker="o", lw=2.3, color=NAVY)
    ax3.set_ylabel("Net Revenue (₹ Crores)"); ax3.grid(axis="y", ls="--", alpha=0.35)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("Fulfilment Channel: Net Revenue vs Cancel Rate %", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.bar(ful["Fulfilment"], ful["net_revenue_inr"] / 1e7, color=[NAVY, AMBER], width=0.45)
    ax4.set_ylim(0, ful["net_revenue_inr"].max() / 1e7 * 1.25); ax4.set_ylabel("Net Revenue (₹ Crores)")
    for b, (_, r) in zip(b4, ful.iterrows()):
        ax4.text(b.get_x() + b.get_width()/2, r["net_revenue_inr"]/1e7 + 0.12, f"₹{r['net_revenue_inr']/1e7:.2f} Cr\n({r['cancel_rate_pct']:.1f}% cancel)", ha="center", fontweight="bold", fontsize=8.5)

    fig.savefig(DASH_DIR / "Amazon_India_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Amazon India KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
