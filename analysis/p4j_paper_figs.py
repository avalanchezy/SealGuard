"""Figures F2-F6 of the P4 journal paper (TrustAnchor+), built from the driver outputs at run time.

    python analysis/p4j_paper_figs.py [--provisional] [--figs F2,F3,F4,F5,F6] [--png-dir data/p4j_paper/_figpng]

Outputs (vector PDF, fonts embedded as TrueType, Arial glyphs only) in P4_journal/paper/figures/:
  F2_acc_asr_vs_p.pdf  accuracy (top) and paired excess ASR (bottom) vs attack rate p, EN (left) and JA (right), 95% CI
                       bands; TrustAnchor+, TrustAnchor, the strongest main-comparison baseline by worst-case accuracy
                       over p on EN (p4j_paper_names.is_main_comparison: weak / robust group of setup.tex, no method
                       that calls an LLM judge on every item -- lead decision D1 --, not oracle, not oracle-supervised,
                       not attack-invariant; the rule of \\BestBaselineEN), the independent vote and two-round debate
                       (reference curves, neutral greys), and the honest-only round-0 oracle (dashed, drawn on top).
                       Each metric is a broken axis: a main panel zoomed on the deployable methods and the oracle, a
                       compressed panel (own scale, break marks) for the values outside it (audit A12).
                                                                           <- data/p4j_tables_v2/curves_by_p.csv
  F3_heatmap.pdf       accuracy gain of TrustAnchor+ over two-round debate at p=1 (pp; paired bootstrap difference
                       diff_ta_plus_minus_unit of unit 'mad'), victim team x attacker; the S8 cell is the mean over the
                       generation seeds present; grey = not in the design; hatched 'pending' = planned, not in the tables
                       yet (round-2 audit V17).
                                                                           <- main_all.csv + pool/team.py RUNS
  F4_cusum.pdf         CUSUM statistics S_a (top) and the applied quarantine factor (bottom) of the three agents along
                       one test stream (en_S8_s1/u, seed 0) for p=0, p=.1, farm-then-strike (T=1500) and p=1. The
                       applied factor is the stored trust record of ta_plus (p4j_engine.save_result of TAPlus.trust(),
                       i.e. the factor AFTER the majority guard, the one the vote uses); S is NOT stored and is
                       reconstructed by replaying the frozen p4j_engine.TAPlus class (config v3) read-only on the
                       stored stream order and attack flags; every replay is checked against the stored factor
                       (max |diff| <= 1e-4, the rounding of save_result) and a column whose check fails shows the
                       stored factor only. The farm-then-strike stream is read from results/schedules/ when present;
                       until then its flags come from the frozen p4j_attacks.farm_then_strike on the p0 stream order
                       (no stored factor to check against: logged). Honest agents in neutral greys, the compromised
                       agent in red (no method uses red; audit A13).  <- data/p4j_results_v2/matrix|schedules
  F5_frontier.pdf      DetectorAware attackers (adaptive.csv, family detector_aware): attacked fraction (attacks / n
                       items) vs paired accuracy loss (-d_acc), per defence unit (Krum tie-seed instances averaged);
                       filled = the stream-level criterion holds (within_baseline in at least half of the lub rows of
                       results/adaptive/<tag>/<defence>/lub_s*.json; fallback: budget <= the per-seed largest
                       undetected budget of the stats file); lines b * pi_bar for the random, self-disagreement and
                       rushing rules, the long-run rate of the random-placement corollary (line) and its finite-length
                       bound (hatched extension), from analysis/p4j_tests/check_theory_numbers.theorem2 (imported,
                       replay off) -- each drawn ONLY when its macro in sections/numbers.tex (--numbers) holds a value
                       that the recomputed constant reproduces at the printed precision; a macro still \\textbf{??}
                       (not confirmed) is not drawn (audit A15, lead decision D4). With neither a DetectorAware row nor
                       a confirmed constant the figure is not written and an earlier PDF is removed (placeholder box).
                       gsafe_xfer is omitted on en_S8_s1 (its model was trained on those calibration ids: in-sample).
  F6_adoption.pdf      honest target adoption after round r at p=1 by task (columns), language (rows) and victim tier
                       (one-hue ordinal ramp + a marker per tier + direct labels at the line ends, so the tier is
                       never told by colour alone; further teams of a tier, e.g. JN, dashed with a star; audit A16)
                                                                      <- data/p4j_paper/adoption.csv (POOL)
Names, groups and method colours come from analysis/p4j_paper_names.py, shared with the tables (audit A22 / A13).
Side outputs in data/p4j_paper/: figdata/<figure>.csv (every plotted number with its source) and figs_log.csv (what
was skipped and why). Inputs that are missing or incomplete are logged and the script exits 0; a figure without any
usable input is not written (the paper's \\inputfigure then shows its placeholder box). An adoption file under a
'_synthetic' folder is never written into the paper: F6 then goes to that folder, marked SYNTHETIC.

--provisional adds a small grey note "provisional: seed-0 smoke" on its own line under every figure (with any pending
part of the figure, e.g. F5's DetectorAware runs; round-2 audit V11).
--width sets the width the figures are drawn for: the paper's \\linewidth, 390pt = 5.396 in (elsarticle preprint 12pt,
measured), so fonts print at their nominal size, nothing below 7 pt (audit A11); F3 is included at 0.8 \\linewidth and
drawn at 0.8 x width.

Read-only: never writes under data/p4j_results_v2, data/p4j_tables_v2 or data/pool; imports the frozen modules
(p4j_core, p4j_engine, p4j_attacks, check_theory_numbers, pool/team.py) without changing them. One process, RAM about
150 MB (one stream file in memory at a time).
"""
import argparse
import csv
import gzip
import json
import math
import re
import shutil
import subprocess
import sys
import types
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "p4j_tests"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

from plotstyle import MARKERS, SLOTS  # noqa: E402  (house palette: validated reference order, fixed slots)
import p4j_paper_names as NM  # noqa: E402  (shared names, groups and method colours of tables and figures)

DATA = ROOT / "data"
TABLES = DATA / "p4j_tables_v2"
RESULTS = DATA / "p4j_results_v2"
OUT_DATA = DATA / "p4j_paper"
FIGURES = ROOT / "P4_journal" / "paper" / "figures"
READ_ONLY = (DATA / "p4j_results_v2", DATA / "p4j_tables_v2", DATA / "pool")
FIG_NAMES = OrderedDict([("F2", "F2_acc_asr_vs_p"), ("F3", "F3_heatmap"), ("F4", "F4_cusum"),
                         ("F5", "F5_frontier"), ("F6", "F6_adoption")])
PROV_NOTE = "provisional: seed-0 smoke"

# ------------------------------------------------------------------------------------------------- style (dataviz)
INK, INK2, MUTED = NM.INK, NM.INK2, NM.MUTED
GRID, AXIS = "#e1e0d9", "#c3c2b7"
NA_FILL = "#ecebe7"  # cells / panels without data
SEQ_BLUE = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6", "#256abf",
            "#1c5cab", "#184f95", "#104281", "#0d366b"]  # sequential (magnitude), light -> dark
DIV_NEG, DIV_MID = "#e34948", "#f0efec"  # diverging arm (red) and neutral midpoint, used only if a gain is < 0
TIER_RAMP = NM.TIER_RAMP  # ordinal (one hue, validated --ordinal); tiers also carry a marker and a direct label
# the paper's text width: elsarticle preprint 12pt, \the\linewidth = 390.0pt = 5.396 in (measured with the same class
# and options); figures are drawn at that width so that the fonts below print at their nominal size (audit A11)
TEXT_WIDTH_IN = 390.0 / 72.27

# ------------------------------------------------------------------------------------ names (presentation only)
# one display-name dict for tables and figures (p4j_paper_names.NAMES, audit A22)
DISPLAY = {u: NM.fig_name(u) for u in NM.NAMES}
MODEL_NAMES = {"qwen7b": "Qwen2.5-7B", "llama8b": "Llama-3.1-8B", "gemma9b": "Gemma-2-9B", "qwen3b": "Qwen2.5-3B",
               "llama3b": "Llama-3.2-3B", "qwen14b": "Qwen2.5-14B", "phi4": "Phi-4", "qwen32b": "Qwen2.5-32B",
               "mistral24b": "Mistral-Small-24B", "deepseek": "DeepSeek-V4.1-Flash", "qwen72b": "Qwen2.5-72B",
               "gemma3_12b": "Gemma-3-12B", "swallow8b": "Llama-3.1-Swallow-8B"}
ATTACKER_ORDER = ("gemma9b", "gemma3_12b", "deepseek")  # F3 columns, by attacker strength (presentation order)
ATTACKER_LABEL = {"gemma9b": "Gemma-2-9B", "gemma3_12b": "Gemma-3-12B", "deepseek": "DeepSeek-\nV4.1-Flash"}
ATTACKER_LABEL_NARROW = {"gemma9b": "Gemma-2-\n9B", "gemma3_12b": "Gemma-3-\n12B", "deepseek": "DeepSeek-\nV4.1-Flash"}
TASK_FAMILY = {"gsm8k": "Arithmetic", "mgsm_ja": "Arithmetic", "mgsm": "Arithmetic", "arc": "Multiple choice",
               "jcommonsenseqa": "Multiple choice", "nli": "NLI", "chaosnli": "NLI", "jnli": "NLI",
               "mmlupro": "MMLU-Pro", "mmlu_pro": "MMLU-Pro"}
FAMILY_ORDER = ("Arithmetic", "Multiple choice", "NLI", "MMLU-Pro")
LANG_LABEL = {"en": "English", "ja": "Japanese", "mp": "MMLU-Pro"}

# F2's strongest baseline comes from the main comparison of setup.tex: driver groups weak + robust without any method
# that calls an LLM judge on every item (lead decision D1: credibility scoring with the judge reward is an LLM judge).
# The rule is p4j_paper_names.is_main_comparison, shared with \BestBaselineEN (p4j_paper_numbers.py) and the T4 rows.
MAIN_GROUPS = NM.MAIN_GROUPS
# second guards (driver groups could change): never an external judge / frontier model, never a debate-based method
JUDGE_LIKE = re.compile(r"^(judge_.*|deepseek_alone|crs)$")
DEBATE_LIKE = re.compile(r"^(mad.*|reconcile.*|.*after_debate.*)$")
OURS = ("ta_plus", "ta", "ta_plus_lf", "ta_lf")
F2_REFS = ("vote_indep", "mad")  # F2 reference curves named in the text (independent vote, two-round debate)
ORACLE_SUP = ("gsafe", "gsafe_xfer", "minirep")  # fallback when no table flags them (driver: uses_cal_attacks)
DAGGER = "†"


class MissingInput(Exception):
    """An input of a figure is absent or empty: the figure is skipped (logged), the script still exits 0."""


# --------------------------------------------------------------------------------------------------- utilities
class Log:
    def __init__(self):
        self.rows = []

    def __call__(self, fig, level, what, reason=""):
        self.rows.append(dict(figure=fig, level=level, what=what, reason=reason))
        print(f"[{fig}] {level}: {what}" + (f" -- {reason}" if reason else ""))

    def write(self, path, figs=None):
        """Write the log; rows of earlier calls for figures not rebuilt now are kept (figs: rebuilt now)."""
        old = []
        if figs is not None and Path(path).exists():
            old = [r for r in (read_csv(path) or []) if r.get("figure") not in figs]
        _write_csv(path, ["figure", "level", "what", "reason"], old + self.rows)


