"""Shared presentation layer of the P4 journal paper's generated tables and figures (TrustAnchor+, KBS extension).

One source for what a reader sees of a method, so a method reads the same in every table and figure (audit A22) and
keeps one colour across the figures (audit A13):

  NAMES        driver unit -> display name, plain text ('MAD, R=2', 'DS one-coin, batch').
               tex_name()  -> the LaTeX form used by analysis/p4j_paper_tables.py ('MAD, $R{=}2$', '\\TAP{}').
               fig_name()  -> the matplotlib form used by analysis/p4j_paper_figs.py ('MAD, $R{=}2$', 'TrustAnchor+').
  GROUP        driver unit -> display group (GROUP_ORDER); GROUP_HEAD: the italic heading row of a group;
               DRIVER_GROUPS: the driver groups (main_all.csv 'group') a display group may come from (check only).
  JUDGE_CALLING  units that call an LLM judge on every item (lead decision D1): the LLM-judge group, never a
               deployable aggregator baseline (\\BestBaselineEN, F2, T2/T4 grouping).
  MAIN_GROUPS  display groups of the main comparison (weak + robust baselines of setup.tex, without judge-calling
               methods): the candidates of \\BestBaselineEN (p4j_paper_numbers.py), of F2's strongest baseline and of
               T4's strongest robust rows.
  STYLE        fixed figure colour / marker per method role (validated palette slots, analysis/plotstyle.py):
               TrustAnchor+ slot 1 (blue, circle), TrustAnchor slot 2 (orange, square), the main-comparison baseline
               drawn in colour slot 3 (aqua, diamond; F2 draws one baseline in colour, so the three coloured series
               clear the all-pairs CVD checks), the reference curves in neutral greys with distinct markers, the
               honest-only oracle as a dashed ink line, the compromised agent in the otherwise unused red.

Nothing here reads data; the module is imported by the table, figure and number scripts.
"""
import re
from pathlib import Path

# -------------------------------------------------------------------------------------------------------- names
NAMES = {
    "ta_plus": "TrustAnchor+", "ta": "TrustAnchor", "ta_plus_lf": "TrustAnchor+-lf", "ta_lf": "TrustAnchor-lf",
    "vote_r0": "Round-0 plurality", "vote_indep": "Independent vote", "vote_conf": "Conf.-weighted vote",
    "best_single": "Best single agent", "self_consistency": "Self-consistency", "ta_noq": "Fixed calib. weights",
    "trimmed_vote": "Trimmed vote", "coord_median": "Coord. median", "geo_median": "Geometric median",
    "krum": "Krum", "multi_krum": "Multi-Krum", "hedge": "Hedge", "eigentrust": "EigenTrust",
    "beta_forget": "Beta, forgetting", "ds1_batch": "DS one-coin, batch", "ds1_online": "DS one-coin, online",
    "dsK_batch": "DS class-cond., batch", "dsK_online": "DS class-cond., online", "mace": "MACE",
    "cpwbft": "CP-WBFT", "cpwbft_probe": "CP-WBFT-probe", "crs_sc": "Credibility (SC)",
    "blindguard": "BlindGuard-offline", "minirep_pub": "MiniRep-pub",
    "mad_r1": "MAD, R=1", "mad": "MAD, R=2", "mad_g_r1": "Guarded MAD, R=1", "mad_g": "Guarded MAD, R=2",
    "mad_s_r1": "Spotlighting MAD, R=1", "mad_s": "Spotlighting MAD, R=2",
    "reconcile_r1": "ReConcile-style, R=1", "reconcile": "ReConcile-style vote",
    "crs": "Credibility (judge)",
    "judge_r0_qwen14b": "Judge Qwen-14B (r0)", "judge_tr_qwen14b": "Judge Qwen-14B (tr)",
    "judge_r0_deepseek": "Judge DeepSeek (r0)", "judge_tr_deepseek": "Judge DeepSeek (tr)",
    "gsafe": "G-Safeguard-style", "gsafe_xfer": "G-Safeguard transfer", "minirep": "MiniRep-offline",
    "ta_after_debate": "TA after debate", "ta_after_debate_r1": "TA after debate, R=1",
    # the honest-only post-debate oracles carry their debate rounds as the debate rows do ('MAD, R=2'); the longer
    # 'Honest oracle, post-debate, R=1' overflowed the first column of T11 (round 2)
    "ds_after_debate": "DS after debate", "honest_oracle": "Honest oracle, R=2",
    "honest_oracle_r1": "Honest oracle, R=1", "oracle_r0_honest": "Honest round-0 oracle",
    "deepseek_alone": "DeepSeek alone",
}

