"""
Render Power-BI-styled mockup screenshots of each report page.

Output: ../Australian Property Market Dashboard/screenshots/*.png
"""
from __future__ import annotations
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch
import matplotlib.ticker as mtick

DATA = "/sessions/inspiring-sweet-hopper/mnt/Australian Property Market Dashboard/data"
OUT  = "/sessions/inspiring-sweet-hopper/mnt/Australian Property Market Dashboard/screenshots"
os.makedirs(OUT, exist_ok=True)

# Power BI-like palette
PBI_BG     = "#F3F2F1"
PBI_CARD   = "#FFFFFF"
PBI_INK    = "#252423"
PBI_MUTED  = "#605E5C"
PBI_ACCENT = "#118DFF"
PBI_GREEN  = "#2E8B57"
PBI_RED    = "#C73E1D"
PBI_AMBER  = "#E0A800"

STATE_ORDER = ["NSW","VIC","QLD","SA","WA","TAS","NT","ACT"]
STATE_COLOR = {
    "NSW":"#118DFF","VIC":"#12239E","QLD":"#E66C37","SA":"#6B007B",
    "WA": "#E044A7","TAS":"#744DA9","NT": "#D9B300","ACT":"#00B7C3",
}

state    = pd.read_csv(f"{DATA}/dim_state.csv")
date     = pd.read_csv(f"{DATA}/dim_date.csv")
rppi     = pd.read_csv(f"{DATA}/fact_rppi.csv")
dwell    = pd.read_csv(f"{DATA}/fact_dwelling_values.csv")
rent     = pd.read_csv(f"{DATA}/fact_rent_yield.csv")
income   = pd.read_csv(f"{DATA}/fact_household_income.csv")
afford   = pd.read_csv(f"{DATA}/fact_affordability.csv")
loans    = pd.read_csv(f"{DATA}/fact_lending.csv")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def style_axes(ax):
    ax.set_facecolor(PBI_CARD)
    for s in ("top","right"):
        ax.spines[s].set_visible(False)
    for s in ("left","bottom"):
        ax.spines[s].set_color("#D2D0CE")
    ax.tick_params(colors=PBI_MUTED, labelsize=8)
    ax.grid(axis="y", color="#EDEBE9", linewidth=0.8, zorder=0)

def card(ax, title):
    ax.set_title(title, fontsize=10, color=PBI_INK, weight="600",
                 loc="left", pad=10)

def fmt_aud(x):
    if abs(x) >= 1e6:
        return f"${x/1e6:.2f}M"
    if abs(x) >= 1e3:
        return f"${x/1e3:.0f}K"
    return f"${x:.0f}"

