"""Draw the one-glance summary figure for findings.md -> tpr_tnr.png

Left:  how well the judge agrees with the labels on the test set (TPR, TNR), with 95% Wilson CIs.
Right: raw vs corrected pass rate on 600 new traces.

TPR/TNR/p_obs are computed from the judge_*.jsonl files. The corrected rate and its CI
are copied from report.py's output (judgy's bootstrap is random, so they are fixed here
to keep the figure identical to the report).

Usage (from repo root):
  uv run python modules/03-llm-judge/make_figure.py
"""
import json
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).parent

# From `report.py` (corrected success rate and 95% CI from judgy)
THETA, THETA_LO, THETA_HI = 0.796, 0.715, 0.908

# Reference palette (light mode): one accent hue + gray for the de-emphasised bar
SURFACE, INK, INK2 = "#ffffff", "#191919", "#666666"
GRID, BASE = "#e7e7e7", "#c2c2c2"
ACCENT, MUTED = "#257de0", "#c2c2c2"


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (HERE / name).read_text().splitlines()]


def style(ax) -> None:
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(BASE)
    ax.tick_params(axis="y", length=0, colors=INK, labelsize=9.5, pad=8)
    ax.tick_params(axis="x", length=0, colors=INK2, labelsize=9)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def bar(ax, y, value, lo, hi, color, label, sub=None, height=0.34):
    ax.barh(y, value, height=height, color=color, zorder=2)
    if lo is not None:
        ax.plot([lo, hi], [y, y], color=INK, linewidth=1.6, zorder=3, solid_capstyle="butt")
        for x in (lo, hi):
            ax.plot([x, x], [y - 0.09, y + 0.09], color=INK, linewidth=1.6, zorder=3)
    x_text = (hi if hi is not None else value) + 0.03
    ax.text(x_text, y + (0.07 if sub else 0), label, va="center", ha="left",
            fontsize=12, fontweight="bold", color=INK)
    if sub:
        ax.text(x_text, y - 0.17, sub, va="center", ha="left", fontsize=8.5, color=INK2)


def main() -> None:
    test = load("judge_test.jsonl")
    new = [x for x in load("judge_new.jsonl") if x["judge"] in ("Pass", "Fail")]
    n_pass = sum(x["human"] == "Pass" for x in test)
    n_fail = sum(x["human"] == "Fail" for x in test)
    tp = sum(x["human"] == "Pass" and x["judge"] == "Pass" for x in test)
    tn = sum(x["human"] == "Fail" and x["judge"] == "Fail" for x in test)
    p_obs = sum(x["judge"] == "Pass" for x in new) / len(new)

    plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "DejaVu Sans"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9), facecolor=SURFACE,
                               gridspec_kw={"width_ratios": [1, 1], "wspace": 0.62})

    # --- Panel A: judge vs labels (test set)
    style(a)
    lo, hi = wilson(tp, n_pass)
    bar(a, 1, tp / n_pass, lo, hi, ACCENT, f"{tp / n_pass:.0%}", f"{tp} of {n_pass}")
    lo, hi = wilson(tn, n_fail)
    bar(a, 0, tn / n_fail, lo, hi, ACCENT, f"{tn / n_fail:.0%}", f"{tn} of {n_fail}")
    a.set_yticks([1, 0])
    a.set_yticklabels(["Recipes that follow\nthe diet: judge\nalso passed (TPR)", "Recipes that break\nthe diet: judge\nalso failed (TNR)"])
    a.set_xlim(0, 1.32)
    a.set_ylim(-0.6, 1.6)
    a.set_title("Does the judge agree with the labels?", loc="left", fontsize=12.5,
                fontweight="bold", color=INK, pad=22)
    a.text(0, 1.04, "Test set, 66 traces. Whiskers: 95% confidence interval",
           transform=a.transAxes, fontsize=9, color=INK2)

    # --- Panel B: raw vs corrected pass rate
    style(b)
    bar(b, 1, p_obs, None, None, MUTED, f"{p_obs:.0%}", "judge's own count")
    bar(b, 0, THETA, THETA_LO, THETA_HI, ACCENT, f"{THETA:.0%}",
        f"95% CI {THETA_LO:.0%} to {THETA_HI:.0%}")
    b.set_yticks([1, 0])
    b.set_yticklabels(["Raw pass rate", "Corrected for\njudge errors"])
    b.set_xlim(0, 1.32)
    b.set_ylim(-0.6, 1.6)
    b.set_title("How often does the bot meet the restriction?", loc="left", fontsize=12.5,
                fontweight="bold", color=INK, pad=22)
    b.text(0, 1.04, "600 new traces. The judge is too strict, so the raw rate is too low",
           transform=b.transAxes, fontsize=9, color=INK2)

    fig.text(0.012, 0.015,
             "Labels were AI-drafted and not human-reviewed; traces are from the course bot "
             "and 60 hard edge-case queries. Treat as a method demo.",
             fontsize=8, color=INK2)
    fig.subplots_adjust(left=0.13, right=0.985, top=0.80, bottom=0.17)
    out = HERE / "tpr_tnr.png"
    fig.savefig(out, dpi=200, facecolor=SURFACE)
    print(f"wrote {out}  (TPR {tp}/{n_pass}, TNR {tn}/{n_fail}, p_obs {p_obs:.3f})")


if __name__ == "__main__":
    main()
