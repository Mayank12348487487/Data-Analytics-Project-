"""
Custom Python EDA, Statistical Testing, Simulation & Executive Dashboard Renderer
Independently built for MY DATA ANALYTICS PORTFOLIO.

Outputs:
  - dashboards/Page1_Executive_Performance_Dashboard.png
  - dashboards/Page2_Discount_Leakage_and_Profitability_Dashboard.png
  - dashboards/Page3_Customer_RFM_and_Retention_Dashboard.png
  - data/query_outputs/python_statistical_summary.json
  - data/query_outputs/custom_insights_verified.txt
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
from scipy import stats
from sklearn.linear_model import LinearRegression

CUSTOM_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = CUSTOM_ROOT / "data" / "clean"
QOUT_DIR = CUSTOM_ROOT / "data" / "query_outputs"
DASH_DIR = CUSTOM_ROOT / "dashboards"
DASH_DIR.mkdir(parents=True, exist_ok=True)

# Consistent Executive Slate & Teal Theme
NAVY = "#0F2942"
TEAL = "#0D9488"
AMBER = "#D97706"
CRIMSON = "#DC2626"
SLATE = "#64748B"
BG_CANVAS = "#F8FAFC"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#CBD5E1"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#475569"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": CARD_BORDER,
    "axes.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.facecolor": CARD_BG,
    "figure.facecolor": BG_CANVAS,
})


def draw_kpi_card(ax, title: str, value: str, subtitle: str, accent: str = NAVY):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    card = FancyBboxPatch(
        (0.02, 0.05), 0.96, 0.90,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor=CARD_BG, edgecolor=CARD_BORDER, linewidth=1.0
    )
    ax.add_patch(card)
    bar = FancyBboxPatch(
        (0.02, 0.05), 0.028, 0.90,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        facecolor=accent, edgecolor=accent, linewidth=0
    )
    ax.add_patch(bar)
    ax.text(0.09, 0.74, title, fontsize=9.5, fontweight="bold", color=TEXT_MUTED, va="center")
    ax.text(0.09, 0.44, value, fontsize=17, fontweight="bold", color=NAVY, va="center")
    ax.text(0.09, 0.17, subtitle, fontsize=8.2, color=SLATE, va="center")


def add_header_and_watermark(fig, title: str, subtitle: str, page_label: str):
    fig.text(0.025, 0.962, title, fontsize=16, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, subtitle, fontsize=9.5, color=TEXT_MUTED, va="top")
    # Required personal watermark in top-right badge and subtle footer
    fig.text(
        0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO",
        fontsize=9.5, fontweight="bold", color="#FFFFFF", ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.38", facecolor=NAVY, edgecolor=TEAL, linewidth=1.2)
    )
    fig.text(
        0.975, 0.928, page_label,
        fontsize=8.5, color=SLATE, ha="right", va="top"
    )
    fig.text(
        0.025, 0.012,
        "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: INR",
        fontsize=8, color=SLATE, va="bottom"
    )
    fig.text(
        0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO",
        fontsize=8.5, fontweight="bold", color=SLATE, ha="right", va="bottom", alpha=0.85
    )


def style_card_axes(ax, title: str):
    ax.set_facecolor(CARD_BG)
    ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=10)
    ax.tick_params(colors=TEXT_DARK, labelsize=8.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color=CARD_BORDER)


def main():
    fact = pd.read_csv(CLEAN_DIR / "fact_sales.csv", parse_dates=["order_date"])
    dim_cust = pd.read_csv(CLEAN_DIR / "dim_customer.csv")
    dim_prod = pd.read_csv(CLEAN_DIR / "dim_product.csv")
    dim_date = pd.read_csv(CLEAN_DIR / "dim_date.csv", parse_dates=["date_key"])
    rfm = pd.read_csv(CLEAN_DIR / "customer_rfm_clv.csv")

    df = (
        fact.merge(dim_cust[["customer_id", "segment", "region", "city"]], on="customer_id", how="left")
            .merge(dim_prod[["product_id", "product_name", "category", "sub_category", "price_tier"]], on="product_id", how="left")
            .merge(dim_date[["date_key", "calendar_year", "year_month", "fy_india", "fy_quarter", "is_festive_q4"]],
                   left_on="order_date", right_on="date_key", how="left")
    )

    # ---- 1. Statistical Hypothesis Tests ----
    bands = [g["line_margin_pct"].values for _, g in df.groupby("discount_band")]
    kw_stat, kw_p = stats.kruskal(*bands)

    safe_margins = df.loc[df["discount_rate"] <= 0.10, "line_margin_pct"].values
    erosive_margins = df.loc[df["discount_rate"] > 0.10, "line_margin_pct"].values
    mw_u, mw_p = stats.mannwhitneyu(safe_margins, erosive_margins, alternative="greater")
    # Rank-biserial correlation effect size: r = 1 - 2U / (n1*n2)
    n1, n2 = len(safe_margins), len(erosive_margins)
    rank_biserial = float((2 * mw_u) / (n1 * n2) - 1)

    spear_r, spear_p = stats.spearmanr(df["discount_rate"], df["line_margin_pct"])

    ct_loss_disc = pd.crosstab(df["discount_rate"] > 0.10, df["is_loss_making"])
    chi2_disc, chi2_disc_p, _, _ = stats.chi2_contingency(ct_loss_disc)

    # ---- 2. What-If Discount Governance Scenarios ----
    actual_profit = float(df["net_profit"].sum())
    actual_rev = float(df["net_revenue"].sum())

    # Scenario A: Cap at 10% (0% volume loss)
    d10 = df["discount_rate"].clip(upper=0.10)
    rev_a = df["gross_revenue"] * (1 - d10)
    prof_a = float((rev_a - df["total_cost"]).sum())

    # Scenario B: Cap at 10% with conservative 10% volume drop on >10% discounted lines
    vol_mult_b = np.where(df["discount_rate"] > 0.10, 0.90, 1.00)
    prof_b = float(((rev_a - df["total_cost"]) * vol_mult_b).sum())

    # Scenario C: Cap at 15% (0% volume loss)
    d15 = df["discount_rate"].clip(upper=0.15)
    prof_c = float((df["gross_revenue"] * (1 - d15) - df["total_cost"]).sum())

    # ---- 3. Monthly Time Series + 6-Month Hold-Out Forecast ----
    monthly = df.groupby("year_month", as_index=False).agg(
        net_revenue=("net_revenue", "sum"),
        net_profit=("net_profit", "sum"),
        orders=("order_id", "nunique")
    ).sort_values("year_month").reset_index(drop=True)
    monthly["t"] = np.arange(len(monthly))
    monthly["month_num"] = monthly["year_month"].str[-2:].astype(int)
    monthly["margin_pct"] = 100 * monthly["net_profit"] / monthly["net_revenue"]

    def seasonal_trend_fc(train_df, target_t, target_m):
        lr = LinearRegression().fit(train_df[["t"]], train_df["net_revenue"])
        detrended = train_df["net_revenue"] / lr.predict(train_df[["t"]])
        seas_idx = detrended.groupby(train_df["month_num"]).mean()
        return lr.predict(pd.DataFrame({"t": list(target_t)})) * seas_idx.reindex(target_m).values

    train_m, test_m = monthly.iloc[:-6], monthly.iloc[-6:]
    holdout_pred = seasonal_trend_fc(train_m, test_m["t"], test_m["month_num"])
    holdout_mape = float(np.mean(np.abs(holdout_pred - test_m["net_revenue"].values) / test_m["net_revenue"].values) * 100)
    holdout_rmse = float(np.sqrt(np.mean((holdout_pred - test_m["net_revenue"].values) ** 2)))

    q1_2025_t = [len(monthly), len(monthly) + 1, len(monthly) + 2]
    q1_2025_m = [1, 2, 3]
    q1_2025_fc = seasonal_trend_fc(monthly, q1_2025_t, q1_2025_m)

    # ---- 4. Verify Laptop + Accessory Bundle Breakdown ----
    order_sub = df.groupby("order_id").agg(
        has_laptop=("sub_category", lambda s: int("Laptops" in set(s))),
        has_acc=("sub_category", lambda s: int("Accessories" in set(s))),
        avg_disc=("discount_rate", "mean"),
        net_rev=("net_revenue", "sum"),
        net_prof=("net_profit", "sum")
    )
    bundle_stats = order_sub[order_sub["has_laptop"] == 1].groupby("has_acc").agg(
        orders=("net_rev", "count"),
        avg_disc_pct=("avg_disc", lambda x: float(x.mean() * 100)),
        avg_rev=("net_rev", "mean"),
        avg_prof=("net_prof", "mean"),
    )

    # Save verified JSON summary
    summary = {
        "gross_revenue_inr": round(float(df["gross_revenue"].sum()), 2),
        "discount_leakage_inr": round(float(df["discount_amount"].sum()), 2),
        "net_revenue_inr": round(actual_rev, 2),
        "net_profit_inr": round(actual_profit, 2),
        "net_margin_pct": round(100 * actual_profit / actual_rev, 2),
        "spearman_discount_margin_r": round(float(spear_r), 4),
        "spearman_p_value": float(spear_p),
        "kruskal_wallis_h": round(float(kw_stat), 2),
        "kruskal_wallis_p": float(kw_p),
        "mann_whitney_rank_biserial_r": round(rank_biserial, 4),
        "chi2_loss_vs_over10pct": round(float(chi2_disc), 2),
        "scenario_a_cap10_profit_inr": round(prof_a, 2),
        "scenario_a_uplift_pct": round((prof_a / actual_profit - 1) * 100, 2),
        "scenario_b_cap10_elastic_profit_inr": round(prof_b, 2),
        "scenario_b_uplift_pct": round((prof_b / actual_profit - 1) * 100, 2),
        "scenario_c_cap15_profit_inr": round(prof_c, 2),
        "scenario_c_uplift_pct": round((prof_c / actual_profit - 1) * 100, 2),
        "holdout_6m_mape_pct": round(holdout_mape, 2),
        "holdout_6m_rmse_inr": round(holdout_rmse, 2),
        "q1_2025_forecast_inr": {
            "2025-01": round(float(q1_2025_fc[0]), 0),
            "2025-02": round(float(q1_2025_fc[1]), 0),
            "2025-03": round(float(q1_2025_fc[2]), 0),
        },
        "laptop_orders_total": int(order_sub["has_laptop"].sum()),
        "laptop_with_accessory_orders": int(bundle_stats.loc[1, "orders"]),
        "laptop_attach_rate_pct": round(100 * float(bundle_stats.loc[1, "orders"]) / float(order_sub["has_laptop"].sum()), 2),
    }
    (QOUT_DIR / "python_statistical_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # =========================================================================
    # DASHBOARD PAGE 1: EXECUTIVE PERFORMANCE & SEASONALITY
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.65,
                           left=0.075, right=0.965, top=0.87, bottom=0.08)

    add_header_and_watermark(
        fig,
        "Executive Retail Performance & Seasonality Overview (2022–2024)",
        "Cleaned Star Schema: 9,000 Orders | 16,758 Line Items | 1,498 Active Buyers across 10 Indian Cities",
        "Page 1 of 3  |  Executive Overview"
    )

    kpis_p1 = [
        ("GROSS REVENUE", f"₹{df['gross_revenue'].sum()/1e7:.2f} Cr", "Before discounts (List Price)", NAVY),
        ("DISCOUNT LEAKAGE", f"₹{df['discount_amount'].sum()/1e7:.2f} Cr", f"{summary['discount_leakage_inr']/summary['gross_revenue_inr']*100:.2f}% of Gross Revenue", AMBER),
        ("NET REVENUE", f"₹{actual_rev/1e7:.2f} Cr", "FY23-24 YoY Growth: +18.30%", TEAL),
        ("NET PROFIT & MARGIN", f"₹{actual_profit/1e7:.2f} Cr", f"Net Margin: {summary['net_margin_pct']:.2f}%", NAVY),
        ("ORDERS & AOV", "9,000", f"AOV: ₹{actual_rev/9000:,.0f} | 3.57 units/order", TEAL),
    ]
    # 5 cards across 12 cols -> use nested subgridspec for clean 5 equal cards
    gs_kpi = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis_p1):
        draw_kpi_card(fig.add_subplot(gs_kpi[i]), t, v, s, c)

    # Chart 1A: Monthly Net Revenue + 3M Rolling Avg + Q1-2025 Forecast
    ax1 = fig.add_subplot(gs[1, :8])
    style_card_axes(ax1, "Monthly Net Revenue Trend, 3M Rolling Avg & Q1-2025 Forecast (Hold-Out MAPE: 13.5%)")
    x_idx = np.arange(len(monthly))
    ax1.plot(x_idx, monthly["net_revenue"] / 1e6, color=NAVY, lw=2.2, label="Actual Net Revenue")
    ax1.plot(x_idx, monthly["net_revenue"].rolling(3).mean() / 1e6, color=TEAL, lw=1.8, ls="--", label="3M Rolling Average")
    fc_x = [len(monthly) - 1, len(monthly), len(monthly) + 1, len(monthly) + 2]
    fc_y = [monthly["net_revenue"].iloc[-1] / 1e6] + [v / 1e6 for v in q1_2025_fc]
    ax1.plot(fc_x, fc_y, color=AMBER, lw=2.2, marker="o", markersize=5, label="Q1-2025 Forecast")
    # Highlight Oct-Dec festive peaks
    for yr_start in [9, 21, 33]:
        ax1.axvspan(yr_start, yr_start + 2, color=AMBER, alpha=0.09)
    ax1.set_ylim(2.5, 14.8)
    ax1.text(22.0, 12.6, "Q4 Festive Peaks\n(34.5% of Revenue)", fontsize=8, color=AMBER, fontweight="bold", ha="center")
    tick_pos = list(range(0, len(monthly), 3)) + [len(monthly), len(monthly) + 2]
    tick_lbl = list(monthly["year_month"].iloc[::3]) + ["2025-01", "2025-03"]
    ax1.set_xticks(tick_pos)
    ax1.set_xticklabels(tick_lbl, rotation=30, ha="right", fontsize=8)
    ax1.set_ylabel("Net Revenue (₹ Millions)", fontsize=9, color=TEXT_DARK)
    ax1.legend(frameon=False, loc="upper left", fontsize=8.5, ncol=3)

    # Chart 1B: Category Revenue vs Net Profit & Margin
    ax2 = fig.add_subplot(gs[1, 8:])
    style_card_axes(ax2, "Category Mix: Revenue vs Net Margin %")
    cat_df = df.groupby("category", as_index=False).agg(rev=("net_revenue", "sum"), prof=("net_profit", "sum"))
    cat_df["margin"] = 100 * cat_df["prof"] / cat_df["rev"]
    cat_df = cat_df.sort_values("rev", ascending=True)
    bars = ax2.barh(cat_df["category"], cat_df["rev"] / 1e7, color=[SLATE, AMBER, NAVY], height=0.52)
    ax2.set_xlabel("Net Revenue (₹ Crores)", fontsize=9)
    ax2.set_xlim(0, cat_df["rev"].max() / 1e7 * 1.38)
    for b, (_, row) in zip(bars, cat_df.iterrows()):
        ax2.text(
            b.get_width() + 0.3, b.get_y() + b.get_height() / 2,
            f"₹{row['rev']/1e7:.2f} Cr\n({row['margin']:.1f}% margin)",
            va="center", fontsize=8.2, fontweight="bold", color=TEXT_DARK
        )

    # Chart 1C: City Net Revenue & Margin Efficiency
    ax3 = fig.add_subplot(gs[2, :7])
    style_card_axes(ax3, "City Revenue Ranking & Margin Efficiency (₹ Crores)")
    city_df = df.groupby("city", as_index=False).agg(rev=("net_revenue", "sum"), prof=("net_profit", "sum"))
    city_df["margin"] = 100 * city_df["prof"] / city_df["rev"]
    city_df = city_df.sort_values("rev", ascending=True)
    bar_cols = [CRIMSON if m < 8.0 else TEAL if m >= 8.5 else NAVY for m in city_df["margin"]]
    bars3 = ax3.barh(city_df["city"], city_df["rev"] / 1e7, color=bar_cols, height=0.65)
    ax3.set_xlabel("Net Revenue (₹ Crores)  |  Teal ≥8.5% Margin, Navy 8.0–8.5%, Red <8.0%", fontsize=8.5)
    ax3.set_xlim(0, city_df["rev"].max() / 1e7 * 1.25)
    for b, (_, row) in zip(bars3, city_df.iterrows()):
        ax3.text(
            b.get_width() + 0.12, b.get_y() + b.get_height() / 2,
            f"₹{row['rev']/1e7:.2f} Cr | {row['margin']:.1f}%",
            va="center", fontsize=8, color=TEXT_DARK
        )

    # Chart 1D: Indian Fiscal Year Comparison (with explicit partial-year annotation)
    ax4 = fig.add_subplot(gs[2, 7:])
    style_card_axes(ax4, "Indian Fiscal Year (Apr–Mar) Revenue & Margin")
    fy_df = pd.read_csv(QOUT_DIR / "cq02_indian_fiscal_year_performance.csv")
    x_fy = np.arange(len(fy_df))
    b4 = ax4.bar(x_fy, fy_df["net_revenue"] / 1e7, color=[SLATE, NAVY, TEAL, AMBER], width=0.55)
    labels_fy = ["FY21-22\n(3m Q4)", "FY22-23\n(Full 12m)", "FY23-24\n(Full 12m)", "FY24-25\n(9m YTD)"]
    ax4.set_xticks(x_fy)
    ax4.set_xticklabels(labels_fy, fontsize=8.2)
    ax4.set_ylabel("Net Revenue (₹ Crores)", fontsize=9)
    ax4.set_ylim(0, fy_df["net_revenue"].max() / 1e7 * 1.24)
    for b, (_, row) in zip(b4, fy_df.iterrows()):
        ax4.text(
            b.get_x() + b.get_width() / 2, b.get_height() + 0.25,
            f"₹{row['net_revenue']/1e7:.2f} Cr\n({row['net_margin_pct']:.1f}%)",
            ha="center", va="bottom", fontsize=8, fontweight="bold", color=TEXT_DARK
        )

    fig.savefig(DASH_DIR / "Page1_Executive_Performance_Dashboard.png", dpi=150)
    plt.close(fig)

    # =========================================================================
    # DASHBOARD PAGE 2: DISCOUNT LEAKAGE & PROFITABILITY DIAGNOSTICS
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.60,
                           left=0.075, right=0.965, top=0.87, bottom=0.08)

    add_header_and_watermark(
        fig,
        "Discount Leakage & Product Profitability Diagnostics",
        "Root Cause: Discounts >10% Drive 98.9% of Loss-Making Lines (Spearman r = -0.67, Kruskal-Wallis p < 0.001)",
        "Page 2 of 3  |  Profitability Diagnostics"
    )

    kpis_p2 = [
        ("LOSS-MAKING LINES", "2,672 / 16,758", "15.94% of all line items lose money", CRIMSON),
        ("PROFIT ERODED", "₹92.22 L", "Total negative margin absorbed", CRIMSON),
        ("10% CAP (UPPER BOUND)", f"₹{prof_a/1e7:.2f} Cr", f"+{summary['scenario_a_uplift_pct']:.1f}% profit lift (0% vol loss)", TEAL),
        ("10% CAP (ELASTIC -10%)", f"₹{prof_b/1e7:.2f} Cr", f"+{summary['scenario_b_uplift_pct']:.1f}% lift with volume buffer", NAVY),
        ("LAPTOP ATTACH RATE", f"{summary['laptop_attach_rate_pct']:.1f}%", "152 of 1,325 laptop orders", AMBER),
    ]
    gs_kpi2 = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis_p2):
        draw_kpi_card(fig.add_subplot(gs_kpi2[i]), t, v, s, c)

    # Chart 2A: Net Margin % & Profit (₹ Lakhs) by Discount Band
    ax1 = fig.add_subplot(gs[1, :6])
    style_card_axes(ax1, "Net Profit Margin % by Discount Band (>10% Turns Negative)")
    disc_df = pd.read_csv(QOUT_DIR / "cq04_discount_leakage_waterfall.csv")
    d_cols = [TEAL, NAVY, AMBER, CRIMSON]
    bars_d = ax1.bar(disc_df["discount_band"], disc_df["net_margin_pct"], color=d_cols, width=0.52)
    ax1.axhline(0, color=TEXT_DARK, lw=1.0)
    ax1.set_ylim(-39, 25)
    ax1.set_ylabel("Net Profit Margin (%)", fontsize=9)
    ax1.tick_params(axis="x", labelsize=8.3)
    for b, (_, row) in zip(bars_d, disc_df.iterrows()):
        y_pos = row["net_margin_pct"] + (1.2 if row["net_margin_pct"] >= 0 else -4.8)
        ax1.text(
            b.get_x() + b.get_width() / 2, y_pos,
            f"{row['net_margin_pct']:.1f}%\n(₹{row['net_profit']/1e5:+.1f}L | {row['pct_lines_at_loss']:.0f}% loss)",
            ha="center", va="bottom" if row["net_margin_pct"] >= 0 else "top",
            fontsize=8, fontweight="bold", color=TEXT_DARK
        )

    # Chart 2B: Sub-Category Revenue vs Net Margin % Bubble Matrix
    ax2 = fig.add_subplot(gs[1, 6:])
    style_card_axes(ax2, "Sub-Category Portfolio Matrix: Net Revenue vs Margin % (Size = Profit)")
    sub_df = pd.read_csv(QOUT_DIR / "cq05_category_subcategory_leakage.csv")
    cat_colors = {"Technology": NAVY, "Furniture": AMBER, "Office Supplies": TEAL}
    for cat_name, grp in sub_df.groupby("category"):
        sizes = np.clip(grp["net_profit"] / 1e4, 40, 700)
        ax2.scatter(
            grp["net_revenue"] / 1e7, grp["net_margin_pct"],
            s=sizes, color=cat_colors[cat_name], alpha=0.82, edgecolors=CARD_BG, linewidth=1.2, label=cat_name
        )
    ax2.axhline(8.28, color=SLATE, ls="--", lw=1.0)
    ax2.text(9.8, 8.9, "Portfolio Avg (8.3%)", fontsize=7.8, color=SLATE, ha="center")
    for _, r in sub_df.iterrows():
        if r["sub_category"] in ("Laptops", "Phones", "Bookcases", "Tables", "Accessories", "Appliances", "Binders"):
            xy_offsets = {
                "Binders": (6, 4),
                "Accessories": (10, -4),
                "Appliances": (8, 3),
                "Phones": (12, 2),
                "Tables": (8, -9),
                "Bookcases": (6, -3),
                "Laptops": (-25, -22),
            }
            ox, oy = xy_offsets.get(r["sub_category"], (5, 3))
            ax2.annotate(
                f"{r['sub_category']} ({r['net_margin_pct']:.1f}%)",
                (r["net_revenue"] / 1e7, r["net_margin_pct"]),
                xytext=(ox, oy), textcoords="offset points", fontsize=7.8, color=TEXT_DARK
            )
    ax2.set_xlabel("Net Revenue (₹ Crores)", fontsize=9)
    ax2.set_ylabel("Net Margin (%)", fontsize=9)
    ax2.set_xlim(-0.5, 15.2)
    ax2.set_ylim(-1, 36)
    ax2.legend(frameon=False, loc="upper right", fontsize=8.5)

    # Chart 2C: Sub-Category Net Profit Ranking (Horizontal Bar)
    ax3 = fig.add_subplot(gs[2, :7])
    style_card_axes(ax3, "Sub-Category Net Profit Contribution (₹ Lakhs)")
    sub_s = sub_df.sort_values("net_profit", ascending=True)
    b_sub = ax3.barh(sub_s["sub_category"], sub_s["net_profit"] / 1e5,
                     color=[cat_colors[c] for c in sub_s["category"]], height=0.68)
    ax3.set_xlabel("Net Profit (₹ Lakhs)", fontsize=9)
    ax3.set_xlim(0, sub_s["net_profit"].max() / 1e5 * 1.22)
    for b, (_, row) in zip(b_sub, sub_s.iterrows()):
        ax3.text(
            b.get_width() + 0.8, b.get_y() + b.get_height() / 2,
            f"₹{row['net_profit']/1e5:.1f}L ({row['net_margin_pct']:.1f}%)",
            va="center", fontsize=7.8, color=TEXT_DARK
        )

    # Chart 2D: What-If Discount Policy Simulation Comparison
    ax4 = fig.add_subplot(gs[2, 7:])
    style_card_axes(ax4, "Discount Policy Simulation: Net Profit Impact (₹ Crores)")
    scen_names = ["Actual\n(No Cap)", "Cap 15%\n(0% Vol Loss)", "Cap 10%\n(-10% Vol Buffer)", "Cap 10%\n(Upper Bound)"]
    scen_vals = [actual_profit / 1e7, prof_c / 1e7, prof_b / 1e7, prof_a / 1e7]
    scen_cols = [SLATE, AMBER, NAVY, TEAL]
    b_sc = ax4.bar(scen_names, scen_vals, color=scen_cols, width=0.52)
    ax4.set_ylabel("Simulated Net Profit (₹ Crores)", fontsize=9)
    ax4.set_ylim(0, max(scen_vals) * 1.22)
    for b, val in zip(b_sc, scen_vals):
        uplift = (val * 1e7 / actual_profit - 1) * 100
        lbl = f"₹{val:.2f} Cr\n(Base)" if abs(uplift) < 0.1 else f"₹{val:.2f} Cr\n(+{uplift:.1f}%)"
        ax4.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08, lbl, ha="center", va="bottom", fontsize=8.2, fontweight="bold")

    fig.savefig(DASH_DIR / "Page2_Discount_Leakage_and_Profitability_Dashboard.png", dpi=150)
    plt.close(fig)

    # =========================================================================
    # DASHBOARD PAGE 3: CUSTOMER RFM, CONCENTRATION & RETENTION
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.65,
                           left=0.105, right=0.965, top=0.87, bottom=0.08)

    add_header_and_watermark(
        fig,
        "Customer RFM Segmentation, Lifetime Value & Cohort Retention",
        "1,500 Registered Customers (1,498 Active Buyers, 2 Zero-Order) | Broad-Based Revenue Distribution",
        "Page 3 of 3  |  Customer Intelligence"
    )

    active_rfm = rfm[rfm["is_active_buyer"] == 1]
    at_risk = active_rfm[active_rfm["rfm_segment"] == "At Risk (Win-Back Priority)"]
    champ = active_rfm[active_rfm["rfm_segment"] == "Champions"]

    # Pareto top 20%
    sorted_rev = active_rfm.sort_values("monetary_revenue", ascending=False).reset_index(drop=True)
    top20_n = int(round(0.20 * len(sorted_rev)))
    top20_share = 100 * sorted_rev.iloc[:top20_n]["monetary_revenue"].sum() / sorted_rev["monetary_revenue"].sum()

    kpis_p3 = [
        ("ACTIVE BUYERS", f"{len(active_rfm):,} / 1,500", "2 registrants have 0 orders", NAVY),
        ("AVG CUSTOMER CLV", f"₹{active_rfm['monetary_revenue'].mean()/1e5:.2f} L", f"Avg Profit: ₹{active_rfm['lifetime_profit'].mean():,.0f}", TEAL),
        ("CHAMPIONS", f"{len(champ)}", f"Rev: ₹{champ['monetary_revenue'].sum()/1e7:.2f} Cr", TEAL),
        ("AT-RISK WIN-BACK", f"{len(at_risk)}", f"Historical Rev: ₹{at_risk['monetary_revenue'].sum()/1e7:.2f} Cr", CRIMSON),
        ("TOP 20% REVENUE SHARE", f"{top20_share:.1f}%", "Broad-based (not strict 80/20)", AMBER),
    ]
    gs_kpi3 = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis_p3):
        draw_kpi_card(fig.add_subplot(gs_kpi3[i]), t, v, s, c)

    # Chart 3A: RFM Segment Customer Count & Revenue
    ax1 = fig.add_subplot(gs[1, :6])
    style_card_axes(ax1, "RFM Segment Value: Historical Net Revenue (₹ Crores)")
    seg_df = active_rfm.groupby("rfm_segment", as_index=False).agg(
        customers=("customer_id", "count"),
        revenue=("monetary_revenue", "sum"),
        profit=("lifetime_profit", "sum")
    ).sort_values("revenue", ascending=True)
    seg_short = {
        "At Risk (Win-Back Priority)": "At Risk (Win-Back)",
        "Dormant / Hibernating": "Dormant",
        "Recent / Promising": "Promising",
    }
    seg_df["label"] = seg_df["rfm_segment"].map(lambda s: seg_short.get(s, s))
    seg_cols = [CRIMSON if "At Risk" in s else TEAL if s == "Champions" else NAVY if s == "Loyalists" else SLATE for s in seg_df["rfm_segment"]]
    b_rfm = ax1.barh(seg_df["label"], seg_df["revenue"] / 1e7, color=seg_cols, height=0.6)
    ax1.set_xlabel("Historical Net Revenue (₹ Crores)", fontsize=9)
    ax1.set_xlim(0, seg_df["revenue"].max() / 1e7 * 1.32)
    for b, (_, row) in zip(b_rfm, seg_df.iterrows()):
        ax1.text(
            b.get_width() + 0.12, b.get_y() + b.get_height() / 2,
            f"₹{row['revenue']/1e7:.2f} Cr ({int(row['customers'])} cust)",
            va="center", fontsize=8.2, fontweight="bold", color=TEXT_DARK
        )

    # Chart 3B: Customer Revenue Pareto Curve
    ax2 = fig.add_subplot(gs[1, 6:])
    style_card_axes(ax2, "Customer Revenue Concentration (Lorenz / Pareto Curve)")
    sorted_rev["cum_pct"] = 100 * sorted_rev["monetary_revenue"].cumsum() / sorted_rev["monetary_revenue"].sum()
    sorted_rev["cust_pct"] = 100 * (np.arange(len(sorted_rev)) + 1) / len(sorted_rev)
    ax2.plot(sorted_rev["cust_pct"], sorted_rev["cum_pct"], color=NAVY, lw=2.4, label="Actual Concentration")
    ax2.plot([0, 100], [0, 100], color=SLATE, ls="--", lw=1.2, label="Equal Distribution Line")
    ax2.scatter([20], [top20_share], color=AMBER, s=70, zorder=5)
    ax2.annotate(
        f"Top 20% Customers\n= {top20_share:.1f}% of Revenue",
        xy=(20, top20_share), xytext=(34, top20_share - 18),
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.5),
        fontsize=8.5, fontweight="bold", color=TEXT_DARK
    )
    ax2.set_xlabel("Cumulative % of Customers (Ranked by Revenue)", fontsize=9)
    ax2.set_ylabel("Cumulative % of Net Revenue", fontsize=9)
    ax2.legend(frameon=False, loc="lower right", fontsize=8.5)

    # Chart 3C: Customer Segment & Ship Mode Margin Breakdown
    ax3 = fig.add_subplot(gs[2, :5])
    style_card_axes(ax3, "Customer Segment Revenue & Net Margin %")
    cseg = df.groupby("segment", as_index=False).agg(rev=("net_revenue", "sum"), prof=("net_profit", "sum"), cust=("customer_id", "nunique"))
    cseg["margin"] = 100 * cseg["prof"] / cseg["rev"]
    cseg = cseg.sort_values("rev", ascending=False)
    b_cs = ax3.bar(cseg["segment"], cseg["rev"] / 1e7, color=[NAVY, TEAL, AMBER], width=0.5)
    ax3.set_ylabel("Net Revenue (₹ Crores)", fontsize=9)
    ax3.set_ylim(0, cseg["rev"].max() / 1e7 * 1.24)
    for b, (_, row) in zip(b_cs, cseg.iterrows()):
        ax3.text(
            b.get_x() + b.get_width() / 2, b.get_height() + 0.3,
            f"₹{row['rev']/1e7:.2f} Cr\n({row['margin']:.1f}% | {int(row['cust'])} cust)",
            ha="center", va="bottom", fontsize=8, fontweight="bold"
        )

    # Chart 3D: 2022 Cohort Retention Heatmap (Months 1-12)
    ax4 = fig.add_subplot(gs[2, 5:])
    style_card_axes(ax4, "2022 Acquisition Cohorts: Repeat Purchase Retention % (Months 1–12)")
    first_ord = df.groupby("customer_id")["order_date"].min().dt.to_period("M").rename("cohort")
    df_co = df[["customer_id", "order_date"]].drop_duplicates().copy()
    df_co["ord_m"] = df_co["order_date"].dt.to_period("M")
    df_co = df_co.merge(first_ord, on="customer_id")
    df_co["m_num"] = (df_co["ord_m"] - df_co["cohort"]).apply(lambda p: p.n)
    co_2022 = df_co[(df_co["cohort"].astype(str).str.startswith("2022")) & (df_co["m_num"].between(0, 12))]
    co_counts = co_2022.groupby(["cohort", "m_num"])["customer_id"].nunique().unstack(fill_value=0)
    co_ret = co_counts.divide(co_counts[0], axis=0) * 100
    co_ret_m1_12 = co_ret.loc[:, 1:12]
    im = ax4.imshow(co_ret_m1_12.values, cmap="YlGnBu", aspect="auto", vmin=5, vmax=45)
    ax4.set_xticks(range(12))
    ax4.set_xticklabels([f"M{m}" for m in range(1, 13)], fontsize=8)
    ax4.set_yticks(range(len(co_ret_m1_12)))
    ax4.set_yticklabels([str(c) for c in co_ret_m1_12.index], fontsize=7.8)
    ax4.set_xlabel("Months Since First Purchase", fontsize=9)
    ax4.grid(False)
    cbar = fig.colorbar(im, ax=ax4, fraction=0.03, pad=0.02)
    cbar.set_label("Retention %", fontsize=8)

    fig.savefig(DASH_DIR / "Page3_Customer_RFM_and_Retention_Dashboard.png", dpi=150)
    plt.close(fig)

    # Save verified insights text
    insights_lines = [
        f"Gross Revenue: Rs {summary['gross_revenue_inr']:,.2f} | Discount Leakage: Rs {summary['discount_leakage_inr']:,.2f} ({summary['discount_leakage_inr']/summary['gross_revenue_inr']*100:.2f}%)",
        f"Net Revenue: Rs {summary['net_revenue_inr']:,.2f} | Net Profit: Rs {summary['net_profit_inr']:,.2f} ({summary['net_margin_pct']:.2f}% margin)",
        f"Spearman correlation (discount vs line margin %): r = {summary['spearman_discount_margin_r']} (p = {summary['spearman_p_value']:.2e})",
        f"Kruskal-Wallis across discount bands: H = {summary['kruskal_wallis_h']} (p = {summary['kruskal_wallis_p']:.2e})",
        f"Mann-Whitney rank-biserial effect size (<=10% vs >10% discount): r = {summary['mann_whitney_rank_biserial_r']}",
        f"Chi-square (loss-making vs >10% discount): chi2 = {summary['chi2_loss_vs_over10pct']}",
        f"What-If Cap 10% (0% vol loss): Rs {summary['scenario_a_cap10_profit_inr']:,.0f} (+{summary['scenario_a_uplift_pct']:.2f}%)",
        f"What-If Cap 10% (-10% vol buffer on >10% lines): Rs {summary['scenario_b_cap10_elastic_profit_inr']:,.0f} (+{summary['scenario_b_uplift_pct']:.2f}%)",
        f"What-If Cap 15% (0% vol loss): Rs {summary['scenario_c_cap15_profit_inr']:,.0f} (+{summary['scenario_c_uplift_pct']:.2f}%)",
        f"Hold-out Forecast (last 6m): MAPE = {summary['holdout_6m_mape_pct']:.2f}%, RMSE = Rs {summary['holdout_6m_rmse_inr']:,.0f}",
        f"Q1-2025 Forecast: Jan Rs {summary['q1_2025_forecast_inr']['2025-01']:,.0f}, Feb Rs {summary['q1_2025_forecast_inr']['2025-02']:,.0f}, Mar Rs {summary['q1_2025_forecast_inr']['2025-03']:,.0f}",
        f"Laptop Attach Rate: {summary['laptop_with_accessory_orders']}/{summary['laptop_orders_total']} ({summary['laptop_attach_rate_pct']:.2f}%)",
        f"Top 20% Customers Revenue Share: {top20_share:.2f}%",
    ]
    (QOUT_DIR / "custom_insights_verified.txt").write_text("\n".join(insights_lines), encoding="utf-8")
    print("\n".join(insights_lines))


if __name__ == "__main__":
    main()
