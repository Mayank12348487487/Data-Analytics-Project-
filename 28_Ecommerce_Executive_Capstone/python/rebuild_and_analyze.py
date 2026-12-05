"""Custom Rebuild — Project 10 E-Commerce Executive Capstone."""
import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]; ORIG = ROOT.parent
CLEAN_DIR, QOUT_DIR, IMPORT_DIR, DASH_DIR = ROOT/"data/clean", ROOT/"data/query_outputs", ROOT/"data/powerbi_tableau_import", ROOT/"dashboards"
for d in (CLEAN_DIR, QOUT_DIR, IMPORT_DIR, DASH_DIR): d.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, AMBER, CRIMSON, SLATE = "#0F2942", "#0D9488", "#D97706", "#DC2626", "#64748B"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1", "axes.spines.top": False, "axes.spines.right": False, "axes.facecolor": "#FFFFFF", "figure.facecolor": "#F8FAFC"})


def draw_kpi(ax, t, v, s, c=NAVY):
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.96, 0.90, boxstyle="round,pad=0.02,rounding_size=0.06", facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=1))
    ax.add_patch(FancyBboxPatch((0.02, 0.05), 0.028, 0.90, boxstyle="round,pad=0.0,rounding_size=0.02", facecolor=c, edgecolor=c, lw=0))
    ax.text(0.09, 0.74, t, fontsize=9, fontweight="bold", color="#475569", va="center")
    ax.text(0.09, 0.44, v, fontsize=16, fontweight="bold", color=NAVY, va="center")
    ax.text(0.09, 0.17, s, fontsize=7.8, color=SLATE, va="center")


def main():
    cust = pd.read_csv(ORIG / "customers.csv")
    prod = pd.read_csv(ORIG / "products.csv")
    ords = pd.read_csv(ORIG / "orders.csv")
    items = pd.read_csv(ORIG / "order_items.csv")

    ords["ship_before_order_flag"] = (pd.to_datetime(ords["ship_date"]) < pd.to_datetime(ords["order_date"])).astype(int)
    ords["year_month"] = pd.to_datetime(ords["order_date"]).dt.strftime("%Y-%m")
    cust.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    prod.to_csv(CLEAN_DIR / "products_clean.csv", index=False)
    ords.to_csv(CLEAN_DIR / "orders_clean.csv", index=False)
    items.to_csv(CLEAN_DIR / "order_items_clean.csv", index=False)

    db = ROOT / "data" / "ecommerce_capstone_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    cust.to_sql("customers", con, index=False)
    prod.to_sql("products", con, index=False)
    ords.to_sql("orders", con, index=False)
    items.to_sql("order_items", con, index=False, chunksize=25000)

    res, cur, buf = {}, None, []
    for line in (ROOT / "sql" / "custom_analysis.sql").read_text().splitlines():
        if line.strip().lower().startswith("-- name:"): cur = line.split(":", 1)[1].strip(); continue
        buf.append(line); stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur: qdf = pd.read_sql_query(body, con); res[cur] = qdf; qdf.to_csv(QOUT_DIR / f"{cur}.csv", index=False)
            buf, cur = [], None
    con.close()

    with pd.ExcelWriter(IMPORT_DIR / "Ecommerce_Capstone_Aggregated_BI.xlsx", engine="openpyxl") as w:
        for k, qdf in res.items(): qdf.to_excel(w, sheet_name=k[:31], index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat = res["category_revenue_and_margin"].sort_values("line_revenue_usd")
    ch = res["channel_ltv_performance"].sort_values("total_revenue_usd")
    m_df = ords.groupby("year_month", as_index=False)["total"].sum().sort_values("year_month")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.78, left=0.11, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "E-Commerce Executive Capstone: Revenue, Categories & Acquisition", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, "20,000 Orders | 50,000 Line Items | 5,000 Customers | 1,000 SKUs (Restored Missing SQL/Python/BI)", fontsize=9.2, color="#475569", va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top", bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("ORDER TOTAL REV", f"${kpi['total_order_total_usd']/1e6:.2f}M", f"Line items: ${kpi['total_line_items_usd']/1e6:.2f}M", NAVY),
        ("TOTAL ORDERS", f"{int(kpi['total_orders']):,}", f"AOV: ${kpi['avg_order_total_usd']:.2f}", TEAL),
        ("ACTIVE BUYERS", f"{int(kpi['ordering_customers']):,}", "of 5,000 registered", NAVY),
        ("DELIVERED RATE", f"{kpi['delivered_pct']:.1f}%", "Fulfillment status", TEAL),
        ("TOP CATEGORY", cat.iloc[-1]["category"], f"${cat.iloc[-1]['line_revenue_usd']/1e6:.2f}M line rev", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)
    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Line Revenue ($M) & Est Profit by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b1 = ax1.barh(cat["category"], cat["line_revenue_usd"]/1e6, color=NAVY, height=0.58); ax1.set_xlim(0, cat["line_revenue_usd"].max()/1e6 * 1.35)
    for b, (_, r) in zip(b1, cat.iterrows()): ax1.text(b.get_width() + 0.04, b.get_y() + b.get_height()/2, f"USD {r['line_revenue_usd']/1e6:.2f}M (prof USD {r['est_profit_usd']/1e6:.2f}M)", va="center", fontsize=8)
    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Monthly Order Total Revenue ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax2.plot(range(len(m_df)), m_df["total"]/1e3, marker="o", ms=3.5, lw=2.0, color=TEAL)
    ax2.set_xticks(range(0, len(m_df), 4)); ax2.set_xticklabels(m_df["year_month"].iloc[::4], rotation=30, ha="right", fontsize=8)
    ax2.set_ylabel("Revenue ($K)")
    ax3 = fig.add_subplot(gs[2, :]); ax3.set_title("Acquisition Channel Order Revenue ($M)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b3 = ax3.barh(ch["acquisition_channel"], ch["total_revenue_usd"]/1e6, color=TEAL, height=0.55); ax3.set_xlim(0, ch["total_revenue_usd"].max()/1e6 * 1.25)
    for b, (_, r) in zip(b3, ch.iterrows()): ax3.text(b.get_width() + 0.03, b.get_y() + b.get_height()/2, f"${r['total_revenue_usd']/1e6:.2f}M ({int(r['orders']):,} orders)", va="center", fontsize=8.5)
    fig.savefig(DASH_DIR / "Ecommerce_Capstone_Dashboard_Custom.png", dpi=150); plt.close(fig)
    print("V1P10 KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
