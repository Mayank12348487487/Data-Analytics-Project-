"""
Custom SQLite Investigation & SQL City Crime Profile — SQL Murder Mystery
Independently rebuilt in CUSTOM_VERSION; verifies culprit chain + visualizes
SQL City crime distribution with MY DATA ANALYTICS PORTFOLIO watermark.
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
ORIG_DB = ROOT.parent / "database" / "sql-murder-mystery.db"
SQL_PATH = ROOT / "sql" / "custom_analysis.sql"
QOUT_DIR, DASH_DIR = ROOT/"data/query_outputs", ROOT/"dashboards"
for d in (QOUT_DIR, DASH_DIR):
    d.mkdir(parents=True, exist_ok=True)

NAVY, TEAL, AMBER, CRIMSON, SLATE = "#0F2942", "#0D9488", "#D97706", "#DC2626", "#64748B"
BG_CANVAS, CARD_BG, CARD_BORDER, TEXT_DARK, TEXT_MUTED = "#F8FAFC", "#FFFFFF", "#CBD5E1", "#0F172A", "#475569"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": CARD_BORDER, "axes.spines.top": False, "axes.spines.right": False, "axes.facecolor": CARD_BG, "figure.facecolor": BG_CANVAS})


def main():
    con = sqlite3.connect(ORIG_DB)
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

    ct = res["crime_types_city_summary"].sort_values("incidents")
    culp = res["murder_mystery_culprit_chain"]

    fig = plt.figure(figsize=(14, 7.5), dpi=150)
    gs = gridspec.GridSpec(2, 1, figure=fig, height_ratios=[1.6, 1.0], hspace=0.35, left=0.12, right=0.96, top=0.84, bottom=0.09)
    fig.text(0.025, 0.955, "SQL Murder Mystery: Relational Investigation & Crime Profile", fontsize=15.5, fontweight="bold", color=NAVY, va="top")
    fig.text(0.025, 0.915, "Verified Relational Join Chain across 8 Tables in sql-murder-mystery.db", fontsize=9.2, color=TEXT_MUTED, va="top")
    fig.text(0.975, 0.952, "MY DATA ANALYTICS PORTFOLIO", fontsize=9.2, fontweight="bold", color="#FFFFFF", ha="right", va="top",
             bbox=dict(boxstyle="round,pad=0.36", facecolor=NAVY, edgecolor=TEAL, lw=1.2))
    fig.text(0.025, 0.015, "MY DATA ANALYTICS PORTFOLIO  |  Custom Analytics Dashboard", fontsize=8, color=SLATE)

    ax1 = fig.add_subplot(gs[0]); ax1.set_title("Crime Scene Reports by Offense Type", fontsize=11, fontweight="bold", color=NAVY, loc="left", pad=8)
    b1 = ax1.barh(ct["type"], ct["incidents"], color=[CRIMSON if t == "murder" else NAVY for t in ct["type"]], height=0.6)
    ax1.set_xlim(0, ct["incidents"].max() * 1.18)
    for b, v in zip(b1, ct["incidents"]):
        ax1.text(v + 2, b.get_y() + b.get_height()/2, f"{int(v)}", va="center", fontsize=8.5, fontweight="bold")

    ax2 = fig.add_subplot(gs[1]); ax2.axis("off"); ax2.set_title("Verified Investigation Findings (SQL Join Proof)", fontsize=11, fontweight="bold", color=NAVY, loc="left")
    tbl = ax2.table(cellText=[[r.role, str(r.person_id), r.name, r.plate_number, str(r.transcript)[:78] + "..."] for r in culp.itertuples()],
                    colLabels=["Role", "Person ID", "Name", "License Plate", "Evidence Summary"], loc="center", cellLoc="left")
    tbl.auto_set_font_size(False); tbl.set_fontsize(8.5); tbl.scale(1.0, 1.8)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0: cell.set_facecolor(NAVY); cell.set_text_props(color="#FFFFFF", fontweight="bold")
        else: cell.set_facecolor("#FFFFFF" if r % 2 else "#F1F5F9")
        cell.set_edgecolor(CARD_BORDER)

    fig.savefig(DASH_DIR / "SQL_Murder_Mystery_Summary_Custom.png", dpi=150)
    plt.close(fig)
    print(culp[["role", "person_id", "name", "plate_number"]].to_string(index=False))


if __name__ == "__main__":
    main()
