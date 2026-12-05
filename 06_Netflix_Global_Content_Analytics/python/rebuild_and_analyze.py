"""
Custom ETL, SQLite Analysis & Executive Dashboard — Netflix Content Catalog
Independently rebuilt in CUSTOM_VERSION; fixes missing SQL script & adds
month_added / content_lag_years feature engineering.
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
    titles = pd.read_csv(ORIG / "Titles.csv")
    genres = pd.read_csv(ORIG / "Genre.csv")
    countries = pd.read_csv(ORIG / "Country.csv")

    dt = pd.to_datetime(titles["date_added"], errors="coerce")
    titles["month_added"] = dt.dt.month
    titles["month_added_name"] = dt.dt.strftime("%b")
    titles["content_lag_years"] = titles["year_added"] - titles["release_year"]

    titles.to_csv(CLEAN_DIR / "titles_clean.csv", index=False)
    genres.to_csv(CLEAN_DIR / "genres_clean.csv", index=False)
    countries.to_csv(CLEAN_DIR / "countries_clean.csv", index=False)

    db_path = ROOT / "data" / "netflix_custom.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    titles.to_sql("titles", con, index=False)
    genres.to_sql("genres", con, index=False)
    countries.to_sql("countries", con, index=False)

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

    with pd.ExcelWriter(IMPORT_DIR / "Netflix_Clean_Model.xlsx", engine="openpyxl") as writer:
        titles.to_excel(writer, sheet_name="titles", index=False)
        genres.to_excel(writer, sheet_name="genres", index=False)
        countries.to_excel(writer, sheet_name="countries", index=False)

    kpi = res["kpi_executive_summary"].iloc[0]
    yr_df = res["additions_by_year"]
    yr_df = yr_df[yr_df["year_added"] >= 2015]
    top_g = res["top_genres_by_type"].head(10).sort_values("total_titles", ascending=True)
    top_c = res["top_countries"].head(10).sort_values("titles", ascending=True)
    rat_df = res["rating_mix"].head(8).sort_values("titles", ascending=True)

    fig = plt.figure(figsize=(16, 9.5), dpi=150)
    gs = gridspec.GridSpec(3, 12, figure=fig, height_ratios=[0.95, 2.2, 2.1], hspace=0.45, wspace=0.98, left=0.14, right=0.965, top=0.87, bottom=0.08)
    fig.text(0.025, 0.962, "Netflix Global Content Library & Catalog Strategy", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.932, f"{int(kpi['total_titles']):,} Titles across {int(kpi['unique_countries'])} Countries & {int(kpi['unique_genres'])} Genres (Star-Schema Bridge Model)", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.960, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.975, 0.928, "Netflix Executive Dashboard", fontsize=8.5, color=SLATE, ha="right", va="top")
    fig.text(0.025, 0.012, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)
    fig.text(0.975, 0.012, "MY DATA ANALYTICS PORTFOLIO", fontsize=8.2, fontweight="bold", color=SLATE, ha="right")

    gs_k = gridspec.GridSpecFromSubplotSpec(1, 5, subplot_spec=gs[0, :], wspace=0.14)
    kcards = [
        ("TOTAL TITLES", f"{int(kpi['total_titles']):,}", f"{int(kpi['total_movies']):,} Movies | {int(kpi['total_tv_shows']):,} TV", NAVY),
        ("MOVIE SHARE", f"{kpi['movie_share_pct']:.1f}%", f"Avg Duration: {kpi['avg_movie_duration_min']:.1f} min", TEAL),
        ("TV SEASONS AVG", f"{kpi['avg_tv_seasons']:.2f}", "Avg seasons per TV show", AMBER),
        ("UNIQUE GENRES", f"{int(kpi['unique_genres'])}", "Multi-genre bridge table", NAVY),
        ("UNIQUE COUNTRIES", f"{int(kpi['unique_countries'])}", "Excl. Unknown origin", TEAL),
    ]
    for i, (t, v, s, c) in enumerate(kcards):
        draw_kpi(fig.add_subplot(gs_k[i]), t, v, s, c)

    ax1 = fig.add_subplot(gs[1, :6])
    ax1.set_title("Annual Catalog Additions by Format (2015–2021)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.plot(yr_df["year_added"], yr_df["movies_added"], marker="o", lw=2.3, color=NAVY, label="Movies")
    ax1.plot(yr_df["year_added"], yr_df["tv_shows_added"], marker="s", lw=2.3, color=TEAL, label="TV Shows")
    ax1.set_ylabel("Titles Added", fontsize=9); ax1.legend(frameon=False, fontsize=8.5)
    ax1.grid(axis="y", ls="--", alpha=0.35)

    ax2 = fig.add_subplot(gs[1, 6:])
    ax2.set_title("Top 10 Producing Countries (Unique Titles)", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b2 = ax2.barh(top_c["country"], top_c["titles"], color=NAVY, height=0.6)
    ax2.set_xlim(0, top_c["titles"].max() * 1.2)
    for b, v in zip(b2, top_c["titles"]):
        ax2.text(v + 40, b.get_y() + b.get_height()/2, f"{int(v):,}", va="center", fontsize=8.2, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :6])
    ax3.set_title("Top 10 Genres by Title Count", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b3 = ax3.barh(top_g["genre"], top_g["total_titles"], color=TEAL, height=0.6)
    ax3.set_xlim(0, top_g["total_titles"].max() * 1.2)
    for b, v in zip(b3, top_g["total_titles"]):
        ax3.text(v + 30, b.get_y() + b.get_height()/2, f"{int(v):,}", va="center", fontsize=8.2, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 6:])
    ax4.set_title("Top Content Maturity Ratings", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b4 = ax4.barh(rat_df["rating"], rat_df["titles"], color=AMBER, height=0.6)
    ax4.set_xlim(0, rat_df["titles"].max() * 1.22)
    for b, (_, r) in zip(b4, rat_df.iterrows()):
        ax4.text(b.get_width() + 40, b.get_y() + b.get_height()/2, f"{int(r['titles']):,} ({r['share_pct']:.1f}%)", va="center", fontsize=8.2)

    fig.savefig(DASH_DIR / "Netflix_Catalog_Dashboard_Custom.png", dpi=150)
    plt.close(fig)
    print("Netflix KPIs:", kpi.to_dict())


if __name__ == "__main__":
    main()
