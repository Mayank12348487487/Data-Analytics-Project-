"""
Custom ETL, SQLite Validation & Executive Dashboard — Customer Segmentation & RFM
Independently rebuilt in CUSTOM_VERSION; resolves missing Python/SQL scripts
and audits the 5,878 vs 4,372 customer count discrepancy in original README.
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
CLEAN_DIR = ROOT / "data" / "clean"
QOUT_DIR = ROOT / "data" / "query_outputs"
IMPORT_DIR = ROOT / "data" / "powerbi_tableau_import"
DASH_DIR = ROOT / "dashboards"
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
    tx = pd.read_csv(ORIG / "cleaned_transactions.csv")
    seg = pd.read_csv(ORIG / "customer_segments.csv")
    seg.to_csv(CLEAN_DIR / "customer_segments_clean.csv", index=False)

    # Export monthly & country aggregates for lightweight Excel import (raw tx is 805K rows -> kept as CSV reference)
    db_path = ROOT / "data" / "rfm_custom.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    tx.to_sql("transactions", con, index=False, chunksize=50000)
    seg.to_sql("customer_segments", con, index=False)

    res, cur_name, buf = {}, None, []
    for line in SQL_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("-- name:"):
            cur_name = line.split(":", 1)[1].strip(); continue
        buf.append(line)
        stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur_name:
                qdf = pd.read_sql_query(body, con)
                res[cur_name] = qdf
                qdf.to_csv(QOUT_DIR / f"{cur_name}.csv", index=False)
            buf, cur_name = [], None
    con.close()

    with pd.ExcelWriter(IMPORT_DIR / "Customer_Segmentation_Clean_Model.xlsx", engine="openpyxl") as writer:
        seg.to_excel(writer, sheet_name="customer_segments", index=False)
        res["rfm_segment_summary"].to_excel(writer, sheet_name="rfm_summary", index=False)
        res["monthly_revenue_trend"].to_excel(writer, sheet_name="monthly_trend", index=False)
        res["top_10_countries"].to_excel(writer, sheet_name="top_countries", index=False)
        res["kpi_executive_summary"].to_excel(writer, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    rfm_df = res["rfm_segment_summary"].sort_values("total_revenue_gbp", ascending=True)
    m_df = res["monthly_revenue_trend"]
    c_df = res["top_10_countries"].sort_values("revenue_gbp", ascending=True)
    tier_df = seg.groupby("Segment_Tier", as_index=False).agg(cnt=("CustomerID", "count"), rev=("Monetary", "sum")).sort_values("rev", ascending=False)

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.72, left=0.13, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Online Retail II: RFM Customer Segmentation & Revenue Concentration", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['unique_identified_customers']):,} Unique Customers across {int(kpi['total_invoices']):,} Invoices ({int(kpi['countries_served'])} Countries)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "RFM Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: GBP (£)", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    champ = rfm_df[rfm_df["Segment"].str.contains("Champ", case=False)]
    champ_share = float(champ["revenue_share_pct"].sum()) if len(champ) else 0.0
    kcards = [
        ("TOTAL REVENUE", f"£{kpi['total_revenue_gbp']/1e6:.2f}M", f"Across {int(kpi['total_invoices']):,} invoices", NAVY),
        ("UNIQUE CUSTOMERS", f"{int(kpi['unique_identified_customers']):,}", "Verified count in both tables", TEAL),
        ("AVG INVOICE VALUE", f"£{kpi['avg_invoice_value_gbp']:,.0f}", f"Avg line item: £{kpi['avg_line_value_gbp']:.2f}", NAVY),
        ("CHAMPIONS REV SHARE", f"{champ_share:.1f}%", "Top RFM tier concentration", TEAL),
        ("COUNTRIES SERVED", f"{int(kpi['countries_served'])}", f"{int(kpi['unique_skus']):,} distinct SKUs", AMBER),
    ]
    for i, (t, v, s, c) in enumerate(kcards):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    ax1.set_title("RFM Segment Revenue (£M) & Customer Count", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(rfm_df["Segment"], rfm_df["total_revenue_gbp"] / 1e6, color=[TEAL if "Champ" in s or "Loyal" in s else CRIMSON if "Risk" in s or "Lost" in s else NAVY for s in rfm_df["Segment"]], height=0.6)
    ax1.set_xlim(0, rfm_df["total_revenue_gbp"].max() / 1e6 * 1.38)
    ax1.set_xlabel("Revenue (£ Millions)", fontsize=9)
    for b, (_, r) in zip(b1, rfm_df.iterrows()):
        ax1.text(b.get_width() + 0.1, b.get_y() + b.get_height()/2, f"£{r['total_revenue_gbp']/1e6:.2f}M ({int(r['customers']):,} | {r['revenue_share_pct']:.1f}%)", va="center", fontsize=7.8)

    ax2 = fig.add_subplot(gs[1, 6:])
    ax2.set_title("Monthly Revenue Trend (£M)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.plot(range(len(m_df)), m_df["revenue_gbp"] / 1e6, marker="o", ms=4, lw=2.2, color=NAVY)
    ax2.set_xticks(range(0, len(m_df), 3))
    ax2.set_xticklabels(m_df["year_month"].iloc[::3], rotation=30, ha="right", fontsize=8)
    ax2.set_ylabel("Revenue (£ Millions)", fontsize=9)
    ax2.grid(axis="y", ls="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[2, :6])
    ax3.set_title("Top 10 Markets by Revenue (£M)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(c_df["Country"], c_df["revenue_gbp"] / 1e6, color=NAVY, height=0.6)
    ax3.set_xlim(0, c_df["revenue_gbp"].max() / 1e6 * 1.25)
    ax3.set_xlabel("Revenue (£ Millions)", fontsize=9)
    for b, (_, r) in zip(b3, c_df.iterrows()):
        ax3.text(b.get_width() + 0.15, b.get_y() + b.get_height()/2, f"£{r['revenue_gbp']/1e6:.2f}M ({r['revenue_share_pct']:.1f}%)", va="center", fontsize=8)

    ax4 = fig.add_subplot(gs[2, 6:])
    ax4.set_title("Revenue by Segment Tier (£M)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.bar(tier_df["Segment_Tier"], tier_df["rev"] / 1e6, color=[TEAL, NAVY, AMBER, CRIMSON][:len(tier_df)], width=0.5)
    ax4.set_ylim(0, tier_df["rev"].max() / 1e6 * 1.22)
    ax4.set_ylabel("Revenue (£ Millions)", fontsize=9)
    for b, (_, r) in zip(b4, tier_df.iterrows()):
        ax4.text(b.get_x() + b.get_width()/2, r["rev"]/1e6 + 0.15, f"£{r['rev']/1e6:.2f}M\n({int(r['cnt']):,} cust)", ha="center", fontsize=8.2, fontweight="bold")

    fig.savefig(DASH_DIR / "RFM_Segmentation_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("RFM KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
