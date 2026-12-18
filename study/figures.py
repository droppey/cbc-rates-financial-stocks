"""The paper's two figures, as SVG files whose bytes do not change between runs."""
import io
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BANK = "#257de0"   # categorical slot 1, the same hue the website uses for the bank group
LIFE = "#f47230"   # categorical slot 2 (below 3:1 on white, so it is always named by the legend)
CUT = "#882255"    # Figure 2 cuts: colorblind-safe wine, distinct from Figure 1's Bank/Life hues
HIKE = "#117777"   # Figure 2 hikes: colorblind-safe teal, distinct from Figure 1's Bank/Life hues
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
DASH = (0, (6, 4))
STYLE = {
    "svg.hashsalt": "cbc-rates-financial-stocks", "svg.fonttype": "path",
    "font.family": "DejaVu Sans", "font.size": 8.5, "text.color": INK,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    "legend.frameon": False, "legend.fontsize": 8,
}
def _save(fig, out: Path) -> None:
    buf = io.BytesIO()
    fig.savefig(buf, format="svg", metadata={"Date": None}, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(buf.getvalue().replace(b"\r\n", b"\n"))


TITLE = {"cut": "Rate cuts", "hike": "Rate increases"}


def paths(res: dict, out: Path) -> None:
    """Figure 1: mean CAR of bank-type and life-insurance-type groups from day −5, for cuts and for increases."""
    days = res["meta"]["rel_days"]
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.8), sharey=True, gridspec_kw={"wspace": 0.08})
        for ax, d in zip(axes, ("cut", "hike")):
            n = res["meta"][f"n_{d}"]
            ax.axhline(0, color=AXIS, linewidth=0.8)
            ax.axvline(0, color=INK2, linewidth=1, linestyle=DASH)
            ax.plot(days, 100 * np.array(res["paths"][d]["life"]), color=LIFE, linewidth=2, label="Life-insurance type")
            ax.plot(days, 100 * np.array(res["paths"][d]["bank"]), color=BANK, linewidth=2, linestyle=DASH,
                    label="Bank type")
            ax.set_title(f"{TITLE[d]} (n = {n})", loc="left", fontsize=8.5)
            ax.set_xlabel("Trading days from day 0")
        axes[0].set_ylabel("Cumulative abnormal return (%)")
        axes[0].legend(loc="lower left")
        _save(fig, out)


def events(res: dict, out: Path) -> None:
    """Figure 2: life minus bank CAR over days 0 to 4 for every decision, by date."""
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(6.5, 2.6))
        ax.axhline(0, color=AXIS, linewidth=0.8)
        specs = (
            ("cut", dict(s=24, marker="o", facecolors=CUT, edgecolors="none", linewidths=0)),
            ("hike", dict(s=26, marker="^", facecolors="none", edgecolors=HIKE, linewidths=1.2)),
        )
        for d, kw in specs:
            ev = [e for e in res["events"] if e["direction"] == d and e["life"]["d0_4"] is not None
                  and e["bank"]["d0_4"] is not None]
            # day of year, so two cuts in the same month do not sit on one vertical line
            x = [int(e["day0"][:4]) + (pd.Timestamp(e["day0"]).day_of_year - 0.5) / 366 for e in ev]
            y = [100 * (e["life"]["d0_4"] - e["bank"]["d0_4"]) for e in ev]
            ax.scatter(x, y, label=TITLE[d], **kw)
        ax.set_ylabel("Life minus bank, days 0–4 (pp)")
        ax.legend(loc="upper right")
        _save(fig, out)


def draw_all(res: dict, out_dir: Path) -> list[Path]:
    files = [Path(out_dir) / n for n in ("fig1_paths.svg", "fig2_events.svg")]
    for draw, f in zip((paths, events), files):
        draw(res, f)
    return files
