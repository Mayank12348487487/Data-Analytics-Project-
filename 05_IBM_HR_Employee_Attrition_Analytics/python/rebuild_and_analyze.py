"""
Custom ETL, Statistical Testing & Dashboard — IBM HR Employee Attrition
Independently rebuilt in CUSTOM_VERSION; fixes broken hardcoded path and
currency mismatch (USD, not INR) from original repo.
"""
import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT.parent
SQL_PATH = ROOT / "sql" / "custom_analysis.sql"
CLEAN_DIR = ROOT / "data" / "clean"
QOUT_DIR = ROOT / "data" / "query_outputs"
IMPORT_DIR = ROOT / "data" / "powerbi_tableau_import"
DASH_DIR = ROOT / "dashboards"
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
    df = pd.read_csv(ORIG / "HR_Data_cleaned.csv")
    df["Attrition_Flag"] = (df["Attrition"] == "Yes").astype(int)
    df.to_csv(CLEAN_DIR / "hr_employees_clean.csv", index=False)

    db_path = ROOT / "data" / "hr_analytics_custom.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    df.to_sql("hr_employees", con, index=False)
    res, cur_name, buf = {}, None, []
    for line in SQL_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("-- name:"):
            cur_name = line.split(":", 1)[1].strip(); continue
        buf.append(line)
        stmt = "\n".join(buf)
        if sqlite3.complete_statement(stmt) and stmt.strip():
            body = "\n".join(l for l in buf if not l.strip().startswith("--")).strip()
            if body and cur_name:
                qdf = pd.read_sql_query(body, con)
                res[cur_name] = qdf
                qdf.to_csv(QOUT_DIR / f"{cur_name}.csv", index=False)
            buf, cur_name = [], None
    con.close()

    with pd.ExcelWriter(IMPORT_DIR / "HR_Attrition_Clean_Model.xlsx", engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="hr_employees", index=False)
        res["kpi_executive_summary"].to_excel(writer, sheet_name="executive_kpis", index=False)

    # Statistical tests
    chi2_ot, p_ot, _, _ = stats.chi2_contingency(pd.crosstab(df["OverTime"], df["Attrition_Flag"]))
    inc_yes = df.loc[df["Attrition_Flag"] == 1, "MonthlyIncome"]
    inc_no = df.loc[df["Attrition_Flag"] == 0, "MonthlyIncome"]
    mw_u, mw_p = stats.mannwhitneyu(inc_no, inc_yes)
    stats_out = {
        "overtime_chi2": round(float(chi2_ot), 2),
        "overtime_p": float(p_ot),
        "median_income_retained_usd": float(inc_no.median()),
        "median_income_attrited_usd": float(inc_yes.median()),
        "income_mannwhitney_p": float(mw_p),
    }
    (QOUT_DIR / "hr_stat_tests.json").write_text(json.dumps(stats_out, indent=2), encoding="utf-8")

    kpi = res["kpi_executive_summary"].iloc[0]
    role_df = res["attrition_by_job_role"].sort_values("attrition_rate_pct", ascending=True)
    ot_df = res["attrition_by_overtime_and_dept"]
    sal_df = df.groupby("Salary Band", as_index=False).agg(rate=("Attrition_Flag", "mean"), cnt=("Attrition_Flag", "count")).sort_values("rate", ascending=False)

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.70, left=0.125, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "IBM HR Workforce & Attrition Analytics", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"1,470 Employees | OverTime Chi2={chi2_ot:.1f} (p<0.001) | Median Monthly Income: Retained USD {inc_no.median():,.0f} vs Left USD {inc_yes.median():,.0f}", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "HR Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: USD", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    kcards = [
        ("TOTAL HEADCOUNT", f"{int(kpi['total_employees']):,}", f"{int(kpi['active_employees']):,} active | {int(kpi['attrited_employees'])} left", NAVY),
        ("ATTRITION RATE", f"{kpi['attrition_rate_pct']:.2f}%", "Company-wide baseline", CRIMSON),
        ("AVG MONTHLY INCOME", f"${kpi['avg_monthly_income_usd']:,.0f}", f"Median left: ${inc_yes.median():,.0f}", TEAL),
        ("OVERTIME SHARE", f"{kpi['overtime_pct']:.1f}%", "Key burnout driver", AMBER),
        ("AVG TENURE", f"{kpi['avg_tenure_years']:.1f} yrs", f"Avg Age: {kpi['avg_age']:.1f} yrs", NAVY),
    ]
    for i, (t, v, s, c) in enumerate(kcards):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    ax1.set_title("Attrition Rate % by Job Role", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(role_df["JobRole"], role_df["attrition_rate_pct"], color=[CRIMSON if v > 20 else AMBER if v > 15 else TEAL for v in role_df["attrition_rate_pct"]], height=0.6)
    ax1.set_xlim(0, 48)
    ax1.set_xlabel("Attrition Rate (%)", fontsize=9)
    for b, (_, r) in zip(b1, role_df.iterrows()):
        ax1.text(b.get_width() + 0.6, b.get_y() + b.get_height()/2, f"{r['attrition_rate_pct']:.1f}% (n={int(r['employees'])})", va="center", fontsize=8)

    ax2 = fig.add_subplot(gs[1, 6:])
    ax2.set_title("Department x OverTime Attrition Rate (%)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    piv = ot_df.pivot(index="Department", columns="OverTime", values="attrition_rate_pct")
    x = np.arange(len(piv))
    w = 0.35
    b_no = ax2.bar(x - w/2, piv["No"], w, label="No OverTime", color=TEAL)
    b_yes = ax2.bar(x + w/2, piv["Yes"], w, label="Yes OverTime", color=CRIMSON)
    ax2.set_xticks(x); ax2.set_xticklabels(piv.index, fontsize=8.5)
    ax2.set_ylim(0, 46); ax2.set_ylabel("Attrition Rate (%)", fontsize=9)
    ax2.legend(frameon=False, fontsize=8.5)
    for b in list(b_no) + list(b_yes):
        ax2.text(b.get_x() + b.get_width()/2, b.get_height() + 0.8, f"{b.get_height():.1f}%", ha="center", fontsize=8, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :6])
    ax3.set_title("Attrition Rate % by Salary Band", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.bar(sal_df["Salary Band"], sal_df["rate"]*100, color=[CRIMSON, AMBER, TEAL], width=0.48)
    ax3.set_ylim(0, 28); ax3.set_ylabel("Attrition Rate (%)", fontsize=9)
    for b, (_, r) in zip(b3, sal_df.iterrows()):
        ax3.text(b.get_x() + b.get_width()/2, r["rate"]*100 + 0.6, f"{r['rate']*100:.1f}%\n(n={int(r['cnt'])})", ha="center", fontsize=8.5, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:])
    ax4.set_title("Attrition Rate % by Years at Company Band", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    df["tenure_band"] = pd.cut(df["YearsAtCompany"], bins=[-1, 2, 5, 10, 50], labels=["0-2 yrs", "3-5 yrs", "6-10 yrs", "11+ yrs"])
    tb = df.groupby("tenure_band", observed=False).agg(rate=("Attrition_Flag", "mean"), cnt=("Attrition_Flag", "count"))
    b4 = ax4.bar(tb.index.astype(str), tb["rate"]*100, color=[CRIMSON, AMBER, NAVY, TEAL], width=0.5)
    ax4.set_ylim(0, 36); ax4.set_ylabel("Attrition Rate (%)", fontsize=9)
    for b, (_, r) in zip(b4, tb.iterrows()):
        ax4.text(b.get_x() + b.get_width()/2, r["rate"]*100 + 0.6, f"{r['rate']*100:.1f}%\n(n={int(r['cnt'])})", ha="center", fontsize=8.5, fontweight="bold")

    fig.savefig(DASH_DIR / "HR_Attrition_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("HR KPIs:", kpi.to_dict(), stats_out)


if __name__ == "__main__":
    main()