# ------------------------------------------------------------------------------------------------------- groups
GROUP_ORDER = ("ours", "weak", "robust", "strong", "debate", "judge", "sup", "diag", "other")
GROUP = {}
for _g, _units in (
        ("ours", ("ta_plus", "ta", "ta_plus_lf", "ta_lf")),
        ("weak", ("vote_r0", "vote_indep", "vote_conf", "best_single", "self_consistency", "ta_noq")),
        ("robust", ("trimmed_vote", "coord_median", "geo_median", "krum", "multi_krum", "hedge", "eigentrust",
                    "beta_forget", "ds1_batch", "ds1_online", "dsK_batch", "dsK_online", "mace", "cpwbft",
                    "cpwbft_probe", "crs_sc")),
        ("strong", ("blindguard", "minirep_pub")),
        ("debate", ("mad_r1", "mad", "mad_g_r1", "mad_g", "mad_s_r1", "mad_s", "reconcile_r1", "reconcile")),
        ("judge", ("crs", "judge_r0_qwen14b", "judge_tr_qwen14b", "judge_r0_deepseek", "judge_tr_deepseek")),
        ("sup", ("gsafe", "gsafe_xfer", "minirep")),
        ("diag", ("ta_after_debate", "ta_after_debate_r1", "ds_after_debate", "honest_oracle", "honest_oracle_r1",
                  "oracle_r0_honest", "deepseek_alone"))):
    for _u in _units:
        GROUP[_u] = _g
# italic heading row of each group (tables); the dagger of the oracle-supervised group is added by the table code
# the main comparison of setup.tex is weak + robust (MAIN_GROUPS), so both headings say so (round-2 audit R2-11)
GROUP_HEAD = {"ours": "Ours", "weak": "Weak baselines (main comparison)", "robust": "Robust baselines (main comparison)",
              "strong": "Strong baselines", "debate": "Debate",
              "judge": "LLM judges (one judge call per item)", "sup": "Oracle-supervised",
              "diag": "Diagnostics and references", "other": "Other"}
# display group -> driver groups (main_all.csv 'group') it may come from; check_groups() of the tables logs others
DRIVER_GROUPS = {"ours": ("ours",), "weak": ("weak",), "robust": ("robust",), "strong": ("strong",),
                 "debate": ("weak", "strong"), "judge": ("robust", "strong"), "sup": ("strong",),
                 "diag": ("diagnostic", "oracle", "strong")}
JUDGE_CALLING = frozenset(u for u, g in GROUP.items() if g == "judge")
MAIN_GROUPS = ("weak", "robust")
SUP_UNITS = ("gsafe", "gsafe_xfer", "minirep")  # fallback when a CSV lacks the oracle_supervised flag
TIE_UNITS = ("krum", "multi_krum")


def group_of(unit):
    return GROUP.get(unit, "other")


def is_main_comparison(unit, driver_group=None):
    """A candidate of the main comparison (\\BestBaselineEN, F2's baseline, T4's strongest rows): a weak or robust
    baseline of setup.tex that calls no LLM judge (D1). driver_group: the unit's group column in the driver tables,
    which must agree (weak / robust) when given."""
    if unit in JUDGE_CALLING or group_of(unit) not in MAIN_GROUPS:
        return False
    return driver_group is None or driver_group in MAIN_GROUPS


# ------------------------------------------------------------------------------------------------ name renderers
_EQ = re.compile(r"\b([Rk])=(\d+)")


def plain_name(unit):
    return NAMES.get(unit, unit)


def tex_name(unit):
    """LaTeX display name: \\TAP{} / \\TA{} macros, $R{=}2$, an inter-word space after abbreviation dots."""
    s = NAMES.get(unit)
    if s is None:
        return r"\texttt{" + str(unit).replace("_", r"\_") + "}"
    s = s.replace("TrustAnchor+", "\x00P").replace("TrustAnchor", "\x00A")
    s = _EQ.sub(lambda m: "$" + m.group(1) + "{=}" + m.group(2) + "$", s)
    s = s.replace(". ", ".\\ ")
    return s.replace("\x00P", r"\TAP{}").replace("\x00A", r"\TA{}")


_MAIN_TEX = Path(__file__).resolve().parent.parent / "P4_journal" / "paper" / "main.tex"


