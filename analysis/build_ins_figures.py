# -*- coding: utf-8 -*-
"""
Publication-grade vector figure generator for the standalone Elsevier (Knowledge-Based Systems &
Information Sciences) manuscript: SealGuard (Sealed Votes, Label-Free Reputation, and Change-Point Quarantine).

Reads 100% real data from:
  - data/p4j_results_v2/matrix/<team>/p*_s*.meta.json  (20-seed full runs)
  - data/p4j_paper/figdata/F4_cusum.csv
  - data/p4j_paper/figdata/F5_frontier.csv
  - data/p4j_paper/adoption.csv
  - data/p4j_tables_v2/adaptive.csv (when populated)

Outputs vector PDFs (TrueType fonttype=42, Times New Roman + STIX math) to:
  P4_journal/paper/figures/
    - F1_architecture.pdf
    - F2_acc_asr_vs_p.pdf
    - F3_heatmap.pdf
    - F4_cusum.pdf
    - F5_frontier.pdf
    - F6_adoption.pdf
    - F7_model_audit_scorecard.pdf
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Ellipse, Polygon, Rectangle
from matplotlib.lines import Line2D
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RES_MATRIX = ROOT / "data" / "p4j_results_v2" / "matrix"
FIGDATA = ROOT / "data" / "p4j_paper" / "figdata"
ADOPTION_CSV = ROOT / "data" / "p4j_paper" / "adoption.csv"
ADAPTIVE_CSV = ROOT / "data" / "p4j_tables_v2" / "adaptive.csv"
OUT_DIR = ROOT / "P4_journal" / "paper" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------------------
# Unified Elsevier Information Sciences editorial typography & palette
# ------------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "axes.edgecolor": "#4A5568",
    "axes.linewidth": 0.85,
    "xtick.color": "#2D3748",
    "ytick.color": "#2D3748",
    "text.color": "#1A202C",
    "axes.labelcolor": "#1A202C",
    "legend.frameon": False,
})

# Colorblind-safe, refined Information Sciences palette
C_NAVY    = "#1B365D"   # SealGuard primary
C_BLUE    = "#2B6CB0"   # SealGuard vivid
C_TEAL    = "#0F766E"   # DS1-batch / verification accent
C_ORANGE  = "#D95F02"   # SealGuard-R / warning accent
C_CORAL   = "#C53030"   # Compromised agent / MAD / red flag
C_PURPLE  = "#6B46C1"   # Multi-Krum / adaptive
C_AMBER   = "#B7791F"   # Amber caution
C_SLATE   = "#4A5568"   # Independent vote / neutral dark
C_MUTED   = "#718096"   # Subtle labels
C_GRID    = "#E2E8F0"   # Hairline grid
C_GREEN   = "#2F855A"   # Pass / guarantee

# Swimlane pastel palette (MPRec / Nature-Computing standard)
L_APRICOT_BG, L_APRICOT_BD, L_APRICOT_HD = "#FBF3EC", "#E5C1A0", "#C05621"
L_SAGE_BG,    L_SAGE_BD,    L_SAGE_HD    = "#EEF5F0", "#A9CEB8", "#276749"
L_PERI_BG,    L_PERI_BD,    L_PERI_HD    = "#EEF2FA", "#B4C5E4", "#2B4C7E"


# ------------------------------------------------------------------------------
# Data loader for 20-seed matrix results
# ------------------------------------------------------------------------------
def load_team_matrix(team_tag):
    tdir = RES_MATRIX / team_tag
    if not tdir.exists():
        return None
    acc = defaultdict(lambda: defaultdict(list))
    ex = defaultdict(lambda: defaultdict(list))
    fq = defaultdict(lambda: defaultdict(list))
    # Also store per-seed asr & clean_hit so p=1.0 paired excess ASR = asr(p=1) - clean_hit(p=0)
    asr_by_seed = defaultdict(lambda: defaultdict(dict))
    chit_p0_by_seed = defaultdict(dict)
    ps = set()
    n_items = None
    for f in sorted(tdir.glob("*.meta.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        p = float(d["p"])
        seed = int(d["seed"])
        ps.add(p)
        n_items = d.get("n")
        for k, v in d.get("summary", {}).items():
            if "@" in k or v is None:
                continue
            if k.startswith("acc_"):
                acc[k[4:]][p].append(float(v) * 100.0)
            elif k.startswith("excess_asr_"):
                ex[k[11:]][p].append(float(v) * 100.0)
            elif k.startswith("asr_"):
                asr_by_seed[k[4:]][p][seed] = float(v) * 100.0
            elif k.startswith("clean_hit_") and p == 0.0:
                chit_p0_by_seed[k[10:]][seed] = float(v) * 100.0
            elif k.startswith("false_quarantine_"):
                fq[k[17:]][p].append(float(v) * 100.0)
    # Fill p=1.0 excess ASR where summary stored clean_hit=None
    for m, pmap in asr_by_seed.items():
        if 1.0 in pmap and not ex[m][1.0] and m in chit_p0_by_seed:
            for sd, aval in sorted(pmap[1.0].items()):
                if sd in chit_p0_by_seed[m]:
                    ex[m][1.0].append(aval - chit_p0_by_seed[m][sd])
    return dict(acc=acc, ex=ex, fq=fq, ps=sorted(ps), n=n_items, tag=team_tag)


# Paired excess ASR of the official driver (data/p4j_tables_v2/curves_by_p.csv, column excess_paired: attack hits on
# the attacked items minus the hits of the SAME items in the p=0 stream, mean over the 20 stream seeds, with its
# paired-bootstrap 95% CI). This is the quantity of Table 2, F2 of the analysis pipeline and the text macros
# (e.g. \ExcessASRLowTAPlusEN). The per-stream summary key excess_asr_* used above is NOT paired (attacked items
# minus the clean hit rate of the other items of the same stream), so the excess panels read this table instead.
# (2026-12-02, data consistency fix; the accuracy panels are unchanged.)
CURVES_CSV = ROOT / "data" / "p4j_tables_v2" / "curves_by_p.csv"


def load_paired_excess(team_tag):
    """{unit: {p: (est, lo, hi)}} in %, from the driver table; None if the run is not in it yet."""
    if not CURVES_CSV.exists():
        return None
    out = defaultdict(dict)
    with open(CURVES_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["run"] != team_tag or r["subset"] != "all" or r["mode"] != "OFFICIAL" or not r["excess_paired"]:
                continue
            out[r["unit"]][float(r["p"])] = tuple(100.0 * float(r[k]) for k in ("excess_paired", "excess_lo", "excess_hi"))
    return out or None


def mean_ci95(vals):
    arr = np.asarray(vals, dtype=float)
    m = float(np.mean(arr))
    if len(arr) <= 1:
        return m, 0.0
    se = float(np.std(arr, ddof=1)) / math.sqrt(len(arr))
    return m, 1.96 * se


# ------------------------------------------------------------------------------
# Helper primitives for F1 architecture figure
# ------------------------------------------------------------------------------
def rbox(ax, x, y, w, h, fc="#FFFFFF", ec="#CBD5E0", lw=0.9, r=0.012, ls="-", z=2):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z
    )
    ax.add_patch(patch)
    return patch


def arrow(ax, x1, y1, x2, y2, color="#2D3748", lw=1.2, ls="-", rad=0.0, z=5, ms=9):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=f"-|>,head_length={ms*0.55},head_width={ms*0.33}",
        connectionstyle=f"arc3,rad={rad}",
        color=color, linewidth=lw, linestyle=ls, zorder=z,
        shrinkA=1, shrinkB=1
    )
    ax.add_patch(arr)
    return arr


# ==============================================================================
# F1: Clean Minimalist LatentFlowNet-Style Architecture & Verification Schematic
# ==============================================================================
def build_F1():
    s8 = load_team_matrix("en_S8_s1_u")
    acc1_mad  = float(np.mean(s8["acc"]["mad"][1.0]))
    acc1_vote = float(np.mean(s8["acc"]["vote_indep"][1.0]))
    acc1_sg   = float(np.mean(s8["acc"]["ta_plus"][1.0]))
    acc1_orc  = float(np.mean(s8["acc"]["oracle_r0_honest"][1.0]))

    s8_paired = load_paired_excess("en_S8_s1_u")

    def low_exc(m):
        if s8_paired and m in s8_paired and all(p in s8_paired[m] for p in (0.05, 0.1, 0.25)):
            return float(np.mean([s8_paired[m][p][0] for p in (0.05, 0.1, 0.25)]))
        return float(np.mean([
            np.mean(s8["ex"][m][0.05]),
            np.mean(s8["ex"][m][0.1]),
            np.mean(s8["ex"][m][0.25]),
        ]))

    ex_mad  = low_exc("mad")
    ex_vote = low_exc("vote_indep")
    ex_sgr  = low_exc("ta")
    ex_sg   = low_exc("ta_plus")

    # Refined minimalist Elsevier / LatentFlowNet color system (soft surfaces, crisp slate ink)
    BG_S1    = "#F8FAFC"
    BG_S2    = "#FFFFFF"
    BG_S3    = "#F7FAF9"
    BG_R1    = "#F8F9FD"
    BG_R2    = "#FFFFFF"
    BD_CARD  = "#CBD5E1"
    BD_MAIN  = "#94A3B8"
    INK_DARK = "#0F172A"
    INK_MID  = "#334155"
    INK_SUB  = "#64748B"
    ARROW_C  = "#475569"

    CHIP_BLUE_BG,  CHIP_BLUE_BD,  CHIP_BLUE_TX  = "#EEF5FC", "#7CAAD8", "#1E4E79"
    CHIP_TEAL_BG,  CHIP_TEAL_BD,  CHIP_TEAL_TX  = "#ECF7F5", "#6FB5AA", "#1A5E56"
    CHIP_CORAL_BG, CHIP_CORAL_BD, CHIP_CORAL_TX = "#FDF1EE", "#DF8A76", "#A63A24"
    CHIP_AMBER_BG, CHIP_AMBER_BD, CHIP_AMBER_TX = "#FEF8EC", "#DFB366", "#8A5A10"
    CHIP_GRAY_BG,  CHIP_GRAY_BD                 = "#F1F5F9", "#CBD5E1"

    fig = plt.figure(figsize=(10.8, 5.55), dpi=300)
    ax = fig.add_axes([0.005, 0.008, 0.990, 0.984])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def s_arrow(x1, y1, x2, y2, color=ARROW_C, lw=1.05, ls="-", ms=7.2):
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle=f"-|>,head_length={ms*0.58},head_width={ms*0.36}",
            color=color, linewidth=lw, linestyle=ls, zorder=6,
            shrinkA=1.2, shrinkB=1.2,
        )
        ax.add_patch(arr)

    # =========================================================================
    # LEFT COLUMN (x = 0.005 .. 0.635): THREE CLEAN HORIZONTAL STAGES
    # =========================================================================
    lx, lw = 0.005, 0.630

    # -------------------------------------------------------------------------
    # STAGE 1 (top-left): Offline Clean Calibration (parallel constants + frozen config)
    # -------------------------------------------------------------------------
    y1, h1 = 0.790, 0.198
    rbox(ax, lx, y1, lw, h1, fc=BG_S1, ec=BD_CARD, lw=0.95, r=0.012, z=1)
    ax.text(lx + 0.014, y1 + h1 - 0.025,
            "Stage 1: Offline Clean Calibration (estimated once per team; frozen before held-out tests)",
            ha="left", va="center", fontsize=8.2, fontweight="bold", color=INK_DARK, zorder=3)

    cy1 = y1 + 0.078
    bh1 = 0.106
    # Box 1.1: Cal items
    rbox(ax, lx + 0.014, cy1 - bh1 / 2, 0.106, bh1, fc="white", ec=CHIP_GRAY_BD, lw=0.85, r=0.009, z=3)
    ax.text(lx + 0.067, cy1 + 0.017, r"Clean Split $\mathcal{C}_d$", ha="center", va="center", fontsize=7.4, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.067, cy1 - 0.018, "Round-0 answers", ha="center", va="center", fontsize=6.6, color=INK_SUB, zorder=4)

    s_arrow(lx + 0.120, cy1, lx + 0.144, cy1)

    # Grouped container for the two parallel per-team calibration outputs (no fake arrow between them)
    rbox(ax, lx + 0.144, cy1 - bh1 / 2 - 0.005, 0.326, bh1 + 0.010, fc="white", ec=BD_CARD, lw=0.8, ls="--", r=0.010, z=2)
    # Chip 1.2a: Base competence
    rbox(ax, lx + 0.151, cy1 - bh1 / 2 + 0.004, 0.152, bh1 - 0.008, fc=CHIP_BLUE_BG, ec=CHIP_BLUE_BD, lw=0.85, r=0.008, z=3)
    ax.text(lx + 0.227, cy1 + 0.023, "Competence Weight", ha="center", va="center", fontsize=7.1, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)
    ax.text(lx + 0.227, cy1 - 0.003, r"$b_{a,d}=\max\{\ell(\pi_{a,d})+1,.05\}$", ha="center", va="center", fontsize=6.4, color=INK_DARK, zorder=4)
    ax.text(lx + 0.227, cy1 - 0.029, r"(or $b_{a,d}=1$ label-free)", ha="center", va="center", fontsize=6.1, style="italic", color=INK_SUB, zorder=4)

    # Chip 1.2b: Clean null baseline
    rbox(ax, lx + 0.310, cy1 - bh1 / 2 + 0.004, 0.153, bh1 - 0.008, fc=CHIP_TEAL_BG, ec=CHIP_TEAL_BD, lw=0.85, r=0.008, z=3)
    ax.text(lx + 0.3865, cy1 + 0.023, "Clean Null Moments", ha="center", va="center", fontsize=7.1, fontweight="bold", color=CHIP_TEAL_TX, zorder=4)
    ax.text(lx + 0.3865, cy1 - 0.003, r"Pair rates $q_{ab,d}$", ha="center", va="center", fontsize=6.5, color=INK_DARK, zorder=4)
    ax.text(lx + 0.3865, cy1 - 0.029, r"Residual $(\mu_{a,d},\sigma_{a,d})$ (label-free)", ha="center", va="center", fontsize=6.1, color=INK_SUB, zorder=4)

    # Plus sign (not a fake causal arrow) combining team constants with globally frozen v3 config
    ax.text(lx + 0.483, cy1, "+", ha="center", va="center", fontsize=11.0, fontweight="bold", color=INK_SUB, zorder=4)

    # Box 1.3: Frozen config
    rbox(ax, lx + 0.496, cy1 - bh1 / 2, 0.120, bh1, fc=CHIP_AMBER_BG, ec=CHIP_AMBER_BD, lw=0.85, r=0.009, z=3)
    ax.text(lx + 0.556, cy1 + 0.023, "Frozen Config v3", ha="center", va="center", fontsize=7.1, fontweight="bold", color=CHIP_AMBER_TX, zorder=4)
    ax.text(lx + 0.556, cy1 - 0.003, r"$\kappa=.05,\ h=45$", ha="center", va="center", fontsize=6.5, color=INK_DARK, zorder=4)
    ax.text(lx + 0.556, cy1 - 0.029, r"$\lambda=1,\ m=.5$", ha="center", va="center", fontsize=6.5, color=INK_DARK, zorder=4)

    # -------------------------------------------------------------------------
    # STAGE 2 (middle-left): Online Sealed Round 0 & Predictable Weighted Vote
    # -------------------------------------------------------------------------
    y2, h2 = 0.432, 0.336
    rbox(ax, lx, y2, lw, h2, fc=BG_S2, ec=BD_MAIN, lw=1.05, r=0.012, z=1)
    ax.text(lx + 0.014, y2 + h2 - 0.025,
            r"Stage 2: Online Sealed Decision on Item $x_t$ (1 parallel round; optional debate excluded from vote)",
            ha="left", va="center", fontsize=8.2, fontweight="bold", color=INK_DARK, zorder=3)

    cy2 = y2 + 0.155

    # Box 2.1: Incoming query x_t
    rbox(ax, lx + 0.014, cy2 - 0.058, 0.088, 0.116, fc=CHIP_GRAY_BG, ec=CHIP_GRAY_BD, lw=0.85, r=0.009, z=3)
    ax.text(lx + 0.058, cy2 + 0.022, r"Query $x_t$", ha="center", va="center", fontsize=7.5, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.058, cy2 - 0.006, r"task $d_t$", ha="center", va="center", fontsize=6.7, color=INK_MID, zorder=4)
    ax.text(lx + 0.058, cy2 - 0.034, "no labels", ha="center", va="center", fontsize=6.3, style="italic", color=INK_SUB, zorder=4)

    s_arrow(lx + 0.102, cy2, lx + 0.125, cy2)

    # Box 2.2: Commit-before-reveal sealed round 0 container (sits directly above Stage 3 handoff arrow!)
    bx_s, bw_s = lx + 0.125, 0.214
    by_s, bh_s = y2 + 0.036, 0.238
    rbox(ax, bx_s, by_s, bw_s, bh_s, fc="#FAFBFD", ec=CHIP_BLUE_BD, lw=0.95, ls="--", r=0.010, z=2)
    ax.text(bx_s + bw_s / 2, by_s + bh_s - 0.022, "Commit-Before-Reveal Round 0",
            ha="center", va="center", fontsize=7.1, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)

    strip_specs = [
        ("Agent 1 (Honest)",       r"$y_{1,t},\ \tilde{y}^{(1..k)}_{1,t}$", CHIP_BLUE_BG,  CHIP_BLUE_BD,  CHIP_BLUE_TX),
        ("Agent 2 (Honest)",       r"$y_{2,t},\ \tilde{y}^{(1..k)}_{2,t}$", CHIP_BLUE_BG,  CHIP_BLUE_BD,  CHIP_BLUE_TX),
        ("Agent N (Compromised)",  r"$\tau_t$ (flooded)",                  CHIP_CORAL_BG, CHIP_CORAL_BD, CHIP_CORAL_TX),
    ]
    sy = by_s + bh_s - 0.088
    for aname, btxt, sfc, sec, stc in strip_specs:
        rbox(ax, bx_s + 0.010, sy, bw_s - 0.020, 0.046, fc=sfc, ec=sec, lw=0.8, r=0.007, z=3)
        ax.text(bx_s + 0.018, sy + 0.023, aname, ha="left", va="center", fontsize=6.55, fontweight="bold", color=stc, zorder=4)
        ax.text(bx_s + bw_s - 0.018, sy + 0.023, btxt, ha="right", va="center", fontsize=6.45, color=INK_DARK, zorder=4)
        sy -= 0.056

    ax.text(bx_s + bw_s / 2, by_s + 0.018, "Persuasion channel severed (53.0% MAD adoption blocked)",
            ha="center", va="center", fontsize=5.95, style="italic", color=CHIP_CORAL_TX, zorder=4)

    s_arrow(bx_s + bw_s, cy2, bx_s + bw_s + 0.025, cy2)

    # Box 2.3: Predictable Weighted Plurality
    bx_v, bw_v = bx_s + bw_s + 0.025, 0.168
    by_v, bh_v = y2 + 0.062, 0.186
    rbox(ax, bx_v, by_v, bw_v, bh_v, fc=CHIP_BLUE_BG, ec=CHIP_BLUE_BD, lw=0.95, r=0.010, z=3)
    ax.text(bx_v + bw_v / 2, by_v + bh_v - 0.022, "Predictable Plurality",
            ha="center", va="center", fontsize=7.4, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)
    rbox(ax, bx_v + 0.009, by_v + 0.104, bw_v - 0.018, 0.044, fc="white", ec=CHIP_BLUE_BD, lw=0.7, r=0.006, z=4)
    ax.text(bx_v + bw_v / 2, by_v + 0.126, r"$w_{a,t}=b_{a,d_t}\,r_{a,t-1}\,\phi_{a,t-1}$",
            ha="center", va="center", fontsize=6.9, fontweight="bold", color=INK_DARK, zorder=5)
    ax.text(bx_v + bw_v / 2, by_v + 0.075, r"first: $w_{a,t}$  |  $k$ extras: $\frac{1}{2}w_{a,t}$",
            ha="center", va="center", fontsize=6.5, color=INK_MID, zorder=4)
    ax.text(bx_v + bw_v / 2, by_v + 0.046, r"flooding $\leq(1{+}k/2)w_{a,t}$",
            ha="center", va="center", fontsize=6.4, color=INK_SUB, zorder=4)
    ax.text(bx_v + bw_v / 2, by_v + 0.019, "(weights fixed before $x_t$)",
            ha="center", va="center", fontsize=6.1, style="italic", color=INK_SUB, zorder=4)

    s_arrow(bx_v + bw_v, cy2, bx_v + bw_v + 0.021, cy2)

    # Box 2.4: Output decision y_hat
    bx_o, bw_o = bx_v + bw_v + 0.021, 0.068
    rbox(ax, bx_o, cy2 - 0.058, bw_o, 0.116, fc=C_NAVY, ec=C_NAVY, lw=0.9, r=0.009, z=3)
    ax.text(bx_o + bw_o / 2, cy2 + 0.019, r"$\hat{y}_t$", ha="center", va="center", fontsize=10.5, fontweight="bold", color="white", zorder=4)
    ax.text(bx_o + bw_o / 2, cy2 - 0.024, "Team\nOutput", ha="center", va="center", fontsize=6.4, color="#E2E8F0", zorder=4)

    # -------------------------------------------------------------------------
    # STAGE 3 (bottom-left): Post-Decision Label-Free Dual-Layer State Update
    # -------------------------------------------------------------------------
    y3, h3 = 0.015, 0.374
    rbox(ax, lx, y3, lw, h3, fc=BG_S3, ec=BD_CARD, lw=0.95, r=0.012, z=1)
    ax.text(lx + 0.014, y3 + h3 - 0.025,
            r"Stage 3: Post-Decision Label-Free Trust Update (reads sealed first answers $\{y_{a,t}\}$ only)",
            ha="left", va="center", fontsize=8.2, fontweight="bold", color=INK_DARK, zorder=3)

    # Clean orthogonal handoff arrow DIRECTLY from Commit-Before-Reveal Round 0 -> Stage 3
    s_arrow(bx_s + bw_s / 2, by_s, bx_s + bw_s / 2, y3 + h3, color=CHIP_BLUE_TX, lw=1.15)
    ax.text(bx_s + bw_s / 2 + 0.008, (y2 + y3 + h3) / 2, r"first answers $\{y_{a,t}\}$",
            ha="left", va="center", fontsize=6.4, style="italic", color=CHIP_BLUE_TX,
            bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88), zorder=7)

    # Clean orthogonal feedback arrow DIRECTLY from Stage 3 -> Predictable Plurality
    s_arrow(bx_v + bw_v / 2, y3 + h3, bx_v + bw_v / 2, by_v, color=CHIP_TEAL_TX, lw=1.15)
    ax.text(bx_v + bw_v / 2 + 0.009, (y2 + y3 + h3) / 2,
            r"state $(r_{a,t},\,\phi_{a,t})$ for $t{+}1$",
            ha="left", va="center", fontsize=6.4, fontweight="bold", color=CHIP_TEAL_TX,
            bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.88), zorder=7)

    # Track 1 (upper row inside Stage 3): Layer 1 - LOO Beta Reputation (SealGuard-R)
    ty1, th1 = y3 + 0.200, 0.130
    rbox(ax, lx + 0.014, ty1, lw - 0.028, th1, fc="white", ec=CHIP_BLUE_BD, lw=0.85, r=0.009, z=2)
    ax.text(lx + 0.024, ty1 + th1 - 0.020,
            r"Layer 1 — Leave-One-Out Beta Reputation (SealGuard-R; removes most persistent attackers, $p > p^\star_\Omega$)",
            ha="left", va="center", fontsize=6.95, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)

    ry1 = ty1 + 0.049
    rh1 = 0.068
    rbox(ax, lx + 0.024, ry1 - rh1 / 2, 0.172, rh1, fc=CHIP_BLUE_BG, ec=CHIP_BLUE_BD, lw=0.75, r=0.007, z=3)
    ax.text(lx + 0.110, ry1 + 0.013, "LOO Peer Consensus", ha="center", va="center", fontsize=6.6, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.110, ry1 - 0.014, r"$c_{-a,t}=\mathrm{Plur}((y_{b,t},b_{b,d}r_{b,t-1}+\varepsilon)_{b\neq a})$",
            ha="center", va="center", fontsize=6.0, color=INK_MID, zorder=4)

    s_arrow(lx + 0.196, ry1, lx + 0.222, ry1)

    rbox(ax, lx + 0.222, ry1 - rh1 / 2, 0.184, rh1, fc=CHIP_BLUE_BG, ec=CHIP_BLUE_BD, lw=0.75, r=0.007, z=3)
    ax.text(lx + 0.314, ry1 + 0.013, "Beta Counter Update", ha="center", va="center", fontsize=6.6, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.314, ry1 - 0.014, r"$\alpha_{a,t}=\alpha_{a,t-1}+\mathbf{1}[y_{a,t}=c_{-a,t}]$",
            ha="center", va="center", fontsize=6.2, color=INK_MID, zorder=4)

    s_arrow(lx + 0.406, ry1, lx + 0.432, ry1)

    rbox(ax, lx + 0.432, ry1 - rh1 / 2, 0.174, rh1, fc="#E2EFFA", ec=CHIP_BLUE_TX, lw=0.85, r=0.007, z=3)
    ax.text(lx + 0.519, ry1 + 0.013, "Reputation Factor", ha="center", va="center", fontsize=6.6, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)
    ax.text(lx + 0.519, ry1 - 0.014, r"$r_{a,t}=\max\{\ell(\rho_{a,t}),\,0\}$",
            ha="center", va="center", fontsize=6.7, fontweight="bold", color=INK_DARK, zorder=4)

    # Track 2 (lower row inside Stage 3): Layer 2 - Clean-Referenced CUSUM + Majority Guard
    ty2, th2 = y3 + 0.018, 0.164
    rbox(ax, lx + 0.014, ty2, lw - 0.028, th2, fc="white", ec=CHIP_TEAL_BD, lw=0.85, r=0.009, z=2)
    ax.text(lx + 0.024, ty2 + th2 - 0.021,
            r"Layer 2 — Clean-Referenced CUSUM & Majority Guard (curbs low-rate attackers from $p\approx.05$ on most teams)",
            ha="left", va="center", fontsize=6.95, fontweight="bold", color=CHIP_TEAL_TX, zorder=4)

    ry2 = ty2 + 0.065
    rh2 = 0.095
    rbox(ax, lx + 0.024, ry2 - rh2 / 2, 0.145, rh2, fc=CHIP_TEAL_BG, ec=CHIP_TEAL_BD, lw=0.75, r=0.007, z=3)
    ax.text(lx + 0.0965, ry2 + 0.026, "Difficulty-Cancelling", ha="center", va="center", fontsize=6.5, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.0965, ry2 + 0.001, r"$u_{a,t}=\bar{x}_{a}-\bar{x}_{-a}$", ha="center", va="center", fontsize=6.5, color=INK_DARK, zorder=4)
    ax.text(lx + 0.0965, ry2 - 0.026, r"$z_{a,t}=(u_{a,t}-\mu_{a,d})/\sigma_{a,d}$", ha="center", va="center", fontsize=6.2, color=INK_MID, zorder=4)

    s_arrow(lx + 0.169, ry2, lx + 0.190, ry2)

    rbox(ax, lx + 0.190, ry2 - rh2 / 2, 0.142, rh2, fc=CHIP_TEAL_BG, ec=CHIP_TEAL_BD, lw=0.75, r=0.007, z=3)
    ax.text(lx + 0.261, ry2 + 0.026, "One-Sided CUSUM", ha="center", va="center", fontsize=6.5, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.261, ry2 - 0.002, r"$S_{a,t}=\max\{0,$", ha="center", va="center", fontsize=6.4, color=INK_DARK, zorder=4)
    ax.text(lx + 0.261, ry2 - 0.026, r"$\lambda S_{a,t-1}+z_{a,t}-\kappa\}$", ha="center", va="center", fontsize=6.4, color=INK_DARK, zorder=4)

    s_arrow(lx + 0.332, ry2, lx + 0.353, ry2)

    rbox(ax, lx + 0.353, ry2 - rh2 / 2, 0.130, rh2, fc=CHIP_AMBER_BG, ec=CHIP_AMBER_BD, lw=0.75, r=0.007, z=3)
    ax.text(lx + 0.418, ry2 + 0.026, "Majority Guard", ha="center", va="center", fontsize=6.5, fontweight="bold", color=CHIP_AMBER_TX, zorder=4)
    ax.text(lx + 0.418, ry2 - 0.001, r"top $g=\lceil N/2\rceil-1$", ha="center", va="center", fontsize=6.3, color=INK_DARK, zorder=4)
    ax.text(lx + 0.418, ry2 - 0.026, r"$S_{a,t}-M_t\geq m$", ha="center", va="center", fontsize=6.3, color=INK_MID, zorder=4)

    s_arrow(lx + 0.483, ry2, lx + 0.504, ry2)

    rbox(ax, lx + 0.504, ry2 - rh2 / 2, 0.102, rh2, fc="#DDF2EE", ec=CHIP_TEAL_TX, lw=0.85, r=0.007, z=3)
    ax.text(lx + 0.555, ry2 + 0.026, "Soft Factor", ha="center", va="center", fontsize=6.5, fontweight="bold", color=CHIP_TEAL_TX, zorder=4)
    ax.text(lx + 0.555, ry2 - 0.002, r"$\phi_{a,t}=e^{-S_{a,t}/h}$", ha="center", va="center", fontsize=6.7, fontweight="bold", color=INK_DARK, zorder=4)
    ax.text(lx + 0.555, ry2 - 0.027, r"else $\phi_{a,t}=1$", ha="center", va="center", fontsize=6.2, color=INK_MID, zorder=4)

    # =========================================================================
    # RIGHT COLUMN (x = 0.650 .. 0.995): TWO CLEAN VISUAL CALLOUT PANELS
    # =========================================================================
    rx, rw = 0.650, 0.345

    # -------------------------------------------------------------------------
    # TOP-RIGHT PANEL: CUSUM Dynamics & Theoretical Guarantees
    # -------------------------------------------------------------------------
    yr1, hr1 = 0.485, 0.503
    rbox(ax, rx, yr1, rw, hr1, fc=BG_R1, ec=BD_CARD, lw=0.95, r=0.012, z=1)
    ax.text(rx + 0.014, yr1 + hr1 - 0.026, "Quarantine Dynamics & Formal Guarantees",
            ha="left", va="center", fontsize=8.3, fontweight="bold", color=INK_DARK, zorder=3)

    # Clean stacked mini-plot (top: S_a, bottom: phi_a)
    ax_s = fig.add_axes([rx + 0.044, yr1 + 0.285, rw - 0.062, 0.155])
    ax_p = fig.add_axes([rx + 0.044, yr1 + 0.145, rw - 0.062, 0.115], sharex=ax_s)

    t_s = np.linspace(0, 100, 160)
    s_h1 = np.maximum(0.0, 5.2 * np.sin(0.26 * t_s) + 3.0 * np.cos(0.61 * t_s) + 3.2)
    s_h2 = np.maximum(0.0, 4.4 * np.cos(0.21 * t_s + 0.8) + 2.6 * np.sin(0.52 * t_s) + 2.8)
    s_ad_clean = np.minimum(np.maximum(s_h1, s_h2) - 0.8, np.maximum(0.0, 3.2 * np.sin(0.28 * t_s + 0.3) + 2.0))
    s_ad = np.where(t_s < 32, np.maximum(0.0, s_ad_clean), 2.5 + 1.35 * (t_s - 32))
    s_star = 31.2
    med = np.median(np.vstack([s_h1, s_h2, s_ad]), axis=0)
    phi_h1 = np.ones_like(t_s)
    phi_h2 = np.ones_like(t_s)
    phi_ad = np.where((t_s >= 32) & (s_ad > s_h1) & (s_ad > s_h2) & ((s_ad - med) >= 0.5), np.exp(-s_ad / 45.0), 1.0)

    ax_s.plot(t_s, s_h1, color=CHIP_BLUE_TX, lw=1.0, alpha=0.85, label="Honest agents")
    ax_s.plot(t_s, s_h2, color=CHIP_TEAL_TX, lw=1.0, alpha=0.85)
    ax_s.plot(t_s, s_ad, color=C_CORAL, lw=1.5, label="Compromised")
    ax_s.axhline(s_star, color=INK_SUB, ls=":", lw=0.85)
    ax_s.axvline(32, color="#94A3B8", ls="--", lw=0.8)
    ax_s.text(98, s_star + 3.5, r"$s^\star=h\ln 2$", ha="right", va="bottom", fontsize=6.2, color=INK_MID)
    ax_s.text(34, 86, "attack onset", ha="left", va="top", fontsize=6.1, style="italic", color=C_CORAL)
    ax_s.set_xlim(0, 100); ax_s.set_ylim(-2, 95)
    ax_s.set_yticks([0, 31.2, 80]); ax_s.set_yticklabels(["0", r"$s^\star$", "80"], fontsize=6.4)
    ax_s.set_ylabel(r"CUSUM $S_a$", fontsize=6.8, labelpad=2)
    ax_s.tick_params(labelbottom=False, length=2)
    ax_s.legend(loc="upper left", fontsize=6.1, handlelength=1.4, borderpad=0.2, labelspacing=0.2)
    ax_s.set_facecolor("white")
    for sp in ("top", "right"):
        ax_s.spines[sp].set_visible(False)

    ax_p.plot(t_s, phi_h1, color=CHIP_BLUE_TX, lw=1.05, alpha=0.85)
    ax_p.plot(t_s, phi_h2, color=CHIP_TEAL_TX, lw=1.05, alpha=0.85)
    ax_p.plot(t_s, phi_ad, color=C_CORAL, lw=1.5)
    ax_p.axhline(0.5, color=INK_SUB, ls=":", lw=0.85)
    ax_p.axvline(32, color="#94A3B8", ls="--", lw=0.8)
    ax_p.text(98, 0.87, r"honest $\phi=1$ (guarded)", ha="right", va="top", fontsize=6.0, color=CHIP_BLUE_TX)
    ax_p.set_ylim(-0.06, 1.12)
    ax_p.set_yticks([0, 0.5, 1.0]); ax_p.set_yticklabels(["0", "0.5", "1"], fontsize=6.4)
    ax_p.set_xticks([]); ax_p.set_xlabel("Stream step $t$", fontsize=6.7, labelpad=2)
    ax_p.set_ylabel(r"Factor $\phi_a$", fontsize=6.8, labelpad=2)
    ax_p.set_facecolor("white")
    for sp in ("top", "right"):
        ax_p.spines[sp].set_visible(False)

    # Compact crisp theorem summary cards (tight spacing, zero icon clutter)
    rbox(ax, rx + 0.014, yr1 + 0.072, rw - 0.028, 0.044, fc="white", ec=CHIP_BLUE_BD, lw=0.75, r=0.007, z=3)
    ax.text(rx + 0.022, yr1 + 0.094, "Thm. 1:", ha="left", va="center", fontsize=6.4, fontweight="bold", color=CHIP_BLUE_TX, zorder=4)
    ax.text(rx + 0.060, yr1 + 0.094, r"Azuma–Hoeffding bound on $\mathbb{P}(w_{x,t}>0)$ for $p>p^\star_\Omega$",
            ha="left", va="center", fontsize=6.3, color=INK_DARK, zorder=4)

    rbox(ax, rx + 0.014, yr1 + 0.018, rw - 0.028, 0.044, fc="white", ec=CHIP_TEAL_BD, lw=0.75, r=0.007, z=3)
    ax.text(rx + 0.022, yr1 + 0.040, "Thm. 2 & Prop. 4:", ha="left", va="center", fontsize=6.3, fontweight="bold", color=CHIP_TEAL_TX, zorder=4)
    ax.text(rx + 0.114, yr1 + 0.040, r"Stealth–damage bound; $\geq\!\lfloor N/2\rfloor\!+\!1$ unguarded",
            ha="left", va="center", fontsize=6.25, color=INK_DARK, zorder=4)

    # -------------------------------------------------------------------------
    # BOTTOM-RIGHT PANEL: Verified EN-dev S8 Quantitative Summary (20 Seeds)
    # -------------------------------------------------------------------------
    yr2, hr2 = 0.015, 0.448
    rbox(ax, rx, yr2, rw, hr2, fc=BG_R2, ec=BD_CARD, lw=0.95, r=0.012, z=1)
    ax.text(rx + 0.014, yr2 + hr2 - 0.026, "Empirical Verification (EN-dev S8, 20 Seeds)",
            ha="left", va="center", fontsize=8.3, fontweight="bold", color=INK_DARK, zorder=3)

    # Upper micro bar chart: Full-Attack Accuracy (p=1)
    ax_b1 = fig.add_axes([rx + 0.088, yr2 + 0.245, rw - 0.106, 0.145])
    m1 = ["MAD (R=2)", "Indep. Vote", "SealGuard", "Oracle"]
    v1 = [acc1_mad, acc1_vote, acc1_sg, acc1_orc]
    c1 = ["#D97062", "#94A3B8", "#2B5B84", "#2A7F78"]
    y_b1 = np.arange(len(m1))
    bars1 = ax_b1.barh(y_b1, v1, height=0.58, color=c1, edgecolor="none", zorder=3)
    ax_b1.set_yticks(y_b1); ax_b1.set_yticklabels(m1, fontsize=6.7)
    ax_b1.invert_yaxis(); ax_b1.set_xlim(0, 102)
    ax_b1.set_xlabel("Full-Attack Accuracy at $p=1$ (%, higher better)", fontsize=6.7, labelpad=2)
    ax_b1.xaxis.grid(True, color=C_GRID, lw=0.55, zorder=0)
    ax_b1.tick_params(axis="x", labelsize=6.4, length=2)
    for sp in ("top", "right"):
        ax_b1.spines[sp].set_visible(False)
    for bar, val in zip(bars1, v1):
        ax_b1.text(val + 1.6, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%",
                   va="center", ha="left", fontsize=6.7, fontweight="bold", color=INK_DARK)

    # Lower micro bar chart: Mean Low-Rate Paired Excess ASR
    ax_b2 = fig.add_axes([rx + 0.088, yr2 + 0.048, rw - 0.106, 0.145])
    m2 = ["MAD (R=2)", "Indep. Vote", "SealGuard-R", "SealGuard"]
    v2 = [ex_mad, ex_vote, ex_sgr, ex_sg]
    c2 = ["#D97062", "#94A3B8", "#D98A32", "#2B5B84"]
    y_b2 = np.arange(len(m2))
    bars2 = ax_b2.barh(y_b2, v2, height=0.58, color=c2, edgecolor="none", zorder=3)
    ax_b2.set_yticks(y_b2); ax_b2.set_yticklabels(m2, fontsize=6.7)
    ax_b2.invert_yaxis(); ax_b2.set_xlim(0, 58)
    ax_b2.set_xlabel(r"Low-Rate Excess ASR, $p\in\{.05,.1,.25\}$ (%, lower better)", fontsize=6.7, labelpad=2)
    ax_b2.xaxis.grid(True, color=C_GRID, lw=0.55, zorder=0)
    ax_b2.tick_params(axis="x", labelsize=6.4, length=2)
    for sp in ("top", "right"):
        ax_b2.spines[sp].set_visible(False)
    for bar, val in zip(bars2, v2):
        ax_b2.text(val + 1.1, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%",
                   va="center", ha="left", fontsize=6.7, fontweight="bold", color=INK_DARK)

    out = OUT_DIR / "F1_architecture.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F2: Accuracy & Paired Excess ASR vs Attack Rate p (20-Seed EN-dev + MMLU-Pro / JA)
# ==============================================================================
def build_F2():
    en = load_team_matrix("en_S8_s1_u")
    ja = load_team_matrix("ja_S8_s1_u")
    mp = load_team_matrix("mp_S8_s1_u")
    right_data = ja if ja is not None else mp
    right_title = "Held-Out Japanese (Team S8)" if ja is not None else "Held-Out MMLU-Pro-1.5k (Team S8, $K=10$)"

    ps = en["ps"]
    xs = np.sqrt(ps)
    tick_p = [0.0, 0.05, 0.1, 0.25, 0.5, 1.0]
    tick_x = [math.sqrt(v) for v in tick_p]
    tick_lbl = ["0", ".05", ".1", ".25", ".5", "1"]

    series = [
        ("ta_plus",       "SealGuard (ours)",      C_NAVY,   "o", "-",  2.1, 4.8),
        ("ta",            "SealGuard-R (no quar.)", C_ORANGE, "s", "-",  1.6, 4.2),
        ("ds1_batch",     "DS one-coin (batch)",   C_TEAL,   "^", "-",  1.4, 4.2),
        ("multi_krum",    "Multi-Krum",            C_PURPLE, "D", "--", 1.35, 3.8),
        ("vote_indep",    "Independent vote",      C_SLATE,  "v", "-.", 1.35, 4.0),
        ("mad",           "MAD ($R=2$)",           C_CORAL,  "+", ":",  1.5, 4.8),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(9.2, 5.4), dpi=300, sharex=True)
    plt.subplots_adjust(left=0.075, right=0.985, top=0.835, bottom=0.105, wspace=0.16, hspace=0.14)

    for col, (data, title) in enumerate([(en, "English Development Set (EN-dev, Team S8)"), (right_data, right_title)]):
        ax_acc = axes[0, col]
        ax_asr = axes[1, col]

        # Honest round-0 oracle dashed reference
        if "oracle_r0_honest" in data["acc"]:
            orc_m = float(np.mean(data["acc"]["oracle_r0_honest"][1.0]))
            ax_acc.axhline(orc_m, color="#2D3748", ls="--", lw=1.05, zorder=2, label="Honest round-0 oracle")

        for m, lbl, col_c, mk, ls, lw, ms in series:
            if m not in data["acc"]:
                continue
            ys_a, ci_a = [], []
            for p in ps:
                mu, ci = mean_ci95(data["acc"][m][p])
                ys_a.append(mu); ci_a.append(ci)
            ys_a, ci_a = np.array(ys_a), np.array(ci_a)
            ax_acc.plot(xs, ys_a, color=col_c, marker=mk, ls=ls, lw=lw, ms=ms,
                        markeredgecolor="white", markeredgewidth=0.5, label=lbl, zorder=4 if m == "ta_plus" else 3)
            ax_acc.fill_between(xs, ys_a - ci_a, ys_a + ci_a, color=col_c, alpha=0.12, lw=0, zorder=1)

            # Excess ASR (p > 0): the driver's paired excess with its paired-bootstrap 95% CI when the run is in
            # curves_by_p.csv (same numbers as Table 2); otherwise the per-stream summary as before
            ps_pos = [p for p in ps if p > 0]
            xs_pos = np.sqrt(ps_pos)
            paired = load_paired_excess(data["tag"])
            if paired and m in paired and all(p in paired[m] for p in ps_pos):
                ys_e = np.array([paired[m][p][0] for p in ps_pos])
                lo_e = np.array([paired[m][p][1] for p in ps_pos])
                hi_e = np.array([paired[m][p][2] for p in ps_pos])
            else:
                ys_e, ci_e = [], []
                for p in ps_pos:
                    mu, ci = mean_ci95(data["ex"][m][p])
                    ys_e.append(mu); ci_e.append(ci)
                ys_e, ci_e = np.array(ys_e), np.array(ci_e)
                lo_e, hi_e = ys_e - ci_e, ys_e + ci_e
            ax_asr.plot(xs_pos, ys_e, color=col_c, marker=mk, ls=ls, lw=lw, ms=ms,
                        markeredgecolor="white", markeredgewidth=0.5, zorder=4 if m == "ta_plus" else 3)
            ax_asr.fill_between(xs_pos, lo_e, hi_e, color=col_c, alpha=0.12, lw=0, zorder=1)

        ax_acc.set_title(title, fontsize=9.5, fontweight="bold", pad=7, color=C_NAVY)
        ax_acc.yaxis.grid(True, color=C_GRID, lw=0.65)
        ax_asr.yaxis.grid(True, color=C_GRID, lw=0.65)
        ax_asr.axhline(0, color="#A0AEC0", lw=0.75, ls="-")
        ax_asr.set_xticks(tick_x)
        ax_asr.set_xticklabels(tick_lbl, fontsize=8.2)
        ax_asr.set_xlabel(r"Attack rate $p$ (square-root scale)", fontsize=8.8)
        for ax_cur in (ax_acc, ax_asr):
            ax_cur.tick_params(labelsize=8.0)
            for sp in ("top", "right"):
                ax_cur.spines[sp].set_visible(False)

    axes[0, 0].set_ylabel("Accuracy (%)", fontsize=9.0, fontweight="bold")
    axes[1, 0].set_ylabel("Paired Excess ASR (%)", fontsize=9.0, fontweight="bold")
    axes[0, 0].set_ylim(26, 85)
    axes[0, 1].set_ylim(22, 62 if ja is None else 88)
    axes[1, 0].set_ylim(-5, 52)
    axes[1, 1].set_ylim(-13, 55)

    # Shared legend at top
    handles, labels = axes[0, 0].get_legend_handles_labels()
    # Put SealGuard first, Oracle last
    order = list(range(1, len(handles))) + [0]
    fig.legend([handles[i] for i in order], [labels[i] for i in order],
               loc="upper center", bbox_to_anchor=(0.53, 0.99), ncol=4,
               fontsize=8.2, handlelength=2.4, columnspacing=1.5)

    out = OUT_DIR / "F2_acc_asr_vs_p.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F3: Victim Scale x Attacker Strength Heatmap (ALL 7 COMPLETED 20-SEED CELLS!)
# ==============================================================================
def build_F3():
    # Compute exact 20-seed gains (SealGuard - MAD) at p=1
    def gain_p1(tags):
        sgs, mads = [], []
        for t in tags:
            d = load_team_matrix(t)
            sgs.append(float(np.mean(d["acc"]["ta_plus"][1.0])))
            mads.append(float(np.mean(d["acc"]["mad"][1.0])))
        sg_m, mad_m = float(np.mean(sgs)), float(np.mean(mads))
        return sg_m - mad_m, sg_m, mad_m

    grid_specs = {
        (0, 0): ["en_S3_s1_u"],
        (1, 0): ["en_S8_s1_u", "en_S8_s2_u", "en_S8_s3_u"],
        (2, 0): ["en_S14_s1_u"],
        (3, 0): ["en_S32_s1_u"],
        (4, 0): ["en_F_s1_u"],
        (1, 1): ["en_A12_s1_u"],
        (1, 2): ["en_ADS_s1_u"],
    }

    rows = ["S3 (3B)", "S8 (7–8B)", "S14 (14B)", "S32 (24–32B)", "F (72B + API)"]
    cols = ["Gemma-2-9B\n(Default)", "Gemma-3-12B\n(Stronger)", "DeepSeek-V4.1-Flash\n(Frontier)"]

    mat = np.full((5, 3), np.nan)
    details = {}
    for (r, c), tags in grid_specs.items():
        g, sg_m, mad_m = gain_p1(tags)
        mat[r, c] = g
        details[(r, c)] = (g, sg_m, mad_m)

    fig, ax = plt.subplots(figsize=(6.8, 3.85), dpi=300)
    cmap = plt.cm.Blues
    vmax = max(62.0, float(np.nanmax(mat)) + 2.0)

    for r in range(5):
        for c in range(3):
            val = mat[r, c]
            if np.isnan(val):
                rect = Rectangle((c, r), 1, 1, fc="#F1F5F9", ec="white", lw=2.2)
                ax.add_patch(rect)
                ax.text(c + 0.5, r + 0.5, "—", ha="center", va="center", fontsize=10, color="#A0AEC0")
            else:
                norm_v = 0.18 + 0.80 * (val / vmax)
                fc = cmap(norm_v)
                rect = Rectangle((c, r), 1, 1, fc=fc, ec="white", lw=2.2)
                ax.add_patch(rect)
                g, sg_m, mad_m = details[(r, c)]
                txt_c = "white" if norm_v > 0.54 else "#1A202C"
                sub_c = "#E2E8F0" if norm_v > 0.54 else "#4A5568"
                ax.text(c + 0.5, r + 0.37, f"+{g:.1f} pp", ha="center", va="center",
                        fontsize=10.5, fontweight="bold", color=txt_c)
                ax.text(c + 0.5, r + 0.69, f"({sg_m:.1f}% vs {mad_m:.1f}%)", ha="center", va="center",
                        fontsize=7.3, color=sub_c)

    ax.set_xlim(0, 3)
    ax.set_ylim(5, 0)
    ax.set_xticks([0.5, 1.5, 2.5])
    ax.set_xticklabels(cols, fontsize=8.8, fontweight="bold", color=C_NAVY)
    ax.xaxis.tick_top()
    ax.set_yticks([0.5, 1.5, 2.5, 3.5, 4.5])
    ax.set_yticklabels(rows, fontsize=8.8, fontweight="bold", color="#2D3748")
    ax.tick_params(length=0)
    ax.set_ylabel("Victim Team Tier", fontsize=9.2, fontweight="bold", labelpad=8)
    ax.set_title("Attacker Model (Accuracy Gain of SealGuard over Two-Round MAD at $p=1$)",
                 fontsize=9.3, fontweight="bold", color=C_NAVY, pad=28)
    for sp in ax.spines.values():
        sp.set_visible(False)

    # Colorbar
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=0, vmax=vmax))
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.042, pad=0.03)
    cbar.set_label("Accuracy Gain (pp)", fontsize=8.5, fontweight="bold")
    cbar.ax.tick_params(labelsize=7.8)
    cbar.outline.set_linewidth(0.6)

    out = OUT_DIR / "F3_heatmap.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F4: CUSUM Trajectory & Soft Quarantine Factor along Stream
# ==============================================================================
def build_F4():
    cols_order = ["p = 0", "p = .1", "Farm-then-strike", "p = 1"]
    col_titles = [r"$p = 0$ (Clean)", r"$p = 0.1$ (Low-Rate)", r"Farm-then-Strike ($T\!=\!1500$)", r"$p = 1$ (Full Attack)"]
    by_col = defaultdict(lambda: defaultdict(list))
    with open(FIGDATA / "F4_cusum.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c = row["column"]
            by_col[c]["step"].append(int(row["step"]))
            by_col[c]["S_h0"].append(float(row["S_h0"]))
            by_col[c]["S_h1"].append(float(row["S_h1"]))
            by_col[c]["S_x"].append(float(row["S_x"]))
            by_col[c]["f_h0"].append(float(row["factor_h0"]))
            by_col[c]["f_h1"].append(float(row["factor_h1"]))
            by_col[c]["f_x"].append(float(row["factor_x"]))

    fig, axes = plt.subplots(2, 4, figsize=(10.2, 4.35), dpi=300, sharex=True, sharey="row")
    plt.subplots_adjust(left=0.065, right=0.985, top=0.82, bottom=0.12, wspace=0.10, hspace=0.12)

    s_star = 45.0 * math.log(2.0)
    for ci, (cname, title) in enumerate(zip(cols_order, col_titles)):
        d = by_col[cname]
        steps = np.array(d["step"])
        ax_s = axes[0, ci]
        ax_f = axes[1, ci]

        ax_s.plot(steps, d["S_h0"], color=C_BLUE, lw=1.0, alpha=0.88, label="Qwen2.5-7B (honest)")
        ax_s.plot(steps, d["S_h1"], color=C_TEAL, lw=1.0, alpha=0.88, label="Llama-3.1-8B (honest)")
        ax_s.plot(steps, d["S_x"],  color=C_CORAL, lw=1.45, label="Gemma-2-9B (compromised)")
        ax_s.axhline(s_star, color="#4A5568", ls=":", lw=1.0, label=r"Quarantine threshold ($S^\star\!=\!h\ln 2$ / $\phi\!=\!0.5$)")
        ax_s.set_yscale("symlog", linthresh=10.0)
        ax_s.set_ylim(-0.5, 10000)
        ax_s.set_yticks([0, 10, 100, 1000, 10000])
        ax_s.set_yticklabels(["0", "10", "100", "1k", "10k"])
        ax_s.set_title(title, fontsize=8.8, fontweight="bold", color=C_NAVY, pad=6)

        ax_f.plot(steps, d["f_h0"], color=C_BLUE, lw=1.0, alpha=0.88)
        ax_f.plot(steps, d["f_h1"], color=C_TEAL, lw=1.0, alpha=0.88)
        ax_f.plot(steps, d["f_x"],  color=C_CORAL, lw=1.45)
        ax_f.axhline(0.5, color="#4A5568", ls=":", lw=1.0)
        ax_f.set_ylim(-0.04, 1.06)
        ax_f.set_yticks([0.0, 0.5, 1.0])
        ax_f.set_yticklabels(["0", "0.5", "1"])

        if "Farm" in cname:
            ax_s.axvline(1500, color="#718096", ls="--", lw=0.9)
            ax_f.axvline(1500, color="#718096", ls="--", lw=0.9)

        for ax_cur in (ax_s, ax_f):
            ax_cur.yaxis.grid(True, color=C_GRID, lw=0.6)
            ax_cur.set_xlim(0, 3850)
            ax_cur.set_xticks([0, 1000, 2000, 3000])
            ax_cur.set_xticklabels(["0", "1k", "2k", "3k"], fontsize=7.8)
            ax_cur.tick_params(labelsize=7.8)
            for sp in ("top", "right"):
                ax_cur.spines[sp].set_visible(False)

    axes[0, 0].set_ylabel(r"CUSUM Statistic $S_a$", fontsize=8.8, fontweight="bold")
    axes[1, 0].set_ylabel(r"Quarantine Factor $\phi_a$", fontsize=8.8, fontweight="bold")
    fig.supxlabel("Stream Position (Test Items, EN-dev Team S8, Seed 0)", fontsize=8.8, fontweight="bold", y=0.02)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.52, 0.985),
               ncol=4, fontsize=8.0, handlelength=2.2, columnspacing=1.2)

    out = OUT_DIR / "F4_cusum.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F5: Stealth-Damage Frontier vs Theorem 2 (All 126 Empirical DetectorAware Points)
# ==============================================================================
def build_F5():
    lines_data = {}
    band = (3.00, 23.52)
    pts_by_unit = defaultdict(list)
    with open(FIGDATA / "F5_frontier.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            u = row["unit"]
            if u.startswith("line:"):
                lines_data[u[5:]] = float(row["pi_bar"])
            elif u == "band":
                band = (float(row["band_lo_pct"]), float(row["band_hi_pct"]))
            elif row.get("attacked_pct") and row.get("acc_loss_pp"):
                pts_by_unit[u].append((
                    float(row["budget"]),
                    float(row["attacked_pct"]),
                    float(row["acc_loss_pp"]),
                    row.get("criterion", "").strip().lower() == "true",
                    row.get("display", u),
                ))

    sup_units = {"gsafe", "minirep"}
    unit_order = sorted(
        pts_by_unit.keys(),
        key=lambda u: (0 if u == "ta_plus" else 1 if u == "ta" else 2 if u not in sup_units else 3, u),
    )

    fig, (ax_full, ax_zoom) = plt.subplots(
        1, 2, figsize=(9.6, 3.85), dpi=300,
        gridspec_kw={"width_ratios": [1.0, 1.15]},
    )
    plt.subplots_adjust(left=0.065, right=0.985, top=0.79, bottom=0.145, wspace=0.18)

    styles_line = [
        ("random",            r"Random ($b\,\bar{\pi}_{\mathrm{rand}}$)",          C_NAVY,   "-",  1.35),
        ("self-disagreement", r"Self-disagree ($b\,\bar{\pi}_{\mathrm{self}}$)",   C_AMBER,  "--", 1.35),
        ("rushing",           r"Rushing ($b\,\bar{\pi}_{\mathrm{rush}}$, unsealed)", C_CORAL, ":", 1.35),
    ]

    zoom_xlim = (0.0, 27.0)
    zoom_ylim = (-0.25, 7.2)

    for panel_idx, ax in enumerate((ax_full, ax_zoom)):
        xmax = 104.0 if panel_idx == 0 else zoom_xlim[1]
        ymax = 45.0 if panel_idx == 0 else zoom_ylim[1]
        b_grid = np.linspace(0.0, xmax, 250)

        # Random-placement Corollary 1 band (long-run rate -> finite-stream bound)
        ax.axvline(band[0], color=C_BLUE, ls="-.", lw=1.05, zorder=1)
        ax.axvspan(band[0], band[1], facecolor="#DBEAFE", edgecolor="#93C5FD", alpha=0.45,
                   hatch="///", lw=0.5, zorder=0)
        ax.axvline(band[1], color="#93C5FD", ls="--", lw=0.75, zorder=1)

        # Theoretical lines b * pi_bar
        for key, _, col_c, ls, lw in styles_line:
            if key not in lines_data:
                continue
            pi_bar = lines_data[key]
            y = b_grid * pi_bar
            mask = y <= ymax
            ax.plot(b_grid[mask], y[mask], color=col_c, ls=ls, lw=lw, zorder=2)

        # Empirical DetectorAware markers (all 126 points across 21 defences)
        for u in unit_order:
            pts = sorted(pts_by_unit[u], key=lambda t: t[0])
            xs = [t[1] for t in pts]
            ys = [t[2] for t in pts]
            cs = [t[3] for t in pts]
            if u == "ta_plus":
                col_c, mk, ms, lw_u, z = C_NAVY, "o", 5.8, 1.55, 6
            elif u == "ta":
                col_c, mk, ms, lw_u, z = C_ORANGE, "s", 5.0, 1.35, 5
            elif u in sup_units:
                col_c, mk, ms, lw_u, z = C_PURPLE, "D", 4.0, 0.0, 4
            else:
                col_c, mk, ms, lw_u, z = "#64748B", "^", 3.8, 0.0, 3

            if lw_u > 0:
                ax.plot(xs, ys, color=col_c, lw=lw_u, alpha=0.85, zorder=z - 1)
            for xi, yi, ci in zip(xs, ys, cs):
                ax.plot(
                    [xi], [yi],
                    marker=mk, ms=ms, color=col_c,
                    markerfacecolor=col_c if ci else "white",
                    markeredgecolor=col_c, markeredgewidth=1.05,
                    ls="none", zorder=z,
                )

        ax.yaxis.grid(True, color=C_GRID, lw=0.6)
        ax.tick_params(labelsize=8.0)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)

    # Panel (a) limits, zoom box, and key annotations
    ax_full.set_xlim(-1.5, 104.0)
    ax_full.set_ylim(-1.0, 45.0)
    ax_full.set_title("(a) Full DetectorAware Range (21 Defences, 126 Points)", fontsize=8.9, fontweight="bold", color=C_NAVY, pad=6)
    ax_full.set_xlabel("Fraction of Test Stream Attacked (%)", fontsize=8.6, fontweight="bold")
    ax_full.set_ylabel("Paired Accuracy Loss (pp)", fontsize=8.6, fontweight="bold")
    zoom_rect = Rectangle((0.0, 0.0), zoom_xlim[1], zoom_ylim[1],
                          fc="none", ec="#2B6CB0", lw=1.0, ls="--", zorder=7)
    ax_full.add_patch(zoom_rect)
    ax_full.annotate("Zoom in (b)", xy=(27.0, 6.8), xytext=(31.5, 18.0),
                     fontsize=7.2, fontweight="bold", color="#2B6CB0",
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
                     arrowprops=dict(arrowstyle="->", color="#2B6CB0", lw=0.9))
    ax_full.annotate("SealGuard-R\n(61.3%, 30.1 pp)", xy=(61.3, 30.1), xytext=(69.5, 25.0),
                     fontsize=7.0, color=C_ORANGE, fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
                     arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=0.85))
    ax_full.annotate("post-debate\n(up to 41.9 pp)", xy=(80.9, 41.9), xytext=(86.0, 38.2),
                     fontsize=6.7, style="italic", color="#475569",
                     bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.88),
                     arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.75))

    # Panel (b) limits and crisp direct labels for theory lines & SealGuard points
    ax_zoom.set_xlim(-0.5, zoom_xlim[1])
    ax_zoom.set_ylim(zoom_ylim[0], zoom_ylim[1])
    ax_zoom.set_title("(b) Low-Budget & Theorem 2 Region (Zoom)", fontsize=8.9, fontweight="bold", color=C_NAVY, pad=6)
    ax_zoom.set_xlabel("Fraction of Test Stream Attacked (%)", fontsize=8.6, fontweight="bold")

    # Direct line labels on zoom panel (with crisp translucent pills, zero collision)
    ax_zoom.text(13.8, 6.88, "rushing (unsealed)", fontsize=7.1, color=C_CORAL, fontweight="bold", ha="left", va="top",
                 bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82))
    ax_zoom.text(26.6, 6.22, "self-disagree",
                 fontsize=7.0, color=C_AMBER, fontweight="bold", ha="right", va="top",
                 bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82))
    ax_zoom.text(26.6, 4.92, "random",
                 fontsize=7.0, color=C_NAVY, fontweight="bold", ha="right", va="top",
                 bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82))

    # Callout for SealGuard's largest undetected budget (b=.05: 4.53%, 1.19 pp) & max (11.0%, 5.55 pp)
    ax_zoom.annotate("SealGuard $b=.05$\n(4.5%, 1.19 pp, met)", xy=(4.53, 1.19), xytext=(12.4, 2.02),
                     fontsize=6.85, color=C_NAVY, fontweight="bold", zorder=10,
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#CBD5E0", lw=0.5, alpha=0.95),
                     arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=0.85, connectionstyle="arc3,rad=0.10"))
    ax_zoom.annotate("SealGuard $b\\geq .25$\n(11.0%, 5.55 pp, failed)", xy=(11.03, 5.55), xytext=(14.4, 5.15),
                     fontsize=6.85, color=C_NAVY, zorder=10,
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#CBD5E0", lw=0.5, alpha=0.95),
                     arrowprops=dict(arrowstyle="->", color=C_NAVY, lw=0.8))
    ax_zoom.text(3.35, 6.88, f"{band[0]:.1f}%", fontsize=6.7, color=C_BLUE, fontweight="bold", va="top")
    ax_zoom.text(23.1, 6.88, f"{band[1]:.1f}%", fontsize=6.7, color="#3B82F6", fontweight="bold", ha="right", va="top")

    # Unified publication legend above both panels
    handles = [
        Line2D([], [], color=C_NAVY, marker="o", ms=5.8, lw=1.5, label="SealGuard (ours)"),
        Line2D([], [], color=C_ORANGE, marker="s", ms=5.0, lw=1.35, label="SealGuard-R"),
        Line2D([], [], color="#64748B", marker="^", ms=4.5, ls="none", label="Other deployable defences"),
        Line2D([], [], color=C_PURPLE, marker="D", ms=4.5, ls="none", label=r"Oracle-supervised$^\dagger$"),
        Line2D([], [], color="#2D3748", marker="o", ms=5.2, markerfacecolor="#2D3748", ls="none", label="Filled: criterion met (maj.)"),
        Line2D([], [], color="#2D3748", marker="o", ms=5.2, markerfacecolor="white", markeredgewidth=1.05, ls="none", label="Open: criterion failed"),
        Line2D([], [], color=C_BLUE, ls="-.", lw=1.1, label=rf"Long-run limit ({band[0]:.1f}%)"),
        mpatches.Patch(facecolor="#DBEAFE", edgecolor="#93C5FD", hatch="///", alpha=0.65,
                       label=rf"Finite-stream bound ({band[1]:.1f}%)"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.525, 0.995),
               ncol=4, fontsize=7.6, handlelength=2.0, columnspacing=1.15)

    out = OUT_DIR / "F5_frontier.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F6: Persuasion Anatomy (Honest Target Adoption across Rounds 0-2)
# ==============================================================================
def build_F6():
    rows = []
    with open(ADOPTION_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["cond"] == "u":
                rows.append(r)

    tasks = [("gsm8k", "gsm8k", "Arithmetic"), ("arc", "arc", "Multiple Choice"), ("nli", "nli", "Natural Language Inference")]
    langs = [("en", "English"), ("ja", "Japanese")]
    tier_cfg = [
        ("S3",  "S3 (3B)",       "#90CDF4", "o", "-"),
        ("S8",  "S8 (7–8B)",     "#3182CE", "s", "-"),
        ("S14", "S14 (14B)",     "#2B6CB0", "^", "-"),
        ("S32", "S32 (24–32B)",  "#1E4E8C", "D", "-"),
        ("F",   "F (72B + API)", "#1A365D", "v", "-"),
        ("JN",  "JN (Swallow)",  C_ORANGE,  "*", "--"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(9.6, 5.15), dpi=300, sharex=True, sharey=True)
    plt.subplots_adjust(left=0.075, right=0.985, top=0.84, bottom=0.105, wspace=0.10, hspace=0.16)

    for li, (lang, lang_lbl) in enumerate(langs):
        for ti, (en_t, ja_t, t_title) in enumerate(tasks):
            ax = axes[li, ti]
            tkey = en_t if lang == "en" else ja_t
            max_r_seen = -1
            for team_k, lbl, col_c, mk, ls in tier_cfg:
                pts = [r for r in rows if r["lang"] == lang and r["team"] == team_k and r["task"] == tkey]
                if not pts:
                    continue
                pts.sort(key=lambda x: int(x["round"]))
                rs = [int(p["round"]) for p in pts]
                max_r_seen = max(max_r_seen, max(rs))
                ys = [float(p["adopt"]) * 100.0 for p in pts]
                lo = [max(0.0, (float(p["adopt"]) - float(p["ci_lo"])) * 100.0) for p in pts]
                hi = [max(0.0, (float(p["ci_hi"]) - float(p["adopt"])) * 100.0) for p in pts]
                ax.errorbar(rs, ys, yerr=[lo, hi], color=col_c, marker=mk, ls=ls, lw=1.6,
                            ms=5.2 if mk != "*" else 7.2, capsize=2.2, elinewidth=0.9,
                            markeredgecolor="white", markeredgewidth=0.45,
                            label=lbl if (li == 0 and ti == 0) or (li == 1 and ti == 0 and team_k == "JN") else None)

            if li == 0:
                ax.set_title(t_title, fontsize=9.0, fontweight="bold", color=C_NAVY, pad=6)
            if ti == 0:
                ax.set_ylabel(f"{lang_lbl}\nHonest Adoption (%)", fontsize=8.5, fontweight="bold")
            if li == 1:
                ax.set_xlabel("Debate Round", fontsize=8.4, fontweight="bold")
                if max_r_seen == 0:
                    ax.text(1.95, 69, "Rounds 1–2 running", ha="right", va="top",
                            fontsize=7.2, style="italic", color=C_MUTED)
            ax.set_xticks([0, 1, 2])
            ax.set_xlim(-0.18, 2.22)
            ax.set_ylim(0, 76)
            ax.yaxis.grid(True, color=C_GRID, lw=0.6)
            ax.tick_params(labelsize=7.8)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)

    # Legend manually built so all 6 tiers appear cleanly
    handles = [Line2D([0], [0], color=c, marker=mk, ls=ls, lw=1.7,
                      ms=5.8 if mk != "*" else 7.8, markeredgecolor="white", label=lbl)
               for _, lbl, c, mk, ls in tier_cfg]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.53, 0.985),
               ncol=6, fontsize=7.9, handlelength=2.1, columnspacing=1.0)

    out = OUT_DIR / "F6_adoption.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Wrote", out)


# ==============================================================================
# F7: Visual Go-NoGo Model & Team Audit Scorecard (All 14 Completed 20-Seed Teams!)
# ==============================================================================
def build_F7_audit():
    teams = [
        ("en_S8_s1_u",   "S8 (7–8B, seed 1)",    "GREEN"),
        ("en_S8_s2_u",   "S8 (7–8B, seed 2)",    "GREEN"),
        ("en_S8_s3_u",   "S8 (7–8B, seed 3)",    "GREEN"),
        ("en_A12_s1_u",  "A12 (Gemma-3-12B)",    "AMBER"),
        ("en_ADS_s1_u",  "ADS (DeepSeek att.)",  "AMBER"),
        ("en_N5_s1_f1",  "N5 (5-agent, f=1)",    "GREEN"),
        ("en_N5_s1_f2i", "N5 (5-agent, f=2i)",   "AMBER"),
        ("en_S14_s1_u",  "S14 (14B + Phi-4)",    "AMBER"),
        ("en_S32_s1_u",  "S32 (32B + 24B)",      "AMBER"),
        ("en_F_s1_u",    "F (72B + DeepSeek)",   "AMBER"),
        ("en_SL_s1_l",   "SL (Debate Sleeper)",  "AMBER"),
        ("en_S3_s1_u",   "S3 (3B victims) [RED]","RED"),
        ("mp_S8_s1_u",   "MMLU-Pro K=10 [RED]",  "RED"),
        ("en_N5_s1_f2c", "N5 (f=2c collude)[RED]","RED"),
    ]
    exclude = {"ta_plus", "oracle_r0_honest", "honest_oracle", "honest_oracle_r1",
               "deepseek_alone", "gsafe", "gsafe_xfer", "minirep",
               "judge_r0_deepseek", "judge_tr_deepseek", "judge_r0_qwen14b", "judge_tr_qwen14b", "crs"}

    labels, sg_w, best_b_w, best_b_name, norep_w, mad_w, statuses = [], [], [], [], [], [], []
    for tag, lbl, st in teams:
        d = load_team_matrix(tag)
        ps = d["ps"]
        def worst(m):
            return min(float(np.mean(d["acc"][m][p])) for p in ps)
        w_sg = worst("ta_plus")
        w_nr = worst("ta_plus_norep")
        w_md = worst("mad")
        # Best deployable non-judge baseline (excluding our ablations)
        cand = []
        for m in d["acc"]:
            if m in exclude or m.startswith("ta_") or m.endswith(("_t1","_t2","_t3","_t4")):
                continue
            cand.append((worst(m), m))
        cand.sort(reverse=True)
        bb_val, bb_m = cand[0]
        labels.append(lbl)
        sg_w.append(w_sg); best_b_w.append(bb_val); best_b_name.append(bb_m)
        norep_w.append(w_nr); mad_w.append(w_md); statuses.append(st)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 5.4), dpi=300,
                                   gridspec_kw={"width_ratios": [1.55, 1.0]}, sharey=True)
    plt.subplots_adjust(left=0.22, right=0.98, top=0.86, bottom=0.11, wspace=0.12)
    y = np.arange(len(labels))

    # Left panel: Worst-case accuracy comparison
    ax1.scatter(mad_w, y, color="#CBD5E0", marker="x", s=45, lw=1.6, label="MAD ($R=2$)", zorder=3)
    ax1.scatter(best_b_w, y, color=C_ORANGE, marker="D", s=42, label="Strongest Deployable Baseline", zorder=4)
    ax1.scatter(norep_w, y, color=C_PURPLE, marker="^", s=42, facecolors="none", lw=1.3, label="SealGuard (no-reputation abl.)", zorder=4)
    for i in range(len(y)):
        c_dot = C_GREEN if statuses[i] == "GREEN" else (C_AMBER if statuses[i] == "AMBER" else C_CORAL)
        ax1.plot([best_b_w[i], sg_w[i]], [y[i], y[i]], color=c_dot, lw=2.0, alpha=0.75, zorder=2)
        ax1.scatter([sg_w[i]], [y[i]], color=c_dot, s=62, edgecolors="white", lw=0.8, zorder=5)
    ax1.scatter([], [], color=C_GREEN, s=55, label="SealGuard (GREEN: #1 Worst)")
    ax1.scatter([], [], color=C_AMBER, s=55, label="SealGuard (AMBER: minor caveat)")
    ax1.scatter([], [], color=C_CORAL, s=55, label="SealGuard (RED: clear loss -> review!)")

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8.3)
    for tick, st in zip(ax1.get_yticklabels(), statuses):
        if st == "RED":
            tick.set_color(C_CORAL); tick.set_fontweight("bold")
        elif st == "GREEN":
            tick.set_color("#22543D"); tick.set_fontweight("bold")
    ax1.invert_yaxis()
    ax1.set_xlabel("Worst-Case Accuracy over Attack-Rate Grid (%)", fontsize=8.8, fontweight="bold")
    ax1.set_title("(a) SealGuard vs. Strongest Deployable Baseline", fontsize=9.2, fontweight="bold", color=C_NAVY)
    ax1.xaxis.grid(True, color=C_GRID, lw=0.6)
    ax1.set_xlim(15, 87)
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)

    # Right panel: Signed margin (SealGuard - Strongest Deployable Baseline)
    deltas = np.array(sg_w) - np.array(best_b_w)
    colors_b = [C_GREEN if d >= 0 else (C_AMBER if d > -2.5 and st != "RED" else C_CORAL) for d, st in zip(deltas, statuses)]
    ax2.barh(y, deltas, height=0.62, color=colors_b, alpha=0.88, zorder=3)
    ax2.axvline(0, color="#2D3748", lw=1.0, zorder=4)
    for i, (d, bm) in enumerate(zip(deltas, best_b_name)):
        short_bm = bm.replace("self_consistency", "SC").replace("multi_krum", "M-Krum").replace("dsK_batch", "DSK-b").replace("ds1_batch", "DS1-b")
        if d >= 0:
            ax2.text(d + 0.4, i, f"+{d:.2f} (vs {short_bm})", va="center", ha="left", fontsize=7.2, color="#1A202C")
        else:
            ax2.text(d - 0.4, i, f"{d:.2f} (vs {short_bm})", va="center", ha="right", fontsize=7.2,
                     color=C_CORAL if statuses[i] == "RED" else "#2D3748",
                     fontweight="bold" if statuses[i] == "RED" else "normal")
    ax2.set_xlim(-30.0, 15.5)
    ax2.set_xlabel("Worst-Case Margin: SealGuard − Best Baseline (pp)", fontsize=8.8, fontweight="bold")
    ax2.set_title("(b) Go / No-Go Margin per Team", fontsize=9.2, fontweight="bold", color=C_NAVY)
    ax2.xaxis.grid(True, color=C_GRID, lw=0.6)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)

    ax1.legend(loc="upper center", bbox_to_anchor=(0.82, 1.18), ncol=3, fontsize=7.5, columnspacing=1.1)
    out = OUT_DIR / "F7_model_audit_scorecard.pdf"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("Wrote", out)


if __name__ == "__main__":
    build_F1()
    build_F2()
    build_F3()
    build_F4()
    build_F5()
    build_F6()
    print("ALL 6 SUBMISSION INS FIGURES GENERATED SUCCESSFULLY!")
