"""Shared matplotlib style for publication figures (IEEE two-column print, 3.5in column).

Palette: validated reference categorical palette (light mode, white surface), fixed slot order; the proposed
method always takes slot 1 (blue) with a thicker line. Secondary encoding = marker shapes (some slots are below
3:1 contrast on white, so identity never relies on color alone; tables carry the exact values).
"""
import matplotlib as mpl
import matplotlib.pyplot as plt

SLOTS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
INK = "#0b0b0b"
INK2 = "#52514e"
GRID = "#e6e5e1"
NEUTRAL = "#8a8984"

COL_W = 3.45  # inches, IEEE column
TEXT_W = 7.16


def setup():
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 7.5,
        "axes.titlesize": 7.5,
        "axes.labelsize": 7.5,
        "xtick.labelsize": 6.8,
        "ytick.labelsize": 6.8,
        "legend.fontsize": 6.5,
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
        "lines.linewidth": 1.2,
        "lines.markersize": 3.6,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    })


def style(k, ours=False):
    """Line style for categorical slot k (0-based). The proposed method: slot 0, thicker, on top."""
    return dict(color=SLOTS[k], marker=MARKERS[k], lw=1.9 if ours else 1.1, ms=4.2 if ours else 3.4,
                zorder=5 if ours else 3, markeredgecolor="white", markeredgewidth=0.4)


def save(fig, path):
    fig.savefig(path)
    plt.close(fig)
