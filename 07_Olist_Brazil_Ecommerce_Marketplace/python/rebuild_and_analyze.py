"""
Custom ETL, SQLite Validation & Executive Dashboard — Olist Brazilian E-Commerce
Independently rebuilt in CUSTOM_VERSION; resolves missing Python & SQL scripts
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
QOUT_DIR = ROOT / "data" / "query_outputs"
IMPORT_DIR = ROOT / "data" / "powerbi_tableau_import"
DASH_DIR = ROOT / "dashboards"
for d in (QOUT_DIR, IMPORT_DIR, DASH_DIR):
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
    db_path = ROOT / "data" / "olist_custom.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)

    files = {
        "customers": "cleaned_customers.csv",
        "orders": "cleaned_orders.csv",
        "order_items": "cleaned_order_items.csv",
        "payments": "cleaned_payments.csv",
        "products": "cleaned_products.csv",
        "reviews": "cleaned_reviews.csv",
        "sellers": "cleaned_sellers.csv",
    }
    for tbl, fname in files.items():
        df = pd.read_csv(ORIG / fname)
        df.to_sql(tbl, con, index=False, chunksize=50000)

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

    with pd.ExcelWriter(IMPORT_DIR / "Olist_Aggregated_BI_Model.xlsx", engine="openpyxl") as writer:
        for k, df in res.items():
            df.to_excel(writer, sheet_name=k[:31], index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat_df = res["top_categories_by_gmv"].head(10).sort_values("gmv_brl", ascending=True)
    st_df = res["state_performance_and_logistics"].sort_values("gmv_brl", ascending=True)
    pay_df = res["payment_method_mix"].sort_values("total_payment_brl", ascending=True)
    del_df = res["delivery_delay_vs_review_score"]

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.90, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Olist Brazil E-Commerce Marketplace: GMV, Logistics & Customer CSAT", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_orders']):,} Orders | {int(kpi['unique_buyers']):,} Unique Buyers | {int(kpi['active_sellers']):,} Sellers across Brazil", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Olist Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: BRL (R$)", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    kcards = [
        ("TOTAL GMV", f"R${kpi['total_gmv_brl']/1e6:.2f}M", f"Freight: R${kpi['total_freight_brl']/1e6:.2f}M", NAVY),
        ("TOTAL ORDERS", f"{int(kpi['total_orders']):,}", f"{int(kpi['unique_buyers']):,} unique buyers", TEAL),
        ("ON-TIME DELIVERY", f"{kpi['on_time_delivery_pct']:.1f}%", f"Avg Delivery: {kpi['avg_delivery_days']:.1f} days", TEAL if kpi['on_time_delivery_pct'] > 85 else AMBER),
        ("AVG REVIEW SCORE", f"{kpi['avg_review_score']:.2f} / 5", "Late orders collapse CSAT", AMBER),
        ("ACTIVE SELLERS", f"{int(kpi['active_sellers']):,}", "Multi-seller marketplace", NAVY),
    ]
    for i, (t, v, s, c) in enumerate(kcards):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    ax1.set_title("Top 10 Product Categories by GMV (R$M)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat_df["category"], cat_df["gmv_brl"] / 1e6, color=NAVY, height=0.6)
    ax1.set_xlim(0, cat_df["gmv_brl"].max() / 1e6 * 1.28)
    for b, (_, r) in zip(b1, cat_df.iterrows()):
        ax1.text(b.get_width() + 0.03, b.get_y() + b.get_height()/2, f"R${r['gmv_brl']/1e6:.2f}M", va="center", fontsize=8.2)

    ax2 = fig.add_subplot(gs[1, 6:])
    ax2.set_title("Top 10 States: GMV (R$M) & On-Time Delivery %", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh(st_df["customer_state"], st_df["gmv_brl"] / 1e6, color=[TEAL if p >= 90 else AMBER for p in st_df["on_time_pct"]], height=0.6)
    ax2.set_xlim(0, st_df["gmv_brl"].max() / 1e6 * 1.32)
    for b, (_, r) in zip(b2, st_df.iterrows()):
        ax2.text(b.get_width() + 0.1, b.get_y() + b.get_height()/2, f"R${r['gmv_brl']/1e6:.2f}M ({r['on_time_pct']:.1f}%)", va="center", fontsize=8)

    ax3 = fig.add_subplot(gs[2, :6])
    ax3.set_title("Delivery Timeliness Impact on Review Score (1–5)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.bar(del_df["delay_bucket"], del_df["avg_review_score"], color=[TEAL, AMBER, CRIMSON][:len(del_df)], width=0.48)
    ax3.set_ylim(0, 5.2); ax3.set_ylabel("Avg Review Score", fontsize=9)
    for b, (_, r) in zip(b3, del_df.iterrows()):
        ax3.text(b.get_x() + b.get_width()/2, r["avg_review_score"] + 0.12, f"{r['avg_review_score']:.2f}★\n(n={int(r['reviewed_orders']):,})", ha="center", fontsize=8.5, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:])
    ax4.set_title("Payment Method Share & Avg Installments", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.barh(pay_df["payment_type"], pay_df["share_pct"], color=NAVY, height=0.52)
    ax4.set_xlim(0, 95); ax4.set_xlabel("Share of Payment Value (%)", fontsize=9)
    for b, (_, r) in zip(b4, pay_df.iterrows()):
        ax4.text(b.get_width() + 1.0, b.get_y() + b.get_height()/2, f"{r['share_pct']:.1f}% ({r['avg_installments']:.1f}x inst.)", va="center", fontsize=8.2)

    fig.savefig(DASH_DIR / "Olist_Marketplace_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Olist KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
