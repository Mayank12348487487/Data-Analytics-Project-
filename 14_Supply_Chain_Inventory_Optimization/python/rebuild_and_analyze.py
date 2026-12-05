"""
Custom ETL, Bug-Fixed Cleaning & Executive Dashboard — Supply Chain & Inventory
Independently rebuilt in CUSTOM_VERSION; fixes the negative-stock abs() bug
from original Python script so stockout_weeks align with dbt tests.
"""
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ORIG_RAW = ROOT.parent / "python" / "data" / "raw"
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
    prods = pd.read_csv(ORIG_RAW / "products_raw.csv")
    sups = pd.read_csv(ORIG_RAW / "suppliers_raw.csv")
    snaps_raw = pd.read_csv(ORIG_RAW / "inventory_snapshots_raw.csv")
    pos_raw = pd.read_csv(ORIG_RAW / "purchase_orders_raw.csv")

    # Bug-fixed snapshot cleaning: negative sensor readings -> NaN (not abs!)
    snaps = snaps_raw.copy()
    snaps["was_invalid_reading"] = (snaps["stock_on_hand"] < 0).astype(int)
    snaps.loc[snaps["stock_on_hand"] < 0, "stock_on_hand"] = np.nan

    # Unknown supplier -1 row
    sups_clean = pd.concat([sups, pd.DataFrame([{"supplier_id": -1, "supplier_name": "No supplier on record", "region": "Unknown", "nominal_lead_time_days": np.nan}])], ignore_index=True)

    # Deduplicate POs and map null supplier_id to -1
    pos = pos_raw.drop_duplicates(subset=["po_id"], keep="first").copy()
    pos["has_unknown_supplier"] = pos["supplier_id"].isna().astype(int)
    pos["supplier_id"] = pos["supplier_id"].fillna(-1).astype(int)
    pos["actual_lead_days"] = (pd.to_datetime(pos["actual_delivery_date"]) - pd.to_datetime(pos["order_date"])).dt.days
    pos["is_on_time"] = (pd.to_datetime(pos["actual_delivery_date"]) <= pd.to_datetime(pos["expected_delivery_date"])).astype(int)

    prods.to_csv(CLEAN_DIR / "products_clean.csv", index=False)
    sups_clean.to_csv(CLEAN_DIR / "suppliers_clean.csv", index=False)
    snaps.to_csv(CLEAN_DIR / "inventory_snapshots_clean.csv", index=False)
    pos.to_csv(CLEAN_DIR / "purchase_orders_clean.csv", index=False)

    db = ROOT / "data" / "supply_chain_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    snaps_raw.to_sql("raw_snapshots", con, index=False)
    prods.to_sql("clean_products", con, index=False)
    sups_clean.to_sql("clean_suppliers", con, index=False)
    snaps.to_sql("clean_snapshots", con, index=False)
    pos.to_sql("clean_purchase_orders", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Supply_Chain_Clean_Model.xlsx", engine="openpyxl") as w:
        snaps.to_excel(w, sheet_name="inventory_snapshots", index=False)
        pos.to_excel(w, sheet_name="purchase_orders", index=False)
        prods.to_excel(w, sheet_name="products", index=False)
        sups_clean.to_excel(w, sheet_name="suppliers", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    so_top = res["top_stockout_products"].head(10).sort_values("stockout_rate_pct")
    sup_df = res["supplier_scorecard"].sort_values("on_time_pct")
    wk_so = snaps.groupby("snapshot_date", as_index=False)["stockout"].mean().sort_values("snapshot_date")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.78, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Supply Chain Inventory Health, Stockout Risk & Supplier On-Time SLA", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, "80 SKUs | 15 Suppliers | 52 Weekly Snapshots (Fixed Negative-Stock Bug & Preserved Unknown-Supplier POs)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Supply Chain BI Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("LATEST INV VALUE", f"${kpi['latest_inventory_value_usd']/1e3:,.1f}K", f"{int(kpi['total_skus'])} active SKUs", NAVY),
        ("STOCKOUT RATE", f"{kpi['overall_stockout_rate_pct']:.2f}%", "Across 52 weeks", CRIMSON),
        ("SUPPLIER ON-TIME %", f"{kpi['supplier_on_time_pct']:.1f}%", f"Across {int(kpi['total_suppliers'])} suppliers", AMBER),
        ("UNKNOWN SUPPLIER PO", f"{int(kpi['unknown_supplier_pos'])}", "Preserved via -1 key", NAVY),
        ("WORST SUPPLIER", sup_df.iloc[0]["supplier_name"], f"{sup_df.iloc[0]['on_time_pct']:.1f}% on-time", CRIMSON),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Top 10 Stockout-Prone SKUs (% of Weeks)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(so_top["product_name"], so_top["stockout_rate_pct"], color=CRIMSON, height=0.6)
    ax1.set_xlim(0, 42); ax1.set_xlabel("Stockout Rate (%)")
    for b, v in zip(b1, so_top["stockout_rate_pct"]):
        ax1.text(v + 0.5, b.get_y() + b.get_height()/2, f"{v:.1f}%", va="center", fontsize=8)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Supplier On-Time Delivery Performance (%)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh(sup_df["supplier_name"], sup_df["on_time_pct"], color=[CRIMSON if p < 60 else AMBER if p < 80 else TEAL for p in sup_df["on_time_pct"]], height=0.62)
    ax2.set_xlim(0, 110); ax2.set_xlabel("On-Time Delivery (%)")
    for b, v in zip(b2, sup_df["on_time_pct"]):
        ax2.text(v + 1.2, b.get_y() + b.get_height()/2, f"{v:.1f}%", va="center", fontsize=7.6)

    ax3 = fig.add_subplot(gs[2, :]); ax3.set_title("Weekly Fleet Stockout Rate Trend (52 Weeks)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax3.plot(range(len(wk_so)), wk_so["stockout"] * 100, color=NAVY, lw=2.0, marker="o", ms=3.5)
    ax3.set_xticks(range(0, len(wk_so), 4)); ax3.set_xticklabels(wk_so["snapshot_date"].iloc[::4], rotation=25, ha="right", fontsize=8)
    ax3.set_ylabel("Weekly Stockout Rate (%)"); ax3.grid(axis="y", ls="--", alpha=0.35)

    fig.savefig(DASH_DIR / "Supply_Chain_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Supply Chain KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