# ---------------------------------------------------------------------------
# Page 1: Overview
# ---------------------------------------------------------------------------
def build_overview():
    fig = plt.figure(figsize=(14, 8.5), facecolor=PBI_BG)
    fig.patch.set_facecolor(PBI_BG)

    gs = GridSpec(
        nrows=20, ncols=24,
        left=0.025, right=0.985, top=0.96, bottom=0.04,
        wspace=0.6, hspace=0.6, figure=fig,
    )

    # Title bar
    ax_title = fig.add_subplot(gs[0:2, 0:24]); ax_title.axis("off")
    ax_title.text(0, 0.55, "Australian Property Market — National Overview",
                  fontsize=18, weight="700", color=PBI_INK)
    ax_title.text(0, 0.05, "ABS RPPI · ABS Dwelling Values · CoreLogic / SQM yields  |  2014Q1 – 2025Q1",
                  fontsize=9.5, color=PBI_MUTED)

    # KPI cards
    last_q = "2024Q4"
    nat_median   = dwell[dwell.quarter_label==last_q].median_dwelling_price_aud.mean()
    nat_yield    = rent[rent.quarter_label==last_q].gross_rental_yield_pct.mean()
    nat_pti      = afford[afford.quarter_label==last_q].price_to_income_ratio.mean()
    nat_loans_q  = loans[loans.quarter_label==last_q].new_loan_commitments_aud_m.sum()/1000
    nat_yoy = ((dwell[dwell.quarter_label=="2024Q4"].median_dwelling_price_aud.mean()
                / dwell[dwell.quarter_label=="2023Q4"].median_dwelling_price_aud.mean())-1)*100

    kpis = [
        ("National Median Price", fmt_aud(nat_median), f"+{nat_yoy:.1f}% YoY",
         PBI_GREEN if nat_yoy>=0 else PBI_RED),
        ("Avg. Gross Yield",      f"{nat_yield:.2f}%", "Capital cities",     PBI_ACCENT),
        ("Avg. Price-to-Income",  f"{nat_pti:.1f}x",   "Demographia method", PBI_AMBER),
        ("Q4-2024 New Lending",   f"${nat_loans_q:.1f}B","All states",       PBI_ACCENT),
    ]
    for i,(lbl,val,sub,col) in enumerate(kpis):
        ax = fig.add_subplot(gs[2:5, i*6:(i+1)*6]); ax.axis("off")
        ax.add_patch(FancyBboxPatch((0,0), 1, 1, transform=ax.transAxes,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            fc=PBI_CARD, ec="#EDEBE9", lw=1.0))
        ax.text(0.05, 0.72, lbl, transform=ax.transAxes,
                fontsize=9, color=PBI_MUTED, weight="600")
        ax.text(0.05, 0.36, val, transform=ax.transAxes,
                fontsize=22, color=PBI_INK, weight="700")
        ax.text(0.05, 0.12, sub, transform=ax.transAxes,
                fontsize=9, color=col, weight="600")

    # Median price by state — bar
    ax = fig.add_subplot(gs[6:13, 0:11])
    style_axes(ax); card(ax, "Median Dwelling Price — by State, 2024Q4")
    snap = (dwell[dwell.quarter_label==last_q]
            .merge(state, on="state_code")
            .sort_values("median_dwelling_price_aud", ascending=True))
    bars = ax.barh(snap.state_code, snap.median_dwelling_price_aud/1000,
                   color=[STATE_COLOR[s] for s in snap.state_code], zorder=2)
    ax.set_xlabel("AUD '000", color=PBI_MUTED, fontsize=8.5)
    for b in bars:
        ax.text(b.get_width()+10, b.get_y()+b.get_height()/2,
                f"${b.get_width():,.0f}K", va="center",
                fontsize=8.5, color=PBI_INK, weight="600")
    ax.set_xlim(0, snap.median_dwelling_price_aud.max()/1000*1.15)

    # RPPI national 8-capitals trend
    ax = fig.add_subplot(gs[6:13, 12:24])
    style_axes(ax); card(ax, "8-Capitals Property Price Index — Sep-2003 = 100")
    ts = rppi[rppi.capital_city=="8-Capitals"].sort_values("quarter_label")
    ax.fill_between(ts.quarter_label, ts.rppi_index, color=PBI_ACCENT, alpha=0.18)
    ax.plot(ts.quarter_label, ts.rppi_index, color=PBI_ACCENT, lw=2.2, zorder=3)
    ticks = ts.quarter_label.iloc[::8]
    ax.set_xticks(ticks); ax.set_xticklabels(ticks, rotation=0)
    ax.set_ylabel("Index", color=PBI_MUTED, fontsize=8.5)

    # Yield vs Affordability scatter
    ax = fig.add_subplot(gs[14:20, 0:11])
    style_axes(ax); card(ax, "Trade-off: Rental Yield vs Affordability  (2024Q4)")
    df = (rent[rent.quarter_label==last_q]
          .merge(afford[afford.quarter_label==last_q], on="state_code")
          .merge(state, on="state_code"))
    for _,r in df.iterrows():
        ax.scatter(r.price_to_income_ratio, r.gross_rental_yield_pct,
                   s=240, c=STATE_COLOR[r.state_code], alpha=0.9,
                   edgecolor="white", lw=1.6, zorder=3)
        ax.text(r.price_to_income_ratio+0.08, r.gross_rental_yield_pct+0.02,
                r.state_code, fontsize=9, color=PBI_INK, weight="600")
    ax.set_xlabel("Price-to-Income Ratio  (lower = more affordable)",
                  color=PBI_MUTED, fontsize=9)
    ax.set_ylabel("Gross Rental Yield (%)", color=PBI_MUTED, fontsize=9)
    ax.axhline(4.0, color="#D2D0CE", lw=0.8, ls="--", zorder=1)
    ax.axvline(5.0, color="#D2D0CE", lw=0.8, ls="--", zorder=1)

    # Lending stacked bar over time
    ax = fig.add_subplot(gs[14:20, 12:24])
    style_axes(ax); card(ax, "Quarterly New Loan Commitments — by State (AUD billions)")
    pivot = (loans.merge(state, on="state_code")
             .pivot(index="quarter_label", columns="state_code",
                    values="new_loan_commitments_aud_m").fillna(0)/1000)
    pivot = pivot[STATE_ORDER]
    bottom = np.zeros(len(pivot))
    for st in STATE_ORDER:
        ax.bar(pivot.index, pivot[st], bottom=bottom,
               color=STATE_COLOR[st], width=0.9, label=st)
        bottom += pivot[st].values
    ticks = pivot.index[::8]
    ax.set_xticks(ticks); ax.set_xticklabels(ticks, rotation=0)
    ax.set_ylabel("AUD billion", color=PBI_MUTED, fontsize=8.5)
    ax.legend(ncol=8, frameon=False, loc="upper left",
              bbox_to_anchor=(0,-0.12), fontsize=8)

    fig.savefig(f"{OUT}/01_overview.png", dpi=160,
                facecolor=PBI_BG, bbox_inches="tight")
    plt.close(fig)
    print("wrote 01_overview.png")


