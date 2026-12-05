"""
Custom ETL, SQLite Validation & Executive Dashboard — Blinkit Quick-Commerce
  independently rebuilt from CSVs with attribution).
"""
import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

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


def header_wm(fig, title, sub, pg):
    fig.text(0.025, 0.962, title, fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, sub, fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, pg, fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")


def main():
    tables = {
        "customers": pd.read_csv(ORIG / "Customers.csv"),
        "delivery": pd.read_csv(ORIG / "Delivery.csv"),
        "feedback": pd.read_csv(ORIG / "Feedback.csv"),
        "inventory": pd.read_csv(ORIG / "Inventory.csv"),
        "marketing": pd.read_csv(ORIG / "Marketing.csv"),
        "order_items": pd.read_csv(ORIG / "OrderItems.csv"),
        "orders": pd.read_csv(ORIG / "Orders.csv"),
        "products": pd.read_csv(ORIG / "Products.csv"),
    }
    tables["delivery"]["reasons_if_delayed"] = tables["delivery"]["reasons_if_delayed"].fillna("On Time")
    for name, df in tables.items():
        df.to_csv(CLEAN_DIR / f"{name}_clean.csv", index=False)

    db_path = ROOT / "data" / "blinkit_custom.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    for name, df in tables.items():
        df.to_sql(name, con, index=False)

    res = {}
    cur_name, buf = None, []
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

    # Export clean Excel workbook (skip 75K inventory detail to keep Excel lightweight, include aggregated inventory)
    with pd.ExcelWriter(IMPORT_DIR / "Blinkit_Clean_Model.xlsx", engine="openpyxl") as writer:
        for k in ["orders", "order_items", "products", "customers", "delivery", "feedback", "marketing"]:
            tables[k].to_excel(writer, sheet_name=k, index=False)
        res["inventory_damage_by_category"].to_excel(writer, sheet_name="inventory_summary", index=False)
        res["kpi_executive_summary"].to_excel(writer, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat_df = res["category_profitability"].sort_values("item_revenue_inr", ascending=True)
    del_df = res["delivery_sla_and_csat"]
    mkt_df = res["marketing_channel_roi"].sort_values("channel_roas", ascending=True)
    inv_df = res["inventory_damage_by_category"].sort_values("damage_rate_pct", ascending=True)

    # Render Unified Executive Dashboard
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=1.05, left=0.13, right=0.965, top=0.87, bottom=0.08)
    header_wm(fig, "Blinkit Quick-Commerce: Operations, Margin & Marketing ROI",
              f"{int(kpi['total_orders']):,} Orders | {int(kpi['ordering_customers']):,} Active Buyers (of {int(kpi['registered_customers']):,}) | 268 SKUs",
              "Executive Overview Dashboard")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    kcards = [
        ("TOTAL REVENUE", f"₹{kpi['total_revenue_inr']/1e6:.2f}M", f"AOV: ₹{kpi['avg_order_value_inr']:.0f} / order", NAVY),
        ("ON-TIME DELIVERY", f"{kpi['on_time_delivery_pct']:.1f}%", f"Avg Time: {kpi['avg_delivery_minutes']:.1f} mins", TEAL if kpi['on_time_delivery_pct'] >= 70 else AMBER),
        ("AVG CSAT RATING", f"{kpi['avg_csat_rating']:.2f} / 5", "Across 5,000 order feedbacks", NAVY),
        ("MARKETING ROAS", f"{kpi['blended_roas']:.2f}x", f"Spend: ₹{kpi['total_marketing_spend_inr']/1e6:.2f}M", TEAL),
        ("TOP SHRINKAGE CAT", f"{inv_df.iloc[-1]['damage_rate_pct']:.1f}%", f"{inv_df.iloc[-1]['category']} damage rate", CRIMSON),
    ]
    for i, (t, v, s, c) in enumerate(kcards):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    ax1.set_title("Category Item Revenue (₹ Lakhs) & Avg Margin %", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat_df["category"], cat_df["item_revenue_inr"] / 1e5, color=NAVY, height=0.62)
    ax1.set_xlim(0, cat_df["item_revenue_inr"].max() / 1e5 * 1.32)
    ax1.set_xlabel("Item Revenue (₹ Lakhs)", fontsize=9)
    ax1.grid(axis="x", ls="--", alpha=0.3)
    for b, (_, r) in zip(b1, cat_df.iterrows()):
        ax1.text(b.get_width() + 0.15, b.get_y() + b.get_height()/2, f"₹{r['item_revenue_inr']/1e5:.1f}L ({r['avg_margin_pct']:.0f}%)", va="center", fontsize=7.8)

    ax2 = fig.add_subplot(gs[1, 6:])
    ax2.set_title("Marketing Channel ROAS & CAC (₹)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh(mkt_df["channel"], mkt_df["channel_roas"], color=[TEAL if v >= 2.0 else NAVY for v in mkt_df["channel_roas"]], height=0.55)
    ax2.set_xlim(0, mkt_df["channel_roas"].max() * 1.35)
    ax2.set_xlabel("Return on Ad Spend (ROAS)", fontsize=9)
    ax2.grid(axis="x", ls="--", alpha=0.3)
    for b, (_, r) in zip(b2, mkt_df.iterrows()):
        ax2.text(b.get_width() + 0.04, b.get_y() + b.get_height()/2, f"{r['channel_roas']:.2f}x | CAC ₹{r['cac_inr']:.0f}", va="center", fontsize=8.2, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :6])
    ax3.set_title("Delivery Status Breakdown & Avg CSAT Rating", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ds = tables["delivery"].merge(tables["feedback"][["order_id", "rating"]], on="order_id", how="left").groupby("delivery_status", as_index=False).agg(cnt=("order_id", "count"), csat=("rating", "mean"), mins=("delivery_time_minutes", "mean")).sort_values("cnt", ascending=True)
    b3 = ax3.barh(ds["delivery_status"], ds["cnt"], color=[CRIMSON if "Signif" in s else AMBER if "Slight" in s else TEAL for s in ds["delivery_status"]], height=0.52)
    ax3.set_xlim(0, ds["cnt"].max() * 1.42)
    ax3.set_xlabel("Orders", fontsize=9)
    for b, (_, r) in zip(b3, ds.iterrows()):
        ax3.text(b.get_width() + 50, b.get_y() + b.get_height()/2, f"{int(r['cnt']):,} ({r['csat']:.2f}★ | {r['mins']:.1f}m)", va="center", fontsize=8.2, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:])
    ax4.set_title("Inventory Shrinkage: Damaged Stock Rate % by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.barh(inv_df["category"], inv_df["damage_rate_pct"], color=AMBER, height=0.62)
    ax4.set_xlim(0, inv_df["damage_rate_pct"].max() * 1.28)
    ax4.set_xlabel("Damaged / Stock Received (%)", fontsize=9)
    for b, (_, r) in zip(b4, inv_df.iterrows()):
        ax4.text(b.get_width() + 0.08, b.get_y() + b.get_height()/2, f"{r['damage_rate_pct']:.2f}% ({int(r['total_damaged_units']):,} u)", va="center", fontsize=7.6)

    fig.savefig(DASH_DIR / "Blinkit_Executive_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Blinkit KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