def paper_method_names(main_tex=_MAIN_TEX):
    """(full method, base layer) as the paper prints them: the bodies of \\newcommand{\\TAP}{...} and
    \\newcommand{\\TA}{...} in main.tex, so that the figures follow a rename of the method in the text (tables use the
    macros directly). Falls back to TrustAnchor+ / TrustAnchor when main.tex or a macro is missing."""
    full, base = "TrustAnchor+", "TrustAnchor"
    try:
        src = Path(main_tex).read_text(encoding="utf-8")
    except OSError:
        return full, base
    m = re.search(r"\\newcommand\{\\TAP\}\{([^{}]+)\}", src)
    if m:
        full = m.group(1).strip()
    m = re.search(r"\\newcommand\{\\TA\}\{([^{}]+)\}", src)
    if m:
        base = m.group(1).strip()
    return full, base


def fig_name(unit):
    """Figure (matplotlib mathtext) display name: the same words as the tables (method names as printed by the
    paper's \\TAP / \\TA macros), $R{=}2$ in math italics."""
    s = NAMES.get(unit, unit)
    full, base = paper_method_names()
    s = s.replace("TrustAnchor+", "\x00P").replace("TrustAnchor", "\x00A").replace("\x00P", full).replace("\x00A", base)
    return _EQ.sub(lambda m: "$" + m.group(1) + "{=}" + m.group(2) + "$", s)


# ------------------------------------------------------------------------------------------------ figure styles
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#898781"
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"  # validated slots 1, 2, 3 and 8
GREY_DARK, GREY_LIGHT = "#52514e", "#b5b4ae"
# reference curves: greys chosen so that, under simulated protanopia / deuteranopia, each stays >= 10 OKLab dE x100
# from the three coloured series (dataviz validator functions; vote #6f6e69: 10.8, MAD #3d3c39: 25.3)
GREY_VOTE, GREY_MAD = "#6f6e69", "#3d3c39"
# Honest victim models (F6 tiers, F4 honest agents) are drawn in violet, a hue that no method uses, so a method colour
# never reappears with another meaning (round-2 audit V12: the blue ramp reused the TrustAnchor+ blue, F4's dark grey
# the 'MAD, R=2' grey). TIER_RAMP: ordinal violet ramp (OKLCH hue 290, L .70 -> .37; validated with the dataviz
# validator --ordinal on white: monotone L, adjacent dL >= .06, light end 2.81:1); the tiers are also told apart by
# marker and direct label, so the ramp is never the only encoding. HONEST_AGENTS: two steps of the same ramp for the
# honest agents of F4 (validated all-pairs with the compromised red: CVD dE >= 22.3, normal-vision dE >= 24.0).
TIER_RAMP = ["#9f89fd", "#876fe4", "#7056c9", "#5b3eae", "#442091"]
HONEST_AGENTS = ("#5b3eae", "#9f89fd")
STYLE = {
    "ta_plus": dict(color=BLUE, marker="o", lw=1.7, ms=4.6, zorder=6),
    "ta": dict(color=ORANGE, marker="s", lw=1.1, ms=4.0, zorder=5),
    "baseline": dict(color=AQUA, marker="D", lw=1.1, ms=3.8, zorder=4),  # the main-comparison baseline in colour
    "vote_indep": dict(color=GREY_VOTE, marker="X", lw=1.0, ms=4.2, zorder=3),
    "mad": dict(color=GREY_MAD, marker="P", lw=1.0, ms=4.2, zorder=3),
    "oracle_r0_honest": dict(color=INK, marker=None, lw=0.9, ls=(0, (4, 2.2)), zorder=7),
    "compromised": dict(color=RED),
    "honest": tuple(dict(color=c) for c in HONEST_AGENTS),
    "other": dict(color="#a8a6a0", marker="o", ms=3.8),
    "sup": dict(color=MUTED, marker="D", ms=4.0),
}
# the three coloured series of a figure (validated all-pairs: palette.md, 'the first three slots')
COLOURED = (BLUE, ORANGE, AQUA)
TIER_MARKERS = ["o", "s", "D", "^", "P", "X", "v"]


def style_of(unit):
    """Figure style of a method: its own entry, the baseline role for main-comparison baselines, else 'other'."""
    if unit in STYLE:
        return dict(STYLE[unit])
    if is_main_comparison(unit):
        return dict(STYLE["baseline"])
    if unit in SUP_UNITS:
        return dict(STYLE["sup"])
    return dict(STYLE["other"])