# ---------------------------------------------------------------------------
# Page 2: Median Price Trends
# ---------------------------------------------------------------------------
def build_price_trends():
    fig = plt.figure(figsize=(14, 8.5), facecolor=PBI_BG)
    gs = GridSpec(20, 24, left=.025, right=.985, top=.96, bottom=.04,
                  wspace=.6, hspace=.6, figure=fig)
    ax_t = fig.add_subplot(gs[0:2, :]); ax_t.axis("off")
    ax_t.text(0,.55, "Median Price Trends — by Capital City",
              fontsize=18, weight="700", color=PBI_INK)
    ax_t.text(0,.05, "ABS RPPI 6416.0  ·  Indexed Sep-2003 = 100",
              fontsize=9.5, color=PBI_MUTED)

    # All-capitals lines
    ax = fig.add_subplot(gs[3:13, 0:14]); style_axes(ax)
    card(ax, "Capital City Price Index Over Time")
    pivot = rppi.pivot(index="quarter_label", columns="capital_city",
                       values="rppi_index").sort_index()
    for cap in ["Sydney","Melbourne","Brisbane","Adelaide","Perth",
                "Hobart","Darwin","Canberra"]:
        ax.plot(pivot.index, pivot[cap], lw=2,
                color=STATE_COLOR[
                    {"Sydney":"NSW","Melbourne":"VIC","Brisbane":"QLD",
                     "Adelaide":"SA","Perth":"WA","Hobart":"TAS",
                     "Darwin":"NT","Canberra":"ACT"}[cap]],
                label=cap)
    ticks = pivot.index[::6]
    ax.set_xticks(ticks); ax.set_xticklabels(ticks, rotation=0)
    ax.legend(ncol=4, frameon=False, fontsize=8.5, loc="upper left")
    ax.set_ylabel("Index (Sep-2003 = 100)", color=PBI_MUTED, fontsize=8.5)

    # Top YoY movers
    ax = fig.add_subplot(gs[3:13, 15:24]); style_axes(ax)
    card(ax, "YoY Index Change — 2024Q4 vs 2023Q4")
    cy = pivot.loc["2024Q4"]; py = pivot.loc["2023Q4"]
    yoy = ((cy/py)-1)*100
    yoy = yoy[[c for c in yoy.index if c!="8-Capitals"]].sort_values()
    colors = [PBI_GREEN if v>=0 else PBI_RED for v in yoy]
    bars = ax.barh(yoy.index, yoy.values, color=colors)
    ax.set_xlabel("YoY %", color=PBI_MUTED, fontsize=8.5)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    for b,v in zip(bars, yoy.values):
        ax.text(v+(0.3 if v>=0 else -0.3), b.get_y()+b.get_height()/2,
                f"{v:+.1f}%", va="center",
                ha="left" if v>=0 else "right",
                fontsize=8.5, weight="600", color=PBI_INK)
    ax.axvline(0, color="#888", lw=0.8)

    # Median price (state) heatmap
    ax = fig.add_subplot(gs[14:20, 0:24]); style_axes(ax)
    card(ax, "Median Dwelling Price ($'000) — quarterly heatmap by state")
    h = (dwell.merge(state, on="state_code")
         .pivot(index="state_code", columns="quarter_label",
                values="median_dwelling_price_aud")
         .reindex(STATE_ORDER)/1000)
    im = ax.imshow(h.values, aspect="auto", cmap="YlGnBu", origin="lower")
    ax.set_yticks(range(len(STATE_ORDER))); ax.set_yticklabels(STATE_ORDER)
    cols = h.columns.tolist()
    tick_idx = list(range(0, len(cols), 6))
    ax.set_xticks(tick_idx); ax.set_xticklabels([cols[i] for i in tick_idx])
    cbar = plt.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cbar.set_label("AUD '000", color=PBI_MUTED, fontsize=8.5)
    cbar.ax.tick_params(colors=PBI_MUTED, labelsize=8)

    fig.savefig(f"{OUT}/02_price_trends.png", dpi=160,
                facecolor=PBI_BG, bbox_inches="tight")
    plt.close(fig); print("wrote 02_price_trends.png")


