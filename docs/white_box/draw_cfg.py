"""Draw CFG figures (numbered circles, double circle = predicate) with matplotlib."""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

from cfg_data import GRAPHS

R = 2.6  # node radius in data units


def draw_graph(g, out_path, dpi=170):
    w, h = g["size"]
    fig, ax = plt.subplots(figsize=(w, h))
    xs = [p[0] for p in g["nodes"].values()]
    ys = [p[1] for p in g["nodes"].values()]
    ax.set_xlim(min(xs) - 12, max(xs) + 16)
    ax.set_ylim(max(ys) + 7, min(ys) - 7)  # inverted y: entry on top
    ax.set_aspect("equal")
    ax.axis("off")

    for u, v, label, rad in g["edges"]:
        (x1, y1), (x2, y2) = g["nodes"][u], g["nodes"][v]
        arrow = FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11, lw=1.15, color="#1a1a1a",
            connectionstyle=f"arc3,rad={rad}", shrinkA=R * 3.3, shrinkB=R * 3.3, zorder=1,
        )
        ax.add_patch(arrow)
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            ln = math.hypot(dx, dy) or 1
            nx, ny = -dy / ln, dx / ln
            off = 2.6 + abs(rad) * ln * 0.25
            side = 1 if rad >= 0 else -1
            if rad == 0:
                side = 1 if (dx >= 0) else -1
                side = -side if ny < 0 else side
            ax.text(mx + nx * off * side, my + ny * off * side, label,
                    fontsize=8.5 if label in ("T", "F") else 7.5, style="italic" if label not in ("T", "F") else "normal",
                    ha="center", va="center", color="#b00020", fontweight="bold", zorder=5,
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))

    for n, (x, y) in g["nodes"].items():
        ax.add_patch(Circle((x, y), R, fc="#ffffff", ec="#111111", lw=1.5, zorder=3))
        if n in g["preds"]:
            ax.add_patch(Circle((x, y), R * 0.78, fc="none", ec="#111111", lw=1.2, zorder=4))
        ax.text(x, y, str(n), ha="center", va="center", fontsize=9.5, fontweight="bold", zorder=6)

    fig.savefig(out_path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    for key, g in GRAPHS.items():
        p = os.path.join(out_dir, f"cfg_{key}.png")
        draw_graph(g, p)
        paths[key] = p
    return paths


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for k, p in draw_all(os.path.join(here, "figures")).items():
        print(p)
