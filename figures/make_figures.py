"""make_figures.py -- draw the release figures from data shipped in this repository (no hand-typed numbers).

Run from anywhere:  python figures/make_figures.py
Writes figures/dial_ladder.svg (hero) and figures/rate_ratio.svg. Python 3.11, matplotlib 3.x.

Sources: data/delta_powers_c.csv (the proved bound c_m for every degree m = 1..20000, each printed value above its certified
ball; written by tools/build_data.py) and data/headline.json (the broken-ceiling points and the failures at height 17).
The certified balls are about 1e-40 wide, so every plotted bound is exact to far below one pixel.
"""
import csv
import json
import logging
import math
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

BG, BORDER, GRID, AX, TXT = "#1c2026", "#2f353d", "#22272e", "#9aa4ae", "#e8edf2"
ACCENT = "#39ff14"
CAT = ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181"]
plt.rcParams.update({"svg.fonttype": "none", "font.family": ["Segoe UI", "Helvetica", "Arial", "sans-serif"],
                     "font.size": 11, "text.color": TXT, "axes.labelcolor": TXT, "xtick.color": AX,
                     "ytick.color": AX, "axes.edgecolor": BORDER, "figure.facecolor": BG, "axes.facecolor": BG,
                     "svg.hashsalt": "delta-powers"})


def rows():
    with open(os.path.join(ROOT, "data", "delta_powers_c.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def headline():
    with open(os.path.join(ROOT, "data", "headline.json"), encoding="utf-8") as f:
        return json.load(f)["values"]


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8, which="major")
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color(BORDER)


def save(fig, name):
    fig.savefig(os.path.join(HERE, name), format="svg", facecolor=BG, metadata={"Date": None})
    plt.close(fig)


def dial_ladder():
    R = rows()
    H = headline()
    fixed = [(int(r["m"]), float(r["c_m_upper"])) for r in R if r["height_eta0"] == "17"]
    rising = [(int(r["m"]), float(r["c_m_upper"])) for r in R if r["height_eta0"] != "17"]
    assert fixed[-1][0] == 280 and rising[0][0] == 281
    fig, ax = plt.subplots(figsize=(9, 5.2))
    style(ax)
    ms = [m for m, _ in fixed + rising if m >= 2]
    ax.plot(ms, [2 * math.log2(m) / m for m in ms], color=AX, lw=1.6, ls="--", label="2 log2(m)/m (the proved rate)")
    ax.plot([m for m, _ in fixed], [c for _, c in fixed], color=CAT[0], lw=2,
            label="proved bound, fixed height 17 (m = 1..280)")
    ax.plot([m for m, _ in rising], [c for _, c in rising], color=ACCENT, lw=2,
            label="proved bound, height rising with m (m = 281..20000)")
    ax.axhline(0.5, color=CAT[1], lw=2)
    ax.text(1.05, 0.52, "1/2: de Bruijn 1950, every degree", color=CAT[1], ha="left", va="bottom", fontsize=10)
    # the old fixed-height wall: proved up to 280, certified failure at 320, nothing claimed between
    ax.axvspan(281, 319, facecolor=CAT[3], alpha=0.25, lw=1, edgecolor=CAT[3])
    ax.axvline(320, color=CAT[3], lw=2)
    ax.text(380, 0.11, "old wall: at height 17 the\nmethod fails at m = 320\n(certified); 281-319 not run at 17",
            color=CAT[3], ha="left", va="bottom", fontsize=10)
    good = [w for w in H["wall"]["value"] if w["c"]]
    ax.plot([w["m"] for w in good], [float(w["c"]) for w in good], "D", color=CAT[4], ms=8, zorder=5,
            label="past the wall, height raised (%d sealed points)" % len(good))
    last = rising[-1]
    ax.annotate("m = %d: below %s" % (last[0], H["c_20000"]["value"]), (last[0], last[1]), xytext=(-12, 22),
                textcoords="offset points", ha="right", color=TXT, fontsize=10,
                arrowprops=dict(arrowstyle="-", color=AX, lw=1))
    ax.annotate("Delta (m = 1): %s" % H["T_1"]["value"], (1, fixed[0][1]), xytext=(14, -22), textcoords="offset points",
                ha="left", color=TXT, fontsize=10, arrowprops=dict(arrowstyle="-", color=AX, lw=1))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.9, 30000)
    ax.set_ylim(0.001, 1.2)
    ax.set_xlabel("m (the power of Delta; the L-function has degree m + 1), log scale")
    ax.set_ylabel("heat dial: proved bound on Lambda, log scale")
    ax.legend(loc="lower left", frameon=False, fontsize=10)
    fig.tight_layout()
    save(fig, "dial_ladder.svg")
    return {"fixed": len(fixed), "rising": len(rising), "wall_points": len(good)}


def rate_ratio():
    R = rows()
    H = headline()
    pts = [(int(r["m"]), float(r["c_m_times_m_over_log2m_upper"]), r["height_eta0"] == "17") for r in R if int(r["m"]) >= 2]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    style(ax)
    ax.plot([m for m, v, f in pts if f], [v for m, v, f in pts if f], color=CAT[0], lw=2, label="fixed height 17")
    ax.plot([m for m, v, f in pts if not f], [v for m, v, f in pts if not f], color=ACCENT, lw=2,
            label="height rising with m")
    ax.axhline(2, color=AX, lw=1.6, ls="--")
    ax.text(2.2, 2.01, "2: the law c_m < 2 log2(m)/m", color=AX, ha="left", va="bottom", fontsize=10)
    mx, am = H["rate_max_281_20000"]["value"], H["rate_argmax"]["value"]
    ax.plot([am], [float(mx)], "o", color=CAT[1], ms=8, zorder=5)
    ax.annotate("largest: %s at m = %d" % (mx, am), (am, float(mx)), xytext=(-10, -30), textcoords="offset points",
                ha="right", color=TXT, fontsize=10, arrowprops=dict(arrowstyle="-", color=AX, lw=1))
    ax.set_xscale("log")
    ax.set_xlim(1.8, 30000)
    ax.set_ylim(0.8, 2.15)
    ax.set_xlabel("m, log scale")
    ax.set_ylabel("c_m x m / log2(m)  (upper value)")
    ax.legend(loc="lower right", frameon=False, fontsize=10)
    fig.tight_layout()
    save(fig, "rate_ratio.svg")
    return {"max": mx, "argmax": am}


if __name__ == "__main__":
    print("dial_ladder.svg", dial_ladder())
    print("rate_ratio.svg", rate_ratio())
