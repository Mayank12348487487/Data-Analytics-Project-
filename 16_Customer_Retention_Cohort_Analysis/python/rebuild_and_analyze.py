"""
Custom ETL & Executive Dashboard — Customer Retention & Behavior
Independently rebuilt in CUSTOM_VERSION; reads existing SQLite DB, exports
missing clean CSVs & Excel BI model, and builds Executive Dashboard.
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
ORIG_DB = ROOT.parent / "sql" / "database" / "customer_retention.db"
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
    con = sqlite3.connect(ORIG_DB)
    cust = pd.read_sql_query("SELECT * FROM customers", con)
    tx = pd.read_sql_query("SELECT * FROM transactions", con)
    cust.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    tx.to_csv(CLEAN_DIR / "transactions_clean.csv", index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Customer_Retention_Clean_Model.xlsx", engine="openpyxl") as w:
        cust.to_excel(w, sheet_name="customers", index=False)
        tx.to_excel(w, sheet_name="transactions", index=False)
        res["rfm_segment_summary"].to_excel(w, sheet_name="rfm_segments", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    seg = res["rfm_segment_summary"].sort_values("total_revenue_usd")
    ch = res["channel_ltv_performance"].sort_values("total_revenue_usd")
    tx["month"] = tx["transaction_date"].str.slice(0, 7)
    m_df = tx.groupby("month", as_index=False).agg(rev=("amount", "sum"), active=("customer_id", "nunique")).sort_values("month")
    coh_df = cust.assign(sm=cust["signup_date"].str.slice(0, 7)).merge(
        tx.groupby("customer_id", as_index=False)["transaction_date"].max(), on="customer_id", how="left"
    )
    coh_df["active_60d"] = (pd.to_datetime("2024-12-31") - pd.to_datetime(coh_df["transaction_date"])).dt.days <= 60
    coh_s = coh_df.groupby("sm", as_index=False)["active_60d"].mean().sort_values("sm")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.75, left=0.11, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Customer Retention, Cohort Decay & Acquisition Channel LTV", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_customers'])} Customers | {int(kpi['total_transactions']):,} Transactions | Cutoff: 2024-12-31 (60-Day Active Window)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Customer Retention Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    active_pct = 100.0 * kpi["active_60d_customers"] / kpi["total_customers"]
    for i, (t, v, s, c) in enumerate([
        ("TOTAL REVENUE", f"${kpi['total_revenue_usd']/1e3:,.1f}K", f"AOV: ${kpi['avg_order_value_usd']:.2f}", NAVY),
        ("CUSTOMERS", f"{int(kpi['total_customers']):,}", f"{int(kpi['total_transactions']):,} transactions", TEAL),
        ("60-DAY ACTIVE", f"{int(kpi['active_60d_customers'])} ({active_pct:.1f}%)", "Bought within 60 days", AMBER),
        ("TOP CHANNEL", ch.iloc[-1]["acquisition_channel"], f"${ch.iloc[-1]['total_revenue_usd']/1e3:,.1f}K rev", TEAL),
        ("LOYAL AVG SPEND", f"${seg.loc[seg['segment']=='Loyal', 'avg_monetary_usd'].iloc[0]:,.0f}", "Highest-value segment", NAVY),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Revenue by Retention Segment ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(seg["segment"], seg["total_revenue_usd"] / 1e3, color=[CRIMSON if s == "Churned" else AMBER if s == "At Risk" else TEAL if s == "Loyal" else NAVY for s in seg["segment"]], height=0.55)
    ax1.set_xlim(0, seg["total_revenue_usd"].max() / 1e3 * 1.35); ax1.set_xlabel("Total Revenue ($K)")
    for b, (_, r) in zip(b1, seg.iterrows()):
        ax1.text(b.get_width() + 2, b.get_y() + b.get_height()/2, f"${r['total_revenue_usd']/1e3:.1f}K ({int(r['customers'])} cust)", va="center", fontsize=8.2)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("60-Day Retention Rate (%) by Signup Cohort", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.plot(range(len(coh_s)), coh_s["active_60d"] * 100, marker="o", lw=2.2, color=TEAL)
    ax2.set_xticks(range(0, len(coh_s), 3)); ax2.set_xticklabels(coh_s["sm"].iloc[::3], rotation=30, ha="right", fontsize=8)
    ax2.set_ylabel("Still Active (%)"); ax2.grid(axis="y", ls="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Acquisition Channel Revenue ($K) & Revenue/Customer", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(ch["acquisition_channel"], ch["total_revenue_usd"] / 1e3, color=NAVY, height=0.55)
    ax3.set_xlim(0, ch["total_revenue_usd"].max() / 1e3 * 1.35); ax3.set_xlabel("Total Revenue ($K)")
    for b, (_, r) in zip(b3, ch.iterrows()):
        ax3.text(b.get_width() + 2, b.get_y() + b.get_height()/2, f"${r['total_revenue_usd']/1e3:.1f}K (${r['revenue_per_customer_usd']:,.0f}/cust)", va="center", fontsize=8.2)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("Monthly Active Buyers Trend", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax4.plot(range(len(m_df)), m_df["active"], marker="s", lw=2.2, color=NAVY)
    ax4.set_xticks(range(0, len(m_df), 3)); ax4.set_xticklabels(m_df["month"].iloc[::3], rotation=30, ha="right", fontsize=8)
    ax4.set_ylabel("Active Customers"); ax4.grid(axis="y", ls="--", alpha=0.35)

    fig.savefig(DASH_DIR / "Customer_Retention_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Retention KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