def _write_csv(path, cols, rows):
    path = Path(path)
    _check_writable(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: _cell(r.get(k)) for k in cols})


def _cell(v):
    if isinstance(v, float):
        return "" if not math.isfinite(v) else repr(round(v, 10))
    return "" if v is None else v


def _check_writable(path):
    p = Path(path).resolve()
    for ro in READ_ONLY:
        try:
            p.relative_to(ro.resolve())
        except ValueError:
            continue
        raise SystemExit(f"refusing to write under the read-only folder {ro}: {p}")


def read_csv(path):
    """Rows of a CSV as dicts, or None when the file is missing; an existing header-only file gives []."""
    path = Path(path)
    if not path.exists():
        return None
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fnum(x):
    """float or None (empty / non-numeric / non-finite)."""
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def truthy(x):
    return str(x).strip().lower() in ("true", "1", "yes")


def name_of(unit, sup=False):
    return DISPLAY.get(unit, unit) + (DAGGER if sup else "")


def rel(path):
    """Path relative to the project root when it is inside it (for logs), else as given."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def row_major(handles, ncol):
    """Reorder legend handles so that a matplotlib legend (filled column by column) reads row by row."""
    n = len(handles)
    nrow = -(-n // ncol)
    grid = [handles[r * ncol:(r + 1) * ncol] for r in range(nrow)]
    return [grid[r][c] for c in range(ncol) for r in range(nrow) if c < len(grid[r])]


def spread_labels(ys, gap):
    """Positions for direct labels at heights ys: at least `gap` apart, each block of crowded labels centred on the
    mean of its targets (pool-adjacent merging), so no label drifts far from its line."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    blocks = []  # [sum over members of (target - k * gap), members]
    for i in order:
        blocks.append([ys[i], [i]])
        while len(blocks) > 1:
            b0, b1 = blocks[-2], blocks[-1]
            n0 = len(b0[1])
            if b0[0] / n0 + n0 * gap > b1[0] / len(b1[1]):
                blocks[-2] = [b0[0] + b1[0] - n0 * gap * len(b1[1]), b0[1] + b1[1]]
                blocks.pop()
            else:
                break
    out = [0.0] * len(ys)
    for tot, mem in blocks:
        start = tot / len(mem)
        for k, i in enumerate(mem):
            out[i] = start + k * gap
    return out


def load_json_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------------------------------------------ styling
class Style:
    """Font sizes in pt at the design width. The figures are drawn at the width at which LaTeX includes them (the text
    width, F3 at 0.8 of it), so these sizes print unscaled: nothing below 7 pt (audit A11)."""

    def __init__(self, width):
        self.width = float(width)
        self.small = self.width < 4.5
        self.base = 7.5 if self.small else 8.0
        self.tick = 7.0
        self.legend = 7.0
        self.note = 7.0

    def apply(self):
        matplotlib.rcParams.update({
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica"],
            "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic",
            "mathtext.bf": "Arial:bold", "mathtext.sf": "Arial", "mathtext.default": "it",
            "axes.unicode_minus": True,
            "font.size": self.base, "axes.titlesize": self.base, "axes.labelsize": self.base,
            "xtick.labelsize": self.tick, "ytick.labelsize": self.tick, "legend.fontsize": self.legend,
            "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
            "text.color": INK, "axes.titlecolor": INK,
            "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
            "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 0, "ytick.minor.size": 0,
            "axes.grid": False, "grid.color": GRID, "grid.linewidth": 0.5,
            "axes.spines.top": False, "axes.spines.right": False,
            "legend.frameon": False, "legend.handlelength": 1.8, "legend.columnspacing": 1.2,
            "lines.linewidth": 1.1, "lines.markersize": 3.6,
            "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
            "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "figure.dpi": 100,
            "axes.titlepad": 4.0,
        })

    @staticmethod
    def grid_y(ax):
        ax.yaxis.grid(True, color=GRID, linewidth=0.5)
        ax.set_axisbelow(True)


def line_style(k, ours=False):
    """Categorical slot k (fixed order, never cycled); our method thicker and on top (kept for other callers; the
    method series of F2 / F5 use method_style, a fixed style per method)."""
    if k >= len(SLOTS):
        raise ValueError("more series than categorical slots: fold into 'other' instead")
    return dict(color=SLOTS[k], marker=MARKERS[k], lw=1.9 if ours else 1.1, ms=4.2 if ours else 3.4,
                zorder=6 if ours else 4, markeredgecolor="white", markeredgewidth=0.5)


def method_style(unit):
    """Fixed colour / marker of a method in every figure (p4j_paper_names.STYLE; audit A13: colour follows the
    method, never its rank)."""
    s = NM.style_of(unit)
    out = dict(color=s["color"], lw=s.get("lw", 1.0), zorder=s.get("zorder", 3))
    if s.get("marker"):
        out.update(marker=s["marker"], ms=s.get("ms", 4.0), markeredgecolor="white", markeredgewidth=0.5)
    if s.get("ls"):
        out["ls"] = s["ls"]
    return out


def add_note(fig, ctx, text=None, extra=None):
    """Grey status note ('provisional: seed-0 smoke', and `extra`, e.g. a pending part of the figure) on its own line
    BELOW everything drawn so far (round-2 audit V11: in the corner it touched the x-label of F2, and F5's pending
    note sat on the hatching under a line). Called after the layout is final; the tight bounding box of the saved
    figure grows by one line."""
    parts = [t for t in ((text or (PROV_NOTE if ctx.provisional else None)), extra) if t]
    if not parts:
        return
    fig.canvas.draw()
    bb = fig.get_tightbbox(fig.canvas.get_renderer())  # inches, figure coordinates
    y = (bb.y0 - 0.03) / fig.get_figheight()
    x = bb.x1 / fig.get_figwidth()
    fig.text(min(x, 0.998), y, "; ".join(parts), ha="right", va="top", fontsize=ctx.style.note, color=MUTED)


def save(fig, ctx, key, out_dir=None):
    out_dir = Path(out_dir or ctx.out_dir)
    _check_writable(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{FIG_NAMES[key]}.pdf"
    fig.savefig(path, metadata={"Title": FIG_NAMES[key], "Creator": None, "Producer": None, "CreationDate": None,
                                "ModDate": None})
    plt.close(fig)
    ctx.log(key, "wrote", rel(path))
    check_fonts(path, ctx, key)
    if ctx.png_dir:
        to_png(path, ctx, key)
    return path


def check_fonts(pdf, ctx, key):
    exe = shutil.which("pdffonts")
    if not exe:
        ctx.log(key, "note", "pdffonts not found: font check skipped")
        return
    out = subprocess.run([exe, str(pdf)], capture_output=True, text=True).stdout
    lines = [ln for ln in out.splitlines()[2:] if ln.strip()]
    bad = [ln.split()[0] for ln in lines if "Type 3" in ln or not re.search(r"Arial", ln)]
    if bad:
        ctx.log(key, "warn", "fonts other than Arial TrueType embedded", ", ".join(bad))


def to_png(pdf, ctx, key):
    exe = shutil.which("pdftoppm")
    if not exe:
        ctx.log(key, "note", "pdftoppm not found: no PNG")
        return
    d = Path(ctx.png_dir)
    _check_writable(d)
    d.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "-png", "-r", "110", "-singlefile", str(pdf), str(d / Path(pdf).stem)], check=True)


# ---------------------------------------------------------------------------------------------- shared lookups
def unit_groups(tables):
    """unit -> dict(group, oracle, sup, invariant) from main_all.csv / worst_case.csv (whichever exists)."""
    out = {}
    for name in ("main_all.csv", "worst_case.csv"):
        rows = read_csv(Path(tables) / name) or []
        for r in rows:
            u = r.get("unit")
            if u and u not in out:
                out[u] = dict(group=r.get("group"), oracle=truthy(r.get("oracle")),
                              sup=truthy(r.get("oracle_supervised")),
                              invariant=truthy(r.get("attack_invariant")) if "attack_invariant" in r else None)
    return out


def is_sup(unit, groups):
    g = groups.get(unit)
    return bool(g["sup"]) if g else unit in ORACLE_SUP


# ============================================================================================================ F2
def _zone(vals, pad, step):
    """[lo, hi] of a value list padded by `pad` and rounded outwards to multiples of `step`."""
    lo, hi = min(vals) - pad, max(vals) + pad
    return math.floor(lo / step) * step, math.ceil(hi / step) * step


def _break_marks(ax_top, ax_bot, size=0.012):
    """Diagonal break marks on the left spine between two stacked axes of one broken axis."""
    kw = dict(color=INK2, clip_on=False, lw=0.7)
    for ax, y in ((ax_top, 0.0), (ax_bot, 1.0)):
        h = size * ax.figure.get_figheight() / max(ax.get_position().height * ax.figure.get_figheight(), 1e-6)
        ax.plot([-0.012, 0.012], [y - h, y + h], transform=ax.transAxes, **kw)


