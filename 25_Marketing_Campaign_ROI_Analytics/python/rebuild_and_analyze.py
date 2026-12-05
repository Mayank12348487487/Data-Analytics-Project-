"""Custom Rebuild — Project 07 Marketing Campaign ROI Dashboard."""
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
    df = pd.read_csv(ORIG / "campaign_performance.csv")
    df["clicks_gt_impr_flag"] = (df["clicks"] > df["impressions"]).astype(int)
    df["date_inverted_flag"] = (pd.to_datetime(df["end_date"]) < pd.to_datetime(df["start_date"])).astype(int)
    df.to_csv(CLEAN_DIR / "campaign_performance_clean.csv", index=False)

    con = sqlite3.connect(ROOT / "data" / "marketing_roi_custom.db")
    df.to_sql("campaigns", con, if_exists="replace", index=False)
    res, cur, buf = {}, None, []
    for line in (ROOT / "sql" / "custom_analysis.sql").read_text().splitlines():
        if line.strip().lower().startswith("-- name:"): cur = line.split(":", 1)[1].strip(); continue
        buf.append(line); stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur: qdf = pd.read_sql_query(body, con); res[cur] = qdf; qdf.to_csv(QOUT_DIR / f"{cur}.csv", index=False)
            buf, cur = [], None
    con.close()
    with pd.ExcelWriter(IMPORT_DIR / "Marketing_ROI_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="campaigns", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    ch = res["channel_roi_performance"].sort_values("roas")
    fig = plt.figure(figsize=(15, 8.5), dpi=150)
    gs = gridspec.GridSpec(2, 12, figure=fig, height_ratios=[0.85, 2.4], hspace=0.42, wspace=0.75, left=0.11, right=0.965, top=0.85, bottom=0.09)
    fig.text(0.025, 0.955, "Marketing Campaign ROI & Channel Efficiency", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.920, "100 Campaigns | Restored Missing SQL, Python & BI Layer + Funnel Anomaly Audit", fontsize=9.2, color="#475569", va="top")
    fig.text(0.975, 0.952, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top", bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.015, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    gs_k = gridspec.GridSpecFromSubplotSpec(1, 4, subplot_spec=gs[0, :], wspace=0.15)
    for i, (t, v, s, c) in enumerate([
        ("TOTAL SPEND", f"${kpi['total_spend_usd']/1e6:.2f}M", f"{int(kpi['total_campaigns'])} campaigns", NAVY),
        ("ATTRIBUTED REV", f"${kpi['total_revenue_usd']/1e6:.2f}M", f"Net ROI: {kpi['net_roi_pct']:.1f}%", TEAL),
        ("BLENDED ROAS", f"{kpi['blended_roas']:.2f}x", "Revenue / Ad Spend", TEAL),
        ("BLENDED CPA", f"${kpi['blended_cpa_usd']:.2f}", f"{int(kpi['total_conversions']):,} conversions", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)
    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("Channel ROAS & CPA ($)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b1 = ax1.barh(ch["channel"], ch["roas"], color=TEAL, height=0.55); ax1.set_xlim(0, ch["roas"].max() * 1.38)
    for b, (_, r) in zip(b1, ch.iterrows()): ax1.text(b.get_width() + 0.05, b.get_y() + b.get_height()/2, f"{r['roas']:.2f}x (CPA ${r['cpa_usd']:.1f})", va="center", fontsize=8.2)
    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Channel Revenue vs Spend ($K)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    b2 = ax2.barh(ch["channel"], ch["revenue_usd"]/1e3, color=NAVY, height=0.55); ax2.set_xlim(0, ch["revenue_usd"].max()/1e3 * 1.25)
    for b, v in zip(b2, ch["revenue_usd"]/1e3): ax2.text(v + 8, b.get_y() + b.get_height()/2, f"${v:,.0f}K", va="center", fontsize=8.2)
    fig.savefig(DASH_DIR / "Marketing_ROI_Dashboard_Custom.png", dpi=150); plt.close(fig)
    print("V1P07 KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