# ---------------------------------------------------------------------------
# Page 3: Rental Yield
# ---------------------------------------------------------------------------
def build_yield_page():
    fig = plt.figure(figsize=(14, 8.5), facecolor=PBI_BG)
    gs = GridSpec(20, 24, left=.025, right=.985, top=.96, bottom=.04,
                  wspace=.6, hspace=.6, figure=fig)
    ax_t = fig.add_subplot(gs[0:2, :]); ax_t.axis("off")
    ax_t.text(0,.55, "Rental Yield Analysis", fontsize=18, weight="700", color=PBI_INK)
    ax_t.text(0,.05, "Gross yield = annual rent / median price  ·  CoreLogic / SQM",
              fontsize=9.5, color=PBI_MUTED)

    # Yield over time per state
    ax = fig.add_subplot(gs[3:13, 0:14]); style_axes(ax)
    card(ax, "Gross Rental Yield Over Time — by State")
    pv = rent.pivot(index="quarter_label", columns="state_code",
                    values="gross_rental_yield_pct").sort_index()
    for st in STATE_ORDER:
        ax.plot(pv.index, pv[st], lw=2, color=STATE_COLOR[st], label=st)
    ticks = pv.index[::6]
    ax.set_xticks(ticks); ax.set_xticklabels(ticks, rotation=0)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    ax.set_ylabel("Gross Yield (%)", color=PBI_MUTED, fontsize=8.5)
    ax.legend(ncol=4, frameon=False, fontsize=8.5, loc="upper left")

    # Median weekly rent vs yield (latest)
    ax = fig.add_subplot(gs[3:13, 15:24]); style_axes(ax)
    card(ax, "Weekly Rent vs Yield — 2024Q4")
    snap = (rent[rent.quarter_label=="2024Q4"]
            .merge(state, on="state_code"))
    for _,r in snap.iterrows():
        ax.scatter(r.median_weekly_rent_aud, r.gross_rental_yield_pct,
                   s=300, c=STATE_COLOR[r.state_code],
                   edgecolor="white", lw=1.6, zorder=3, alpha=0.9)
        ax.text(r.median_weekly_rent_aud+8, r.gross_rental_yield_pct,
                r.state_code, fontsize=9, weight="600", color=PBI_INK,
                va="center")
    ax.set_xlabel("Median Weekly Rent (AUD)", color=PBI_MUTED, fontsize=9)
    ax.set_ylabel("Gross Yield (%)", color=PBI_MUTED, fontsize=9)

    # Yield ranking bar (latest)
    ax = fig.add_subplot(gs[14:20, 0:14]); style_axes(ax)
    card(ax, "Yield Ranking — 2024Q4")
    snap_sorted = snap.sort_values("gross_rental_yield_pct")
    bars = ax.barh(snap_sorted.state_code, snap_sorted.gross_rental_yield_pct,
                   color=[STATE_COLOR[s] for s in snap_sorted.state_code])
    ax.set_xlabel("Gross Yield (%)", color=PBI_MUTED, fontsize=8.5)
    for b,v in zip(bars, snap_sorted.gross_rental_yield_pct):
        ax.text(v+0.05, b.get_y()+b.get_height()/2, f"{v:.2f}%",
                va="center", fontsize=8.5, weight="600", color=PBI_INK)

    # Mini KPI cards (right)
    cards = [
        ("Highest yield", "NT  6.50%", "Darwin", PBI_GREEN),
        ("Lowest yield",  "NSW 3.00%", "Sydney", PBI_RED),
        ("National avg",  "4.21%",     "Q4-2024",PBI_ACCENT),
    ]
    for i,(lbl,val,sub,col) in enumerate(cards):
        ax = fig.add_subplot(gs[14+i*2:14+i*2+2, 15:24]); ax.axis("off")
        ax.add_patch(FancyBboxPatch((0,0),1,1, transform=ax.transAxes,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            fc=PBI_CARD, ec="#EDEBE9"))
        ax.text(.04,.62, lbl, transform=ax.transAxes,
                fontsize=8.5, color=PBI_MUTED, weight="600")
        ax.text(.04,.20, val, transform=ax.transAxes,
                fontsize=18, color=col, weight="700")
        ax.text(.55,.30, sub, transform=ax.transAxes,
                fontsize=9, color=PBI_MUTED)

    fig.savefig(f"{OUT}/03_rental_yield.png", dpi=160,
                facecolor=PBI_BG, bbox_inches="tight")
    plt.close(fig); print("wrote 03_rental_yield.png")