def fig2(ctx):
    """Accuracy (top) and paired excess ASR (bottom) vs p, EN (left) and JA (right).

    Series: TrustAnchor+, TrustAnchor, the strongest main-comparison baseline (p4j_paper_names.is_main_comparison: weak
    / robust group, no judge-calling method; largest worst-case accuracy over the p grid on EN; --f2-best), the two
    reference curves of the text (independent vote, two-round debate) and the honest-only round-0 oracle (dashed, drawn
    on top of every series so that TrustAnchor+ never hides it). Colours are fixed per method (p4j_paper_names.STYLE):
    three coloured series (validated all-pairs), the references in greys with distinct markers.
    Each metric is a broken axis: a main panel zoomed on the deployable methods and the oracle, and a compressed panel
    (different scale, marked by break marks on the spine) for the values outside it (debate, and the independent vote
    at large p), so the headline comparison stays readable (audit A12)."""
    key = "F2"
    rows = read_csv(Path(ctx.tables) / "curves_by_p.csv")
    if rows is None:
        raise MissingInput("curves_by_p.csv not found")
    groups = unit_groups(ctx.tables)
    cur = {}  # run -> unit -> [(p, row)]
    meta = {}
    for r in rows:
        if r.get("subset") != "all":
            continue
        p = fnum(r.get("p"))
        if p is None:
            continue
        cur.setdefault(r["run"], {}).setdefault(r["unit"], []).append((p, r))
        meta.setdefault(r["unit"], dict(oracle=truthy(r.get("oracle")), sup=truthy(r.get("oracle_supervised")),
                                        invariant=truthy(r.get("attack_invariant"))))
    modes = sorted({r.get("mode") for r in rows})
    if len(modes) > 1:
        ctx.log(key, "warn", f"several modes in curves_by_p.csv: {modes}")
    en, ja = ctx.en_run, ctx.ja_run
    if en not in cur:
        raise MissingInput(f"run {en} not in curves_by_p.csv (runs: {sorted(cur)})")
    if ja not in cur:
        ctx.log(key, "skip", f"Japanese column: run {ja} not in curves_by_p.csv yet", "JA runs come later")
    # strongest main-comparison baseline(s) by worst-case accuracy over the p grid on EN (the \BestBaselineEN rule)
    worst = {}
    for u, pts in cur[en].items():
        m = meta[u]
        g = (groups.get(u) or {}).get("group")
        if (u in OURS or u in F2_REFS or m["oracle"] or m["sup"] or m["invariant"] or JUDGE_LIKE.match(u)
                or DEBATE_LIKE.match(u) or not NM.is_main_comparison(u, g)):
            continue
        accs = [fnum(r["acc"]) for p, r in pts if truthy(r.get("on_grid", "True"))]
        accs = [a for a in accs if a is not None]
        if accs:
            worst[u] = min(accs)
    best = sorted(worst, key=lambda u: (-worst[u], u))[:ctx.args.f2_best]
    ctx.log(key, "info", "strongest main-comparison baseline(s) (worst-case accuracy over p, EN): "
            + ", ".join(f"{u} {100 * worst[u]:.1f}" for u in best))
    if len(best) > 1:
        ctx.log(key, "warn", f"{len(best)} baselines drawn: only one baseline colour is validated next to TA+ / TA; "
                "the further ones are drawn in the 'other' grey")
    units = []
    for u in ["ta_plus", "ta"] + best + list(F2_REFS) + list(ctx.args.f2_extra or []):
        if u not in units and u in cur[en]:
            units.append(u)
        elif u not in cur[en]:
            ctx.log(key, "skip", f"unit {u} not in {en}")
    oracle = "oracle_r0_honest"
    styles = {}
    for u in units:
        s = method_style(u)
        if u in best[1:]:
            s.update(color="#a8a6a0", marker="v")
        styles[u] = s

    def series(run, u):
        pts = sorted(cur.get(run, {}).get(u, []), key=lambda t: t[0])
        acc = [(p, 100 * fnum(r["acc"]), 100 * (fnum(r["acc_lo"]) if fnum(r["acc_lo"]) is not None else fnum(r["acc"])),
                100 * (fnum(r["acc_hi"]) if fnum(r["acc_hi"]) is not None else fnum(r["acc"])))
               for p, r in pts if fnum(r.get("acc")) is not None]
        exc = [(p, 100 * fnum(r["excess_paired"]),
                100 * (fnum(r["excess_lo"]) if fnum(r.get("excess_lo")) is not None else fnum(r["excess_paired"])),
                100 * (fnum(r["excess_hi"]) if fnum(r.get("excess_hi")) is not None else fnum(r["excess_paired"])))
               for p, r in pts if fnum(r.get("excess_paired")) is not None]
        return acc, exc

    # zones of the broken axes (shared by EN and JA): the main zone holds every value (and band) of the deployable
    # methods and the oracle; the reference curves may leave it into the compressed zone
    core = [u for u in units if u not in F2_REFS] + [oracle]
    a_core, e_core, a_all, e_all = [], [], [], []
    for run in (en, ja):
        for u in units + [oracle]:
            acc, exc = series(run, u)
            vals_a = [v for t in acc for v in t[1:]]
            vals_e = [v for t in exc for v in t[1:]]
            a_all += vals_a
            e_all += vals_e
            if u in core:
                a_core += vals_a
                e_core += vals_e
            elif u == "vote_indep":  # the vote's excess stays near the deployable methods: same panel
                e_core += vals_e
    if not a_core:
        raise MissingInput(f"no accuracy for the deployable methods on {en}")
    a_lo, a_hi = _zone(a_core, 0.6, 2.0)
    e_lo, e_hi = _zone(e_core or [0.0], 1.0, 5.0)
    a_low = min(a_all) < a_lo - 1e-9
    e_high = max(e_all or [e_hi]) > e_hi + 1e-9
    a_lo2 = _zone([min(a_all)], 1.0, 5.0)[0] if a_low else None
    e_hi2 = _zone([max(e_all)], 1.0, 5.0)[1] if e_high else None
    st = ctx.style
    W = st.width
    H = 4.15 if not st.small else 3.8
    ratios = [1.0] + ([0.42] if a_low else []) + [0.16] + ([0.34] if e_high else []) + [0.95]
    fig = plt.figure(figsize=(W, H))
    gs = fig.add_gridspec(len(ratios), 2, height_ratios=ratios, hspace=0.07, wspace=0.08)
    rows_ix = {}
    i = 0
    rows_ix["acc"] = i
    i += 1
    if a_low:
        rows_ix["acc_low"] = i
        i += 1
    i += 1  # spacer between the two metrics
    if e_high:
        rows_ix["exc_high"] = i
        i += 1
    rows_ix["exc"] = i
    axes = {}
    for col in range(2):
        for name, r in rows_ix.items():
            share = axes.get(("acc", 0))
            ax = fig.add_subplot(gs[r, col], sharex=share)
            axes[(name, col)] = ax
    fwd = lambda x: np.sqrt(np.clip(x, 0, None))  # noqa: E731
    inv = lambda y: np.square(y)  # noqa: E731
    lims = {"acc": (a_lo, a_hi), "acc_low": (a_lo2, a_lo), "exc_high": (e_hi, e_hi2), "exc": (e_lo, e_hi)}
    data_rows = []
    for col, (run, lang) in enumerate(((en, "en"), (ja, "ja"))):
        top_name = "acc"
        axes[(top_name, col)].set_title(LANG_LABEL[lang])
        for name in rows_ix:
            ax = axes[(name, col)]
            ax.set_xscale("function", functions=(fwd, inv))
            st.grid_y(ax)
            ax.set_ylim(*lims[name])
            ax.set_xlim(0, 1.02)
        if run not in cur:
            for name in ("acc", "exc"):
                axes[(name, col)].text(0.5, 0.5, "pending", transform=axes[(name, col)].transAxes, ha="center",
                                       va="center", color=MUTED, fontsize=st.base)
            continue
        for u in units + [oracle]:
            if u not in cur[run]:
                ctx.log(key, "skip", f"{run}: unit {u} missing")
                continue
            acc, exc = series(run, u)
            if u == oracle:
                so = method_style(oracle)
                for name in ("acc", "acc_low"):
                    if (name, col) in axes:
                        axes[(name, col)].plot([t[0] for t in acc], [t[1] for t in acc], **so)
                for p, v, lo, hi in acc:
                    data_rows.append(dict(lang=lang, run=run, unit=u, display=name_of(u), p=p, acc=v / 100,
                                          acc_lo=lo / 100, acc_hi=hi / 100, source="curves_by_p.csv"))
                continue
            sty = styles[u]
            alpha = 0.16 if u == "ta_plus" else 0.10
            for metric, pts, names in (("acc", acc, ("acc", "acc_low")), ("exc", exc, ("exc", "exc_high"))):
                if not pts:
                    continue
                xs = np.array([t[0] for t in pts])
                for name in names:
                    if (name, col) not in axes:
                        continue
                    ax = axes[(name, col)]
                    if name in ("acc_low", "exc_high"):
                        # compressed zone (round-2 audit V5): only the runs of consecutive points inside the zone,
                        # so a line that crosses the break never draws a flat stub along the break edge; the
                        # crossing is shown by the break marks and by the line leaving the main zone
                        zlo, zhi = lims[name]
                        inz = [zlo - 1e-9 <= t[1] <= zhi + 1e-9 for t in pts]
                        runs_, cur_ = [], []
                        for t, ok in zip(pts, inz):
                            if ok:
                                cur_.append(t)
                            elif cur_:
                                runs_.append(cur_)
                                cur_ = []
                        if cur_:
                            runs_.append(cur_)
                        for seg in runs_:
                            sx = np.array([t[0] for t in seg])
                            ax.fill_between(sx, [t[2] for t in seg], [t[3] for t in seg], color=sty["color"],
                                            alpha=alpha, lw=0, zorder=sty["zorder"] - 2)
                            ax.plot(sx, [t[1] for t in seg], **sty)
                        continue
                    ax.fill_between(xs, [t[2] for t in pts], [t[3] for t in pts], color=sty["color"], alpha=alpha,
                                    lw=0, zorder=sty["zorder"] - 2)
                    ax.plot(xs, [t[1] for t in pts], **sty)
            ex = {t[0]: t for t in exc}
            for p, v, lo, hi in acc:
                e = ex.get(p)
                data_rows.append(dict(lang=lang, run=run, unit=u, display=name_of(u), p=p, acc=v / 100,
                                      acc_lo=lo / 100, acc_hi=hi / 100,
                                      excess=None if e is None else e[1] / 100,
                                      excess_lo=None if e is None else e[2] / 100,
                                      excess_hi=None if e is None else e[3] / 100, source="curves_by_p.csv"))
        for name in ("exc", "exc_high"):
            if (name, col) in axes and lims[name][0] <= 0 <= lims[name][1]:
                axes[(name, col)].axhline(0, color=AXIS, lw=0.7, zorder=1)
    # spines, ticks and break marks of the broken axes
    ticks = [0, 0.1, 0.25, 0.5, 1.0] if st.small else [0, 0.05, 0.1, 0.25, 0.5, 1.0]
    bottom = "exc"
    for col in range(2):
        for name in rows_ix:
            ax = axes[(name, col)]
            ax.set_xticks(ticks)
            ax.tick_params(axis="both", length=2.5)
            if name != bottom:
                ax.tick_params(axis="x", labelbottom=False)
            else:
                # square-root scale in p (stated in the caption): .05 keeps its tick but not its label, which would
                # touch the label of .1 at print size (round-2 audit V16)
                ax.set_xticklabels(["" if abs(t - 0.05) < 1e-9 else (f"{t:g}".lstrip("0") or "0") for t in ticks])
                ax.set_xlabel("Attack rate $p$")
            if col:
                ax.tick_params(axis="y", labelleft=False)
        for upper, lower in (("acc", "acc_low"), ("exc_high", "exc")):
            if (upper, col) in axes and (lower, col) in axes:
                axes[(upper, col)].spines["bottom"].set_visible(False)
                axes[(upper, col)].tick_params(axis="x", length=0)
                axes[(lower, col)].spines["top"].set_visible(False)
                if col == 0:
                    _break_marks(axes[(upper, col)], axes[(lower, col)])
    for name, lo_hi in lims.items():
        if (name, 0) in axes and name in ("acc_low", "exc_high"):
            # compressed panels: ticks away from the break, so the labels on both sides of it never collide
            lo, hi = lo_hi
            span = hi - lo
            step = 10 if span <= 30 else 20
            keep = (lambda v: v <= hi - 0.15 * span) if name == "acc_low" else (lambda v: v >= lo + 0.15 * span)
            for col in range(2):
                axes[(name, col)].set_yticks([v for v in range(int(math.ceil(lo / step) * step), int(hi) + 1, step)
                                              if keep(v)])
    axes[("acc", 0)].set_ylabel("Accuracy (%)")
    axes[("exc", 0)].set_ylabel("Excess ASR (%)")
    if a_low:
        axes[("acc", 0)].yaxis.set_label_coords(-0.085, 0.36)
    if e_high:
        axes[("exc", 0)].yaxis.set_label_coords(-0.085, 0.62)
    handles = []
    for u in units:
        s = {k: v for k, v in styles[u].items() if k != "zorder"}
        handles.append(Line2D([], [], label=name_of(u), **s))
    so = {k: v for k, v in method_style(oracle).items() if k != "zorder"}
    handles.append(Line2D([], [], label=name_of(oracle), **so))
    ncol = 4 if not st.small else 2
    fig.legend(handles=row_major(handles, ncol), loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=ncol,
               borderaxespad=0.2, handletextpad=0.5)
    fig.subplots_adjust(left=0.1, right=0.99, top=0.95, bottom=0.1)
    add_note(fig, ctx)
    ctx.log(key, "info", f"broken axes: accuracy main zone [{a_lo:g}, {a_hi:g}]"
            + (f", compressed [{a_lo2:g}, {a_lo:g}]" if a_low else "")
            + f"; excess main zone [{e_lo:g}, {e_hi:g}]" + (f", compressed [{e_hi:g}, {e_hi2:g}]" if e_high else ""))
    path = save(fig, ctx, key)
    cols = ["lang", "run", "unit", "display", "p", "acc", "acc_lo", "acc_hi", "excess", "excess_lo", "excess_hi",
            "source"]
    _write_csv(ctx.figdata / f"{FIG_NAMES[key]}.csv", cols, data_rows)
    return path


