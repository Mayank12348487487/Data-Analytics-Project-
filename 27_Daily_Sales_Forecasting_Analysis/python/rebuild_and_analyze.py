"""Custom Rebuild — Project 09 Sales Forecasting & Time-Series Trend Analysis."""
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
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
    df = pd.read_csv(ORIG / "daily_sales.csv")
    df["ma_7d"] = df["daily_sales"].rolling(7).mean().round(2)
    df["ma_30d"] = df["daily_sales"].rolling(30).mean().round(2)
    df["year_month"] = df["date"].str.slice(0, 7)
    df.to_csv(CLEAN_DIR / "daily_sales_clean.csv", index=False)

    con = sqlite3.connect(ROOT / "data" / "forecasting_custom.db")
    df.to_sql("daily_sales", con, if_exists="replace", index=False)
    kpi = pd.read_sql_query("SELECT * FROM (SELECT COUNT(*) AS total_days, ROUND(SUM(daily_sales), 2) AS total_sales_usd, ROUND(AVG(daily_sales), 2) AS avg_daily_sales_usd, ROUND(AVG(CASE WHEN promo_active = 1 THEN daily_sales END), 2) AS avg_promo_sales_usd, ROUND(AVG(CASE WHEN promo_active = 0 THEN daily_sales END), 2) AS avg_nonpromo_sales_usd, ROUND(AVG(CASE WHEN is_weekend = 1 THEN daily_sales END), 2) AS avg_weekend_sales_usd, ROUND(AVG(CASE WHEN is_weekend = 0 THEN daily_sales END), 2) AS avg_weekday_sales_usd FROM daily_sales)", con)
    kpi.to_csv(QOUT_DIR / "kpi_executive_summary.csv", index=False)
    con.close()

    m = df.groupby("year_month", as_index=False)["daily_sales"].sum().sort_values("year_month")
    m["t"] = np.arange(len(m)); m["mo"] = m["year_month"].str[-2:].astype(int)
    tr, te = m.iloc[:-6], m.iloc[-6:]
    lr = LinearRegression().fit(tr[["t"]], tr["daily_sales"])
    seas = (tr["daily_sales"] / lr.predict(tr[["t"]])).groupby(tr["mo"]).mean()
    pred = lr.predict(te[["t"]]) * seas.reindex(te["mo"]).values
    mape = float(np.mean(np.abs(pred - te["daily_sales"].values) / te["daily_sales"].values) * 100)

    with pd.ExcelWriter(IMPORT_DIR / "Sales_Forecasting_Clean_Model.xlsx", engine="openpyxl") as w:
        df.to_excel(w, sheet_name="daily_sales", index=False)
        m.to_excel(w, sheet_name="monthly_sales", index=False)

    k = kpi.iloc[0]
    promo_lift = 100.0 * (k["avg_promo_sales_usd"] / k["avg_nonpromo_sales_usd"] - 1)
    fig = plt.figure(figsize=(15, 8.5), dpi=150)
    gs = gridspec.GridSpec(2, 12, figure=fig, height_ratios=[0.85, 2.4], hspace=0.42, wspace=0.75, left=0.09, right=0.965, top=0.85, bottom=0.09)
    fig.text(0.025, 0.955, "Daily Sales Time-Series, Promo Lift & Hold-Out Forecast", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.920, f"{int(k['total_days']):,} Days (2022–2024) | 6-Month Hold-Out MAPE: {mape:.2f}%", fontsize=9.2, color="#475569", va="top")
    fig.text(0.975, 0.952, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top", bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.015, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    gs_k = gridspec.GridSpecFromSubplotSpec(1, 4, subplot_spec=gs[0, :], wspace=0.15)
    for i, (t, v, s, c) in enumerate([
        ("3-YEAR SALES", f"${k['total_sales_usd']/1e6:.2f}M", f"Avg/day: ${k['avg_daily_sales_usd']:,.0f}", NAVY),
        ("PROMO LIFT", f"{promo_lift:+.1f}%", f"Promo ${k['avg_promo_sales_usd']:,.0f} vs ${k['avg_nonpromo_sales_usd']:,.0f}", TEAL),
        ("WEEKEND VS WEEKDAY", f"${k['avg_weekend_sales_usd']:,.0f}", f"vs Weekday ${k['avg_weekday_sales_usd']:,.0f}", AMBER),
        ("HOLDOUT MAPE (6M)", f"{mape:.2f}%", "Seasonal-trend benchmark", NAVY),
    ]):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)
    ax1 = fig.add_subplot(gs[1, :]); ax1.set_title("Monthly Sales Trend ($M) & 6-Month Hold-Out Validation", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax1.plot(range(len(m)), m["daily_sales"]/1e6, marker="o", lw=2.2, color=NAVY, label="Actual Monthly Sales")
    ax1.plot(range(len(tr), len(m)), pred/1e6, marker="s", lw=2.2, ls="--", color=AMBER, label=f"Hold-Out Forecast (MAPE {mape:.1f}%)")
    ax1.set_xticks(range(0, len(m), 3)); ax1.set_xticklabels(m["year_month"].iloc[::3], rotation=30, ha="right", fontsize=8)
    ax1.set_ylabel("Monthly Sales ($M)"); ax1.legend(frameon=False)
    fig.savefig(DASH_DIR / "Sales_Forecasting_Dashboard_Custom.png", dpi=150); plt.close(fig)
    print("V1P09 KPIs:", k.to_dict(), "mape:", round(mape, 2))


if __name__ == "__main__":
    main()