# ---------------------------------------------------------------------------
# Page 4: Affordability
# ---------------------------------------------------------------------------
def build_affordability():
    fig = plt.figure(figsize=(14, 8.5), facecolor=PBI_BG)
    gs = GridSpec(20, 24, left=.025, right=.985, top=.96, bottom=.04,
                  wspace=.6, hspace=.6, figure=fig)
    ax_t = fig.add_subplot(gs[0:2, :]); ax_t.axis("off")
    ax_t.text(0,.55, "Affordability Index — Price-to-Income",
              fontsize=18, weight="700", color=PBI_INK)
    ax_t.text(0,.05, "Demographia median-multiple method  ·  3 = affordable, 5+ = severely unaffordable",
              fontsize=9.5, color=PBI_MUTED)

    # PTI over time (lines)
    ax = fig.add_subplot(gs[3:12, 0:14]); style_axes(ax)
    card(ax, "Price-to-Income Ratio Over Time")
    pv = afford.pivot(index="quarter_label", columns="state_code",
                      values="price_to_income_ratio").sort_index()
    for st in STATE_ORDER:
        ax.plot(pv.index, pv[st], lw=2, color=STATE_COLOR[st], label=st)
    for y, lbl, c in [(3,"Affordable",PBI_GREEN),(5,"Seriously Unaffordable",PBI_AMBER),
                       (7,"Severely Unaffordable",PBI_RED)]:
        ax.axhline(y, color=c, lw=0.9, ls="--", alpha=0.7)
        ax.text(pv.index[2], y+0.1, lbl, fontsize=8, color=c)
    ticks = pv.index[::6]
    ax.set_xticks(ticks); ax.set_xticklabels(ticks, rotation=0)
    ax.set_ylabel("Median price ÷ median annual income",
                  color=PBI_MUTED, fontsize=8.5)
    ax.legend(ncol=4, frameon=False, fontsize=8.5, loc="upper left")

    # Latest PTI bar
    ax = fig.add_subplot(gs[3:12, 15:24]); style_axes(ax)
    card(ax, "PTI by State — 2024Q4")
    snap = afford[afford.quarter_label=="2024Q4"].sort_values("price_to_income_ratio")
    bars = ax.barh(snap.state_code, snap.price_to_income_ratio,
                   color=[PBI_GREEN if v<=4 else PBI_AMBER if v<=7 else PBI_RED
                          for v in snap.price_to_income_ratio])
    for b,v in zip(bars, snap.price_to_income_ratio):
        ax.text(v+0.08, b.get_y()+b.get_height()/2, f"{v:.1f}x",
                va="center", fontsize=9, weight="600", color=PBI_INK)
    ax.axvline(3, color=PBI_GREEN, lw=0.8, ls="--", alpha=0.6)
    ax.axvline(5, color=PBI_AMBER, lw=0.8, ls="--", alpha=0.6)
    ax.set_xlabel("Price-to-income (×)", color=PBI_MUTED, fontsize=8.5)

    # Income vs price scatter
    ax = fig.add_subplot(gs[13:20, 0:24]); style_axes(ax)
    card(ax, "Median Income vs Median Dwelling Price — 2024Q4")
    df = afford[afford.quarter_label=="2024Q4"].merge(state, on="state_code")
    for _,r in df.iterrows():
        ax.scatter(r.median_annual_household_income_aud/1000,
                   r.median_dwelling_price_aud/1000,
                   s=350, c=STATE_COLOR[r.state_code], edgecolor="white",
                   lw=1.6, zorder=3, alpha=0.9)
        ax.text(r.median_annual_household_income_aud/1000+1.5,
                r.median_dwelling_price_aud/1000,
                f"{r.state_code}  ({r.price_to_income_ratio:.1f}x)",
                fontsize=9, weight="600", color=PBI_INK, va="center")
    # Reference lines for PTI multiples
    inc = np.linspace(70,160,50)
    for m, c, lbl in [(3,PBI_GREEN,"3× (affordable)"),
                      (5,PBI_AMBER,"5×"),(7,PBI_RED,"7×")]:
        ax.plot(inc, inc*m, color=c, lw=0.8, ls="--", alpha=0.5)
        ax.text(inc[-1], inc[-1]*m, f"  {lbl}", fontsize=8, color=c, va="center")
    ax.set_xlabel("Median annual household income (AUD '000)",
                  color=PBI_MUTED, fontsize=9)
    ax.set_ylabel("Median dwelling price (AUD '000)",
                  color=PBI_MUTED, fontsize=9)

    fig.savefig(f"{OUT}/04_affordability.png", dpi=160,
                facecolor=PBI_BG, bbox_inches="tight")
    plt.close(fig); print("wrote 04_affordability.png")


if __name__ == "__main__":
    build_overview()
    build_price_trends()
    build_yield_page()
    build_affordability()
    print("Done.")