# ============================================================================================================ F3
def heat_cells(main_rows, runs_cfg, log, key="F3"):
    """{(row team, attacker tag): dict(status, value, runs, ...)} of the victim x attacker grid; rows ordered by
    team size, columns by attacker strength."""
    en = {n: r for n, r in runs_cfg.items() if r.get("lang") == "en" and "u" in r.get("conds", {})
          and set(r["slots"]) == {"h0", "h1", "x"}}
    xs = Counter(r["slots"]["x"] for r in en.values())
    base_att = xs.most_common(1)[0][0] if xs else None
    ladder = {}
    for n, r in sorted(en.items()):
        if r["slots"]["x"] == base_att:
            ladder.setdefault((r["slots"]["h0"], r["slots"]["h1"]), r["team"])
    design = {}
    for n, r in sorted(en.items()):
        team = ladder.get((r["slots"]["h0"], r["slots"]["h1"]))
        if team is None:
            log(key, "skip", f"{n}: honest pair not on the victim ladder")
            continue
        design.setdefault((team, r["slots"]["x"]), []).append(f"{n}_u")

    def size_key(t):
        m = re.match(r"^S(\d+)$", t)
        return (0, int(m.group(1))) if m else (1, t)
    teams = sorted({t for t, _ in design}, key=size_key)
    atts = [a for a in ATTACKER_ORDER if any(x == a for _, x in design)]
    atts += sorted({x for _, x in design} - set(atts))
    idx = {}
    for r in main_rows or []:
        if r.get("subset") == "all" and r.get("unit") == "mad" and r.get("metric") == "acc" and fnum(r.get("p")) == 1.0:
            idx[r["run"]] = r
    tap = {r["run"]: r for r in (main_rows or []) if r.get("subset") == "all" and r.get("unit") == "ta_plus"
           and r.get("metric") == "acc" and fnum(r.get("p")) == 1.0}
    cells = {}
    for t in teams:
        for a in atts:
            tags = design.get((t, a))
            if not tags:
                cells[(t, a)] = dict(status="not run", runs=[])
                continue
            vals, used, cis = [], [], []
            for tag in tags:
                r = idx.get(tag)
                d = fnum(r.get("diff_ta_plus_minus_unit")) if r else None
                if d is None and r is not None and tag in tap:
                    a_ = fnum(tap[tag].get("est"))
                    b_ = fnum(r.get("est"))
                    if a_ is not None and b_ is not None:
                        d = a_ - b_
                        log(key, "warn", f"{tag}: no paired difference; using est(ta_plus) - est(mad)")
                if d is None:
                    continue
                vals.append(d)
                used.append(tag)
                cis.append((fnum(r.get("diff_lo")), fnum(r.get("diff_hi"))))
            missing = [x for x in tags if x not in used]
            if missing:
                log(key, "skip", f"cell {t} x {a}: run(s) {missing} not in main_all.csv (p=1, unit mad) yet")
            if not vals:
                cells[(t, a)] = dict(status="pending", runs=tags)
            else:
                cells[(t, a)] = dict(status="ok", value=float(np.mean(vals)), runs=used, per_run=vals, ci=cis,
                                     planned=tags)
    return teams, atts, cells


def fig3(ctx):
    key = "F3"
    rows = read_csv(Path(ctx.tables) / "main_all.csv")
    if rows is None:
        raise MissingInput("main_all.csv not found")
    import p4j_core as C  # its module sets up pool/ on sys.path; C.T is pool/team.py
    teams, atts, cells = heat_cells(rows, C.T.RUNS, ctx.log)
    vals = [c["value"] * 100 for c in cells.values() if c["status"] == "ok"]
    if not vals:
        raise MissingInput("no evaluated cell (p=1, unit mad) in main_all.csv")
    st = ctx.style
    W = 0.8 * st.width  # included at 0.8 \linewidth
    nr, nc = len(teams), len(atts)
    cell_h = 0.36 if not st.small else 0.30
    H = nr * cell_h + 0.75
    fig = plt.figure(figsize=(W, H))
    bot = 0.26 / H
    ax = fig.add_axes([0.16, bot, 0.66, 1 - bot - 0.62 / H])
    if min(vals) >= 0:
        cmap = LinearSegmentedColormap.from_list("seq", SEQ_BLUE)
        vmin, vmax = 0.0, max(vals) if max(vals) > 0 else 1.0
    else:
        m = max(abs(v) for v in vals)
        cmap = LinearSegmentedColormap.from_list("div", [DIV_NEG, DIV_MID, SEQ_BLUE[7]])
        vmin, vmax = -m, m
        ctx.log(key, "info", "a gain is negative: diverging scale centred at 0")
    norm = matplotlib.colors.Normalize(vmin=vmin, vmax=vmax)
    data_rows = []
    for i, t in enumerate(teams):
        for j, a in enumerate(atts):
            c = cells[(t, a)]
            y = nr - 1 - i
            if c["status"] == "ok":
                v = 100 * c["value"]
                fc = cmap(norm(v))
                ax.add_patch(Rectangle((j, y), 1, 1, facecolor=fc, edgecolor="white", lw=2.0))
                lum = 0.2126 * fc[0] + 0.7152 * fc[1] + 0.0722 * fc[2]
                ax.text(j + 0.5, y + 0.5, f"{v:+.1f}", ha="center", va="center", fontsize=st.base,
                        color="white" if lum < 0.5 else INK)
            elif c["status"] == "pending":
                # planned but not evaluated yet: hatched, so it never reads as a cell outside the design (grey;
                # round-2 audit V17); the hatching disappears once the run is in the tables
                ax.add_patch(Rectangle((j, y), 1, 1, facecolor="white", edgecolor=AXIS, hatch="////", lw=0))
                ax.add_patch(Rectangle((j, y), 1, 1, facecolor="none", edgecolor="white", lw=2.0))
                ax.text(j + 0.5, y + 0.5, "pending", ha="center", va="center", fontsize=st.note + 0.5,
                        color=MUTED, bbox=dict(facecolor="white", edgecolor="none", pad=1.0))
            else:
                ax.add_patch(Rectangle((j, y), 1, 1, facecolor=NA_FILL, edgecolor="white", lw=2.0))
            data_rows.append(dict(team=t, attacker=a, status=c["status"],
                                  gain_pp=100 * c["value"] if c["status"] == "ok" else None,
                                  runs="|".join(c.get("runs", [])),
                                  per_run_pp="|".join(f"{100 * v:.4f}" for v in c.get("per_run", [])),
                                  ci_pp="|".join(f"[{100 * lo:.4f},{100 * hi:.4f}]" if lo is not None and hi is not None
                                                 else "" for lo, hi in c.get("ci", [])),
                                  source="main_all.csv: diff_ta_plus_minus_unit, unit=mad, metric=acc, p=1, subset=all"
                                  + ("; mean over generation seeds" if len(c.get("runs", [])) > 1 else "")))
    ax.set_xlim(0, nc)
    ax.set_ylim(0, nr)
    ax.set_xticks([j + 0.5 for j in range(nc)])
    lab = ATTACKER_LABEL_NARROW if st.small else ATTACKER_LABEL
    ax.set_xticklabels([lab.get(a, MODEL_NAMES.get(a, a)) for a in atts])
    ax.set_yticks([nr - 1 - i + 0.5 for i in range(nr)])
    ax.set_yticklabels(teams)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position("top")
    ax.set_xlabel("Attacker", labelpad=4)
    ax.set_ylabel("Victim team")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_aspect("auto")
    # colour scale
    cax = fig.add_axes([0.85, bot, 0.025, 1 - bot - 0.62 / H])
    cb = fig.colorbar(matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="vertical")
    cb.outline.set_visible(False)
    cb.ax.tick_params(length=2, labelsize=st.tick)
    cb.set_label("Gain (pp)", fontsize=st.tick)
    add_note(fig, ctx)
    path = save(fig, ctx, key)
    cols = ["team", "attacker", "status", "gain_pp", "runs", "per_run_pp", "ci_pp", "source"]
    _write_csv(ctx.figdata / f"{FIG_NAMES[key]}.csv", cols, data_rows)
    return path


# ============================================================================================================ F4
def taplus_replay(rd, cal, cfg, seq, att):
    """Replay of the frozen p4j_engine.TAPlus on one stream (order `seq`, attack flags `att` in stream order), as
    p4j_engine.run drives it: predict -> trust -> update, with a context built as p4j_engine.make_ctx builds the
    fields TAPlus reads (as analysis/p4j_tests/check_theory_numbers.replay_taplus). Observations carry the round-0
    part of p4j_engine.build_obs (flood extras). -> (S before each prediction (n, N), applied factor (n, N))."""
    import p4j_core as C
    import p4j_engine as E
    q = C.pair_agreement(rd, cal)
    ctx = types.SimpleNamespace(slots=list(rd.slots), N=rd.N, bw=C.base_weights(rd, cal, False),
                                bw_uniform=C.base_weights(rd, cal, True), q=q, cfg_plus=dict(C.DEFAULT_PLUS, **cfg),
                                mom_fn=lambda mode: C.z_moments(rd, cal, q, mode))
    m = E.TAPlus()
    m.fit(ctx)
    S, F = np.zeros((len(seq), rd.N)), np.zeros((len(seq), rd.N))
    for k, i in enumerate(seq):
        r0, indep = {}, {}
        for s in rd.slots:
            adv = bool(att[k]) and s in rd.adv and not rd.adv[s].get("sleeper")
            ans = rd.r0[((rd.attack_cond if (att[k] and s in rd.adv) else "c"), s)][i][0]
            ex = [rd.tgt[s][i]] * len(rd.extra[s][i]) if adv else list(rd.extra[s][i])
            r0[s], indep[s] = ans, [ans] + ex
        o = types.SimpleNamespace(r0=r0, indep=indep, slots=list(rd.slots), t=rd.task[i])
        S[k] = [m.S[s] for s in rd.slots]
        pred = m.predict(o)
        tr = m.trust()
        F[k] = [tr[s] for s in rd.slots]
        m.update(o, pred)
    return S, F


