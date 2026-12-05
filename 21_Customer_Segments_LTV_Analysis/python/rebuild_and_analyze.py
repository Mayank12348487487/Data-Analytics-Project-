"""Custom Rebuild — Project 03 Customer Analysis: Segments & Retention."""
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
    df = pd.read_csv(ORIG / "customer_list.csv")
    df.to_csv(CLEAN_DIR / "customer_list_clean.csv", index=False)
    con = sqlite3.connect(ROOT / "data" / "cust_analysis_custom.db")
    df.to_sql("customers", con, if_exists="replace", index=False)
    res, cur, buf = {}, None, []
    for line in (ROOT / "sql" / "custom_analysis.sql").read_text().splitlines():
        if line.strip().lower().startswith("-- name:"): cur = line.split(":", 1)[1].strip(); continue
        buf.append(line); stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur: qdf = pd.read_sql_query(body, con); res[cur] = qdf; qdf.to_csv(QOUT_DIR / f"{cur}.csv", index=False)
            buf, cur = [], None
    con.close()
    with pd.ExcelWriter(IMPORT_DIR / "Customer_Analysis_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="customers", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    seg = res["segment_summary"].sort_values("total_spent_usd")
    ctry = res["country_summary"].sort_values("total_spent_usd")
    fig = plt.figure(figsize=(15, 8.5), dpi=150)
    gs = gridspec.GridSpec(2, 12, figure=fig, height_ratios=[0.85, 2.4], hspace=0.42, wspace=0.75, left=0.11, right=0.965, top=0.85, bottom=0.09)
    fig.text(0.025, 0.955, "Customer Segments, LTV & Country Distribution", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.920, "500 Customers | Restored Missing SQL, Python & BI Layer", fontsize=9.2, color="#475569", va="top")
    fig.text(0.975, 0.952, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top", bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.015, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    gs_k = gridspec.GridSpecFromSubplotSpec(1, 4, subplot_spec=gs[0, :], wspace=0.15)
    for i, (t, v, s, c) in enumerate([
        ("CUSTOMERS", f"{int(kpi['total_customers'])}", f"{int(kpi['countries'])} countries", NAVY),
        ("TOTAL SPEND", f"${kpi['total_spent_usd']/1e6:.2f}M", f"{int(kpi['total_orders']):,} total orders", TEAL),
        ("AVG LTV", f"${kpi['avg_ltv_usd']:,.0f}", "Per customer", NAVY),
        ("AVG LOYALTY PTS", f"{int(kpi['avg_loyalty_points']):,}", "Reward engagement", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)
    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Total Spend by Customer Segment ($M)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b1 = ax1.barh(seg["segment"], seg["total_spent_usd"]/1e6, color=NAVY, height=0.5); ax1.set_xlim(0, seg["total_spent_usd"].max()/1e6 * 1.35)
    for b, (_, r) in zip(b1, seg.iterrows()): ax1.text(b.get_width() + 0.02, b.get_y() + b.get_height()/2, f"${r['total_spent_usd']/1e6:.2f}M ({int(r['customers'])} cust)", va="center", fontsize=8.2)
    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Total Spend by Country ($M)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b2 = ax2.barh(ctry["country"], ctry["total_spent_usd"]/1e6, color=TEAL, height=0.55); ax2.set_xlim(0, ctry["total_spent_usd"].max()/1e6 * 1.25)
    for b, v in zip(b2, ctry["total_spent_usd"]/1e6): ax2.text(v + 0.01, b.get_y() + b.get_height()/2, f"${v:.2f}M", va="center", fontsize=8.2)
    fig.savefig(DASH_DIR / "Customer_Analysis_Dashboard_Custom.png", dpi=150); plt.close(fig)
    print("V1P03 KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
