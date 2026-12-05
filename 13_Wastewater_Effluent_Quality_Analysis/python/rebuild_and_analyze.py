"""
Custom ETL & Executive Dashboard — Wastewater Effluent Quality (UCI Dataset)
Independently rebuilt in CUSTOM_VERSION; reads existing SQLite DB / raw CSV
without imputing missing chemical sensor readings (preserving NULL integrity).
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
ORIG_DB = ROOT.parent / "sql" / "database" / "wastewater.db"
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
    con = sqlite3.connect(ORIG_DB)
    df = pd.read_sql_query("SELECT * FROM plant_readings", con)
    df.to_csv(CLEAN_DIR / "water_treatment_clean.csv", index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Wastewater_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="plant_readings", index=False)
        res["kpi_executive_summary"].to_excel(w, sheet_name="executive_kpis", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    st_df = res["performance_by_plant_status"].sort_values("days")

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.72, left=0.15, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Urban Wastewater Treatment Plant: Effluent Compliance & Removal Efficiency", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, "UCI Sensor Dataset (165 Operational Days) | NULLs Preserved Without Synthetic Imputation", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Process Engineering BI Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate([
        ("DISCHARGE COMPLIANCE", f"{kpi['compliance_rate_pct']:.1f}%", "BOD<=40, COD<=160, SS<=60", TEAL),
        ("GLOBAL BOD REMOVAL", f"{kpi['avg_bod_removal_pct']:.1f}%", f"Effluent avg: {kpi['avg_effluent_bod_mgl']:.1f} mg/L", NAVY),
        ("BIOLOGICAL STAGE", f"{kpi['avg_bio_stage_bod_removal_pct']:.1f}%", f"vs Primary {kpi['avg_primary_bod_removal_pct']:.1f}%", TEAL),
        ("AVG EFFLUENT COD", f"{kpi['avg_effluent_cod_mgl']:.1f} mg/L", "Limit: 160 mg/L", NAVY),
        ("AVG EFFLUENT SS", f"{kpi['avg_effluent_ss_mgl']:.1f} mg/L", "Limit: 60 mg/L", AMBER),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :7]); ax1.set_title("Daily Effluent BOD (mg/L) vs Discharge Limit (40 mg/L)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    valid = df.dropna(subset=["effluent_bod_mgl"])
    ax1.plot(valid["day_id"], valid["effluent_bod_mgl"], color=NAVY, lw=1.5, label="Effluent BOD")
    ax1.axhline(40, color=CRIMSON, ls="--", lw=1.4, label="Regulatory Limit (40 mg/L)")
    ax1.set_xlabel("Operational Day ID"); ax1.set_ylabel("BOD (mg/L)"); ax1.legend(frameon=False, fontsize=8.5)

    ax2 = fig.add_subplot(gs[1, 7:]); ax2.set_title("BOD Removal Efficiency by Treatment Stage (%)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    stages = ["Primary\nSettler", "Biological\nSecondary", "Global\nPlant"]
    svals = [kpi["avg_primary_bod_removal_pct"], kpi["avg_bio_stage_bod_removal_pct"], kpi["avg_bod_removal_pct"]]
    b2 = ax2.bar(stages, svals, color=[AMBER, TEAL, NAVY], width=0.5)
    ax2.set_ylim(0, 108); ax2.set_ylabel("Avg BOD Removal (%)")
    for b, v in zip(b2, svals):
        ax2.text(b.get_x() + b.get_width()/2, v + 1.5, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=9)

    ax3 = fig.add_subplot(gs[2, :6]); ax3.set_title("Operational Days by Plant Status", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(st_df["plant_status"], st_df["days"], color=NAVY, height=0.55)
    ax3.set_xlim(0, st_df["days"].max() * 1.25); ax3.set_xlabel("Days")
    for b, (_, r) in zip(b3, st_df.iterrows()):
        ax3.text(b.get_width() + 1.5, b.get_y() + b.get_height()/2, f"{int(r['days'])}d ({r['avg_bod_removal_pct']:.1f}% BOD rem)", va="center", fontsize=8)

    ax4 = fig.add_subplot(gs[2, 6:]); ax4.set_title("Daily Effluent COD (mg/L) vs Discharge Limit (160 mg/L)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    vcod = df.dropna(subset=["effluent_cod_mgl"])
    ax4.plot(vcod["day_id"], vcod["effluent_cod_mgl"], color=TEAL, lw=1.5, label="Effluent COD")
    ax4.axhline(160, color=CRIMSON, ls="--", lw=1.4, label="Regulatory Limit (160 mg/L)")
    ax4.set_xlabel("Operational Day ID"); ax4.set_ylabel("COD (mg/L)"); ax4.legend(frameon=False, fontsize=8.5)

    fig.savefig(DASH_DIR / "Wastewater_Quality_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Wastewater KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