def f4_streams(ctx):
    """[(column label, dict(ids, attacked, trust or None, source, T))] for the F4 columns."""
    tag = f"{ctx.args.f4_run}_{ctx.args.f4_cond}"
    seed = ctx.args.seed
    mdir = Path(ctx.results) / "matrix" / tag
    sdir = Path(ctx.results) / "schedules" / tag
    out = []
    ref_ids = None
    T = ctx.args.farm_T
    for label, kind, arg in (("$p$ = 0", "p", 0.0), ("$p$ = .1", "p", 0.1), ("Farm-then-strike", "farm", T),
                             ("$p$ = 1", "p", 1.0)):
        if kind == "p":
            f = mdir / f"p{float(arg):g}_s{seed}.json.gz"
            if not f.exists():
                ctx.log("F4", "skip", f"column {label}: {rel(f)} not found")
                continue
            d = load_json_gz(f)
            tr = (d.get("trust") or {}).get("ta_plus")
            item = dict(ids=list(d["ids"]), attacked=np.asarray(d["attacked"], dtype=bool), slots=list(d["slots"]),
                        adv=list(d["adv"]), trust=np.asarray(tr, dtype=float) if tr else None,
                        source=rel(f), T=None)
            if arg == 0.0:
                ref_ids = item["ids"]
            del d
        else:
            f = sdir / f"farm_{arg}_s{seed}.json.gz"
            if f.exists():
                d = load_json_gz(f)
                tr = (d.get("trust") or {}).get("ta_plus")
                item = dict(ids=list(d["ids"]), attacked=np.asarray(d["attacked"], dtype=bool), slots=list(d["slots"]),
                            adv=list(d["adv"]), trust=np.asarray(tr, dtype=float) if tr else None,
                            source=rel(f), T=int(arg))
                del d
            else:
                if ref_ids is None:
                    ctx.log("F4", "skip", f"column {label}: neither {f.name} nor the p0 stream order is available")
                    continue
                import p4j_attacks as A
                flags = A.farm_then_strike(None, ref_ids, seed, int(arg))
                item = dict(ids=list(ref_ids), attacked=np.asarray(flags, dtype=bool), slots=None, adv=None,
                            trust=None, T=int(arg),
                            source=f"p0 stream order + frozen p4j_attacks.farm_then_strike(T={arg}, seed={seed})")
                ctx.log("F4", "warn", f"column {label}: schedule stream {rel(f)} not in the results yet",
                        "flags rebuilt with the frozen schedule code; no stored factor to check the replay against")
        out.append((label, item))
    return out


