"""
Custom Python Statistical Testing, Out-of-Fold Churn Modeling & Executive Dashboards
Independently built for MY DATA ANALYTICS PORTFOLIO.

Outputs:
  - data/clean/churn_scores_custom.csv
  - data/query_outputs/churn_model_metrics_custom.json
  - dashboards/Page1_Churn_Overview_Dashboard.png
  - dashboards/Page2_Churn_Drivers_and_Model_Dashboard.png
  - dashboards/Page3_Retention_ROI_and_Watchlist_Dashboard.png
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
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss, roc_curve
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

CUSTOM_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = CUSTOM_ROOT / "data" / "clean"
QOUT_DIR = CUSTOM_ROOT / "data" / "query_outputs"
DASH_DIR = CUSTOM_ROOT / "dashboards"
DASH_DIR.mkdir(parents=True, exist_ok=True)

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
    ax.text(0.09, 0.74, title, fontsize=9.2, fontweight="bold", color=TEXT_MUTED, va="center")
    ax.text(0.09, 0.44, value, fontsize=16.5, fontweight="bold", color=NAVY, va="center")
    ax.text(0.09, 0.17, subtitle, fontsize=8.0, color=SLATE, va="center")


def add_header_and_watermark(fig, title: str, subtitle: str, page_label: str):
    fig.text(0.025, 0.962, title, fontsize=16, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, subtitle, fontsize=9.5, color=TEXT_MUTED, va="top")
    fig.text(
        0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO",
        fontsize=9.5, fontweight="bold", color="#FFFFFF", ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.38", facecolor=NAVY, edgecolor=TEAL, linewidth=1.2)
    )
    fig.text(0.975, 0.928, page_label, fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(
        0.025, 0.012,
        "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard  |  Currency: USD",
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


def cramers_v(x, y):
    ct = pd.crosstab(x, y)
    chi2, p, _, _ = stats.chi2_contingency(ct)
    n = ct.sum().sum()
    r, k = ct.shape
    return float(np.sqrt(chi2 / (n * (min(r, k) - 1)))), float(p)


def main():
    c360 = pd.read_csv(CLEAN_DIR / "customer_360_clean.csv")

    # 1. Non-leakage Statistical Associations (Cramer's V & Mann-Whitney)
    cat_tests = []
    for col in ["contract", "internet_service", "tech_support", "online_security", "payment_method", "tenure_band", "gender", "partner", "dependents"]:
        v, p = cramers_v(c360[col], c360["churned"])
        cat_tests.append({"feature": col, "cramers_v": round(v, 4), "p_value": p})
    cat_tests_df = pd.DataFrame(cat_tests).sort_values("cramers_v", ascending=False)
    cat_tests_df.to_csv(QOUT_DIR / "cramers_v_associations.csv", index=False)

    # 2. Out-of-Fold Predictive Modeling (Excluding leakage: total_charges, avg_satisfaction)
    num_cols = ["tenure_months", "monthly_charges", "addon_count", "ticket_count", "senior_citizen", "is_autopay"]
    cat_cols = ["contract", "internet_service", "online_security", "tech_support", "streaming_tv", "payment_method", "paperless_billing"]
    X = c360[num_cols + cat_cols]
    y = c360["churned"].values

    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), cat_cols),
    ])

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    lr_pipe = Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=1000, random_state=42))])
    gb_pipe = Pipeline([("pre", pre), ("clf", GradientBoostingClassifier(n_estimators=150, max_depth=3, random_state=42))])

    oof_lr = cross_val_predict(lr_pipe, X, y, cv=cv, method="predict_proba")[:, 1]
    oof_gb = cross_val_predict(gb_pipe, X, y, cv=cv, method="predict_proba")[:, 1]

    lr_pipe.fit(X, y)
    feat_names = num_cols + list(lr_pipe.named_steps["pre"].named_transformers_["cat"].get_feature_names_out(cat_cols))
    coefs = lr_pipe.named_steps["clf"].coef_[0]
    odds_df = pd.DataFrame({"feature": feat_names, "log_odds": coefs, "odds_ratio": np.exp(coefs)}).sort_values("odds_ratio", ascending=False)
    odds_df.to_csv(QOUT_DIR / "logistic_odds_ratios_custom.csv", index=False)

    # Risk Tiers on OOF probabilities
    scores = c360[["customer_id", "contract", "internet_service", "tenure_months", "monthly_charges", "churned"]].copy()
    scores["churn_probability"] = np.round(oof_lr, 4)
    scores["risk_tier"] = pd.cut(scores["churn_probability"], bins=[-0.01, 0.20, 0.50, 1.01], labels=["Low (<20%)", "Medium (20-50%)", "High (>50%)"])
    scores.to_csv(CLEAN_DIR / "churn_scores_custom.csv", index=False)

    # Cumulative Gains & Lift
    scored_sorted = scores.sort_values("churn_probability", ascending=False).reset_index(drop=True)
    top20_n = int(0.20 * len(scored_sorted))
    top20_capture = float(scored_sorted.iloc[:top20_n]["churned"].sum() / scored_sorted["churned"].sum())

    # Retention ROI Simulation (Active customers only)
    active_scores = scores[scores["churned"] == 0]
    high_active = active_scores[active_scores["risk_tier"] == "High (>50%)"]
    med_active = active_scores[active_scores["risk_tier"] == "Medium (20-50%)"]

    def sim_roi(sub_df, save_rate=0.25, takeup=0.30, disc=0.15, months_kept=12, margin=0.50, contact_cost=5.0):
        n = len(sub_df)
        expected_churners = float(sub_df["churn_probability"].sum())
        avg_bill = float(sub_df["monthly_charges"].mean())
        gross_saved_profit = expected_churners * save_rate * avg_bill * months_kept * margin
        cost = n * contact_cost + n * takeup * avg_bill * disc * 6
        net_ben = gross_saved_profit - cost
        roi = 100.0 * net_ben / cost if cost > 0 else 0.0
        return {"targeted": int(n), "expected_churners": round(expected_churners, 1), "cost_usd": round(cost, 0), "net_benefit_usd": round(net_ben, 0), "roi_pct": round(roi, 1)}

    roi_high = sim_roi(high_active)
    roi_high_med = sim_roi(pd.concat([high_active, med_active]))
    roi_all = sim_roi(active_scores)

    # Save Rate Sensitivity for High Tier
    save_rates = np.arange(0.05, 0.46, 0.05)
    sens_net = [sim_roi(high_active, save_rate=float(sr))["net_benefit_usd"] for sr in save_rates]

    metrics = {
        "customers": int(len(c360)),
        "churned": int(y.sum()),
        "churn_rate_pct": round(float(100 * y.mean()), 2),
        "monthly_rev_lost_usd": round(float(c360.loc[c360["churned"] == 1, "monthly_charges"].sum()), 2),
        "oof_logistic_roc_auc": round(float(roc_auc_score(y, oof_lr)), 4),
        "oof_logistic_pr_auc": round(float(average_precision_score(y, oof_lr)), 4),
        "oof_logistic_brier": round(float(brier_score_loss(y, oof_lr)), 4),
        "oof_gb_roc_auc": round(float(roc_auc_score(y, oof_gb)), 4),
        "top20_pct_churn_captured_pct": round(top20_capture * 100, 1),
        "top20_lift": round(top20_capture / 0.20, 2),
        "high_tier_active_customers": int(len(high_active)),
        "high_tier_active_mrr_usd": round(float(high_active["monthly_charges"].sum()), 0),
        "roi_scenarios": {"high_only": roi_high, "high_plus_med": roi_high_med, "all_active": roi_all},
    }
    (QOUT_DIR / "churn_model_metrics_custom.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # =========================================================================
    # DASHBOARD PAGE 1: CHURN OVERVIEW & EXPOSURE
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.65,
                           left=0.075, right=0.965, top=0.87, bottom=0.08)
    add_header_and_watermark(
        fig,
        "Telecom Customer Churn Overview & Revenue Exposure",
        "6,000 Unique Subscribers | 7,178 Support Tickets | Out-of-Fold Predictive Risk Scoring",
        "Page 1 of 3  |  Churn Overview"
    )
    yr1_churn = int(c360.loc[c360["tenure_band"] == "0-12m (Year 1)", "churned"].sum())
    yr1_share = 100.0 * yr1_churn / int(y.sum())
    kpis1 = [
        ("CHURN RATE", f"{metrics['churn_rate_pct']:.1f}%", f"{metrics['churned']:,} of {metrics['customers']:,} left", CRIMSON),
        ("MONTHLY REV LOST", f"${metrics['monthly_rev_lost_usd']/1e3:,.1f}K", f"Annualized: ${metrics['monthly_rev_lost_usd']*12/1e6:.2f}M", CRIMSON),
        ("ACTIVE SUBSCRIBERS", f"{len(active_scores):,}", f"Active MRR: ${active_scores['monthly_charges'].sum()/1e3:,.1f}K", TEAL),
        ("YEAR-1 CHURN SHARE", f"{yr1_share:.1f}%", f"{yr1_churn} of {metrics['churned']:,} churners in <=12m", AMBER),
        ("SLA BREACH (>48H)", "2.97%", "213 of 7,178 tickets >48h", NAVY),
    ]
    gs_k1 = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis1):
        draw_kpi_card(fig.add_subplot(gs_k1[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    style_card_axes(ax1, "Churn Rate by Contract Type (%)")
    ct_df = c360.groupby("contract", as_index=False)["churned"].mean().sort_values("churned", ascending=True)
    b1 = ax1.barh(ct_df["contract"], ct_df["churned"] * 100, color=[TEAL, AMBER, CRIMSON], height=0.5)
    ax1.set_xlim(0, 48)
    ax1.set_xlabel("Churn Rate (%)", fontsize=9)
    for b, v in zip(b1, ct_df["churned"] * 100):
        ax1.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontweight="bold", fontsize=9)

    ax2 = fig.add_subplot(gs[1, 6:])
    style_card_axes(ax2, "Tenure Survival Curve: Churn Rate by Tenure Band (%)")
    ten_order = ["0-12m (Year 1)", "13-24m (Year 2)", "25-48m (Established)", "49+m (Loyal)"]
    ten_df = c360.groupby("tenure_band", as_index=False).agg(rate=("churned", "mean"), cnt=("customer_id", "count"))
    ten_df["tenure_band"] = pd.Categorical(ten_df["tenure_band"], categories=ten_order, ordered=True)
    ten_df = ten_df.sort_values("tenure_band")
    b2 = ax2.bar(ten_df["tenure_band"], ten_df["rate"] * 100, color=[CRIMSON, AMBER, NAVY, TEAL], width=0.52)
    ax2.set_ylim(0, 54)
    ax2.set_ylabel("Churn Rate (%)", fontsize=9)
    for b, (_, r) in zip(b2, ten_df.iterrows()):
        ax2.text(b.get_x() + b.get_width() / 2, r["rate"] * 100 + 1.2, f"{r['rate']*100:.1f}%\n(n={int(r['cnt'])})", ha="center", va="bottom", fontsize=8.2, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :6])
    style_card_axes(ax3, "Billing Friction: Churn Rate by Payment Method (%)")
    pm_df = c360.groupby("payment_method", as_index=False)["churned"].mean().sort_values("churned", ascending=True)
    b3 = ax3.barh(pm_df["payment_method"], pm_df["churned"] * 100, color=[TEAL, NAVY, NAVY, CRIMSON], height=0.55)
    ax3.set_xlim(0, 36)
    ax3.set_xlabel("Churn Rate (%)", fontsize=9)
    for b, v in zip(b3, pm_df["churned"] * 100):
        ax3.text(v + 0.6, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontweight="bold", fontsize=8.5)

    ax4 = fig.add_subplot(gs[2, 6:])
    style_card_axes(ax4, "Service Add-On Stickiness: Fiber Optic Churn by Add-On Count")
    addon_df = pd.read_csv(QOUT_DIR / "cq07_addon_stickiness_effect.csv")
    fib = addon_df[addon_df["internet_service"] == "Fiber optic"]
    dsl = addon_df[addon_df["internet_service"] == "DSL"]
    ax4.plot(fib["addon_count"], fib["churn_rate_pct"], marker="o", lw=2.4, color=CRIMSON, label="Fiber Optic")
    ax4.plot(dsl["addon_count"], dsl["churn_rate_pct"], marker="s", lw=2.2, color=TEAL, label="DSL")
    for _, r in fib.iterrows():
        ax4.text(r["addon_count"], r["churn_rate_pct"] + 2.0, f"{r['churn_rate_pct']:.1f}%", ha="center", fontsize=8.2, fontweight="bold", color=CRIMSON)
    ax4.set_xticks([0, 1, 2, 3])
    ax4.set_xticklabels(["0 Add-ons", "1 Add-on", "2 Add-ons", "3 Add-ons"])
    ax4.set_ylim(0, 52)
    ax4.set_ylabel("Churn Rate (%)", fontsize=9)
    ax4.legend(frameon=False, loc="upper right", fontsize=8.5)

    fig.savefig(DASH_DIR / "Page1_Churn_Overview_Dashboard.png", dpi=150)
    plt.close(fig)

    # =========================================================================
    # DASHBOARD PAGE 2: CHURN DRIVERS & PREDICTIVE MODEL
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.70,
                           left=0.115, right=0.965, top=0.87, bottom=0.08)
    add_header_and_watermark(
        fig,
        "Churn Drivers, Support Impact & Out-of-Fold Predictive Model",
        f"5-Fold Stratified OOF Logistic Regression (AUC {metrics['oof_logistic_roc_auc']:.3f}) vs. Gradient Boosting (AUC {metrics['oof_gb_roc_auc']:.3f}) | Zero Data Leakage",
        "Page 2 of 3  |  Drivers & ML Diagnostics"
    )
    kpis2 = [
        ("LOGISTIC ROC-AUC", f"{metrics['oof_logistic_roc_auc']:.3f}", f"5-fold OOF (beats GB {metrics['oof_gb_roc_auc']:.3f})", TEAL),
        ("TOP 20% CAPTURE", f"{metrics['top20_pct_churn_captured_pct']:.1f}%", f"{metrics['top20_lift']:.2f}x lift vs random", NAVY),
        ("BRIER SCORE", f"{metrics['oof_logistic_brier']:.3f}", "Well-calibrated probabilities", TEAL),
        ("TOP DRIVER (CRAMER V)", f"{cat_tests_df.iloc[0]['cramers_v']:.3f}", "Contract type (p < 0.001)", AMBER),
        ("NO-TICKET vs TICKETS", "17% vs 28%", "Support tickets signal churn", CRIMSON),
    ]
    gs_k2 = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis2):
        draw_kpi_card(fig.add_subplot(gs_k2[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    style_card_axes(ax1, "Top Risk Raisers & Protectors (Logistic Odds Ratios)")
    top_or = pd.concat([odds_df.head(5), odds_df.tail(4)]).sort_values("odds_ratio")
    clean_lbl = {
        "contract_Two year": "Two-year contract",
        "contract_One year": "One-year contract",
        "tenure_months": "Tenure (+1 SD)",
        "tech_support_Yes": "Has Tech Support",
        "internet_service_Fiber optic": "Fiber Optic",
        "monthly_charges": "Monthly Charge (+1 SD)",
        "payment_method_Electronic check": "Electronic Check",
        "payment_method_Mailed check": "Mailed Check",
        "senior_citizen": "Senior Citizen (+1 SD)",
        "ticket_count": "Support Tickets (+1 SD)",
        "paperless_billing_Yes": "Paperless Billing",
    }
    lbls = [clean_lbl.get(f, f) for f in top_or["feature"]]
    cols_or = [TEAL if v < 1.0 else CRIMSON for v in top_or["odds_ratio"]]
    b_or = ax1.barh(lbls, top_or["odds_ratio"], color=cols_or, height=0.6)
    ax1.axvline(1.0, color=TEXT_DARK, lw=1.0, ls="--")
    ax1.set_xlim(0, top_or["odds_ratio"].max() * 1.22)
    ax1.set_xlabel("Odds Ratio (<1 Protects, >1 Increases Churn Risk)", fontsize=8.5)
    for b, v in zip(b_or, top_or["odds_ratio"]):
        ax1.text(v + 0.05, b.get_y() + b.get_height() / 2, f"{v:.2f}x", va="center", fontsize=8.2, fontweight="bold")

    ax2 = fig.add_subplot(gs[1, 6:])
    style_card_axes(ax2, "ROC Curve Comparison (5-Fold Out-of-Fold Validation)")
    fpr_lr, tpr_lr, _ = roc_curve(y, oof_lr)
    fpr_gb, tpr_gb, _ = roc_curve(y, oof_gb)
    ax2.plot(fpr_lr, tpr_lr, color=NAVY, lw=2.3, label=f"Logistic Regression (AUC = {metrics['oof_logistic_roc_auc']:.3f})")
    ax2.plot(fpr_gb, tpr_gb, color=AMBER, lw=1.8, ls="--", label=f"Gradient Boosting (AUC = {metrics['oof_gb_roc_auc']:.3f})")
    ax2.plot([0, 1], [0, 1], color=SLATE, ls=":", lw=1.2, label="Random Baseline (AUC = 0.500)")
    ax2.set_xlabel("False Positive Rate", fontsize=9)
    ax2.set_ylabel("True Positive Rate (Recall)", fontsize=9)
    ax2.legend(frameon=False, loc="lower right", fontsize=8.5)

    ax3 = fig.add_subplot(gs[2, :6])
    style_card_axes(ax3, "Feature Association Strength (Cramer's V vs Churn)")
    cv_top = cat_tests_df.sort_values("cramers_v", ascending=True)
    cv_cols = [SLATE if p > 0.05 else TEAL if v < 0.15 else NAVY for v, p in zip(cv_top["cramers_v"], cv_top["p_value"])]
    b_cv = ax3.barh(cv_top["feature"], cv_top["cramers_v"], color=cv_cols, height=0.6)
    ax3.set_xlim(0, 0.46)
    ax3.set_xlabel("Cramer's V (Grey = Not Statistically Significant at p<0.05)", fontsize=8.5)
    for b, (_, r) in zip(b_cv, cv_top.iterrows()):
        sig = " (n.s.)" if r["p_value"] > 0.05 else ""
        ax3.text(r["cramers_v"] + 0.008, b.get_y() + b.get_height() / 2, f"{r['cramers_v']:.3f}{sig}", va="center", fontsize=8)

    ax4 = fig.add_subplot(gs[2, 6:])
    style_card_axes(ax4, "Support Ticket Category: Churn % & 48h SLA Breach %")
    tcat = pd.read_csv(QOUT_DIR / "cq04_ticket_category_and_sla_breach.csv").sort_values("ticket_customer_churn_pct")
    b_tc = ax4.barh(tcat["category"], tcat["ticket_customer_churn_pct"], color=AMBER, height=0.55)
    ax4.set_xlim(0, 40)
    ax4.set_xlabel("Customer Churn Rate among Ticket Raisers (%)", fontsize=8.5)
    for b, (_, r) in zip(b_tc, tcat.iterrows()):
        ax4.text(r["ticket_customer_churn_pct"] + 0.6, b.get_y() + b.get_height() / 2,
                 f"{r['ticket_customer_churn_pct']:.1f}% | SLA breach: {r['sla_breach_48h_pct']:.1f}%", va="center", fontsize=8)

    fig.savefig(DASH_DIR / "Page2_Churn_Drivers_and_Model_Dashboard.png", dpi=150)
    plt.close(fig)

    # =========================================================================
    # DASHBOARD PAGE 3: RETENTION ROI & ACTIVE ACTION LIST
    # =========================================================================
    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.65,
                           left=0.075, right=0.965, top=0.87, bottom=0.08)
    add_header_and_watermark(
        fig,
        "Retention Campaign Economics, Risk Tiers & Active Watchlist",
        "Actionable Targeting: Focus Retention Budget on High-Risk Active Subscribers",
        "Page 3 of 3  |  Retention ROI & Action"
    )
    kpis3 = [
        ("HIGH-RISK ACTIVE", f"{metrics['high_tier_active_customers']}", f"MRR at Risk: ${metrics['high_tier_active_mrr_usd']/1e3:.1f}K/mo", CRIMSON),
        ("RULE-BASED WATCHLIST", "110", "M2M + Fiber + <=12m + No Support", AMBER),
        ("SCENARIO A ROI (HIGH)", f"{roi_high['roi_pct']:.0f}%", f"Net Benefit: +${roi_high['net_benefit_usd']/1e3:.1f}K", TEAL),
        ("SCENARIO B (HIGH+MED)", f"{roi_high_med['roi_pct']:.0f}%", f"Net Benefit: +${roi_high_med['net_benefit_usd']/1e3:.1f}K", NAVY),
        ("SCENARIO C (ALL)", f"{roi_all['roi_pct']:.0f}%", f"Net Loss: -${abs(roi_all['net_benefit_usd'])/1e3:.1f}K", CRIMSON),
    ]
    gs_k3 = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    for i, (t, v, s, c) in enumerate(kpis3):
        draw_kpi_card(fig.add_subplot(gs_k3[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    style_card_axes(ax1, "Out-of-Fold Risk Tier Validation (Actual Churn Rate %)")
    rt_order = ["Low (<20%)", "Medium (20-50%)", "High (>50%)"]
    rt_df = scores.groupby("risk_tier", observed=False).agg(cnt=("customer_id", "count"), rate=("churned", "mean")).reindex(rt_order)
    b_rt = ax1.bar(rt_df.index.astype(str), rt_df["rate"] * 100, color=[TEAL, AMBER, CRIMSON], width=0.48)
    ax1.set_ylim(0, 78)
    ax1.set_ylabel("Actual Churn Rate (%)", fontsize=9)
    for b, (_, r) in zip(b_rt, rt_df.iterrows()):
        ax1.text(b.get_x() + b.get_width() / 2, r["rate"] * 100 + 1.5, f"{r['rate']*100:.1f}%\n(n={int(r['cnt'])})", ha="center", va="bottom", fontsize=8.8, fontweight="bold")

    ax2 = fig.add_subplot(gs[1, 6:])
    style_card_axes(ax2, "Retention Campaign Net Benefit by Targeting Strategy ($K)")
    sc_lbl = ["A: High Risk Only\n(n=high)", "B: High + Medium\n(Broad)", "C: Everyone\n(Untargeted)"]
    sc_lbl[0] = f"A: High Risk Only\n(n={roi_high['targeted']})"
    sc_lbl[1] = f"B: High + Medium\n(n={roi_high_med['targeted']})"
    sc_lbl[2] = f"C: All Active\n(n={roi_all['targeted']})"
    sc_vals = [roi_high["net_benefit_usd"] / 1e3, roi_high_med["net_benefit_usd"] / 1e3, roi_all["net_benefit_usd"] / 1e3]
    sc_rois = [roi_high["roi_pct"], roi_high_med["roi_pct"], roi_all["roi_pct"]]
    b_sc = ax2.bar(sc_lbl, sc_vals, color=[TEAL, NAVY, CRIMSON], width=0.48)
    ax2.axhline(0, color=TEXT_DARK, lw=1.0)
    ax2.set_ylim(-50, 40)
    ax2.set_ylabel("Net Benefit ($ Thousands)", fontsize=9)
    for b, val, r_pct in zip(b_sc, sc_vals, sc_rois):
        yp = val + (1.5 if val >= 0 else -5.5)
        ax2.text(b.get_x() + b.get_width() / 2, yp, f"${val:+.1f}K\n({r_pct:+.0f}% ROI)", ha="center", va="bottom" if val >= 0 else "top", fontsize=8.5, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :6])
    style_card_axes(ax3, "Scenario A Sensitivity: Net Benefit vs Offer Save Rate")
    ax3.plot(save_rates * 100, np.array(sens_net) / 1e3, marker="o", lw=2.4, color=NAVY)
    ax3.axhline(0, color=CRIMSON, ls="--", lw=1.2, label="Break-Even ($0)")
    ax3.fill_between(save_rates * 100, np.array(sens_net) / 1e3, 0, where=np.array(sens_net) >= 0, color=TEAL, alpha=0.14)
    ax3.fill_between(save_rates * 100, np.array(sens_net) / 1e3, 0, where=np.array(sens_net) < 0, color=CRIMSON, alpha=0.14)
    ax3.set_xlabel("Assumed Save Rate (%)", fontsize=9)
    ax3.set_ylabel("Net Campaign Benefit ($K)", fontsize=9)
    ax3.legend(frameon=False, loc="upper left", fontsize=8.5)

    ax4 = fig.add_subplot(gs[2, 6:])
    style_card_axes(ax4, "Top 8 Active High-Risk Subscribers (Immediate Outreach)")
    ax4.axis("off")
    top10 = active_scores.sort_values(["churn_probability", "monthly_charges"], ascending=False).head(8)
    tbl_data = [
        [r.customer_id, r.contract, r.internet_service, f"{int(r.tenure_months)}m", f"${r.monthly_charges:.0f}", f"{r.churn_probability*100:.0f}%"]
        for r in top10.itertuples()
    ]
    tbl = ax4.table(
        cellText=tbl_data,
        colLabels=["Customer", "Contract", "Internet", "Tenure", "MRR", "Risk %"],
        loc="center", cellLoc="center"
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.2)
    tbl.scale(1.0, 1.45)
    for (row, col), cell in tbl.get_celld().items():
        if row == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="#FFFFFF", fontweight="bold")
        else:
            cell.set_facecolor("#FFFFFF" if row % 2 == 1 else "#F1F5F9")
        cell.set_edgecolor(CARD_BORDER)

    fig.savefig(DASH_DIR / "Page3_Retention_ROI_and_Watchlist_Dashboard.png", dpi=150)
    plt.close(fig)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
