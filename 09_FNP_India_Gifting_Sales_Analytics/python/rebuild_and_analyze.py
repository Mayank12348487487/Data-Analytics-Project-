"""
Custom ETL, SQLite Validation & Executive Dashboard — Ferns & Petals (FNP) Sales
Independently rebuilt in CUSTOM_VERSION; fixes missing SQL/Python layer and
cleans multiline addresses in customers.csv.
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
RAW_DIR = ROOT.parent / "Excel FNP Sales Dashboard" / "fnp datasets"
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
    cust = pd.read_csv(RAW_DIR / "customers.csv")
    cust["Address"] = cust["Address"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    prod = pd.read_csv(RAW_DIR / "products.csv").rename(columns={"Price (INR)": "price_inr"})
    ords = pd.read_csv(RAW_DIR / "orders.csv")
    od = pd.to_datetime(ords["Order_Date"], dayfirst=True, errors="coerce")
    dd = pd.to_datetime(ords["Delivery_Date"], dayfirst=True, errors="coerce")
    ords["delivery_days"] = (dd - od).dt.days
    ords["order_month"] = od.dt.strftime("%Y-%m")

    cust.to_csv(CLEAN_DIR / "customers_clean.csv", index=False)
    prod.to_csv(CLEAN_DIR / "products_clean.csv", index=False)
    ords.to_csv(CLEAN_DIR / "orders_clean.csv", index=False)

    db = ROOT / "data" / "fnp_sales_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    cust.to_sql("customers", con, index=False)
    prod.to_sql("products", con, index=False)
    ords.to_sql("orders", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "FNP_Sales_Clean_Model.xlsx", engine="openpyxl") as w:
        ords.to_excel(w, sheet_name="orders", index=False)
        cust.to_excel(w, sheet_name="customers", index=False)
        prod.to_excel(w, sheet_name="products", index=False)
        res["kpi_executive_summary"].to_excel(w, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    occ = res["revenue_by_occasion"].sort_values("revenue_inr")
    cat = res["revenue_by_category"].sort_values("revenue_inr")
    city = res["top_cities"].head(8).sort_values("revenue_inr")
    m_rev = ords.merge(prod[["Product_ID", "price_inr"]], on="Product_ID").assign(rev=lambda x: x["Quantity"] * x["price_inr"]).groupby("order_month", as_index=False)["rev"].sum().sort_values("order_month")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.75, left=0.125, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Ferns & Petals (FNP) Gifting Sales & Delivery SLA Analytics", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_orders']):,} Orders | {int(kpi['active_customers'])} Customers | 70 Gifting SKUs (Cleaned Multiline Addresses)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "FNP Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("TOTAL REVENUE", f"₹{kpi['total_revenue_inr']/1e5:.2f} L", f"₹{kpi['total_revenue_inr']:,.0f}", NAVY),
        ("TOTAL ORDERS", f"{int(kpi['total_orders']):,}", f"{int(kpi['total_units_sold']):,} units sold", TEAL),
        ("AVG ORDER VALUE", f"₹{kpi['avg_order_value_inr']:,.0f}", "Per gifting order", NAVY),
        ("AVG DELIVERY TIME", f"{kpi['avg_delivery_days']:.2f} days", "Order to delivery SLA", AMBER),
        ("TOP OCCASION", occ.iloc[-1]["Occasion"], f"₹{occ.iloc[-1]['revenue_inr']/1e5:.2f} L ({occ.iloc[-1]['revenue_share_pct']:.1f}%)", TEAL),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Revenue by Gifting Occasion (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(occ["Occasion"], occ["revenue_inr"] / 1e5, color=NAVY, height=0.55)
    ax1.set_xlim(0, occ["revenue_inr"].max() / 1e5 * 1.32); ax1.set_xlabel("Revenue (₹ Lakhs)")
    for b, (_, r) in zip(b1, occ.iterrows()):
        ax1.text(b.get_width() + 0.15, b.get_y() + b.get_height()/2, f"₹{r['revenue_inr']/1e5:.2f}L ({r['revenue_share_pct']:.1f}%)", va="center", fontsize=8.2)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Monthly Revenue Trend (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.plot(range(len(m_rev)), m_rev["rev"] / 1e5, marker="o", lw=2.2, color=TEAL)
    ax2.set_xticks(range(len(m_rev))); ax2.set_xticklabels(m_rev["order_month"], rotation=35, ha="right", fontsize=7.5)
    ax2.set_ylabel("Revenue (₹ Lakhs)"); ax2.grid(axis="y", ls="--", alpha=0.35)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Revenue by Product Category (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(cat["Category"], cat["revenue_inr"] / 1e5, color=TEAL, height=0.55)
    ax3.set_xlim(0, cat["revenue_inr"].max() / 1e5 * 1.25); ax3.set_xlabel("Revenue (₹ Lakhs)")
    for b, v in zip(b3, cat["revenue_inr"] / 1e5):
        ax3.text(v + 0.15, b.get_y() + b.get_height()/2, f"₹{v:.2f}L", va="center", fontsize=8.2, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("Top Cities by Gifting Revenue (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.barh(city["City"], city["revenue_inr"] / 1e5, color=AMBER, height=0.55)
    ax4.set_xlim(0, city["revenue_inr"].max() / 1e5 * 1.28); ax4.set_xlabel("Revenue (₹ Lakhs)")
    for b, (_, r) in zip(b4, city.iterrows()):
        ax4.text(b.get_width() + 0.1, b.get_y() + b.get_height()/2, f"₹{r['revenue_inr']/1e5:.2f}L ({r['avg_delivery_days']:.1f}d)", va="center", fontsize=8)

    fig.savefig(DASH_DIR / "FNP_Sales_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("FNP KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