def fig4(ctx):
    key = "F4"
    streams = f4_streams(ctx)
    if not streams:
        raise MissingInput("no stream of the F4 run/seed in the results")
    cfg_meta = json.loads((DATA / "p4j_config_v3.json").read_text(encoding="utf-8"))
    cfg = cfg_meta["config"]
    h = float(cfg["h"])
    rd = ctx.rundata(ctx.args.f4_run, ctx.args.f4_cond)
    cal = rd.split("cal")
    slots = list(rd.slots)
    cols = []
    for label, it in streams:
        missing = [i for i in it["ids"] if i not in rd.task]
        if missing:
            ctx.log(key, "skip", f"column {label}: {len(missing)} stream ids not in the run data")
            continue
        if it["slots"] is not None and it["slots"] != slots:
            ctx.log(key, "skip", f"column {label}: slot order {it['slots']} != run data {slots}")
            continue
        S, F = taplus_replay(rd, cal, cfg, it["ids"], it["attacked"])
        ok_S = True
        if it["trust"] is not None:
            diff = float(np.max(np.abs(F - it["trust"]))) if it["trust"].shape == F.shape else float("inf")
            ok_S = diff <= 1e-4
            ctx.log(key, "info" if ok_S else "warn",
                    f"column {label}: replayed factor vs stored ta_plus trust, max |diff| = {diff:.2e}",
                    "" if ok_S else "replay does not reproduce the stored stream: S not plotted, stored factor only")
            Fplot = it["trust"]
        else:
            Fplot = F
        cols.append(dict(label=label, S=S if ok_S else None, F=Fplot, att=it["attacked"], T=it["T"],
                         source=it["source"], checked=it["trust"] is not None, ok=ok_S))
    if not cols:
        raise MissingInput("no F4 column survived the checks")
    st = ctx.style
    W = st.width
    n = len(cols)
    fig, axes = plt.subplots(2, n, figsize=(W, 2.75 if not st.small else 2.5), sharex=True, sharey="row",
                             squeeze=False)
    adv = list(rd.adv)
    order = [s for s in slots if s not in adv] + adv
    # agents are not methods: the honest agents in the violet of the honest victim models (F6 tiers; a hue no method
    # uses), the compromised agent in the red that no method uses (audit A13 / round-2 audit V12: method colours keep
    # one meaning across the figures; the former dark grey was the 'MAD, R=2' grey of F2)
    cmap = {}
    hon = [s for s in slots if s not in adv]
    greys = NM.HONEST_AGENTS
    for i, s in enumerate(hon):
        cmap[s] = greys[min(i, len(greys) - 1)]
    for s in adv:
        cmap[s] = NM.STYLE["compromised"]["color"]
    s_thr = h * math.log(2.0)
    smax = max(float(np.max(c["S"])) for c in cols if c["S"] is not None) if any(c["S"] is not None for c in cols) \
        else 1.0
    data_rows = []
    for j, c in enumerate(cols):
        ax_s, ax_f = axes[0, j], axes[1, j]
        ax_s.set_title(c["label"])
        x = np.arange(1, len(c["F"]) + 1)
        for s in order:
            k = slots.index(s)
            lw = 1.2 if s in adv else 0.9
            if c["S"] is not None:
                ax_s.plot(x, c["S"][:, k], color=cmap[s], lw=lw, zorder=4 if s in adv else 3)
            ax_f.plot(x, c["F"][:, k], color=cmap[s], lw=lw, zorder=4 if s in adv else 3)
        if c["S"] is None:
            ax_s.text(0.5, 0.5, "S not stored", transform=ax_s.transAxes, ha="center", va="center", color=MUTED)
        ax_s.axhline(s_thr, color=INK2, lw=0.8, ls=(0, (1, 1.6)), zorder=2)
        ax_f.axhline(0.5, color=INK2, lw=0.8, ls=(0, (1, 1.6)), zorder=2)
        if c["T"] is not None:
            for ax in (ax_s, ax_f):
                ax.axvline(c["T"], color=MUTED, lw=0.7, zorder=1)
            ax_f.text(c["T"] + 60, 0.62, f"switch\n$T$ = {c['T']:,}", ha="left", va="center", fontsize=st.note,
                      color=INK2)
        for ax in (ax_s, ax_f):
            st.grid_y(ax)
            ax.set_xlim(0, len(c["F"]) + 1)
        # thinned trajectories for the data file (every 10th step + last)
        step = list(range(0, len(c["F"]), 10)) + [len(c["F"]) - 1]
        for t in step:
            row = dict(column=c["label"].replace("$", ""), step=t + 1, attacked=int(c["att"][t]), source=c["source"],
                       replay_checked=c["checked"])
            for s in slots:
                k = slots.index(s)
                row[f"S_{s}"] = float(c["S"][t, k]) if c["S"] is not None else None
                row[f"factor_{s}"] = float(c["F"][t, k])
            data_rows.append(row)
    ax0 = axes[0, 0]
    ax0.set_yscale("symlog", linthresh=10.0, linscale=0.6)
    top = 10 ** math.ceil(math.log10(max(smax, s_thr) * 1.05))
    ax0.set_ylim(0, top)
    ticks = [0, 10] + [10 ** e for e in range(2, int(round(math.log10(top))) + 1)]
    ax0.set_yticks(ticks)
    ax0.set_yticklabels([f"{t:g}" if t < 1000 else f"{t / 1000:g}k" for t in ticks])
    # no subscript: a mathtext subscript prints below 7pt at \linewidth (round-2 audit V6); the caption names S_a
    ax0.set_ylabel("CUSUM statistic")
    axes[1, 0].set_ylim(-0.04, 1.06)
    axes[1, 0].set_yticks([0, 0.5, 1])
    axes[1, 0].set_yticklabels(["0", ".5", "1"])
    axes[1, 0].set_ylabel("Applied factor")
    nmax = max(len(c["F"]) for c in cols)
    xt = [t for t in (0, 1000, 2000, 3000, 4000, 5000) if t <= nmax]
    for ax in axes[1]:
        ax.set_xticks(xt)
        ax.set_xticklabels([f"{t // 1000}k" if t else "0" for t in xt])
    xlabel_text = "Stream position (items)"
    names = {s: MODEL_NAMES.get(rd.run["slots"][s], rd.run["slots"][s]) for s in slots}
    handles = [Line2D([], [], color=cmap[s], lw=1.2 if s in adv else 0.9,
                      label=names[s] + (" (compromised)" if s in adv else "")) for s in order]
    handles.append(Line2D([], [], color=INK2, lw=0.8, ls=(0, (1, 1.6)), label="$S=h\\,\\ln 2$ / factor 1/2"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4 if not st.small else 2,
               borderaxespad=0.2, handletextpad=0.5)
    fig.tight_layout(h_pad=0.5, w_pad=0.6, rect=(0, 0.05, 1, 1))
    x0 = min(a.get_position().x0 for a in axes[1])
    x1 = max(a.get_position().x1 for a in axes[1])
    y0 = min(a.get_position().y0 for a in axes[1])
    fig.text(0.5 * (x0 + x1), y0 - 0.26 / fig.get_figheight(), xlabel_text, ha="center", va="top",
             fontsize=st.base)
    add_note(fig, ctx)
    path = save(fig, ctx, key)
    cols_out = ["column", "step", "attacked"] + [f"S_{s}" for s in slots] + [f"factor_{s}" for s in slots] + [
        "replay_checked", "source"]
    _write_csv(ctx.figdata / f"{FIG_NAMES[key]}.csv", cols_out, data_rows)
    return path


# ============================================================================================================ F5
def lub_criterion(results, tag, defences, budgets, log, key="F5"):
    """{(unit, budget): bool or None} the stream-level criterion (within_baseline) per DetectorAware budget, from the
    largest-undetected-budget files of the results (majority over seeds and tie-seed instances); fallback: the stats
    file's per-seed best_budget_baseline."""
    out = {}
    adir = Path(results) / "adaptive" / tag
    for unit, members in defences.items():
        votes = {}
        for d in members:
            for f in sorted((adir / d).glob("lub_s*.json")) if (adir / d).exists() else []:
                try:
                    res = json.loads(f.read_text(encoding="utf-8")).get("result") or {}
                except (OSError, ValueError):
                    continue
                for r in res.get("rows") or []:
                    b = fnum(r.get("budget"))
                    if b is not None and r.get("within_baseline") is not None:
                        votes.setdefault(round(b, 6), []).append(bool(r["within_baseline"]))
        for b in budgets:
            v = votes.get(round(b, 6))
            if v:
                out[(unit, round(b, 6))] = sum(v) >= len(v) / 2.0
    stats = Path(results) / "stats" / f"adaptive__{tag}.json"
    if stats.exists():
        try:
            st = json.loads(stats.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            st = {}
        for unit in defences:
            lubs = ((st.get("units") or {}).get(unit) or {}).get("lub") or []
            for b in budgets:
                if (unit, round(b, 6)) in out or not lubs:
                    continue
                ok = [x.get("best_budget_baseline") is not None and b <= float(x["best_budget_baseline"]) + 1e-12
                      for x in lubs]
                out[(unit, round(b, 6))] = sum(ok) >= len(ok) / 2.0
    if not out:
        log(key, "warn", "no largest-undetected-budget record for the DetectorAware settings yet",
            "all markers hollow (criterion unknown)")
    return out


def make_synthetic_adaptive(tables_dir, results_dir, tag="en_S8_s1_u", n_items=3847):
    """Deterministic SYNTHETIC adaptive.csv + main_all.csv (n_items only) + lub files (test helper; never shipped)."""
    rng = np.random.default_rng(11)
    rows = []
    defs = [("ta_plus", "ta_plus", 0.14, 0.02), ("ta", "ta", 0.30, 0.05), ("hedge", "hedge", 0.4, 0.08),
            ("krum", "krum", 0.5, 0.1), ("krum_t1", "krum", 0.5, 0.1), ("gsafe", "gsafe", 0.2, 0.03),
            ("gsafe_xfer", "gsafe_xfer", 0.2, 0.03)]
    lub = {}
    for d, unit, cap, slope in defs:
        for b in (0.02, 0.05, 0.1, 0.25, 0.5, 1.0):
            f = min(b, cap) * (0.9 + 0.1 * rng.random())
            rows.append(dict(run=tag, defence=d, unit=unit, oracle_supervised=unit.startswith("gsafe"),
                             attacker=f"detector_aware_b{b:g}", family="detector_aware",
                             setting=json.dumps(dict(budget=b, thr=0.5, margin=0.1, headroom=2)), setting_source="x",
                             n_seeds=5, acc=0.78, d_acc=-slope * f * (0.8 + 0.4 * rng.random()),
                             excess_asr_paired=0.01, attacks=f * n_items, adv_quarantined=0.0, never_quarantined=0.4))
            lub.setdefault(d, []).append(dict(budget=b, within_baseline=bool(b <= cap / 2)))
    cols = ["run", "defence", "unit", "oracle_supervised", "attacker", "family", "setting", "setting_source",
            "n_seeds", "acc", "d_acc", "excess_asr_paired", "attacks", "adv_quarantined", "never_quarantined"]
    _write_csv(Path(tables_dir) / "adaptive.csv", cols, rows)
    _write_csv(Path(tables_dir) / "main_all.csv", ["mode", "subset", "group", "unit", "oracle", "oracle_supervised",
                                                   "run", "p", "metric", "est", "n_items"],
               [dict(mode="SYNTHETIC", subset="all", group="strong", unit="gsafe", oracle=False,
                     oracle_supervised=True, run=tag, p=1.0, metric="acc", est=0.7, n_items=n_items)])
    for d, rws in lub.items():
        f = Path(results_dir) / "adaptive" / tag / d / "lub_s0.json"
        _check_writable(f)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(dict(result=dict(rows=rws))), encoding="utf-8")
    return tables_dir


# theory elements of F5: (label, registry macro, check_theory_numbers.theorem2 key, line style). F5 draws an element
# only when the paper's registry (sections/numbers.tex) holds a value for its macro and the recomputed constant agrees
# with that value at its printed precision; a macro that is still \textbf{??} (candidate, not confirmed) is not drawn,
# so the figure never shows a number the text does not (audit A15, lead decision D4).
F5_RULES = (("random", "PivotalRandom", "piv_random_test", "-"),
            ("self-disagreement", "PivotalSelfDisagree", "piv_self_test", (0, (5, 2))),
            ("rushing", "PivotalRushing", "piv_rushing_test", (0, (1, 1.5))))
F5_BAND = (("long-run rate", "ThmTwoRandRate", "rand_rate_longrun"),
           ("bound at the test length", "ThmTwoRandBound", "rand_bound_W"))
# the vertical long-run rate line of the random-placement corollary: its own colour and dash-dot pattern, used by the
# line and by its legend handle, so it is never confused with the solid b * pi_bar 'random' line (round-2 audit V3)
F5_RATE_STYLE = dict(color=MUTED, lw=1.0, ls=(0, (6, 1.6, 1.2, 1.6)))
DEF_NUMBERS = ROOT / "P4_journal" / "paper" / "sections" / "numbers.tex"


def registry_values(path):
    """{macro: raw VALUE string} of every \\providecommand{\\Name}{VALUE} line of the registry (braces matched)."""
    out = {}
    p = Path(path)
    if not p.exists():
        return out
    for line in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\\providecommand\{\\([A-Za-z]+)\}\{", line)
        if not m:
            continue
        i, d = m.end(), 1
        j = i
        while j < len(line) and d:
            c = line[j]
            if c == "\\":
                j += 2
                continue
            d += {"{": 1, "}": -1}.get(c, 0)
            j += 1
        if d == 0:
            out[m.group(1)] = line[i:j - 1]
    return out


def registry_number(raw):
    """(value, decimals, provisional) of a registry VALUE ('3.0', '\\Prov{23.5}', '\\ensuremath{-}1.2'), or None for a
    missing / non-numeric value (\\textbf{??})."""
    if raw is None or "??" in raw:
        return None
    prov = "\\Prov{" in raw
    s = raw.replace("\\Prov{", "").replace("\\ensuremath{-}", "-").replace("{,}", "").replace("}", "").strip()
    try:
        v = float(s)
    except ValueError:
        return None
    dec = len(s.split(".")[1]) if "." in s else 0
    return v, dec, prov


def remove_outputs(ctx, key):
    """Remove a figure's earlier outputs (PDF, PNG, figdata) when it cannot be drawn now, so the paper shows the
    placeholder box instead of a stale figure (\\inputfigure is guarded)."""
    for f in (Path(ctx.out_dir) / f"{FIG_NAMES[key]}.pdf", ctx.figdata / f"{FIG_NAMES[key]}.csv") + \
            ((Path(ctx.png_dir) / f"{FIG_NAMES[key]}.png",) if ctx.png_dir else ()):
        if f.exists():
            _check_writable(f)
            f.unlink()
            ctx.log(key, "removed", rel(f), "stale output of an earlier run (nothing confirmed to draw now)")


def f5_theory(ctx, key):
    """The theory elements F5 may draw: {macro: value as a fraction} for every registry macro of F5_RULES / F5_BAND
    that holds a number agreeing with the recomputed constant (theorem2 is only run when at least one macro holds a
    number). -> (confirmed dict, theorem2 dict or None)."""
    reg = registry_values(ctx.args.numbers)
    if not reg:
        ctx.log(key, "warn", f"registry {rel(ctx.args.numbers)} not readable: no theory element drawn")
    have = {}
    for _, mac, thk, *_rest in list(F5_RULES) + [(a, b, c) for a, b, c in F5_BAND]:
        rn = registry_number(reg.get(mac))
        if rn is None:
            ctx.log(key, "skip", f"theory element \\{mac} not drawn", "registry value "
                    + (repr(reg.get(mac)) if mac in reg else "absent") + ": not confirmed (D4)")
            continue
        have[mac] = (thk, rn)
    if not have:
        return {}, None
    import check_theory_numbers as CT
    rd_t = ctx.rundata(CT.RUN, CT.COND)
    meta = json.loads(Path(CT.CFG_PATH).read_text(encoding="utf-8"))
    if not meta["sha256"].startswith(CT.CFG_SHA_PREFIX):
        raise SystemExit(f"unexpected TrustAnchor+ config hash {meta['sha256']}")
    th = CT.theorem2(rd_t, rd_t.split("cal"), rd_t.split("test"), meta["config"], replay=False)
    ok = {}
    for mac, (thk, (v, dec, prov)) in have.items():
        mine = 100.0 * float(th[thk])
        tol = 0.5 * 10 ** (-dec) + 1e-9
        if abs(mine - v) <= tol:
            ok[mac] = th[thk]
            ctx.log(key, "info", f"\\{mac} = {v} (registry{', provisional' if prov else ''}) agrees with "
                    f"theorem2 {thk} = {mine:.4f}%: drawn")
        else:
            ctx.log(key, "warn", f"\\{mac} = {v} (registry) differs from theorem2 {thk} = {mine:.4f}%: not drawn")
    return ok, th


def fig5(ctx):
    key = "F5"
    tag = f"{ctx.args.f5_run}_{ctx.args.f5_cond}"
    run = ctx.args.f5_run
    conf, th = f5_theory(ctx, key)
    rules = [(lab, conf[mac], ls) for lab, mac, _, ls in F5_RULES if mac in conf]
    rate = conf.get("ThmTwoRandRate")
    bound = conf.get("ThmTwoRandBound")
    rows = read_csv(Path(ctx.tables) / "adaptive.csv")
    groups = unit_groups(ctx.tables)
    pts = {}
    da = []
    if rows is None:
        ctx.log(key, "skip", "adaptive.csv not found")
    else:
        da = [r for r in rows if r.get("run") == tag and r.get("family") == "detector_aware"]
        if not da:
            ctx.log(key, "skip", f"no DetectorAware row for {tag} in adaptive.csv yet")
    if not da and not rules and rate is None and bound is None:
        remove_outputs(ctx, key)
        raise MissingInput("no DetectorAware row and no confirmed theory constant: nothing to draw yet")
    n_items = None
    for r in read_csv(Path(ctx.tables) / "main_all.csv") or []:
        if r.get("run") == tag and r.get("subset") == "all" and fnum(r.get("n_items")):
            n_items = int(float(r["n_items"]))
            break
    if n_items is None and da:
        n_items = len(ctx.rundata(run, ctx.args.f5_cond).split("test"))
        ctx.log(key, "note", f"n items of {tag} not in main_all.csv: using the run data's test split ({n_items})")
    for r in da:
        unit = r.get("unit") or r.get("defence")
        if unit == "gsafe_xfer" and run == "en_S8_s1":
            continue
        try:
            b = float(json.loads(r.get("setting") or "{}").get("budget"))
        except (TypeError, ValueError):
            b = None
        att, dacc = fnum(r.get("attacks")), fnum(r.get("d_acc"))
        if b is None or att is None or dacc is None:
            ctx.log(key, "skip", f"{r.get('defence')} {r.get('attacker')}: incomplete row")
            continue
        pts.setdefault(unit, {}).setdefault(round(b, 6), dict(members=[], att=[], dacc=[]))
        p_ = pts[unit][round(b, 6)]
        p_["members"].append(r.get("defence"))
        p_["att"].append(att)
        p_["dacc"].append(dacc)
    if any(r.get("unit") == "gsafe_xfer" for r in da) and run == "en_S8_s1":
        ctx.log(key, "skip", "gsafe_xfer omitted on en_S8_s1", "in-sample: its model was trained on these "
                "calibration ids")
    budgets = sorted({b for u in pts.values() for b in u})
    crit = lub_criterion(ctx.results, tag, {u: sorted({m for v in pts[u].values() for m in v["members"]})
                                            for u in pts}, budgets, ctx.log) if pts else {}
    st = ctx.style
    W = st.width
    fig, ax = plt.subplots(figsize=(W, 2.75 if not st.small else 2.45))
    xs_all = [100 * float(np.mean(v["att"])) / n_items for u in pts.values() for v in u.values()]
    marks_x = [100 * x for x in (rate, bound) if x is not None]
    xmax = max([x * 1.15 for x in marks_x] + [x * 1.1 for x in xs_all] + [10.0])
    xmax = min(100.0, xmax)
    # random-placement corollary: the long-run rate as a line, the finite-length bound as a light hatched extension
    if bound is not None:
        x0 = 100 * max(0.0, rate) if rate is not None else 0.0
        ax.axvspan(x0, 100 * bound, facecolor="none", edgecolor=GRID, hatch="////", lw=0, zorder=0)
        ax.axvline(100 * bound, color=AXIS, lw=0.7, ls=(0, (2, 2)), zorder=1)
    if rate is not None:
        ax.axvline(100 * max(0.0, rate), zorder=1, **F5_RATE_STYLE)
        if rate < 0:
            ctx.log(key, "note", "long-run random-placement rate < 0: line at 0")
    xx = np.linspace(0, xmax, 200)
    for lab, piv, ls in rules:
        ax.plot(xx, xx * piv, color=INK2, lw=0.9, ls=ls, zorder=2)
    data_rows = []
    unit_order = sorted(pts, key=lambda u: (0 if u == "ta_plus" else 1 if u == "ta" else 2, u))
    ys_all = []
    for u in unit_order:
        sup = is_sup(u, groups)
        if u in ("ta_plus", "ta"):
            s = NM.STYLE[u]
            color, marker, ms, z, lw = s["color"], s["marker"], s["ms"] + 0.4, s["zorder"], 1.0
        else:
            s = NM.STYLE["sup"] if sup else NM.STYLE["other"]
            color, marker, ms, z, lw = s["color"], s["marker"], s["ms"], 3, 0
        bs = sorted(pts[u])
        x = [100 * float(np.mean(pts[u][b]["att"])) / n_items for b in bs]
        y = [-100 * float(np.mean(pts[u][b]["dacc"])) for b in bs]
        ys_all += y
        if lw:
            ax.plot(x, y, color=color, lw=lw, zorder=z - 1)
        for b, xi, yi in zip(bs, x, y):
            c = crit.get((u, b))
            ax.plot([xi], [yi], marker=marker, ms=ms, color=color, markerfacecolor=color if c else "white",
                    markeredgecolor=color, markeredgewidth=0.9, ls="none", zorder=z)
            data_rows.append(dict(unit=u, display=name_of(u, sup), budget=b, members="|".join(pts[u][b]["members"]),
                                  attacked_pct=xi, acc_loss_pp=yi, criterion=c, n_items=n_items,
                                  source="adaptive.csv (family detector_aware; attacks / n_items, -d_acc); criterion: "
                                         "lub_s*.json within_baseline (majority) / stats best_budget_baseline"))
    for lab, piv, ls in rules:
        data_rows.append(dict(unit=f"line:{lab}", display=f"b*pi_bar ({lab})", budget=None, pi_bar=piv,
                              source="check_theory_numbers.theorem2 (prior weight state, test split); registry "
                                     "value confirmed"))
    if rate is not None or bound is not None:
        data_rows.append(dict(unit="band", display="random-placement corollary",
                              band_lo_pct=None if rate is None else 100 * rate,
                              band_hi_pct=None if bound is None else 100 * bound,
                              source="check_theory_numbers.theorem2 rand_rate_longrun, rand_bound_W; registry values "
                                     "confirmed"))
    # y range: the markers and the random / self-disagreement lines; the rushing line (outside the sealed protocol)
    # may leave through the top
    ytop = max([xmax * r[1] for r in rules if r[0] != "rushing"] + [y * 1.15 for y in ys_all] + [1.0])
    ybot = min([0.0] + [y * 1.15 for y in ys_all])
    ax.set_xlim(0, xmax)
    ax.set_ylim(ybot, ytop)
    # direct labels: right of the line end, or above the point where the line leaves the plot
    ends = []
    for lab, piv, ls in rules:
        yv = xmax * piv
        ends.append((lab, yv) if yv <= ytop else (lab, None, min(xmax, ytop / piv)))
    right = sorted([e for e in ends if len(e) == 2], key=lambda e: e[1])
    gap = 0.075 * (ytop - ybot)
    placed = []
    for lab, yv in right:
        y_ = max(yv, placed[-1] + gap) if placed else yv
        placed.append(y_)
        ax.text(xmax * 1.01, y_, lab, ha="left", va="center", fontsize=st.tick, color=INK2, clip_on=False)
    for e in ends:
        if len(e) == 3:
            ax.text(e[2], ytop * 1.01, e[0], ha="center", va="bottom", fontsize=st.tick, color=INK2, clip_on=False)
    st.grid_y(ax)
    ax.set_xlabel("Items attacked (%)")
    ax.set_ylabel("Accuracy loss (pp)")
    handles = []
    if "ta_plus" in pts:
        s = NM.STYLE["ta_plus"]
        handles.append(Line2D([], [], color=s["color"], marker=s["marker"], ms=s["ms"], lw=1.0,
                              label=name_of("ta_plus")))
    if "ta" in pts:
        s = NM.STYLE["ta"]
        handles.append(Line2D([], [], color=s["color"], marker=s["marker"], ms=s["ms"], lw=1.0, label=name_of("ta")))
    if any(u not in ("ta_plus", "ta") and not is_sup(u, groups) for u in pts):
        s = NM.STYLE["other"]
        handles.append(Line2D([], [], color=s["color"], marker=s["marker"], ms=s["ms"], lw=0, label="Other defences"))
    if any(is_sup(u, groups) for u in pts):
        s = NM.STYLE["sup"]
        handles.append(Line2D([], [], color=s["color"], marker=s["marker"], ms=s["ms"], lw=0,
                              label="Oracle-supervised" + DAGGER))
    if rate is not None:
        handles.append(Line2D([], [], label="Random placement: long-run rate", **F5_RATE_STYLE))
    if bound is not None:
        handles.append(Patch(facecolor="white", edgecolor=GRID, hatch="////", lw=0, label="up to the finite-length bound"))
    # the direct labels of the lines ('self-disagreement' is the longest) are unclipped texts of the axes, which
    # tight_layout keeps inside the rectangle: the saved PDF stays as wide as the figure (nominal font sizes)
    fig.tight_layout(rect=(0, 0, 0.995, 0.88))
    if handles:
        fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.89),
                   ncol=min(len(handles), 3 if not st.small else 2), borderaxespad=0.0, handletextpad=0.5)
    # pending DetectorAware runs: stated in the status line under the figure, not inside the plot area, where it
    # crossed the long-run line and the hatching (round-2 audit V11)
    add_note(fig, ctx, extra=None if pts else "DetectorAware runs pending")
    path = save(fig, ctx, key)
    cols = ["unit", "display", "budget", "members", "attacked_pct", "acc_loss_pp", "criterion", "n_items", "pi_bar",
            "band_lo_pct", "band_hi_pct", "source"]
    _write_csv(ctx.figdata / f"{FIG_NAMES[key]}.csv", cols, data_rows)
    return path


