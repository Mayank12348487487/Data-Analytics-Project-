"""
Custom ETL, SQLite Validation & Executive Dashboard — Zepto India Inventory
Independently rebuilt in CUSTOM_VERSION; converts paise to INR, removes zero-MRP
anomalies, and builds Python EDA + BI export + Executive Dashboard.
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
    df = pd.read_csv(ORIG / "Zepto_Dataset.csv")
    df = df[df["mrp"] > 0].copy()
    df["mrp_inr"] = (df["mrp"] / 100.0).round(2)
    df["discounted_price_inr"] = (df["discountedSellingPrice"] / 100.0).round(2)
    df["out_of_stock"] = df["outOfStock"].astype(str).str.upper().isin(["TRUE", "1"]).astype(int)
    df["weight_tier"] = pd.cut(df["weightInGms"], bins=[-1, 999, 4999, 1e9], labels=["Low (<1kg)", "Medium (1-5kg)", "Bulk (5kg+)"])
    df.to_csv(CLEAN_DIR / "zepto_inventory_clean.csv", index=False)

    db = ROOT / "data" / "zepto_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    df.to_sql("zepto_clean", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Zepto_Inventory_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="zepto_inventory", index=False)
        res["category_inventory_and_discount"].to_excel(w, sheet_name="category_summary", index=False)
        res["kpi_executive_summary"].to_excel(w, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    cat_df = res["category_inventory_and_discount"].sort_values("est_inventory_value_inr")
    wt_df = df.groupby("weight_tier", observed=False, as_index=False).agg(skus=("name", "count"), val=("discounted_price_inr", lambda s: float((s * df.loc[s.index, "availableQuantity"]).sum())))

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.80, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Zepto Quick-Commerce Inventory Valuation, Pricing & Stockout Audit", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_skus']):,} Validated SKUs across {int(kpi['total_categories'])} Categories (Converted Paise -> INR)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Zepto Inventory Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("INVENTORY VALUE", f"₹{kpi['est_inventory_value_inr']/1e5:.2f} L", f"MRP value: ₹{kpi['est_mrp_value_inr']/1e5:.2f} L", NAVY),
        ("TOTAL SKUS", f"{int(kpi['total_skus']):,}", f"{int(kpi['total_categories'])} categories", TEAL),
        ("AVG DISCOUNT", f"{kpi['avg_discount_pct']:.1f}%", "Across catalog SKUs", AMBER),
        ("STOCKOUT RATE", f"{kpi['stockout_sku_pct']:.1f}%", "SKUs out of stock", CRIMSON),
        ("HIGH-MRP STOCKOUTS", f"{int(kpi['high_mrp_stockouts'])}", "Out of stock & MRP > ₹300", CRIMSON),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Estimated Inventory Value by Category (₹ Lakhs)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(cat_df["Category"], cat_df["est_inventory_value_inr"] / 1e5, color=NAVY, height=0.62)
    ax1.set_xlim(0, cat_df["est_inventory_value_inr"].max() / 1e5 * 1.25); ax1.set_xlabel("Inventory Value (₹ Lakhs)")
    for b, v in zip(b1, cat_df["est_inventory_value_inr"] / 1e5):
        ax1.text(v + 0.05, b.get_y() + b.get_height()/2, f"₹{v:.2f}L", va="center", fontsize=7.8)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Stockout Rate % by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    cat_so = cat_df.sort_values("stockout_pct")
    b2 = ax2.barh(cat_so["Category"], cat_so["stockout_pct"], color=[CRIMSON if p >= 15 else AMBER if p >= 10 else TEAL for p in cat_so["stockout_pct"]], height=0.62)
    ax2.set_xlim(0, cat_so["stockout_pct"].max() * 1.25); ax2.set_xlabel("Out of Stock SKUs (%)")
    for b, v in zip(b2, cat_so["stockout_pct"]):
        ax2.text(v + 0.3, b.get_y() + b.get_height()/2, f"{v:.1f}%", va="center", fontsize=7.8)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Average Discount % by Category", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    cat_dc = cat_df.sort_values("avg_discount_pct")
    b3 = ax3.barh(cat_dc["Category"], cat_dc["avg_discount_pct"], color=TEAL, height=0.62)
    ax3.set_xlim(0, cat_dc["avg_discount_pct"].max() * 1.25); ax3.set_xlabel("Avg Discount (%)")
    for b, v in zip(b3, cat_dc["avg_discount_pct"]):
        ax3.text(v + 0.2, b.get_y() + b.get_height()/2, f"{v:.1f}%", va="center", fontsize=7.8)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("SKU & Inventory Value by Pack Weight Tier", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.bar(wt_df["weight_tier"].astype(str), wt_df["val"] / 1e5, color=[TEAL, NAVY, AMBER], width=0.48)
    ax4.set_ylim(0, wt_df["val"].max() / 1e5 * 1.25); ax4.set_ylabel("Inventory Value (₹ Lakhs)")
    for b, (_, r) in zip(b4, wt_df.iterrows()):
        ax4.text(b.get_x() + b.get_width()/2, r["val"]/1e5 + 0.15, f"₹{r['val']/1e5:.2f}L\n({int(r['skus']):,} SKUs)", ha="center", fontweight="bold", fontsize=8.2)

    fig.savefig(DASH_DIR / "Zepto_Inventory_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Zepto KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
