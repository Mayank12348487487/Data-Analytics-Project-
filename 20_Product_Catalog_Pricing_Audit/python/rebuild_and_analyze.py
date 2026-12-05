"""Custom Rebuild — Project 02 Product Catalog Cleanup & Pricing Audit."""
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
    df = pd.read_csv(ORIG / "product_catalog.csv")
    df["is_active"] = df["is_active"].astype(bool).astype(int)
    df["margin_usd"] = (df["unit_price"] - df["cost_price"]).round(2)
    df["margin_pct"] = (100.0 * df["margin_usd"] / df["unit_price"]).round(2)
    df.to_csv(CLEAN_DIR / "product_catalog_clean.csv", index=False)

    con = sqlite3.connect(ROOT / "data" / "catalog_custom.db")
    df.to_sql("products", con, if_exists="replace", index=False)
    res, cur, buf = {}, None, []
    for line in (ROOT / "sql" / "custom_analysis.sql").read_text().splitlines():
        if line.strip().lower().startswith("-- name:"): cur = line.split(":", 1)[1].strip(); continue
        buf.append(line); stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur:
                qdf = pd.read_sql_query(body, con); res[cur] = qdf; qdf.to_csv(QOUT_DIR / f"{cur}.csv", index=False)
            buf, cur = [], None
    con.close()
    with pd.ExcelWriter(IMPORT_DIR / "Product_Catalog_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="products", index=False)
        res["category_margin_audit"].to_excel(w, sheet_name="category_summary", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat = res["category_margin_audit"].sort_values("avg_margin_pct")
    fig = plt.figure(figsize=(15, 8.5), dpi=150)
    gs = gridspec.GridSpec(2, 12, figure=fig, height_ratios=[0.85, 2.4], hspace=0.42, wspace=0.75, left=0.11, right=0.965, top=0.85, bottom=0.09)
    fig.text(0.025, 0.955, "Product Catalog Cleanup & Pricing Margin Audit", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.920, "200 SKUs | Restored Missing SQL, Python & BI Layer", fontsize=9.2, color="#475569", va="top")
    fig.text(0.975, 0.952, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top", bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.015, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    gs_k = gridspec.GridSpecFromSubplotSpec(1, 4, subplot_spec=gs[0, :], wspace=0.15)
    for i, (t, v, s, c) in enumerate([
        ("TOTAL SKUS", f"{int(kpi['total_skus'])}", f"{int(kpi['active_skus'])} active", NAVY),
        ("AVG MARGIN %", f"{kpi['avg_gross_margin_pct']:.1f}%", f"Avg price: USD {kpi['avg_unit_price_usd']:.0f}", TEAL),
        ("STOCK RETAIL VALUE", f"${kpi['stock_retail_value_usd']/1e6:.2f}M", f"{int(kpi['total_stock_units']):,} units", NAVY),
        ("PRICING ANOMALIES", f"{int(kpi['negative_margin_skus'])}", f"Zero-stock SKUs: {int(kpi['zero_stock_skus'])}", CRIMSON if kpi['negative_margin_skus'] > 0 else TEAL),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)
    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Avg Gross Margin % by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b1 = ax1.barh(cat["category"], cat["avg_margin_pct"], color=TEAL, height=0.55); ax1.set_xlim(0, cat["avg_margin_pct"].max() * 1.28)
    for b, (_, r) in zip(b1, cat.iterrows()): ax1.text(b.get_width() + 0.5, b.get_y() + b.get_height()/2, f"{r['avg_margin_pct']:.1f}% ({int(r['skus'])} SKUs)", va="center", fontsize=8.2)
    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Stock Units by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b2 = ax2.barh(cat["category"], cat["stock_units"], color=NAVY, height=0.55); ax2.set_xlim(0, cat["stock_units"].max() * 1.25)
    for b, v in zip(b2, cat["stock_units"]): ax2.text(v + 50, b.get_y() + b.get_height()/2, f"{int(v):,}", va="center", fontsize=8.2)
    fig.savefig(DASH_DIR / "Product_Catalog_Dashboard_Custom.png", dpi=150); plt.close(fig)
    print("V1P02 KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