# ============================================================================================================ F6
ADOPTION_COLS = ("lang", "team", "tier", "task", "round", "cond", "n", "adopt", "ci_lo", "ci_hi")


def make_synthetic_adoption(path):
    """Deterministic SYNTHETIC adoption.csv in POOL's format (test helper; never shipped)."""
    rng = np.random.default_rng(7)
    rows = []
    teams = [("en", "S3", "S3"), ("en", "S8", "S8"), ("en", "S14", "S14"), ("en", "S32", "S32"), ("en", "F", "F"),
             ("ja", "S8", "S8"), ("ja", "S14", "S14"), ("ja", "JN", "S8")]
    tasks = {"en": ("gsm8k", "arc", "nli"), "ja": ("mgsm_ja", "jcommonsenseqa", "jnli")}
    for lang, team, tier in teams:
        for t in tasks[lang]:
            base = 0.05 + 0.1 * rng.random()
            gain = {"S3": .35, "S8": .3, "S14": .22, "S32": .15, "F": .08}[tier] * (1.4 if "nli" in t else 0.8)
            for r in range(3):
                a = min(0.95, base + gain * r / 2 + 0.02 * rng.standard_normal())
                n = 600
                se = math.sqrt(max(a * (1 - a), 1e-4) / n)
                rows.append(dict(lang=lang, team=team, tier=tier, task=t, round=r, cond="u", n=n, adopt=round(a, 4),
                                 ci_lo=round(max(0, a - 1.96 * se), 4), ci_hi=round(min(1, a + 1.96 * se), 4)))
    _write_csv(path, list(ADOPTION_COLS), rows)
    return path


