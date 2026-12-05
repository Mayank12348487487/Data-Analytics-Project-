"""
Custom ETL, SQLite Analysis & Executive Dashboard — Industrial OEE & Cost
Independently rebuilt in CUSTOM_VERSION; fixes hardcoded PBIP DataFolder path
and constructs unified SQLite + BI + Slate & Teal Executive Dashboard.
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
ORIG_PROC = ROOT.parent / "python" / "data" / "processed"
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
    lines = pd.read_csv(ORIG_PROC / "lines_clean.csv")
    plog = pd.read_csv(ORIG_PROC / "production_log_clean.csv")
    mcost = pd.read_csv(ORIG_PROC / "monthly_costs_clean.csv")
    lines.to_csv(CLEAN_DIR / "lines_clean.csv", index=False)
    plog.to_csv(CLEAN_DIR / "production_log_clean.csv", index=False)
    mcost.to_csv(CLEAN_DIR / "monthly_costs_clean.csv", index=False)

    db = ROOT / "data" / "operations_custom.db"
    if db.exists(): db.unlink()
    con = sqlite3.connect(db)
    lines.to_sql("lines", con, index=False)
    plog.to_sql("production_log", con, index=False)
    mcost.to_sql("monthly_costs", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Industry_Operations_Clean_Model.xlsx", engine="openpyxl") as w:
        lines.to_excel(w, sheet_name="lines", index=False)
        plog.to_excel(w, sheet_name="production_log", index=False)
        mcost.to_excel(w, sheet_name="monthly_costs", index=False)

    oee = res["kpi_oee_by_line"]
    dt = res["downtime_by_reason"].sort_values("total_downtime_mins")
    cost = res["cost_by_category_and_unit"].sort_values("total_cost_usd")
    tot_cost = float(cost["total_cost_usd"].sum())
    tot_units = int(oee["total_units"].sum())
    cpu = tot_cost / tot_units
    worst = oee.iloc[0]
    best = oee.iloc[-1]

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.78, left=0.12, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Industrial Plant Operations: OEE Breakdown & Unit Cost Analytics", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"6 Production Lines | {len(plog):,} Daily Production Logs | Target OEE Benchmark: 85.0%", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Operations & Cost Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("PLANT TOTAL COST", f"${tot_cost/1e6:.2f}M", f"Cost/Unit: ${cpu:.2f}", NAVY),
        ("TOTAL PRODUCTION", f"{tot_units/1e3:,.1f}K", "Gross units across 6 lines", TEAL),
        ("WORST LINE OEE", f"{worst['oee_pct']:.1f}%", f"{worst['line_name']} (Avail {worst['availability_pct']:.1f}%)", CRIMSON),
        ("BEST LINE OEE", f"{best['oee_pct']:.1f}%", f"{best['line_name']} (Exceeds 85% target)", TEAL),
        ("TOP COST DRIVER", cost.iloc[-1]["cost_type"], f"{cost.iloc[-1]['cost_share_pct']:.1f}% of total cost", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6]); ax1.set_title("OEE % by Production Line (vs 85% Target)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(oee["line_name"] + " (" + oee["area"] + ")", oee["oee_pct"], color=[CRIMSON if v < 78 else AMBER if v < 85 else TEAL for v in oee["oee_pct"]], height=0.55)
    ax1.axvline(85, color=NAVY, ls="--", lw=1.3, label="85% Target")
    ax1.set_xlim(0, 102); ax1.set_xlabel("OEE (%)"); ax1.legend(frameon=False, loc="lower right")
    for b, v in zip(b1, oee["oee_pct"]):
        ax1.text(v + 0.8, b.get_y() + b.get_height()/2, f"{v:.1f}%", va="center", fontweight="bold", fontsize=8.5)

    ax2 = fig.add_subplot(gs[1, 6:]); ax2.set_title("Downtime Minutes by Root Cause", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh(dt["downtime_reason"], dt["total_downtime_mins"] / 1e3, color=AMBER, height=0.55)
    ax2.set_xlim(0, dt["total_downtime_mins"].max() / 1e3 * 1.32); ax2.set_xlabel("Downtime (Thousands of Minutes)")
    for b, (_, r) in zip(b2, dt.iterrows()):
        ax2.text(b.get_width() + 0.6, b.get_y() + b.get_height()/2, f"{r['total_downtime_mins']/1e3:.1f}K ({r['downtime_share_pct']:.1f}%)", va="center", fontsize=8.2)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Cost Mix Breakdown ($ Millions)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(cost["cost_type"], cost["total_cost_usd"] / 1e6, color=NAVY, height=0.55)
    ax3.set_xlim(0, cost["total_cost_usd"].max() / 1e6 * 1.32); ax3.set_xlabel("Cost ($ Millions)")
    for b, (_, r) in zip(b3, cost.iterrows()):
        ax3.text(b.get_width() + 0.05, b.get_y() + b.get_height()/2, f"${r['total_cost_usd']/1e6:.2f}M ({r['cost_share_pct']:.1f}%)", va="center", fontsize=8.2)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("OEE Component Comparison: Availability, Performance, Quality", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    x = range(len(oee))
    ax4.plot(x, oee["availability_pct"], marker="o", lw=2, color=CRIMSON, label="Availability %")
    ax4.plot(x, oee["performance_pct"], marker="s", lw=2, color=NAVY, label="Performance %")
    ax4.plot(x, oee["quality_pct"], marker="^", lw=2, color=TEAL, label="Quality %")
    ax4.set_xticks(list(x)); ax4.set_xticklabels(oee["line_name"], fontsize=8.5)
    ax4.set_ylim(75, 102); ax4.set_ylabel("Component (%)"); ax4.legend(frameon=False, fontsize=8.2)

    fig.savefig(DASH_DIR / "Industry_Operations_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Operations KPIs:", {"tot_cost": tot_cost, "tot_units": tot_units, "cpu": round(cpu, 2), "worst_oee": float(worst["oee_pct"]), "best_oee": float(best["oee_pct"])})


if __name__ == "__main__":
    main()
