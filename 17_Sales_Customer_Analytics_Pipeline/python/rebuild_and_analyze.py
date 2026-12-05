"""
Custom ETL & Executive Dashboard — Sales & Customer Analytics Pipeline
Independently rebuilt in CUSTOM_VERSION; reads sheets from existing Excel
model (since raw/processed CSVs were gitignored), exports clean CSVs,
runs SQLite validation, and renders Slate & Teal Executive Dashboard.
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
ORIG_XLSX = ROOT.parent / "excel" / "sales_analysis.xlsx"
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
    xl = pd.ExcelFile(ORIG_XLSX)
    print("Excel sheets:", xl.sheet_names)
    orders = pd.read_excel(ORIG_XLSX, sheet_name="Orders")
    customers = pd.read_excel(ORIG_XLSX, sheet_name="Customers")
    products = pd.read_excel(ORIG_XLSX, sheet_name="Products")

    for df in (orders, customers, products):
        df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    if "order_date" in orders.columns:
        orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce").dt.strftime("%Y-%m-%d")

    orders.to_csv(CLEAN_DIR / "orders_clean.csv", index=False)
    customers.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    products.to_csv(CLEAN_DIR / "products_clean.csv", index=False)

    db = ROOT / "data" / "sales_pipeline_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    orders.to_sql("orders", con, index=False)
    customers.to_sql("customers", con, index=False)
    products.to_sql("products", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Sales_Pipeline_Clean_Model.xlsx", engine="openpyxl") as w:
        orders.to_excel(w, sheet_name="orders", index=False)
        customers.to_excel(w, sheet_name="customers", index=False)
        products.to_excel(w, sheet_name="products", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat = res["category_profitability"].sort_values("revenue_usd")
    oq = res["order_quality_by_category"].sort_values("lost_rate_pct")
    m_df = orders[orders["order_status"] == "Completed"].assign(ym=orders["order_date"].str.slice(0, 7)).groupby("ym", as_index=False)["net_revenue"].sum().sort_values("ym")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.75, left=0.11, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Sales & Customer Analytics Pipeline: Revenue, Margin & Order Quality", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_orders']):,} Total Orders | {int(kpi['completed_orders']):,} Completed | Restored Star-Schema CSVs & SQLite Layer", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Sales Pipeline Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    margin = 100.0 * kpi["net_profit_usd"] / kpi["net_revenue_usd"]
    aov = kpi["net_revenue_usd"] / kpi["completed_orders"]
    for i, (t, v, s, c) in enumerate([
        ("COMPLETED REVENUE", f"${kpi['net_revenue_usd']/1e6:.2f}M", f"AOV: ${aov:,.0f}", NAVY),
        ("NET PROFIT", f"${kpi['net_profit_usd']/1e6:.2f}M", f"Net Margin: {margin:.1f}%", TEAL),
        ("COMPLETED ORDERS", f"{int(kpi['completed_orders']):,}", f"of {int(kpi['total_orders']):,} total", NAVY),
        ("LOST ORDER RATE", f"{kpi['lost_order_pct']:.2f}%", "Cancelled + Returned", CRIMSON),
        ("TOP CATEGORY", cat.iloc[-1]["category"], f"${cat.iloc[-1]['revenue_usd']/1e6:.2f}M rev", TEAL),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Completed Revenue ($M) & Margin by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat["category"], cat["revenue_usd"] / 1e6, color=NAVY, height=0.55)
    ax1.set_xlim(0, cat["revenue_usd"].max() / 1e6 * 1.32); ax1.set_xlabel("Revenue ($ Millions)")
    for b, (_, r) in zip(b1, cat.iterrows()):
        ax1.text(b.get_width() + 0.04, b.get_y() + b.get_height()/2, f"${r['revenue_usd']/1e6:.2f}M ({r['margin_pct']:.1f}%)", va="center", fontsize=8.2)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Monthly Completed Revenue Trend ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.plot(range(len(m_df)), m_df["net_revenue"] / 1e3, marker="o", ms=3.5, lw=2.0, color=TEAL)
    ax2.set_xticks(range(0, len(m_df), 4)); ax2.set_xticklabels(m_df["ym"].iloc[::4], rotation=30, ha="right", fontsize=8)
    ax2.set_ylabel("Revenue ($K)"); ax2.grid(axis="y", ls="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[2, :]); ax3.set_title("Order Quality: Cancelled + Returned Rate % by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(oq["category"], oq["lost_rate_pct"], color=[CRIMSON if p > 13 else AMBER for p in oq["lost_rate_pct"]], height=0.52)
    ax3.set_xlim(0, oq["lost_rate_pct"].max() * 1.25); ax3.set_xlabel("Lost Order Rate (%)")
    for b, (_, r) in zip(b3, oq.iterrows()):
        ax3.text(b.get_width() + 0.2, b.get_y() + b.get_height()/2, f"{r['lost_rate_pct']:.2f}% ({int(r['lost_orders'])}/{int(r['total_orders'])})", va="center", fontsize=8.5)

    fig.savefig(DASH_DIR / "Sales_Pipeline_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Sales Pipeline KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