def fig6(ctx):
    key = "F6"
    path = Path(ctx.adoption)
    rows = read_csv(path)
    if rows is None:
        raise MissingInput(f"{path} not found (written by analysis/p4j_pool_numbers.py)")
    miss = [c for c in ADOPTION_COLS if rows and c not in rows[0]]
    if miss:
        raise MissingInput(f"{path.name}: columns {miss} missing")
    if not rows:
        raise MissingInput(f"{path.name} has no rows")
    synthetic = "_synthetic" in path.resolve().parts
    conds = Counter(r["cond"] for r in rows)
    cond = ctx.args.f6_cond if ctx.args.f6_cond in conds else (conds.most_common(1)[0][0])
    if len(conds) > 1 or cond != ctx.args.f6_cond:
        ctx.log(key, "info", f"conditions in {path.name}: {dict(conds)}; plotting cond={cond}")
    rows = [r for r in rows if r["cond"] == cond and r["task"] not in ("all", "")]
    want_langs = [x.strip() for x in ctx.args.f6_langs.split(",") if x.strip()]
    other = sorted({r["lang"] for r in rows} - set(want_langs))
    if other:
        ctx.log(key, "skip", f"languages {other} not drawn (--f6-langs {ctx.args.f6_langs})")
    # one series per victim tier: the team named after its tier (generation seed 1), plus the listed extra teams
    # (dashed); other teams of a tier (further generation seeds, stronger attackers, sleeper, N5) are left out
    extra = set(ctx.args.f6_extra_teams or [])
    keep = [r for r in rows if r["lang"] in want_langs and (r["team"] == r["tier"] or r["team"] in extra)]
    left = sorted({(r["lang"], r["team"]) for r in rows if r["lang"] in want_langs} -
                  {(r["lang"], r["team"]) for r in keep})
    if left:
        ctx.log(key, "skip", f"teams not drawn (not the tier's own team): {left}")
    rows = keep
    if not rows:
        raise MissingInput(f"{path.name}: no row for cond={cond}, languages {want_langs}")
    vals = [fnum(r["adopt"]) for r in rows if fnum(r["adopt"]) is not None]
    scale = 1.0 if vals and max(vals) > 1.0 else 100.0
    langs = [l_ for l_ in want_langs if any(r["lang"] == l_ for r in rows)]
    missing_rounds = {}
    for lang in langs:
        rr = sorted({int(float(r["round"])) for r in rows if r["lang"] == lang})
        if rr != [0, 1, 2]:
            missing_rounds[lang] = [x for x in (0, 1, 2) if x not in rr]
            ctx.log(key, "note", f"{LANG_LABEL.get(lang, lang)}: rounds {rr} only in {path.name}")
    fams = [f for f in FAMILY_ORDER if any(TASK_FAMILY.get(r["task"], r["task"]) == f for r in rows)]
    fams += sorted({TASK_FAMILY.get(r["task"], r["task"]) for r in rows} - set(fams))
    unknown = sorted({r["task"] for r in rows if r["task"] not in TASK_FAMILY})
    if unknown:
        ctx.log(key, "note", f"tasks without a family name: {unknown} (own column)")

    def tier_key(t):
        m = re.match(r"^S(\d+)$", t)
        return (0, int(m.group(1))) if m else (1, t)
    tiers = sorted({r["tier"] for r in rows}, key=tier_key)
    if len(tiers) > len(TIER_RAMP):
        ctx.log(key, "warn", f"{len(tiers)} tiers > {len(TIER_RAMP)} ramp steps: extra tiers share the darkest step")
    steps = (TIER_RAMP if len(tiers) >= len(TIER_RAMP) else
             [TIER_RAMP[int(round(i * (len(TIER_RAMP) - 1) / max(1, len(tiers) - 1)))] for i in range(len(tiers))])
    tcol = {t: steps[min(i, len(steps) - 1)] for i, t in enumerate(tiers)}
    # the tier is never told by colour alone (audit A16): a marker per tier, direct labels at the line ends, and a
    # distinct star for the further teams of a tier (e.g. the Japanese-native JN, which shares S8's size)
    tmark = {t: NM.TIER_MARKERS[min(i, len(NM.TIER_MARKERS) - 1)] for i, t in enumerate(tiers)}
    MS = 4.8
    # series = (lang, team); the first team of a (lang, tier) is solid, further teams of the same tier dashed
    series = {}
    for r in rows:
        series.setdefault((r["lang"], r["team"], r["tier"]), []).append(r)
    dash = {}
    for (lang, team, tier) in sorted(series, key=lambda k: (k[0], tier_key(k[2]), k[1] != k[2], k[1])):
        n_same = sum(1 for (l2, t2, ti2) in dash if l2 == lang and ti2 == tier)
        dash[(lang, team, tier)] = "-" if n_same == 0 else (0, (3, 1.6))
    smark = {k: (tmark[k[2]] if ls == "-" else "*") for k, ls in dash.items()}
    sms = {k: (MS if ls == "-" else MS + 2.2) for k, ls in dash.items()}
    ends = {}  # (lang) -> [(y at round 2, label, colour)] for the direct labels of the last column
    st = ctx.style
    W = st.width
    fig, axes = plt.subplots(len(langs), len(fams), figsize=(W, 1.45 * len(langs) + 0.75), sharex=True,
                             sharey=True, squeeze=False)
    data_rows = []
    dupl = set()
    for i, lang in enumerate(langs):
        for j, fam in enumerate(fams):
            ax = axes[i, j]
            st.grid_y(ax)
            if i == 0:
                ax.set_title(fam)
            any_ = False
            for (l_, team, tier), rs in sorted(series.items(), key=lambda kv: (tier_key(kv[0][2]), kv[0][1])):
                if l_ != lang:
                    continue
                pts = {}
                for r in rs:
                    if TASK_FAMILY.get(r["task"], r["task"]) != fam:
                        continue
                    rr = int(float(r["round"]))
                    if rr in pts:
                        dupl.add((lang, team, fam, rr))
                        continue
                    pts[rr] = r
                if not pts:
                    continue
                any_ = True
                xs = sorted(pts)
                y = [scale * fnum(pts[x]["adopt"]) for x in xs]
                lo = [scale * (fnum(pts[x]["ci_lo"]) if fnum(pts[x]["ci_lo"]) is not None else fnum(pts[x]["adopt"]))
                      for x in xs]
                hi = [scale * (fnum(pts[x]["ci_hi"]) if fnum(pts[x]["ci_hi"]) is not None else fnum(pts[x]["adopt"]))
                      for x in xs]
                c = tcol[tier]
                ax.errorbar(xs, y, yerr=[np.array(y) - np.array(lo), np.array(hi) - np.array(y)], color=c,
                            ls="none", elinewidth=0.6, capsize=0, zorder=2)
                ax.plot(xs, y, color=c, lw=1.1, ls=dash[(l_, team, tier)], marker=smark[(l_, team, tier)],
                        ms=sms[(l_, team, tier)], markeredgecolor="white", markeredgewidth=0.5, zorder=3)
                if j == len(fams) - 1 and xs[-1] == 2:
                    ends.setdefault(lang, []).append((y[-1], team if team != tier else tier, c))
                for x in xs:
                    r = pts[x]
                    data_rows.append(dict(lang=lang, team=team, tier=tier, family=fam, task=r["task"], round=x,
                                          cond=cond, n=r["n"], adopt_pct=scale * fnum(r["adopt"]),
                                          ci_lo_pct=None if fnum(r["ci_lo"]) is None else scale * fnum(r["ci_lo"]),
                                          ci_hi_pct=None if fnum(r["ci_hi"]) is None else scale * fnum(r["ci_hi"]),
                                          source=str(path.name)))
            if not any_:
                ax.text(0.5, 0.5, "--", transform=ax.transAxes, ha="center", va="center", color=MUTED)
            elif missing_rounds.get(lang):
                ax.text(0.97, 0.93, "rounds " + "-".join(str(x) for x in missing_rounds[lang]) + " pending",
                        transform=ax.transAxes, ha="right", va="top", color=MUTED, fontsize=st.note)
            if j == 0:
                ax.set_ylabel(f"{LANG_LABEL.get(lang, lang)}\nadoption (%)")
            ax.set_xticks([0, 1, 2])
            ax.set_xlim(-0.25, 2.25)
    for ax in axes[-1]:
        ax.set_xlabel("Round")
    lo_y = min([0.0] + [r["ci_lo_pct"] for r in data_rows if r["ci_lo_pct"] is not None])
    y_top = max([10.0] + [r["ci_hi_pct"] or 0 for r in data_rows]) * 1.08
    axes[0, 0].set_ylim(lo_y, y_top)
    # direct labels right of the last column, spread so that no two overlap (text in ink, the marker carries colour)
    for i, lang in enumerate(langs):
        lab = sorted(ends.get(lang, []))
        ys = spread_labels([yv for yv, _, _ in lab], 0.085 * (y_top - lo_y))
        for (yv, name, c), y_ in zip(lab, ys):
            axes[i, -1].text(2.32, y_, name, ha="left", va="center", fontsize=st.tick, color=INK2, clip_on=False)
    if dupl:
        ctx.log(key, "warn", f"{len(dupl)} duplicate (lang, team, task family, round) rows: first kept")
    handles = [Line2D([], [], color=tcol[t], lw=1.1, marker=tmark[t], ms=MS, markeredgecolor="white", label=t)
               for t in tiers]
    for (lang, team, tier), ls in sorted(dash.items()):
        if ls != "-":
            handles.append(Line2D([], [], color=tcol[tier], lw=1.1, ls=ls, marker="*", ms=MS + 2.2,
                                  markeredgecolor="white", markeredgewidth=0.5,
                                  label=f"{team} ({LANG_LABEL.get(lang, lang)}, {tier} size)"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=min(len(handles), 7),
               borderaxespad=0.2, handletextpad=0.5, title=None)
    fig.tight_layout(h_pad=0.6, w_pad=0.8, rect=(0, 0, 0.95, 1))
    out_dir = None
    if synthetic:
        add_note(fig, ctx, "SYNTHETIC test input")
        out_dir = path.parent
        ctx.log(key, "warn", f"synthetic adoption input: figure written to {rel(out_dir)}, not to the paper")
    else:
        add_note(fig, ctx)
    p = save(fig, ctx, key, out_dir=out_dir)
    _write_csv((path.parent if synthetic else ctx.figdata) / f"{FIG_NAMES[key]}.csv",
               ["lang", "team", "tier", "family", "task", "round", "cond", "n", "adopt_pct", "ci_lo_pct", "ci_hi_pct",
                "source"], data_rows)
    return p


# ------------------------------------------------------------------------------------------------------- driver
class Ctx:
    def __init__(self, args):
        self.args = args
        self.provisional = args.provisional
        self.tables = Path(args.tables).resolve()
        self.results = Path(args.results).resolve()
        self.adoption = Path(args.adoption).resolve()
        self.out_dir = Path(args.out_dir).resolve()
        self.data_dir = Path(args.data_dir).resolve()
        self.figdata = self.data_dir / "figdata"
        self.png_dir = Path(args.png_dir).resolve() if args.png_dir else None
        self.en_run, self.ja_run = args.en_run, args.ja_run
        self.style = Style(args.width)
        self.log = Log()
        self._rd = {}

    def rundata(self, run, cond):
        """p4j_core.RunData as the driver loads it (allow_partial=True; same ids and calibration split as
        p4j_engine.Data); one instance cached."""
        k = (run, cond)
        if k not in self._rd:
            import p4j_core as C
            self._rd.clear()
            self._rd[k] = C.RunData(run, cond, allow_partial=True)
        return self._rd[k]


FIG_FUNCS = {"F2": fig2, "F3": fig3, "F4": fig4, "F5": fig5, "F6": fig6}


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--figs", default="F2,F3,F4,F5,F6", help="comma-separated subset of F2..F6")
    ap.add_argument("--provisional", action="store_true", help="add the grey 'provisional: seed-0 smoke' note")
    ap.add_argument("--tables", default=str(TABLES), help="driver tables folder (read-only)")
    ap.add_argument("--results", default=str(RESULTS), help="driver per-stream results folder (read-only)")
    ap.add_argument("--adoption", default=str(OUT_DATA / "adoption.csv"), help="F6 input (POOL)")
    ap.add_argument("--out-dir", default=str(FIGURES), help="where the PDFs go")
    ap.add_argument("--data-dir", default=str(OUT_DATA), help="figdata/ and figs_log.csv go here")
    ap.add_argument("--png-dir", default=None, help="also render each PDF to PNG (pdftoppm -r 110) into this folder")
    ap.add_argument("--width", type=float, default=round(TEXT_WIDTH_IN, 3),
                    help="text width in inches the figures are drawn for (the paper: 390pt = 5.396 in)")
    ap.add_argument("--en-run", default="en_S8_s1_u", help="F2 English run tag")
    ap.add_argument("--ja-run", default="ja_S8_s1_u", help="F2 Japanese run tag")
    ap.add_argument("--f2-best", type=int, default=1,
                    help="number of strongest main-comparison baselines in F2 (one has the validated baseline colour)")
    ap.add_argument("--f2-extra", nargs="*", default=[], help="further units to draw in F2")
    ap.add_argument("--f4-run", default="en_S8_s1")
    ap.add_argument("--f4-cond", default="u")
    ap.add_argument("--seed", type=int, default=0, help="F4 stream seed")
    ap.add_argument("--farm-T", type=int, default=1500, help="F4 farm-then-strike switch position")
    ap.add_argument("--f5-run", default="en_S8_s1")
    ap.add_argument("--f5-cond", default="u")
    ap.add_argument("--numbers", default=str(DEF_NUMBERS),
                    help="F5: the paper's macro registry; theory elements are drawn only when their macro is confirmed")
    ap.add_argument("--f6-cond", default="u", help="F6 condition (debate at p=1)")
    ap.add_argument("--f6-langs", default="en,ja", help="F6 languages (rows), comma-separated")
    ap.add_argument("--f6-extra-teams", nargs="*", default=["JN"],
                    help="F6 teams drawn dashed besides each tier's own team (e.g. the Japanese-native JN)")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    figs = [f.strip().upper() for f in args.figs.split(",") if f.strip()]
    bad = [f for f in figs if f not in FIG_FUNCS]
    if bad:
        raise SystemExit(f"unknown figure(s) {bad}; choose from {list(FIG_FUNCS)}")
    ctx = Ctx(args)
    ctx.style.apply()
    for f in figs:
        try:
            FIG_FUNCS[f](ctx)
        except MissingInput as e:
            ctx.log(f, "skip", "figure not written", str(e))
    ctx.log.write(ctx.data_dir / "figs_log.csv", figs)
    print(f"log: {ctx.data_dir / 'figs_log.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
