"""
Custom ETL, SQLite Analysis & Executive Dashboard — Customer Behavior Trends
Independently rebuilt in CUSTOM_VERSION; removes hardcoded local paths & DB
passwords from original notebook and runs clean SQLite analytics.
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
    df = pd.read_csv(ORIG / "dataset.csv")
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
    df = df.rename(columns={"purchase_amount_(usd)": "purchase_amount"})
    df["review_rating_missing"] = df["review_rating"].isna().astype(int)
    df["review_rating"] = df.groupby("category")["review_rating"].transform(lambda s: s.fillna(s.median()))
    df["age_group"] = pd.qcut(df["age"], q=4, labels=["Young Adult", "Adult", "Middle-aged", "Senior"])
    if (df["discount_applied"] == df["promo_code_used"]).all():
        df = df.drop(columns=["promo_code_used"])
    df.to_csv(CLEAN_DIR / "customer_shopping_clean.csv", index=False)

    db = ROOT / "data" / "customer_behavior_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    df.to_sql("customer_shopping", con, index=False)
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

    with pd.ExcelWriter(IMPORT_DIR / "Customer_Behavior_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="customer_shopping", index=False)
        res["kpi_executive_summary"].to_excel(w, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat_s = df.groupby("category", as_index=False).agg(rev=("purchase_amount", "sum"), avg=("purchase_amount", "mean")).sort_values("rev")
    sea_s = df.groupby("season", as_index=False)["purchase_amount"].sum().sort_values("purchase_amount", ascending=False)
    age_s = df.groupby("age_group", observed=False, as_index=False)["purchase_amount"].sum()
    ship_s = df.groupby("shipping_type", as_index=False)["purchase_amount"].mean().sort_values("purchase_amount")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.72, left=0.11, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Retail Customer Shopping Behavior & Loyalty Analytics", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, "3,900 Transactions | Imputed 37 Category-Median Ratings | Eliminated Redundant Promo Column", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Customer Behavior Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: USD", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("TOTAL REVENUE", f"${kpi['total_revenue_usd']:,.0f}", f"{int(kpi['total_customers']):,} transactions", NAVY),
        ("AVG PURCHASE", f"${kpi['avg_purchase_usd']:.2f}", "Mean basket spend", TEAL),
        ("AVG REVIEW", f"{kpi['avg_review_rating']:.2f} / 5", "37 missing imputed", NAVY),
        ("SUBSCRIPTION RATE", f"{kpi['subscription_rate_pct']:.1f}%", "Subscribers vs non-sub", AMBER),
        ("DISCOUNT USAGE", f"{kpi['discount_usage_pct']:.1f}%", "Promo = Discount (100%)", TEAL),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Revenue by Product Category ($)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat_s["category"], cat_s["rev"] / 1e3, color=NAVY, height=0.55)
    ax1.set_xlim(0, cat_s["rev"].max() / 1e3 * 1.28); ax1.set_xlabel("Revenue ($K)")
    for b, (_, r) in zip(b1, cat_s.iterrows()):
        ax1.text(b.get_width() + 1.5, b.get_y() + b.get_height()/2, f"USD {r['rev']/1e3:.1f}K (avg USD {r['avg']:.1f})", va="center", fontsize=8.2)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Revenue by Season ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.bar(sea_s["season"], sea_s["purchase_amount"] / 1e3, color=[TEAL, NAVY, AMBER, SLATE], width=0.5)
    ax2.set_ylim(0, sea_s["purchase_amount"].max() / 1e3 * 1.22); ax2.set_ylabel("Revenue ($K)")
    for b, v in zip(b2, sea_s["purchase_amount"] / 1e3):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.0, f"${v:.1f}K", ha="center", fontweight="bold", fontsize=8.5)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Avg Spend ($) by Shipping Type", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(ship_s["shipping_type"], ship_s["purchase_amount"], color=TEAL, height=0.55)
    ax3.set_xlim(50, 63); ax3.set_xlabel("Avg Purchase Amount ($)")
    for b, v in zip(b3, ship_s["purchase_amount"]):
        ax3.text(v + 0.15, b.get_y() + b.get_height()/2, f"${v:.2f}", va="center", fontsize=8.2, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("Revenue by Age Quartile ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.bar(age_s["age_group"].astype(str), age_s["purchase_amount"] / 1e3, color=NAVY, width=0.5)
    ax4.set_ylim(0, age_s["purchase_amount"].max() / 1e3 * 1.22); ax4.set_ylabel("Revenue ($K)")
    for b, v in zip(b4, age_s["purchase_amount"] / 1e3):
        ax4.text(b.get_x() + b.get_width()/2, v + 1.0, f"${v:.1f}K", ha="center", fontweight="bold", fontsize=8.5)

    fig.savefig(DASH_DIR / "Customer_Behavior_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Customer Behavior KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
