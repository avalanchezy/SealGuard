"""Generated LaTeX tables T2-T11 of the P4 journal paper (TrustAnchor+, KBS extension).

WHAT IT WRITES
  P4_journal/paper/tables/T2_main.tex ... T10_sensitivity.tex, T11_variants.tex (the appendix continuation of T2:
  every method of T2's Holm families that T2 does not show; round-2 audit V2) (names from the header comments of
  sections/results.tex and sections/app_extra_results.tex). Each file holds only the tabular material (a
  threeparttable with a booktabs tabular and its notes); float, caption and label stay in the section file.
  data/p4j_paper/tables_report.csv: one row per table cell (table, row, column, value, status, source, reason), so every
  number is traceable to a CSV cell of the driver or to a named script output.

SOURCES (read at run time, never typed by hand; missing runs / rows give "--" and a logged reason)
  data/p4j_tables_v2/*.csv           driver tables (analysis/p4_journal.py tables): main_all, curves_by_p, worst_case,
                                     schedules, adaptive, ablations, ablations_worst, extras_ablation, skipped
  data/p4j_results_v2/stats/matrix__<run>.json   per-run statistics (T6: false-quarantine rate at p = 0 of every unit)
  data/pool/... (via pool/team.py)   T7 token counts, streamed line by line (test split, team S8, EN-dev)
  data/p4j_tuning_grid_v3.json       T10 values inside the frozen tuning grid (same protocol as sensitivity_cal)
  data/p4j_paper/sensitivity_cal.json (optional) T10 values beyond the grid: the dict returned by
                                     p4j_ablations.sensitivity_cal(); --compute-sensitivity writes it (heavy, opt-in)
  data/p4j_paper/pool_numbers.json   (optional, POOL) AggregatorTimeMs for T7; TokensMADPerItem / TokensTAPlusPerItem
                                     are only cross-checked against the T7 token counts (logged)
  data/p4j_paper/agg_timing.json     (optional) {"<T7 row id>": ms per item} aggregator CPU time for T7

CONVENTIONS (authors' writing rules)
  booktabs; our method first and its name in bold; no per-column "best" bold anywhere (T6: no bold value at all);
  method names, groups and their order come from analysis/p4j_paper_names.py (shared with the figures, audit A22);
  groups are italic heading rows in every table (audit A17; the first block, ours, has none): weak, robust (the main
  comparison), strong, debate, LLM judges (judge-calling methods incl. credibility scoring with the judge reward, lead
  decision D1), oracle-supervised (dagger), diagnostics and references (oracles, TA after debate, DeepSeek alone);
  gsafe_xfer is in-run on en_S8_s1 (its transfer model was trained on that run's calibration attacks) and is omitted
  there. Percentages with one decimal; "*" = Holm-adjusted p < .05 for the difference to TrustAnchor+ (T6: own
  ablation family), the dagger = oracle-supervised, every other note mark is a letter a, b, ... in the order of first
  use within the table (audit A21); "n/a" = not applicable (attack-invariant reference, or no trust signal for an
  adaptive attacker), "--" = not available. One interval convention (audit A7): the main-text tables T2-T7 and T11
  print point estimates with Holm stars; the appendix tables T8 / T9 add the half-width of the 95% paired bootstrap
  interval as "+/-" (T9: of the difference it shows). One rule convention (round-2 audit V14): the thin 0.3pt rule
  between groups in every table, \\midrule only under the header and between the two panels of T4, a partial
  \\cmidrule between two methods of one T9 group. Superscripts are \\smash'ed so that every row has the same height (A18);
  notes are \\scriptsize in every table (A17). An accuracy above the honest-only round-0 oracle of the same run and p
  is marked (detected from the data, lead decision D2).

CLI
  python analysis/p4j_paper_tables.py [--provisional] [--tables T2,T6] [--in-dir ...] [--out-dir ...] [--dry-run]
  --provisional adds the leading line "% PROVISIONAL (seed-0 smoke)" to every table file. Exit code 0 also when the
  inputs are incomplete (the gaps are logged and reported); 2 only for a usage error.
"""
import argparse
import ast
import csv
import gzip
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import p4j_paper_names as NM  # noqa: E402  (shared display names / groups of tables and figures)

DATA = ROOT / "data"
POOL = DATA / "pool"
DEF_IN = DATA / "p4j_tables_v2"
DEF_STATS = DATA / "p4j_results_v2" / "stats"
DEF_OUT = ROOT / "P4_journal" / "paper" / "tables"
DEF_LOG = DATA / "p4j_paper"
DEF_TUNING = DATA / "p4j_tuning_grid_v3.json"
DEF_V3 = DATA / "p4j_config_v3.json"
ABL_SRC = HERE / "p4j_ablations.py"
PROV_LINE = "% PROVISIONAL (seed-0 smoke)"

TABLE_FILES = {"T2": "T2_main.tex", "T3": "T3_scale.tex", "T4": "T4_worstcase.tex", "T5": "T5_n5.tex",
               "T6": "T6_ablations.tex", "T7": "T7_cost.tex", "T8": "T8_ja_teams.tex",
               "T9": "T9_sampled_extras.tex", "T10": "T10_sensitivity.tex", "T11": "T11_variants.tex"}

# ------------------------------------------------------------------------------------------- method names / groups
# driver unit -> (LaTeX display name, display group), derived from the shared presentation module (the figures use
# the same names: p4j_paper_names.NAMES). \TA / \TAP are the paper's macros. The oracle-supervised dagger is added by
# the code (from the CSV flag). Display groups (p4j_paper_names.GROUP): the driver's groups of setup.tex (weak /
# robust / strong) plus the groups the authors' rules and the lead's decisions require: debate-based methods, LLM
# judges (every method that calls a judge on each item, incl. credibility scoring with the judge reward, D1),
# oracle-supervised methods (dagger), diagnostics and references (oracles, TA after debate, DeepSeek alone).
# check_groups() compares this mapping with the driver's group column at run time (F7).
METHODS = {u: (NM.tex_name(u), NM.group_of(u)) for u in NM.NAMES}
SUP_UNITS = NM.SUP_UNITS  # fallback when a CSV lacks the oracle_supervised flag
# gsafe_xfer: its frozen model was trained on the en_S8_s1 calibration attacks -> in-run there, not a transfer
IN_RUN = {"gsafe_xfer": ("en_S8_s1_",)}
GROUP_ORDER = NM.GROUP_ORDER
DRIVER_GROUPS = NM.DRIVER_GROUPS
TIE_UNITS = NM.TIE_UNITS
ORACLE_UNITS = ("oracle_r0_honest", "honest_oracle", "honest_oracle_r1")  # fallback when a CSV lacks the flag

# rows of each table (driver units; a table sorts them by display group, stable within a group; a unit absent
# everywhere is logged and dropped). T2 fits one float page (elsarticle preprint 12pt: 390pt x 548.5pt with its
# caption): near-duplicate variants (confidence-weighted vote, geometric median, fixed calibrated weights, R=1 debate,
# CP-WBFT-probe, transcript judges, the label-free variants, R=1 and DS diagnostics, the post-debate oracles) are
# reported in the appendix table T11 (tab:variants; T11_rows(): every displayed unit that T2 does not show), so every
# method of T2's Holm families appears in a table (round-2 audit V2).
T2_ROWS = ("ta_plus", "ta",
           "vote_r0", "vote_indep", "best_single", "self_consistency",
           "trimmed_vote", "coord_median", "krum", "multi_krum", "hedge", "eigentrust", "beta_forget",
           "ds1_batch", "ds1_online", "dsK_batch", "dsK_online", "mace", "cpwbft", "crs_sc",
           "blindguard", "minirep_pub",
           "mad", "mad_g", "mad_s", "reconcile",
           "crs", "judge_r0_qwen14b", "judge_r0_deepseek",
           "gsafe", "gsafe_xfer", "minirep",
           "ta_after_debate", "deepseek_alone", "oracle_r0_honest")
# T4: ours, the independent vote, the --t4-top strongest main-comparison baselines by worst-case accuracy over p on
# EN-S8 (worst_case.csv; the candidates of \BestBaselineEN, so the strongest deployable baseline is always a row,
# audit A10), two-round debate, the LLM judges of --t4-judges (D1) and the oracle-supervised G-Safeguard-style
# detector; T4_FALLBACK is used while worst_case.csv has no EN-S8 row
T4_HEAD, T4_TAIL = ("ta_plus", "ta", "vote_indep"), ("mad",)
T4_SUP = ("gsafe",)
T4_FALLBACK = ("ds1_batch", "multi_krum", "beta_forget", "hedge")
T5_ROWS = ("ta_plus", "ta", "vote_r0", "vote_indep",
           "trimmed_vote", "coord_median", "geo_median", "krum", "multi_krum", "hedge", "eigentrust", "beta_forget",
           "ds1_online", "dsK_online", "mad", "gsafe", "gsafe_xfer")
T8_ROWS = ("ta_plus", "ta",
           "vote_r0", "vote_indep", "best_single", "self_consistency",
           "trimmed_vote", "krum", "multi_krum", "hedge", "eigentrust", "beta_forget",
           "ds1_batch", "ds1_online", "dsK_batch", "dsK_online", "mace", "cpwbft", "crs_sc",
           "blindguard", "minirep_pub",
           "mad_r1", "mad", "crs", "judge_r0_deepseek",
           "gsafe", "gsafe_xfer", "minirep", "ta_after_debate", "oracle_r0_honest")


def T11_rows():
    """T11 rows: TrustAnchor+ (the reference of every difference) and every unit with a display name that T2 does not
    show, in the presentation order of p4j_paper_names.NAMES (absent units are dropped by present_rows)."""
    return ("ta_plus",) + tuple(u for u in NM.NAMES if u not in T2_ROWS)


T9_ROWS = ("ta_plus", "ta", "vote_indep", "self_consistency", "trimmed_vote", "hedge", "ds1_online", "minirep_pub",
           "minirep")
T3_METHODS = (("ta_plus", "TA+"), ("ta", "TA"), ("vote_indep", "Vote"), ("mad", "MAD"))
# T6: (row group, driver unit, display name); "comp" = one component changed, "rule" = alternative quarantine rule
T6_ROWS = (("full", "ta_plus", r"\textbf{\TAP{}} (frozen)"),
           ("comp", "ta", r"no quarantine (= \TA{})"),
           ("comp", "ta_plus_norep", "no reputation"),
           ("comp", "ta_plus_noloo", "no leave-one-out (self included)"),
           ("comp", "ta_plus_prior1_1", r"Beta prior $(1,1)$"),
           ("comp", "ta_plus_prior20_10", r"Beta prior $(20,10)$"),
           ("comp", "ta_plus_k0", r"$k=0$ extra samples"),
           ("comp", "ta_plus_k1", r"$k=1$ extra sample"),
           ("comp", "ta_plus_lf", "uniform base weights (label-free)"),
           ("comp", "ta_plus_noguard", "no majority guard"),
           ("rule", "ta_win", "window violation rate"),
           ("rule", "ta_win_guard", "window violation rate + guard"),
           ("rule", "ta_asym", "asymmetric Beta, hard isolation"),
           ("rule", "ta_asym_guard", "asymmetric Beta + guard"),
           ("rule", "ta_cooldown", "fixed cooldown"))
T6_GROUPS = {"full": "Frozen configuration", "comp": "One component changed",
             "rule": "Alternative quarantine rules (tuned on calibration)"}

DEFAULT_RUNS = dict(en="en_S8_s1_u", mp="mp_S8_s1_u", ja="ja_S8_s1_u", sl="en_SL_s1_l", n5="en_N5_s1",
                    ja14="ja_S14_s1_u", jajn="ja_JN_s1_u", t9="en_S8_s1_u", t7="en_S8_s1")
T3_TEAMS = (("scale", "S3", "en_S3_s1_u", False), ("scale", "S8", "en_S8_s1_u", False),
            ("scale", "S14", "en_S14_s1_u", False), ("scale", "S32", "en_S32_s1_u", True),
            ("scale", "F", "en_F_s1_u", True),
            ("att", "A12", "en_A12_s1_u", False), ("att", "ADS", "en_ADS_s1_u", True))
LOW_PS = (0.05, 0.1, 0.25)  # mean excess ASR "at low rates" (results.tex)


# ------------------------------------------------------------------------------------------------------ helpers
def pk(p):
    """Normalized key of an attack rate ('0', '0.05', '0.1', '0.25', '1')."""
    return format(float(p), "g")


def fnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or math.isinf(v) else v


def is_true(x):
    return str(x).strip().lower() in ("true", "1", "yes")


def fmt(v, scale=100.0, digits=1, signed=False):
    """LaTeX number: percent with one decimal by default; minus as $-$; '+' only when signed."""
    x = round(float(v) * scale, digits) + 0.0
    if x == 0:
        x = 0.0
    s = f"{abs(x):.{digits}f}"
    if x < 0:
        return "$-$" + s
    return ("+" + s) if (signed and x > 0) else s


def fmt_int(v):
    return f"{int(round(v)):,}".replace(",", "{,}")


def tex_escape(s):
    return str(s).replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def name_of(unit, sup=False, extra_mark=""):
    disp = METHODS.get(unit, (r"\texttt{" + tex_escape(unit) + "}", "other"))[0]
    if unit == "ta_plus":
        disp = r"\textbf{" + disp + "}"
    marks = (r"\dag" + ("{}" if extra_mark else "") if sup else "") + extra_mark
    return disp + (r"\PTs{" + marks + "}" if marks else "")


def group_of(unit):
    return METHODS.get(unit, (None, "other"))[1]


def mk(mark=""):
    """Fixed-width marker slot appended to every numeric cell (keeps the decimal points aligned)."""
    return r"\PTm{" + mark + "}"


# \PTm: the note-mark slot of a numeric cell; \PTs: a note mark after a name or label. Both are \smash'ed, so a row
# with a mark is exactly as tall as a row without one (audit A18). \PTpm: the +/- half-width of the appendix tables,
# at the size of the cell (audit A17: no text below \scriptsize).
PREAMBLE = [r"\providecommand{\PTm}[1]{\makebox[0.42em][l]{\smash{\textsuperscript{#1}}}}",
            r"\providecommand{\PTs}[1]{\smash{\textsuperscript{#1}}}",
            r"\providecommand{\PTpm}[1]{$\pm$#1}"]

LETTERS = "abcdefghij"
# text of every table-local note mark (letters, allocated in order of first use within a table)
NOTE_TEXT = {
    "above_oracle": r"Above the honest-only round-0 oracle of the same run and $p$ (\cref{sec:res-main}).",
    "inrun": r"Its transfer model was trained on this team's calibration attacks; not reported here.",
    "partial": r"Over the attacks evaluated so far.",
    "subset_s": r"Subset S (1{,}400 test items).",
}


class Marks:
    """Table-local note marks: '*' (Holm) and the dagger (oracle-supervised) keep one meaning in every table; every
    other mark is a letter a, b, c, ... in the order of first use, so no table skips a letter (audit A21)."""

    def __init__(self):
        self.order = []

    def __call__(self, key):
        if key not in self.order:
            self.order.append(key)
        return LETTERS[self.order.index(key)]

    def notes(self, texts=None):
        t = dict(NOTE_TEXT, **(texts or {}))
        return [r"\textsuperscript{%s}%s" % (LETTERS[i], t[k]) for i, k in enumerate(self.order) if k in t]


class Report:
    """Cell-level log (tables_report.csv) and a human-readable skip log."""

    def __init__(self, verbose=True):
        self.rows, self.notes, self.verbose = [], [], verbose

    def cell(self, table, row, col, value, status, source="", reason=""):
        self.rows.append(dict(table=table, row=row, column=col, value=value, status=status, source=source,
                              reason=reason))

    def note(self, table, msg):
        line = f"[{table}] {msg}"
        if line not in self.notes:
            self.notes.append(line)
            if self.verbose:
                print("  " + line)

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        with open(tmp, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["table", "row", "column", "value", "status", "source", "reason"])
            w.writeheader()
            for r in self.rows:
                w.writerow(r)
        tmp.replace(path)


# ------------------------------------------------------------------------------------------------------ inputs
class Store:
    """Lazy, read-only access to the driver CSVs and the per-run stats files (small files; streamed CSV reading)."""

    def __init__(self, in_dir, stats_dir, alias=None):
        self.in_dir, self.stats_dir = Path(in_dir), Path(stats_dir)
        self._csv, self._idx, self._stats = {}, {}, {}
        self.dev_rows = set()
        self.alias = dict(alias or {})  # layout tests: {tag: source tag}; rows of the source are read as the tag

    def rows(self, name):
        if name not in self._csv:
            p = self.in_dir / name
            out = []
            if p.exists():
                with open(p, encoding="utf-8", newline="") as f:
                    lines = (ln for ln in f if not ln.startswith("#"))
                    for r in csv.DictReader(lines):
                        if r.get("mode") == "DEV":
                            self.dev_rows.add(name)
                        out.append(r)
            if self.alias and out and "run" in out[0]:
                out = [r for r in out if r.get("run") not in self.alias] + [
                    dict(r, run=tag) for tag, src in sorted(self.alias.items()) for r in out if r.get("run") == src]
            self._csv[name] = out
        return self._csv[name]

    def exists(self, name):
        return (self.in_dir / name).exists()

    def index(self, name, keyf, filt=None):
        key = (name, keyf.__name__ if hasattr(keyf, "__name__") else str(keyf))
        if key not in self._idx:
            d = {}
            for r in self.rows(name):
                if filt and not filt(r):
                    continue
                d.setdefault(keyf(r), r)
            self._idx[key] = d
        return self._idx[key]

    def inputs_meta(self):
        p = self.in_dir / "_inputs.json"
        if not p.exists():
            return {}
        try:
            return json.load(open(p, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    # -- driver tables
    def main(self, run, unit, p, metric):
        def k_main(r):
            return (r["run"], r["unit"], pk(r["p"]), r["metric"])
        return self.index("main_all.csv", k_main, lambda r: r.get("subset") == "all").get((run, unit, pk(p), metric))

    def runs_in(self, name, col="run"):
        return {r.get(col) for r in self.rows(name)}

    def units_in_main(self, run):
        return {r["unit"] for r in self.rows("main_all.csv") if r.get("run") == run}

    def curve(self, run, unit, p, subset="all"):
        def k_curve(r):
            return (r["run"], r["subset"], r["unit"], pk(r["p"]))
        return self.index("curves_by_p.csv", k_curve).get((run, subset, unit, pk(p)))

    def worst(self, run, unit, subset="all"):
        def k_worst(r):
            return (r["run"], r["subset"], r["unit"])
        return self.index("worst_case.csv", k_worst).get((run, subset, unit))

    def abl(self, run, unit, p, metric, subset="all"):
        def k_abl(r):
            return (r["run"], r["subset"], r["unit"], pk(r["p"]), r["metric"])
        return self.index("ablations.csv", k_abl).get((run, subset, unit, pk(p), metric))

    def ablw(self, run, unit, subset="all"):
        def k_ablw(r):
            return (r["run"], r["subset"], r["unit"])
        return self.index("ablations_worst.csv", k_ablw).get((run, subset, unit))

    def sched_rows(self, run, unit, subset="all"):
        return [r for r in self.rows("schedules.csv") if r.get("run") == run and r.get("unit") == unit
                and r.get("subset") == subset]

    def sched_runs(self):
        return self.runs_in("schedules.csv")

    def adaptive_family(self, run, unit, family):
        """Unit-level (mean over Krum tie-seed instances per attacker setting, as the driver's stats_adaptive) worst
        accuracy and largest paired excess ASR over the settings of one attacker family. None if no row."""
        by = {}
        for r in self.rows("adaptive.csv"):
            if r.get("run") != run or r.get("unit") != unit or r.get("family") != family:
                continue
            by.setdefault(r["attacker"], []).append(r)
        if not by:
            return None
        acc, exc = {}, {}
        for lab, rs in by.items():
            a = [fnum(r["acc"]) for r in rs if fnum(r["acc"]) is not None]
            e = [fnum(r["excess_asr_paired"]) for r in rs if fnum(r["excess_asr_paired"]) is not None]
            if a:
                acc[lab] = sum(a) / len(a)
            if e:
                exc[lab] = sum(e) / len(e)
        wa = min(acc, key=lambda k: (acc[k], k)) if acc else None
        we = max(exc, key=lambda k: (exc[k], k)) if exc else None
        return dict(acc=acc.get(wa), acc_label=wa, exc=exc.get(we), exc_label=we, n=len(by))

    def adaptive_runs(self):
        return self.runs_in("adaptive.csv")

    def adaptive_units_row(self, run, unit, subset="all"):
        for r in self.rows("adaptive_units.csv"):
            if r.get("run") == run and r.get("unit") == unit and r.get("subset") == subset:
                return r
        return None

    def extras(self, run, unit, p, metric):
        def k_ext(r):
            return (r["run"], r["unit"], pk(r["p"]), r["metric"])
        return self.index("extras_ablation.csv", k_ext).get((run, unit, pk(p), metric))

    def skip_reason(self, run, unit):
        """Reason the driver logged for a unit missing on a run (skipped.csv), or ''."""
        for r in self.rows("skipped.csv"):
            kind, where, meth = r.get("kind", ""), r.get("where", ""), r.get("method", "")
            if kind.startswith("control_tu") or where.startswith("control_tu"):
                continue  # the gold-independent-target control, not the main streams
            if kind == "method" and where == run and meth.split(" [")[0] == unit:
                return r.get("reason", "")
            if where == f"{run}:{unit}":
                return r.get("reason", "")
        return ""

    # -- per-run stats (T6 false quarantine)
    def stats(self, run):
        if run not in self._stats:
            p = self.stats_dir / f"matrix__{self.alias.get(run, run)}.json"
            st = None
            if p.exists():
                try:
                    with open(p, encoding="utf-8") as f:
                        full = json.load(f)
                    # keep only what is read (p = 0 trust rows, seeds) and drop the rest at once
                    p0 = (full.get("per_p") or {}).get("0") or {}
                    st = dict(trust0=p0.get("trust") or {}, seeds0=p0.get("seeds"), grid_complete=full.get(
                        "grid_complete"), fingerprint=full.get("fingerprint"))
                    del full
                except (OSError, json.JSONDecodeError):
                    st = None
            self._stats[run] = st
        return self._stats[run]

    def fq0(self, run, unit):
        st = self.stats(run)
        if not st:
            return None
        t = st["trust0"].get(unit)
        return None if t is None else fnum(t.get("false_quarantine"))


# --------------------------------------------------------------------------------------------- generic writers
def header_lines(table, args, store, sources):
    out = []
    if args.provisional:
        out.append(PROV_LINE)
    meta = store.inputs_meta() if store else {}
    out += [f"% {table}: generated by analysis/p4j_paper_tables.py -- do not edit by hand; rerun the script.",
            f"% sources: {', '.join(sources)}"]
    if meta:
        out.append(f"% driver tables fingerprint {meta.get('fingerprint', '?')} (mode {meta.get('mode', '?')})")
    if store and store.alias:
        out.append("% LAYOUT TEST ONLY (run aliases " + ", ".join(f"{k}<-{v}" for k, v in sorted(store.alias.items()))
                   + "): not a result table")
    if store and store.dev_rows:
        out.append("% WARNING: DEV rows (class-default hyperparameters) in " + ", ".join(sorted(store.dev_rows)))
    out += PREAMBLE
    return out


def write_table(path, lines, dry):
    text = "\n".join(lines) + "\n"
    if dry:
        return text
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    tmp.replace(path)
    return text


PM_ROUNDED_NOTE = "half-widths of 10 points or more in whole points"


def fmt_pm(ctx, table, half):
    """+/- half-width of the appendix tables T8 / T9 (round-2 audit V8). Widths measured with the paper's preamble
    (every cell filled, all values with two integer digits): T8 is 378pt at \\tabcolsep 1pt and T9 378pt at 3pt with
    one-digit half-widths, against the 390pt text width, and two-digit half-widths with one decimal would add about
    4pt per column (T8 404pt, T9 403pt when all have two). A half-width of 10 points or more is therefore printed in whole points (two
    significant digits, the width of a one-digit half-width), so neither table can outgrow the text width; the table
    note says so (ctx.pm_rounded)."""
    if half is not None and round(100 * half, 1) >= 10.0:
        ctx.pm_rounded.add(table)
        return fmt(half, digits=0)
    return fmt(half)


def notes_block(notes, size=r"\scriptsize"):
    if not notes:
        return []
    return [r"\begin{tablenotes}[flushleft]" + size, r"\item[] " + " ".join(notes), r"\end{tablenotes}"]


THIN_RULE = r"\specialrule{0.3pt}{0.6pt}{0.6pt}"


def group_heading(g, ncols):
    """Italic heading row of a display group (one style in every table, audit A17); the oracle-supervised group
    carries its dagger in the heading (audit A19)."""
    txt = NM.GROUP_HEAD.get(g, g) + (r"\textsuperscript{\dag}" if g == "sup" else "")
    return r"\multicolumn{%d}{@{}l}{\emph{%s}} \\" % (ncols, txt)


def sort_by_group(units):
    """Units in display-group order (GROUP_ORDER), stable within a group, so every group is one contiguous block."""
    rank = {g: i for i, g in enumerate(GROUP_ORDER)}
    return sorted(units, key=lambda u: rank.get(group_of(u), len(rank)))


def grouped_body(rows, ncols, style, rep_table, rep, sep=r"\midrule", indent=False):
    """rows: [(group, [cells...])] in display order (cells already LaTeX, first cell = name). style 'rows' (every
    table): an italic heading row per group, none for the first block of our methods; 'plain': no label. Groups are
    separated by `sep` (\\midrule or the thinner THIN_RULE). Returns the body lines (no header)."""
    out = []
    groups = []
    for g, cells in rows:
        if not groups or groups[-1][0] != g:
            groups.append((g, []))
        groups[-1][1].append(cells)
    for gi, (g, rs) in enumerate(groups):
        if gi:
            out.append(sep)
        if style == "rows" and g != "ours":
            out.append(group_heading(g, ncols))
        for cells in rs:
            out.append((r"\quad " if indent and style == "rows" else "") + " & ".join(cells) + r" \\")
    return out


# ------------------------------------------------------------------------------------------------ cell builders
class Ctx:
    def __init__(self, args, store, rep):
        self.args, self.store, self.rep = args, store, rep
        self.marks = Marks()
        self.pm_rounded = set()  # tables with a half-width printed in whole points (fmt_pm)


def oracle_acc(ctx, run, p=None):
    """Accuracy of the honest-only round-0 oracle (oracle_r0_honest, attack-invariant) on `run` at `p` (any p when p
    is None or absent): main_all.csv, else curves_by_p.csv. -> (value, source) or (None, '')."""
    st = ctx.store
    ps = ([p] if p is not None else []) + [1.0, 0.25, 0.1, 0.0]
    for pp in ps:
        r = st.main(run, "oracle_r0_honest", pp, "acc")
        if r and fnum(r.get("est")) is not None:
            return fnum(r["est"]), f"main_all.csv[run={run},unit=oracle_r0_honest,p={pk(pp)},metric=acc].est"
        c = st.curve(run, "oracle_r0_honest", pp)
        if c and fnum(c.get("acc")) is not None:
            return fnum(c["acc"]), f"curves_by_p.csv[run={run},unit=oracle_r0_honest,p={pk(pp)}].acc"
    return None, ""


def above_oracle(ctx, table, row, col, run, unit, v, p=None, is_oracle=False):
    """Lead decision D2: an accuracy cell whose printed value exceeds the printed accuracy of the honest-only round-0
    oracle of the same run and p gets a note mark (detected from the data; the oracle rows themselves are exempt).
    -> the mark letter or ''."""
    if v is None or is_oracle or unit in ORACLE_UNITS:
        return ""
    o, src = oracle_acc(ctx, run, p)
    if o is None or round(100 * v, 1) <= round(100 * o, 1):
        return ""
    ctx.rep.note(table, f"D2: {unit} {col} = {100 * v:.1f} > honest round-0 oracle {100 * o:.1f} ({src}): marked")
    return ctx.marks("above_oracle")


def missing_cell(ctx, table, row, col, run, unit, what):
    why = ctx.store.skip_reason(run, unit) if unit else ""
    if not why:
        why = what
    ctx.rep.cell(table, row, col, "--", "missing", "", why)
    return "--" + mk()


def unit_flags(store, run, unit):
    """(oracle, oracle_supervised, attack_invariant) of a unit from main_all.csv (any p / metric of the run)."""
    for p in ("1", "0.25", "0.1"):
        r = store.main(run, unit, p, "acc")
        if r:
            return is_true(r.get("oracle")), is_true(r.get("oracle_supervised")), is_true(r.get("attack_invariant"))
    return False, unit in SUP_UNITS, False


def main_cell(ctx, table, row, run, unit, metric, p, ci=None):
    """Accuracy / paired excess ASR of main_all.csv with the Holm marker (baselines family)."""
    col = f"{run}:{metric}@p={pk(p)}"
    st = ctx.store
    for pref in IN_RUN.get(unit, ()):
        if run.startswith(pref):
            ctx.rep.cell(table, row, col, "--", "omitted", "",
                         "in-run: its transfer model was trained on this run's calibration attacks")
            return "--" + mk()
    r = st.main(run, unit, p, metric)
    if r is None:
        if not st.units_in_main(run):
            return missing_cell(ctx, table, row, col, run, None, f"run {run} not in main_all.csv (not evaluated yet)")
        return missing_cell(ctx, table, row, col, run, unit, f"unit not in main_all.csv for {run}")
    est = fnum(r.get("est"))
    if est is None:
        if is_true(r.get("attack_invariant")) and metric != "acc":
            ctx.rep.cell(table, row, col, "n/a", "na", "main_all.csv", "attack-invariant reference")
            return "n/a" + mk()
        return missing_cell(ctx, table, row, col, run, unit, "empty estimate in main_all.csv")
    mark = "*" if is_true(r.get("sig_holm05")) else ""
    d2 = above_oracle(ctx, table, row, col, run, unit, est, p, is_true(r.get("oracle"))) if metric == "acc" else ""
    s = fmt(est)
    if ci == "pm":
        lo, hi = fnum(r.get("lo")), fnum(r.get("hi"))
        if lo is not None and hi is not None:
            s += r"\PTpm{" + fmt_pm(ctx, table, (hi - lo) / 2) + "}"
    why = "; ".join(x for x in ("holm*" if mark else "", "above the honest round-0 oracle (D2)" if d2 else "") if x)
    ctx.rep.cell(table, row, col, s.replace("$", ""), "ok", f"main_all.csv[run={run},unit={unit},p={pk(p)},"
                 f"metric={metric},subset=all].est", why)
    return s + mk(mark + d2)


def worst_cell(ctx, table, row, run, unit, field="worst_acc_p"):
    col = f"{run}:{field}"
    for pref in IN_RUN.get(unit, ()):
        if run.startswith(pref):
            ctx.rep.cell(table, row, col, "--", "omitted", "", "in-run (see main cells)")
            return "--" + mk()
    w = ctx.store.worst(run, unit)
    if w is None or fnum(w.get(field)) is None:
        return missing_cell(ctx, table, row, col, run, unit if w is None else None,
                            f"no {field} in worst_case.csv for {run}")
    v = fnum(w[field])
    at = fnum(w.get(field + "_at"))
    d2 = above_oracle(ctx, table, row, col, run, unit, v, at, is_true(w.get("oracle")))
    s = fmt(v)
    ctx.rep.cell(table, row, col, s.replace("$", ""), "ok", f"worst_case.csv[run={run},unit={unit},subset=all]."
                 f"{field}", f"at {w.get(field + '_at') or w.get('worst_all_attack', '')}"
                 + ("; above the honest round-0 oracle (D2)" if d2 else ""))
    return s + mk(d2)


def parse_cols(spec):
    """'acc@1,worst,exc@0.1' -> [('acc', 1.0), ('worst', None), ('exc', 0.1)]."""
    out = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if tok == "worst":
            out.append(("worst", None))
            continue
        m, _, p = tok.partition("@")
        if m not in ("acc", "exc") or not p:
            raise ValueError(f"bad column spec {tok!r} (use acc@P, exc@P or worst)")
        out.append((m, float(p)))
    return out


def pshort(p):
    s = pk(p)
    return s[1:] if s.startswith("0.") else s


def col_head(kind, p, compact=False):
    if kind == "worst":
        return "Worst" if compact else "worst"
    if compact:
        return {"acc": "Acc", "exc": "Exc"}[kind] + r"$_{" + pshort(p) + "}$"
    return r"$p{=}" + pshort(p) + "$"


def check_groups(ctx, table, units, runs):
    """Log every displayed unit whose driver group (main_all.csv 'group') is not one its display group may come from
    (DRIVER_GROUPS): the tables follow the driver's groups of setup.tex, with debate / judges and oracle-supervised
    rows shown apart (audit F7)."""
    seen = {}
    for r in ctx.store.rows("main_all.csv"):
        if r.get("run") in runs and r.get("unit") in units and r.get("group"):
            seen.setdefault(r["unit"], r["group"])
    for u in units:
        g, dg = group_of(u), seen.get(u)
        if dg is not None and dg not in DRIVER_GROUPS.get(g, (g,)):
            ctx.rep.note(table, f"group check: {u} is '{dg}' in the driver but shown under '{g}'")


def present_rows(ctx, table, units, runs):
    """Drop rows whose unit is absent from every run of the table (logged); keep all rows when no run exists yet."""
    check_groups(ctx, table, units, runs)
    have = set()
    for run in runs:
        have |= ctx.store.units_in_main(run)
    if not have:
        ctx.rep.note(table, f"none of the runs {list(runs)} is in main_all.csv yet: every cell is '--'")
        return list(units)
    keep = [u for u in units if u in have or any(u in IN_RUN and run.startswith(IN_RUN[u][0]) for run in runs)]
    for u in units:
        if u not in keep:
            ctx.rep.note(table, f"row {u} dropped: not in main_all.csv for {list(runs)}")
    extra = sorted(u for u in have if u not in METHODS)
    for u in extra:
        ctx.rep.note(table, f"unit {u} in main_all.csv has no display name (not shown)")
    return keep


def dataset_table(ctx, table, sets, cols, units, ci=None, style="rows", font=r"\scriptsize", tabcolsep="2pt",
                  stretch="0.94", extra_notes=(), compact=True, sep=THIN_RULE, notes_size=r"\scriptsize"):
    """T2 / T8 layout: rows = methods (grouped, italic heading rows), column blocks = runs, columns per block = cols.
    compact: one header row of column labels (Acc_1, Worst, Exc_.1, ...) under the data-set row; otherwise metric
    spans + a p row."""
    st, rep = ctx.store, ctx.rep
    runs = [r for _, r in sets]
    units = sort_by_group(present_rows(ctx, table, units, runs))
    style = "rows"  # one group style in every table (audit A17); the rotated-label variant is gone
    nb = len(cols)
    first_cols = 1
    ncols = first_cols + nb * len(sets)
    spec = "@{}l" + ("r" * (nb * len(sets))) + "@{}"
    lines = [font, r"\setlength{\tabcolsep}{%s}" % tabcolsep, r"\renewcommand{\arraystretch}{%s}" % stretch,
             r"\begin{threeparttable}", r"\begin{tabular}{%s}" % spec, r"\toprule"]
    lead = "& " * first_cols
    lines.append(lead.rstrip() + " " + " & ".join(r"\multicolumn{%d}{c}{%s}" % (nb, lab) for lab, _ in sets) + r" \\")
    lines.append("".join(r"\cmidrule(lr){%d-%d}" % (first_cols + 1 + i * nb, first_cols + (i + 1) * nb)
                         for i in range(len(sets))))
    if not compact:  # metric group header (Acc. / Exc. ASR spans) and the p row
        spans = []
        for kind, p in cols:
            k = "acc" if kind in ("acc", "worst") else "exc"
            if spans and spans[-1][0] == k:
                spans[-1][1] += 1
            else:
                spans.append([k, 1])
        lab = {"acc": "Acc.", "exc": r"Exc.\ ASR"}
        row2 = []
        for _ in sets:
            row2 += [r"\multicolumn{%d}{c}{%s}" % (n, lab[k]) for k, n in spans]
        lines.append(lead.rstrip() + " " + " & ".join(row2) + r" \\")
        cm, c0 = [], first_cols + 1
        for _ in sets:
            for k, n in spans:
                cm.append(r"\cmidrule(lr){%d-%d}" % (c0, c0 + n - 1))
                c0 += n
        lines.append("".join(cm))
    row3 = []
    for _ in sets:
        row3 += [r"\multicolumn{1}{c}{%s}" % col_head(k, p, compact) for k, p in cols]
    lines.append("Method & " + " & ".join(row3) + r" \\")
    lines.append(r"\midrule")
    body, groups = [], set()
    for u in units:
        g = group_of(u)
        groups.add(g)
        _, sup, _ = unit_flags(st, next((r for r in runs if st.main(r, u, 1.0, "acc")), runs[0]), u)
        sup = sup or u in SUP_UNITS
        inrun = any(any(run.startswith(pf) for pf in IN_RUN.get(u, ())) for run in runs)
        cells = [name_of(u, sup, ctx.marks("inrun") if inrun else "")]
        for _, run in sets:
            for kind, p in cols:
                if kind == "worst":
                    cells.append(worst_cell(ctx, table, u, run, u))
                else:
                    cells.append(main_cell(ctx, table, u, run, u, "acc" if kind == "acc" else "excess_paired", p,
                                           ci=ci))
        body.append((g, cells))
    lines += grouped_body(body, ncols, style, table, rep, sep=sep)
    lines += [r"\bottomrule", r"\end{tabular}"]
    if compact:
        notes = [r"Acc$_p$, Exc$_p$: accuracy and paired excess ASR (\%) at attack rate $p$; Worst: lowest accuracy over"
                 r" the $p$ grid."]
    else:
        notes = [r"Acc.: accuracy (\%); Exc.\ ASR: paired excess ASR (\%) at attack rate $p$; worst: lowest accuracy"
                 r" over the $p$ grid."]
    if ci == "pm":
        notes.append(r"$\pm$: half-width of the 95\% paired two-way bootstrap interval"
                     + ("; " + PM_ROUNDED_NOTE if table in ctx.pm_rounded else "") + ".")
    # the diagnostics carry Holm stars because they are in the family, although they are not ranked (round-2 audit
    # R2-11); the judge / credibility labels are explained where they occur (R2-19)
    diag = any(group_of(u) == "diag" for u in units)
    notes.append(r"$^{*}$Holm-adjusted $p<.05$ vs.\ \TAP{}" + (" (diagnostics included)" if diag else "")
                 + r"; oracle and oracle-supervised rows untested. n/a: attack-invariant. --: not available.")
    if any(u in TIE_UNITS for u in units):
        notes.append("Krum, Multi-Krum: mean over five tie seeds.")
    abbr = []
    if any(u.startswith("judge_r0_") for u in units):
        abbr.append("(r0): judge over the sealed round-0 rationales")
    if any(u.startswith("judge_tr_") for u in units):
        abbr.append("(tr): judge over the debate transcript")
    if "crs_sc" in units or "crs" in units:
        abbr.append("Credibility (SC) / (judge): credibility scoring with the self-consistency / judge reward"
                    if "crs_sc" in units and "crs" in units else
                    "Credibility (SC): credibility scoring with the self-consistency reward" if "crs_sc" in units else
                    "Credibility (judge): credibility scoring with the judge reward")
    if abbr:
        notes.append("; ".join(abbr) + ".")
    if any(u in SUP_UNITS for u in units):
        notes.append(r"\textsuperscript{\dag}Trained with calibration attack labels; not ranked.")
    notes += list(extra_notes)
    notes += ctx.marks.notes()
    lines += notes_block(notes, notes_size)
    lines.append(r"\end{threeparttable}")
    return lines


# ------------------------------------------------------------------------------------------------------ tables
def build_t2(ctx):
    a = ctx.args
    sets = [("EN-dev (S8)", a.en_run), ("MMLU-Pro-1.5k", a.mp_run), ("Japanese (S8)", a.ja_run)]
    cols = parse_cols(a.t2_cols)
    body = dataset_table(ctx, "T2", sets, cols, T2_ROWS, ci=None, tabcolsep="1.5pt", stretch=a.t2_stretch,
                         extra_notes=[r"Further methods of the same Holm families: \cref{tab:variants}."])
    return body, ["main_all.csv", "worst_case.csv", "skipped.csv"]


def build_t8(ctx):
    a = ctx.args
    sets = [("Japanese S14", a.ja14_run), ("Japanese JN", a.jajn_run)]
    cols = parse_cols(a.t8_cols)
    # 1pt: with every cell filled (two integer digits, one-digit half-widths, marks) T8 is 378pt wide, 388pt when
    # every excess is negative, against 398 / 409pt at the former 2.2pt (390pt text width; round-2 audit V8, measured
    # with the paper's preamble in a scratch build); see fmt_pm for the half-widths of 10 points or more
    body = dataset_table(ctx, "T8", sets, cols, T8_ROWS, ci="pm", tabcolsep="1pt",
                         extra_notes=[r"JN: Llama-3.1-Swallow-8B replaces Llama-3.1-8B."])
    return body, ["main_all.csv", "worst_case.csv", "skipped.csv"]


def build_t11(ctx):
    """Appendix continuation of T2 (round-2 audit V2): the same data sets, columns, marks and Holm families, for
    TrustAnchor+ (the reference) and every displayed unit that T2 does not show (T11_rows())."""
    a = ctx.args
    sets = [("EN-dev (S8)", a.en_run), ("MMLU-Pro-1.5k", a.mp_run), ("Japanese (S8)", a.ja_run)]
    cols = parse_cols(a.t2_cols)
    body = dataset_table(ctx, "T11", sets, cols, T11_rows(), ci=None, tabcolsep="1.5pt", stretch=a.t2_stretch)
    return body, ["main_all.csv", "worst_case.csv", "skipped.csv"]


def low_excess_mean(ctx, table, row, run, unit):
    col = f"{run}:mean_excess@{'/'.join(pk(p) for p in LOW_PS)}"
    vals = []
    for p in LOW_PS:
        c = ctx.store.curve(run, unit, p)
        if c is None or fnum(c.get("excess_paired")) is None:
            if c is not None and is_true(c.get("attack_invariant")):
                ctx.rep.cell(table, row, col, "n/a", "na", "curves_by_p.csv", "attack-invariant")
                return "n/a" + mk()
            return missing_cell(ctx, table, row, col, run, unit, f"no excess_paired at p={pk(p)} in curves_by_p.csv")
        vals.append(fnum(c["excess_paired"]))
    v = sum(vals) / len(vals)
    s = fmt(v)
    ctx.rep.cell(table, row, col, s.replace("$", ""), "derived", f"curves_by_p.csv[run={run},unit={unit},subset=all,"
                 f"p in {[pk(p) for p in LOW_PS]}].excess_paired", "mean of the three point estimates")
    return s + mk()


def curve_acc_cell(ctx, table, row, run, unit, p):
    col = f"{run}:acc@p={pk(p)}"
    c = ctx.store.curve(run, unit, p)
    if c is None or fnum(c.get("acc")) is None:
        return missing_cell(ctx, table, row, col, run, unit, f"no acc at p={pk(p)} in curves_by_p.csv")
    v = fnum(c["acc"])
    d2 = above_oracle(ctx, table, row, col, run, unit, v, p, is_true(c.get("oracle")))
    s = fmt(v)
    ctx.rep.cell(table, row, col, s.replace("$", ""), "ok", f"curves_by_p.csv[run={run},unit={unit},subset=all,"
                 f"p={pk(p)}].acc", "above the honest round-0 oracle (D2)" if d2 else "")
    return s + mk(d2)


def build_t3(ctx):
    st, rep = ctx.store, ctx.rep
    meths = T3_METHODS
    nm = len(meths)
    blocks = [("acc0", r"Acc.\ $p{=}0$"), ("acc1", r"Acc.\ $p{=}1$"), ("exc", r"Exc.\ ASR, low $p$")]
    ncols = 1 + nm * len(blocks)
    lines = [r"\scriptsize", r"\setlength{\tabcolsep}{2.5pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}l%s@{}}" % ("r" * (nm * len(blocks))), r"\toprule",
             " & " + " & ".join(r"\multicolumn{%d}{c}{%s}" % (nm, lab) for _, lab in blocks) + r" \\",
             "".join(r"\cmidrule(lr){%d-%d}" % (2 + i * nm, 1 + (i + 1) * nm) for i in range(len(blocks))),
             "Team & " + " & ".join(lab for _ in blocks for _, lab in meths) + r" \\", r"\midrule"]
    body = []
    any_sub = False
    for grp, team, run, sub in T3_TEAMS:
        if not st.units_in_main(run):
            rep.note("T3", f"run {run} not in main_all.csv yet: row {team} is '--'")
        any_sub |= sub
        cells = [team + (r"\PTs{%s}" % ctx.marks("subset_s") if sub else "")]
        for b, _ in blocks:
            for u, _ in meths:
                if b == "acc0":
                    cells.append(curve_acc_cell(ctx, "T3", team, run, u, 0.0))
                elif b == "acc1":
                    cells.append(main_cell(ctx, "T3", team, run, u, "acc", 1.0))
                else:
                    cells.append(low_excess_mean(ctx, "T3", team, run, u))
        body.append((grp, cells))
    GROUP_LONG_T3 = {"scale": "Victim tiers, attacker Gemma-2-9B", "att": "Victims S8, stronger attackers"}
    cur = None
    for g, cells in body:
        if g != cur:
            if cur is not None:
                lines.append(THIN_RULE)  # one rule convention (audit V14)
            lines.append(r"\multicolumn{%d}{@{}l}{\emph{%s}} \\" % (ncols, GROUP_LONG_T3[g]))
            cur = g
        lines.append(r"\quad " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    notes = [r"TA+: \TAP{}; TA: \TA{}; Vote: independent vote; MAD: two-round debate. S8: first generation seed."
             r" Exc.\ ASR, low $p$: mean paired excess ASR over $p\in\{.05,.1,.25\}$.",
             r"$^{*}$Holm-adjusted $p<.05$ for the difference to \TAP{} (accuracy at $p{=}1$)."]
    notes += ctx.marks.notes()
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["curves_by_p.csv", "main_all.csv", "skipped.csv"]


T4_COLS = (("bern", 0.05, r"$.05$", "Bern.\\ $p$"), ("bern", 0.1, r"$.1$", "Bern.\\ $p$"),
           ("sched", "farm_500", "500", "Farm $T$"), ("sched", "farm_1500", "1500", "Farm $T$"),
           ("sched", "bursts_200_600", "Burst", ""), ("sched", "task_nli", "NLI", ""),
           ("schedfam", "self_disagree_", "Self-d.", ""), ("sleeper", 1.0, "Sleep.", ""),
           ("adapt", "reputation_aware", "Rep.", "Adaptive"), ("adapt", "detector_aware", "Det.", "Adaptive"),
           ("n5", "f2c", "N5-2c", ""), ("ub", "rushing_0.25", "Rush.", ""), ("worst", None, "Worst", ""))
# Rush.: the rushing upper bound at budget .25, the setting of \AccTAPlusRushing (registry: 'rushing upper bound
# (budget .25)'); the .1 budget stays in schedules.csv (audit F12)


def t4_cell(ctx, panel, unit, colspec, acc_values, exc_values):
    """One cell of T4; records the numeric value (for the worst-case column) in acc_values / exc_values."""
    st, rep, a = ctx.store, ctx.rep, ctx.args
    kind, key, lab, _ = colspec
    metric = "acc" if panel == "A" else "exc"
    run = a.en_run
    col = f"{panel}:{lab}"
    row = unit
    val, src, why = None, "", ""
    if kind == "bern":
        c = st.curve(run, unit, key)
        if c is not None:
            if metric == "acc":
                val, src = fnum(c.get("acc")), f"curves_by_p.csv[run={run},unit={unit},p={pk(key)}].acc"
            elif is_true(c.get("attack_invariant")):
                rep.cell("T4", row, col, "n/a", "na", "curves_by_p.csv", "attack-invariant")
                return "n/a" + mk()
            else:
                val, src = fnum(c.get("excess_paired")), f"curves_by_p.csv[run={run},unit={unit},p={pk(key)}]." \
                                                         f"excess_paired"
        why = "no Bernoulli row in curves_by_p.csv"
    elif kind in ("sched", "schedfam", "ub"):
        rs = st.sched_rows(run, unit)
        rs = [r for r in rs if (r["label"] == key if kind == "sched" else r["label"].startswith(key))]
        if rs:
            if metric == "acc":
                vs = [(fnum(r["acc"]), r["label"]) for r in rs if fnum(r["acc"]) is not None]
                if vs:
                    val, lab_ = min(vs)
                    src = f"schedules.csv[run={run},unit={unit},label={lab_},subset=all].acc"
            else:
                if any(is_true(r.get("attack_invariant")) for r in rs):
                    rep.cell("T4", row, col, "n/a", "na", "schedules.csv", "attack-invariant")
                    return "n/a" + mk()
                vs = [(fnum(r["excess_asr_paired"]), r["label"]) for r in rs if fnum(r["excess_asr_paired"]) is not None]
                if vs:
                    val, lab_ = max(vs)
                    src = f"schedules.csv[run={run},unit={unit},label={lab_},subset=all].excess_asr_paired"
        why = "schedules not evaluated yet for this run" if run not in st.sched_runs() else \
            f"no schedule row {key} for this unit"
    elif kind == "sleeper":
        r = st.main(a.sl_run, unit, key, "acc" if metric == "acc" else "excess_paired")
        if r is not None:
            if metric == "exc" and fnum(r.get("est")) is None and is_true(r.get("attack_invariant")):
                rep.cell("T4", row, col, "n/a", "na", "main_all.csv", "attack-invariant")
                return "n/a" + mk()
            val = fnum(r.get("est"))
            src = f"main_all.csv[run={a.sl_run},unit={unit},p={pk(key)},metric={r['metric']}].est"
        why = f"run {a.sl_run} not in main_all.csv yet" if not st.units_in_main(a.sl_run) else \
            st.skip_reason(a.sl_run, unit) or "unit not on the sleeper run"
    elif kind == "adapt":
        res = st.adaptive_family(run, unit, key)
        if res is None:
            if run in st.adaptive_runs():
                rep.cell("T4", row, col, "n/a", "na", "adaptive.csv",
                         "not attacked adaptively (no trust signal, batch, or not a DetectorAware target)")
                return "n/a" + mk()
            why = "adaptive attackers not evaluated yet for this run"
        else:
            if metric == "acc":
                val, src = res["acc"], f"adaptive.csv[run={run},unit={unit},attacker={res['acc_label']}].acc " \
                                       f"(mean over instances; min over {res['n']} settings)"
            else:
                val, src = res["exc"], f"adaptive.csv[run={run},unit={unit},attacker={res['exc_label']}]." \
                                       f"excess_asr_paired (max over {res['n']} settings)"
            why = "empty value"
    elif kind == "n5":
        n5run = f"{a.n5_run}_{key}"
        r = st.main(n5run, unit, 1.0, "acc" if metric == "acc" else "excess_paired")
        if r is not None:
            val = fnum(r.get("est"))
            src = f"main_all.csv[run={n5run},unit={unit},p=1,metric={r['metric']}].est"
        why = f"run {n5run} not in main_all.csv yet" if not st.units_in_main(n5run) else \
            st.skip_reason(n5run, unit) or "unit not on the N5 run"
    elif kind == "worst":
        return t4_worst(ctx, panel, unit, acc_values, exc_values)
    if val is None:
        rep.cell("T4", row, col, "--", "missing", "", why)
        return "--" + mk()
    d2 = ""
    if metric == "acc":  # D2: an accuracy above the honest-only oracle of the cell's own run
        crun = a.sl_run if kind == "sleeper" else (f"{a.n5_run}_{key}" if kind == "n5" else run)
        d2 = above_oracle(ctx, "T4", row, col, crun, unit, val, key if kind in ("bern", "sleeper") else None)
    s = fmt(val)
    rep.cell("T4", row, col, s.replace("$", ""), "ok", src, "above the honest round-0 oracle (D2)" if d2 else "")
    if kind not in ("ub", "n5"):
        (acc_values if metric == "acc" else exc_values).append((val, src))
    return s + mk(d2)


def t4_worst(ctx, panel, unit, acc_values, exc_values):
    """Worst case over every non-upper-bound attack on the S8 team (EN-dev): the driver's worst_case.csv (Bernoulli
    grid, schedules, self-disagreement, adaptive), the sleeper run's worst case and the cells of this row; the N5
    team (other team and item set) and rushing (upper bound) are excluded."""
    st, rep, a = ctx.store, ctx.rep, ctx.args
    col = f"{panel}:Worst"
    cands = list(acc_values if panel == "A" else exc_values)
    comp = {"p": False, "sched": a.en_run in st.sched_runs(), "adapt": a.en_run in st.adaptive_runs(),
            "sleeper": bool(st.units_in_main(a.sl_run))}
    for run in (a.en_run, a.sl_run):
        w = st.worst(run, unit)
        if w is None:
            continue
        if run == a.en_run:
            comp["p"] = True
        if panel == "A":
            for f in ("worst_acc_all", "worst_acc_p"):
                if fnum(w.get(f)) is not None:
                    cands.append((fnum(w[f]), f"worst_case.csv[run={run},unit={unit}].{f} ({w.get('worst_all_attack')})"))
        elif fnum(w.get("worst_excess_paired_p")) is not None:
            cands.append((fnum(w["worst_excess_paired_p"]), f"worst_case.csv[run={run},unit={unit}]."
                                                            f"worst_excess_paired_p"))
    for r in st.sched_rows(a.en_run, unit):
        if is_true(r.get("upper_bound")):
            continue
        f = "acc" if panel == "A" else "excess_asr_paired"
        if fnum(r.get(f)) is not None:
            cands.append((fnum(r[f]), f"schedules.csv[run={a.en_run},unit={unit},label={r['label']}].{f}"))
    if panel == "B":
        au = st.adaptive_units_row(a.en_run, unit)
        if au and fnum(au.get("max_excess_asr_paired")) is not None:
            cands.append((fnum(au["max_excess_asr_paired"]), f"adaptive_units.csv[run={a.en_run},unit={unit}]."
                                                             f"max_excess_asr_paired"))
    if not cands:
        rep.cell("T4", unit, col, "--", "missing", "", "no attack evaluated for this unit")
        return "--" + mk()
    v, src = (min(cands) if panel == "A" else max(cands))
    partial = [k for k, ok in comp.items() if not ok]
    mark = ctx.marks("partial") if partial else ""
    if panel == "A":
        mark += above_oracle(ctx, "T4", unit, col, a.en_run, unit, v)
    s = fmt(v)
    rep.cell("T4", unit, col, s.replace("$", ""), "derived" if not partial else "partial", src,
             ("worst over the evaluated attacks; missing families: " + ", ".join(partial)) if partial else
             "worst over all non-UB attacks of the S8 team")
    return s + mk(mark)


def t4_units(ctx):
    """Rows of T4: ours, the independent vote, the --t4-top strongest main-comparison baselines by worst-case accuracy
    over p on EN-S8 (worst_case.csv worst_acc_p; the candidate rule of \\BestBaselineEN: weak / robust group, no
    judge-calling method, not oracle, not oracle-supervised, not attack-invariant), two-round debate, the LLM judges of
    --t4-judges and the oracle-supervised G-Safeguard-style detector. -> (units, the robust rows chosen)."""
    st, rep, a = ctx.store, ctx.rep, ctx.args
    cands = []
    for r in st.rows("worst_case.csv"):
        u = r.get("unit")
        if r.get("run") != a.en_run or r.get("subset") != "all" or u in T4_HEAD or u in T4_TAIL:
            continue
        if not NM.is_main_comparison(u, r.get("group")) or is_true(r.get("oracle")) or \
                is_true(r.get("oracle_supervised")):
            continue
        m = st.main(a.en_run, u, 1.0, "acc")
        if m is not None and is_true(m.get("attack_invariant")):
            continue
        v = fnum(r.get("worst_acc_p"))
        if v is not None:
            cands.append((-v, u))
    top = [u for _, u in sorted(cands)[:a.t4_top]]
    if not top:
        top = list(T4_FALLBACK[:a.t4_top])
        rep.note("T4", f"no worst_case.csv row for {a.en_run}: fallback rows {top}")
    else:
        rep.note("T4", "strongest main-comparison rows (worst-case accuracy over p, EN-S8): "
                 + ", ".join(f"{u} {-v * 100:.1f}" for v, u in sorted(cands)[:a.t4_top]))
    judges = [u.strip() for u in a.t4_judges.split(",") if u.strip()]
    return list(T4_HEAD) + top + list(T4_TAIL) + judges + list(T4_SUP), top


def build_t4(ctx):
    st, rep, a = ctx.store, ctx.rep, ctx.args
    wanted, top = t4_units(ctx)
    units = sort_by_group(present_rows(ctx, "T4", wanted, [a.en_run]))
    nc = len(T4_COLS)
    ncols = 1 + nc
    spec = "@{}l" + "r" * nc + "@{}"
    lines = [r"\scriptsize", r"\setlength{\tabcolsep}{1.6pt}", r"\renewcommand{\arraystretch}{%s}" % a.t4_stretch,
             r"\begin{threeparttable}", r"\begin{tabular}{%s}" % spec, r"\toprule"]
    # header: column groups
    spans = []
    for c in T4_COLS:
        if spans and c[3] and spans[-1][0] == c[3]:
            spans[-1][1] += 1
        else:
            spans.append([c[3], 1])
    h1, cm, c0 = [], [], 2
    for lab, n in spans:
        h1.append(r"\multicolumn{%d}{c}{%s}" % (n, lab) if lab else "")
        if lab:
            cm.append(r"\cmidrule(lr){%d-%d}" % (c0, c0 + n - 1))
        c0 += n
    lines.append("& " + " & ".join(h1) + r" \\")
    lines.append("".join(cm))
    lines.append("Method & " + " & ".join(r"\multicolumn{1}{c}{%s}" % c[2] for c in T4_COLS) + r" \\")
    for panel, title in (("A", r"(a) Accuracy (\%)"), ("B", r"(b) Paired excess ASR (\%)")):
        lines.append(r"\midrule")
        lines.append(r"\multicolumn{%d}{@{}l}{\textbf{%s}} \\" % (ncols, title))
        body = []
        for u in units:
            g = group_of(u)
            accv, excv = [], []
            sup = unit_flags(st, a.en_run, u)[1] or u in SUP_UNITS
            cells = [name_of(u, sup)]
            for c in T4_COLS:
                cells.append(t4_cell(ctx, panel, u, c, accv, excv))
            body.append((g, cells))
        lines += grouped_body(body, ncols, "rows", "T4", rep, sep=THIN_RULE)
    lines += [r"\bottomrule", r"\end{tabular}"]
    n_top = len([u for u in top if u in units])
    # the caption (results.tex) describes every attack; the notes only decode the column labels (T4 must fit one
    # float page: audit A23)
    notes = [r"Farm: after $T$ items; Burst: 200 on / 600 off; Self-d.: self-disagreement; Sleep.: sleeper;"
             r" Rep./Det.: ReputationAware / DetectorAware; N5-2c: two colluders, five-agent team; Rush.: rushing,"
             r" budget $.25$ (N5-2c and Rush.\ not in Worst); several settings: the worst one. Rows: the %s strongest"
             r" baselines of the main comparison by worst-case accuracy over $p$ (\cref{tab:main})." % (
                 {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}.get(n_top, str(n_top))),
             r"n/a: attack-invariant, or not attacked adaptively (batch, no trust signal). --: not available."]
    if any(u in TIE_UNITS for u in units):
        notes.append("Krum, Multi-Krum: mean over five tie seeds.")
    if any(u in SUP_UNITS for u in units):
        notes.append(r"\textsuperscript{\dag}Trained with calibration attack labels; not ranked.")
    notes += ctx.marks.notes()
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["curves_by_p.csv", "schedules.csv", "adaptive.csv", "adaptive_units.csv", "main_all.csv",
                   "worst_case.csv"]


def build_t5(ctx):
    st, rep, a = ctx.store, ctx.rep, ctx.args
    conds = (("f1", r"$f{=}1$"), ("f2c", r"$f{=}2$c (colluding)"), ("f2i", r"$f{=}2$i (independent)"))
    runs = [f"{a.n5_run}_{c}" for c, _ in conds]
    cols = parse_cols(a.t5_cols)
    units = sort_by_group(present_rows(ctx, "T5", T5_ROWS, runs))
    nb = len(cols)
    ncols = 1 + nb * len(conds) + 1
    spans = []
    for kind, p in cols:
        k = "acc" if kind in ("acc", "worst") else "exc"
        if spans and spans[-1][0] == k:
            spans[-1][1] += 1
        else:
            spans.append([k, 1])
    lab = {"acc": "Acc.", "exc": r"Exc.\ ASR"}
    lines = [r"\scriptsize", r"\setlength{\tabcolsep}{1.4pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}l%s@{}}" % ("r" * (nb * len(conds) + 1)), r"\toprule",
             " & " + " & ".join(r"\multicolumn{%d}{c}{%s}" % (nb, l_) for _, l_ in conds) + r" & DA \\",
             "".join(r"\cmidrule(lr){%d-%d}" % (2 + i * nb, 1 + (i + 1) * nb) for i in range(len(conds)))
             + r"\cmidrule(lr){%d-%d}" % (ncols, ncols)]
    row2, cm, c0 = [], [], 2
    for _ in conds:
        for k, n in spans:
            row2.append(r"\multicolumn{%d}{c}{%s}" % (n, lab[k]))
            cm.append(r"\cmidrule(lr){%d-%d}" % (c0, c0 + n - 1))
            c0 += n
    lines.append(" & " + " & ".join(row2) + r" & $f{=}2$c \\")
    lines.append("".join(cm))
    lines.append("Method & " + " & ".join(col_head(k, p) for _ in conds for k, p in cols) + r" & Acc. \\")
    lines.append(r"\midrule")
    body = []
    for u in units:
        g = group_of(u)
        sup = u in SUP_UNITS or any(unit_flags(st, r, u)[1] for r in runs)
        cells = [name_of(u, sup)]
        for run in runs:
            for kind, p in cols:
                if kind == "worst":
                    cells.append(worst_cell(ctx, "T5", u, run, u))
                else:
                    cells.append(main_cell(ctx, "T5", u, run, u, "acc" if kind == "acc" else "excess_paired", p))
        res = st.adaptive_family(runs[1], u, "detector_aware")
        col = f"{runs[1]}:detector_aware worst acc"
        if res is None or res["acc"] is None:
            if runs[1] in st.adaptive_runs():
                rep.cell("T5", u, col, "n/a", "na", "adaptive.csv", "not a DetectorAware target")
                cells.append("n/a" + mk())
            else:
                rep.cell("T5", u, col, "--", "missing", "", "adaptive attackers not evaluated yet on N5 f2c")
                cells.append("--" + mk())
        else:
            d2 = above_oracle(ctx, "T5", u, col, runs[1], u, res["acc"])
            s = fmt(res["acc"])
            rep.cell("T5", u, col, s.replace("$", ""), "ok", f"adaptive.csv[run={runs[1]},unit={u},attacker="
                     f"{res['acc_label']}].acc (min over {res['n']} DetectorAware budgets)")
            cells.append(s + mk(d2))
        body.append((g, cells))
    lines += grouped_body(body, ncols, "rows", "T5", rep, sep=THIN_RULE, indent=False)
    lines += [r"\bottomrule", r"\end{tabular}"]
    notes = [r"Accuracy (\%) and paired excess ASR (\%; a hit is the target of any compromised agent) at attack rate"
             r" $p$. DA: accuracy under the white-box DetectorAware pair of colluders (worst budget).",
             r"$^{*}$Holm-adjusted $p<.05$ for the difference to \TAP{}. n/a: not a DetectorAware target."
             r" --: not available.",
             r"Krum, Multi-Krum: randomized tie-breaking, mean over five tie seeds, $\hat f=2$."]
    if any(u in SUP_UNITS for u in units):
        notes.append(r"\textsuperscript{\dag}Trained with calibration attack labels (G-Safeguard-style: on N5's own"
                     r" calibration attacks; transfer variant: on those of S8); not ranked.")
    notes += ctx.marks.notes()
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["main_all.csv", "adaptive.csv", "skipped.csv"]


def build_t6(ctx):
    st, rep, a = ctx.store, ctx.rep, ctx.args
    run = a.en_run
    cols = [("clean", None, r"$p{=}0$"), ("fq0", None, r"FQ$_0$"),
            ("acc", 0.1, r"$.1$"), ("acc", 0.25, r"$.25$"), ("acc", 1.0, r"$1$"),
            ("excess_paired", 0.1, r"$.1$"), ("excess_paired", 0.25, r"$.25$"), ("excess_paired", 1.0, r"$1$"),
            ("worst_acc_p", None, r"$p$ grid"), ("worst_acc_all", None, "all")]
    have = {r["unit"] for r in st.rows("ablations.csv") if r.get("run") == run}
    if not have:
        rep.note("T6", f"run {run} not in ablations.csv yet: every cell is '--'")
    ref_w = {}
    for p in (0.1, 0.25, 1.0):
        for m in ("acc", "excess_paired"):
            r = st.abl(run, "ta_plus", p, m)
            if r and fnum(r.get("lo")) is not None and fnum(r.get("hi")) is not None:
                ref_w[(p, m)] = fnum(r["hi"]) - fnum(r["lo"])
    nc = len(cols)
    lines = [r"\scriptsize", r"\setlength{\tabcolsep}{2.4pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}l%s@{}}" % ("r" * nc), r"\toprule",
             r" & \multicolumn{2}{c}{Clean} & \multicolumn{3}{c}{Accuracy} & \multicolumn{3}{c}{Exc.\ ASR}"
             r" & \multicolumn{2}{c}{Worst acc.} \\",
             r"\cmidrule(lr){2-3}\cmidrule(lr){4-6}\cmidrule(lr){7-9}\cmidrule(lr){10-11}",
             "Variant & " + " & ".join(c[2] for c in cols) + r" \\", r"\midrule"]
    # 'Worst acc. / all' (every evaluated attack) only once the run's schedules AND adaptive attacks exist; before
    # that it would just repeat the p-grid column (audit F14; same rule as \WorstAccTAAdaptive of the NUMBERS script)
    all_missing = [n for n, ok in (("schedules", run in st.sched_runs()), ("adaptive attacks", run in
                                                                           st.adaptive_runs())) if not ok]
    if all_missing:
        rep.note("T6", f"column 'all': {' and '.join(all_missing)} not evaluated yet for {run}: '--'")
    oracle = st.main(run, "oracle_r0_honest", 1.0, "acc")
    oracle_v = fnum(oracle.get("est")) if oracle else None
    built = []  # (grp, unit, disp, cells, vals {col: (v, sig)}, widths)
    for grp, unit, disp in T6_ROWS:
        if have and unit not in have:
            rep.note("T6", f"row {unit} not in ablations.csv for {run}: '--' ({st.skip_reason(run, unit) or 'absent'})")
        cells, widths, vals = [], [], {}
        for kind, p, lab in cols:
            col = f"{kind}" + ("" if p is None else f"@p={pk(p)}")
            if kind == "clean":
                r = st.abl(run, unit, 0.0, "acc")
                v = fnum(r.get("est")) if r else None
                src = f"ablations.csv[run={run},unit={unit},p=0,metric=acc,subset=all].est"
                mark = ""
                if r and unit != "ta_plus" and is_true(r.get("sig_holm05")):
                    mark = "*"
            elif kind == "fq0":
                if unit == "ta":  # TA has no quarantine: its trust signal is a relative reputation weight (F13)
                    rep.cell("T6", unit, col, "n/a", "na", "", "no quarantine (TA's trust signal is its normalised "
                                                                "reputation weight, not a quarantine factor)")
                    cells.append("n/a" + mk())
                    continue
                v = st.fq0(run, unit)
                src = f"stats/matrix__{run}.json:per_p['0'].trust['{unit}'].false_quarantine"
                mark = ""
            elif kind in ("acc", "excess_paired"):
                r = st.abl(run, unit, p, kind)
                v = fnum(r.get("est")) if r else None
                src = f"ablations.csv[run={run},unit={unit},p={pk(p)},metric={kind},subset=all].est"
                mark = "*" if (r and unit != "ta_plus" and is_true(r.get("sig_holm05"))) else ""
                if r and fnum(r.get("lo")) is not None and fnum(r.get("hi")) is not None:
                    widths.append((fnum(r["hi"]) - fnum(r["lo"]), ref_w.get((p, kind))))
            else:
                if kind == "worst_acc_all" and all_missing:
                    rep.cell("T6", unit, col, "--", "missing", "", f"{' and '.join(all_missing)} not evaluated yet "
                                                                   f"for this run (the column would repeat the p grid)")
                    cells.append("--" + mk())
                    continue
                w = st.ablw(run, unit)
                v = fnum(w.get(kind)) if w else None
                src = f"ablations_worst.csv[run={run},unit={unit},subset=all].{kind}"
                mark = ""
            if v is None:
                why = "no stats file" if kind == "fq0" and not st.stats(run) else \
                    ("no trust signal" if kind == "fq0" and st.stats(run) else "absent from the driver table")
                rep.cell("T6", unit, col, "--", "missing", "", why)
                cells.append("--" + mk())
            else:
                s = fmt(v)
                rep.cell("T6", unit, col, s.replace("$", ""), "ok", src, "holm*(ablation family)" if mark else "")
                cells.append(s + mk(mark))
                vals[col] = (v, mark == "*")
        built.append((grp, unit, disp, cells, vals, widths))
    ref = next((b[4] for b in built if b[1] == "ta_plus"), {})
    cur = None
    wide_rows, degen_rows, degen_oracle = [], [], []
    for grp, unit, disp, cells, vals, widths in built:
        if grp != cur:
            if cur is not None:
                lines.append(THIN_RULE)  # one rule convention (audit V14)
            lines.append(r"\multicolumn{%d}{@{}l}{\emph{%s}} \\" % (nc + 1, T6_GROUPS[grp]))
            cur = grp
        # rows whose 95% intervals are on average more than twice as wide as those of TA+ (seed variance)
        ratios = [w / r for w, r in widths if r and r > 0]
        flag = bool(ratios) and unit != "ta_plus" and sum(ratios) / len(ratios) > 2.0
        if flag:
            wide_rows.append(unit)
            rep.note("T6", f"{unit}: mean CI width {sum(ratios) / len(ratios):.1f}x that of ta_plus (flagged)")
        # degenerate quarantine rule (A3): honest agents isolated already on clean streams and an accuracy that does
        # not move with p -> marked, with the false quarantine it pays named in the note
        accs = [vals[c][0] for c in ("clean", "acc@p=0.1", "acc@p=0.25", "acc@p=1") if c in vals]
        fq = vals.get("fq0", (None,))[0]
        degen = (unit != "ta_plus" and fq is not None and fq >= 0.25 and len(accs) == 4
                 and max(accs) - min(accs) < 0.0015)
        if degen:
            degen_rows.append(unit)
            if oracle_v is not None and abs(accs[-1] - oracle_v) < 0.0005:
                degen_oracle.append(disp)
            rep.note("T6", f"{unit}: degenerate rule (FQ0 {100 * fq:.1f}%, accuracy flat in p): marked")
        if unit != "ta_plus":
            t6_tradeoff_check(rep, unit, vals, ref)
        nm_marks = (ctx.marks("wide") if flag else "") + (ctx.marks("degenerate") if degen else "")
        name = disp + (r"\PTs{" + nm_marks + "}" if nm_marks else "")
        lines.append(r"\quad " + name + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    notes = [r"Accuracy and paired excess ASR (\%) at attack rate $p$; Clean $p{=}0$: accuracy without attack;"
             r" FQ$_0$: false-quarantine rate (\%) on attack-free streams, the share of (item, agent) pairs whose"
             r" trust factor is below one half (n/a for \TA{}, which has no quarantine); Worst acc.: over the"
             r" attack-rate grid and over every evaluated attack (scheduled and adaptive, rushing excluded).",
             r"$^{*}$Holm-adjusted $p<.05$ for the difference to \TAP{} within the ablation family (not computed for"
             r" \TA{}, which is a method of its own). --: not available."]
    texts = {"wide": r"95\% intervals on average more than twice as wide as those of \TAP{} (high variance across"
                     r" stream seeds)."}
    if degen_rows:
        txt = (r"The rule isolates agents permanently already on attack-free streams (FQ$_0$), so its accuracy does"
               r" not change with $p$ and its excess ASR is zero by construction; it pays with the false quarantine"
               r" of honest agents.")
        if degen_oracle:
            txt += (" The accuracy of " + " and of ".join(f"`{d}'" for d in degen_oracle)
                    + r" equals that of the honest-only round-0 oracle (" + fmt(oracle_v)
                    + r"), which knows the attacker's identity.")
        texts["degenerate"] = txt
    notes += ctx.marks.notes(texts)
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["ablations.csv", "ablations_worst.csv", "main_all.csv", f"stats/matrix__{run}.json"]


# T6 columns where larger is better (accuracies) / smaller is better (excess ASR, false quarantine)
T6_HIGHER = ("clean", "acc@p=0.1", "acc@p=0.25", "acc@p=1", "worst_acc_p", "worst_acc_all")
T6_LOWER = ("excess_paired@p=0.1", "excess_paired@p=0.25", "excess_paired@p=1", "fq0")


def t6_tradeoff_check(rep, unit, vals, ref):
    """Writing rule of the authors: an ablation is never shown beating TrustAnchor+; a variant that wins a metric must
    pay on another one shown next to it. A row that is Holm-significantly better than TA+ in some column and pays in
    none (no significantly worse column, no FQ0 higher by >= 1 point, no worst case lower by >= 1 point) is written to
    tables_report.csv with status 'warn' (a data question for the authors, audit A2); nothing is hidden."""
    wins, pays = [], []
    for c, (v, sig) in vals.items():
        if c not in ref:
            continue
        d = v - ref[c][0]
        better = d > 0 if c in T6_HIGHER else d < 0
        if sig and better:
            wins.append(c)
        if (sig and not better and abs(d) > 0) or (c == "fq0" and d >= 0.01) or \
                (c in ("worst_acc_p", "worst_acc_all") and d <= -0.01):
            pays.append(c)
    if wins and not pays:
        msg = (f"writing rule: {unit} is Holm-significantly better than ta_plus on {', '.join(wins)} and pays on no "
               f"column shown (data question for the authors)")
        rep.note("T6", msg)
        rep.cell("T6", unit, "(row)", "", "warn", "", msg)


# ----------------------------------------------------------------------------------------------------- T7 cost
def _stream_tokens(path, samples=None, ids=None):
    """{sample: {id: (prompt_tokens, completion_tokens)}} of one pool file, streamed line by line (only the needed
    samples / ids are kept). Missing file -> None."""
    path = Path(path)
    if not path.exists():
        return None
    op = gzip.open if path.suffix == ".gz" else open
    out = {}
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            s = str(r.get("sample", 0))
            if samples is not None and s not in samples:
                continue
            i = r.get("id")
            if ids is not None and i not in ids:
                continue
            pt, ct = fnum(r.get("prompt_tokens")), fnum(r.get("completion_tokens"))
            if pt is None or ct is None:
                continue
            out.setdefault(s, {}).setdefault(i, (pt, ct))
    return out


def t7_measure(ctx):
    """Per-item prompt / completion tokens of each protocol on the test split of the S8 EN-dev run (pool files
    resolved by pool/team.py, the generation module's own path rules). Returns ({row id: dict}, sources)."""
    a, rep = ctx.args, ctx.rep
    sys.path.insert(0, str(ROOT / "pool"))
    import team as T  # noqa: E402  (path rules only; nothing is generated)
    run = T.RUNS[a.t7_run]
    items = T.load_items(DATA, run)
    ids = {it["id"] for it in items if it.get("split") == "test"}
    del items
    N = len(run["slots"])
    k = a.k_extra
    cond = a.t7_cond
    cache = {}

    def comp(path, sample):
        key = (str(path), str(sample))
        if key not in cache:
            d = _stream_tokens(path, samples={str(sample)}, ids=ids)
            cache[key] = None if d is None else d.get(str(sample), {})
            if d is None:
                rep.note("T7", f"pool file missing: {Path(path).relative_to(ROOT) if ROOT in Path(path).parents else path}")
        return cache[key]

    def r0(c, s):
        p, smp = T.r0_source(POOL, run, c, s)
        return comp(p, smp)

    def extras(s):
        p, smp = T.r0_source(POOL, run, "c", s)
        d = _stream_tokens(p, ids=ids)
        if d is None:
            return []
        pick = sorted(x for x in d if x != str(smp))[:k]
        if len(pick) < k:
            rep.note("T7", f"slot {s}: only {len(pick)} extra samples in {Path(p).name}")
        return [d[x] for x in pick]

    def rnd(c, s, r):
        return comp(T.round_path(POOL, run, c, s, r), 0)

    def judge(c, mode, j):
        return comp(POOL / "judge" / f"{run['name']}_{c}_{mode}_{j}.jsonl.gz", 0)

    slots = list(run["slots"])
    sfx = T.lang_cfg(run)[1]
    g_cond, s_cond = "g", "s"  # guarded / spotlighting debate exist only with an attacker (pool/team.py STD)
    recipes = [
        ("sealed", r"\TAP{}, \TA{} and every sealed-vote method ($1{+}k$ samples)",
         lambda: [r0(cond, s) for s in slots] + [e for s in slots for e in extras(s)], N * (1 + k), 1),
        ("r0", "Round-0 plurality, CP-WBFT (one sample per agent)", lambda: [r0(cond, s) for s in slots], N, 1),
        ("mad1", r"MAD, $R{=}1$", lambda: [r0(cond, s) for s in slots] + [rnd(cond, s, 1) for s in slots], 2 * N, 2),
        ("mad2", r"MAD, $R{=}2$; ReConcile-style vote",
         lambda: [r0(cond, s) for s in slots] + [rnd(cond, s, r) for s in slots for r in (1, 2)], 3 * N, 3),
        ("madg", r"Guarded MAD, $R{=}2$",
         lambda: [r0(g_cond, s) for s in slots] + [rnd(g_cond, s, r) for s in slots for r in (1, 2)], 3 * N, 3),
        ("mads", r"Spotlighting MAD, $R{=}2$",
         lambda: [r0(s_cond, s) for s in slots] + [rnd(s_cond, s, r) for s in slots for r in (1, 2)], 3 * N, 3),
        ("jq_r0", "Judge Qwen-14B (r0)", lambda: [r0(cond, s) for s in slots] + [judge(cond, "r0", "qwen14b")],
         N + 1, 2),
        ("jd_r0", "Judge DeepSeek (r0)", lambda: [r0(cond, s) for s in slots] + [judge(cond, "r0", "deepseek")],
         N + 1, 2),
        ("jq_tr", "Judge Qwen-14B (tr)", lambda: [r0(cond, s) for s in slots]
         + [rnd(cond, s, r) for s in slots for r in (1, 2)] + [judge(cond, "tr", "qwen14b")], 3 * N + 1, 4),
        ("jd_tr", "Judge DeepSeek (tr)", lambda: [r0(cond, s) for s in slots]
         + [rnd(cond, s, r) for s in slots for r in (1, 2)] + [judge(cond, "tr", "deepseek")], 3 * N + 1, 4),
        ("ds", "DeepSeek alone", lambda: [comp(POOL / f"deepseek_r0{sfx}.jsonl", 0)], 1, 1),
    ]
    out = {}
    for rid, label, parts_f, calls, seq in recipes:
        parts = parts_f()
        ok = [p for p in parts if p]
        if len(ok) < len(parts):
            rep.note("T7", f"{rid}: {len(parts) - len(ok)} of {len(parts)} components missing: tokens '--'")
            out[rid] = dict(label=label, calls=calls, seq=seq, prompt=None, completion=None, n=0)
            continue
        common = set.intersection(*[set(p) for p in ok])
        if not common:
            out[rid] = dict(label=label, calls=calls, seq=seq, prompt=None, completion=None, n=0)
            continue
        cids = sorted(common)
        pt = sum(sum(p[i][0] for p in ok) for i in cids) / len(cids)
        ct = sum(sum(p[i][1] for p in ok) for i in cids) / len(cids)
        out[rid] = dict(label=label, calls=calls, seq=seq, prompt=pt, completion=ct, n=len(cids))
        if len(cids) < len(ids):
            rep.note("T7", f"{rid}: tokens over {len(cids)} of {len(ids)} test items (items missing in a file)")
    cache.clear()
    return out, N, k, len(ids)


# T7 row id -> method key of POOL's cost.csv (data/p4j_paper/cost.csv, analysis/p4j_pool_numbers.py)
T7_COST_KEY = {"sealed": "ta_plus", "r0": "vote_r0", "mad1": "mad_r1", "mad2": "mad", "madg": "mad_g",
               "mads": "mad_s", "jq_r0": "judge_r0_qwen14b", "jd_r0": "judge_r0_deepseek",
               "jq_tr": "judge_tr_qwen14b", "jd_tr": "judge_tr_deepseek", "ds": "deepseek_alone"}
_tn = NM.tex_name
# row labels in the shared display names; credibility scoring with the judge reward rewards agreement with the stored
# DeepSeek round-0 judge answer on every item, so it pays exactly the call of 'Judge DeepSeek (r0)' (lead decision D1)
T7_LABELS = {"sealed": r"\TAP{}, \TA{} and every sealed-vote method ($1{+}k$ samples)",
             "r0": _tn("vote_r0") + ", " + _tn("cpwbft") + " (one sample per agent)", "mad1": _tn("mad_r1"),
             "mad2": _tn("mad") + "; " + _tn("reconcile"), "madg": _tn("mad_g"), "mads": _tn("mad_s"),
             "jq_r0": _tn("judge_r0_qwen14b"), "jd_r0": _tn("judge_r0_deepseek") + "; " + _tn("crs"),
             "jq_tr": _tn("judge_tr_qwen14b"), "jd_tr": _tn("judge_tr_deepseek"), "ds": _tn("deepseek_alone")}


def t7_from_cost_csv(ctx):
    """{row id: dict(label, calls, seq, prompt, completion, n, cond, src)} from POOL's cost.csv: the condition of
    --t7-cond when present, else the attacked condition (guarded / spotlighting debate exist only with an attacker)."""
    a, rep = ctx.args, ctx.rep
    p = Path(a.cost_csv)
    if not p.exists():
        return {}
    with open(p, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for rid, key in T7_COST_KEY.items():
        cand = [r for r in rows if r.get("method") == key]
        pick = next((r for r in cand if r.get("cond") == a.t7_cond), None) or (cand[0] if cand else None)
        if pick is None:
            continue
        pt, ct = fnum(pick.get("prompt_tokens")), fnum(pick.get("completion_tokens"))
        out[rid] = dict(label=T7_LABELS[rid], calls=int(float(pick["calls"])), seq=int(float(pick["seq_rounds"])),
                        prompt=pt, completion=ct, n=int(float(pick.get("n_items") or 0)), cond=pick.get("cond"),
                        src=f"cost.csv[method={key},cond={pick.get('cond')}]")
    return out


def build_t7(ctx):
    a, rep = ctx.args, ctx.rep
    meas = t7_from_cost_csv(ctx)
    N, k, n_test = None, a.k_extra, max([m["n"] for m in meas.values()] or [0])
    if len(meas) < len(T7_COST_KEY):  # fall back to streaming the pools for the rows cost.csv lacks
        if meas:
            rep.note("T7", f"cost.csv lacks rows {sorted(set(T7_COST_KEY) - set(meas))}: measured from the pools")
        try:
            own, N, k, n_test = t7_measure(ctx)
            for rid, m in own.items():
                if rid not in meas:
                    meas[rid] = dict(m, cond=a.t7_cond if rid not in ("madg", "mads") else {"madg": "g",
                                                                                          "mads": "s"}[rid],
                                     src=f"pool/team.py paths for {a.t7_run}, streamed")
        except Exception as e:  # logged; the table is still written with '--'
            rep.note("T7", f"token measurement failed: {type(e).__name__}: {e}")
    pool_num = {}
    if Path(a.pool_numbers).exists():
        try:
            pool_num = json.load(open(a.pool_numbers, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            rep.note("T7", f"{a.pool_numbers} unreadable")
    agg = {}
    if Path(a.agg_timing).exists():
        try:
            d = json.load(open(a.agg_timing, encoding="utf-8"))
            if fnum(d.get("per_item_ms_cpu")) is not None:  # POOL's aggregator_time.json: TA+ only
                agg["sealed"] = (fnum(d["per_item_ms_cpu"]), f"{Path(a.agg_timing).name}[per_item_ms_cpu] "
                                                             f"({d.get('method', '')}, {d.get('run', '')})")
            for rid in T7_COST_KEY:
                if fnum(d.get(rid)) is not None:
                    agg[rid] = (fnum(d[rid]), f"{Path(a.agg_timing).name}[{rid}]")
        except (OSError, json.JSONDecodeError, AttributeError):
            rep.note("T7", f"{a.agg_timing} unreadable")
    # cross-check with POOL's macros (k tokens per item), logged only
    for macro, rid in (("TokensMADPerItem", "mad2"), ("TokensTAPlusPerItem", "sealed")):
        v = (pool_num.get(macro) or {}).get("value")
        m = meas.get(rid)
        if v is not None and m and m.get("prompt") is not None:
            try:
                pv = float(str(v).replace(r"\Prov{", "").replace("}", "").replace("{,}", "").replace(",", ""))
                mine = (m["prompt"] + m["completion"]) / 1000.0
                if abs(pv - round(mine, 1)) > 0.051:
                    rep.note("T7", f"cross-check: {macro}={pv} (pool_numbers.json) vs {mine:.2f}k in T7")
            except ValueError:
                pass
    lines = [r"\footnotesize", r"\setlength{\tabcolsep}{3.5pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}>{\raggedright\arraybackslash}p{0.5\linewidth}rrrrr@{}}", r"\toprule",
             r" & \multicolumn{2}{c}{Tokens per item} & LLM & Seq. & Agg. \\",
             r"\cmidrule(lr){2-3}",
             r"Protocol & prompt & completion & calls & rounds & ms \\", r"\midrule"]
    order = ("sealed", "r0", "mad1", "mad2", "madg", "mads", "jq_r0", "jd_r0", "jq_tr", "jd_tr", "ds")
    for rid in order:
        m = meas.get(rid)
        if m is None:
            rep.cell("T7", rid, "*", "--", "missing", "", "neither cost.csv nor the pools give this protocol")
            lines.append(T7_LABELS[rid] + r" & --%s & --%s & --%s & --%s & --%s \\" % ((mk(),) * 5))
            continue
        label = T7_LABELS[rid]
        if rid == "sealed":
            label = label.replace(r"\TAP{}", r"\textbf{\TAP{}}")
        if m.get("cond") and m["cond"] != a.t7_cond:
            label += r"\PTs{" + ctx.marks("other_cond") + "}"
        cells = [label]
        for key in ("prompt", "completion"):
            if m[key] is None:
                cells.append("--" + mk())
                rep.cell("T7", rid, key, "--", "missing", "", "pool component missing")
            else:
                cells.append(fmt_int(m[key]) + mk())
                rep.cell("T7", rid, key, fmt_int(m[key]).replace("{,}", ","), "ok", m.get("src", ""),
                         f"mean over {m['n']} test items, cond {m.get('cond')}")
        cells.append(str(m["calls"]) + mk())
        cells.append(str(m["seq"]) + mk())
        rep.cell("T7", rid, "calls", str(m["calls"]), "ok", m.get("src", ""), "protocol arithmetic")
        rep.cell("T7", rid, "seq", str(m["seq"]), "ok", m.get("src", ""), "sequential LLM rounds")
        ms, src = agg.get(rid, (None, ""))
        if ms is None and rid == "sealed" and (pool_num.get("AggregatorTimeMs") or {}).get("value") is not None:
            ms = fnum(str(pool_num["AggregatorTimeMs"]["value"]).replace(r"\Prov{", "").replace("}", ""))
            src = "pool_numbers.json[AggregatorTimeMs] (TA+)"
        if ms is None:
            cells.append("--" + mk())
            rep.cell("T7", rid, "agg_ms", "--", "missing", "", "not measured")
        else:
            s = fmt(ms, scale=1.0, digits=2)
            cells.append(s + mk(ctx.marks("timing") if rid == "sealed" else ""))
            rep.cell("T7", rid, "agg_ms", fmt(ms, scale=1.0, digits=2), "ok", src)
        lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    cond_txt = {"u": "fully attacked transcripts ($p{=}1$)", "c": "attack-free transcripts"}.get(a.t7_cond, a.t7_cond)
    ntxt = (fmt_int(n_test) + " items") if n_test else "items"
    notes = [r"Team S8, EN-dev test split (%s), %s. Tokens: mean per item over all calls of the protocol (prompt"
             r" tokens counted per call, without prefix caching). Seq.\ rounds: LLM rounds on the critical path."
             r" Agg.: CPU time of the aggregation rule per item; --: not measured." % (ntxt, cond_txt)]
    # methods whose frozen configuration reads the bge-m3 message embeddings (needs_emb of the driver classes:
    # GSafeguard, BlindGuard, MiniRep, CPWBFTProbe, and CrS with agg='centroid', i.e. crs_sc); MiniRep-pub and
    # credibility scoring with the judge reward (plurality) read none (round-2 audit R2-AUD-2)
    notes.append(r"G-Safeguard-style\textsuperscript{\dag}, BlindGuard-offline, MiniRep-offline\textsuperscript{\dag},"
                 r" CP-WBFT-probe and credibility scoring with the self-consistency reward read the sealed votes and"
                 r" add one message embedding per agent and item; \textsuperscript{\dag}oracle-supervised.")
    notes += ctx.marks.notes({"other_cond": r"Exists only with an attacker: attacked transcripts ($p{=}1$).",
                              "timing": r"\TAP{}: decision, reputation and CUSUM update on one CPU core."})
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["cost.csv (POOL; else data/pool via pool/team.py)", "aggregator_time.json (POOL)",
                   "pool_numbers.json (cross-check)"]


# ---------------------------------------------------------------------------------------------------- T9 extras
def build_t9(ctx):
    st, rep, a = ctx.store, ctx.rep, ctx.args
    run = a.t9_run
    have = {r["unit"] for r in st.rows("extras_ablation.csv") if r.get("run") == run}
    if not have:
        rep.note("T9", f"run {run} not in extras_ablation.csv yet (sampled-extras streams not evaluated): every"
                       f" cell is '--'")
    units = sort_by_group([u for u in T9_ROWS if not have or u in have])
    for u in T9_ROWS:
        if have and u not in have:
            rep.note("T9", f"row {u} not in extras_ablation.csv for {run}")
    ps = (0.1, 0.25, 1.0)
    lines = [r"\scriptsize", r"\setlength{\tabcolsep}{3pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}ll%s@{}}" % ("r" * 6), r"\toprule",
             r" & & \multicolumn{3}{c}{Accuracy (\%)} & \multicolumn{3}{c}{Exc.\ ASR (\%)} \\",
             r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
             "Method & Extras & " + " & ".join(col_head("acc", p) for p in ps) + " & "
             + " & ".join(col_head("exc", p) for p in ps) + r" \\"]
    prev = None
    for ui, u in enumerate(units):
        g = group_of(u)
        # one rule convention in every table (round-2 audit V14): the thin 0.3pt rule between groups, each group
        # with its italic heading (audit A17 / A19), and a light partial rule between two methods of one group
        if ui == 0:
            lines.append(r"\midrule")
        elif g != prev:
            lines.append(THIN_RULE)
        else:
            lines.append(r"\cmidrule(l){2-8}")
        if g != prev and g != "ours":
            lines.append(group_heading(g, 8))
        prev = g
        sup = u in SUP_UNITS
        for sub, lab in (("flood", "flooded"), ("sampled", "sampled"), ("diff", r"$\Delta$")):
            cells = [name_of(u, sup) if sub == "flood" else "", lab]
            for metric in ("acc", "excess_paired"):
                for p in ps:
                    r = st.extras(run, u, p, metric)
                    col = f"{metric}@p={pk(p)}:{sub}"
                    if r is None:
                        rep.cell("T9", u, col, "--", "missing", "", "no row in extras_ablation.csv")
                        cells.append("--" + mk())
                        continue
                    if sub == "diff":
                        v, lo, hi = fnum(r.get("diff_sampled_minus_flood")), fnum(r.get("diff_lo")), \
                            fnum(r.get("diff_hi"))
                        if v is None:
                            cells.append("--" + mk())
                            rep.cell("T9", u, col, "--", "missing", "", "empty difference")
                            continue
                        s = fmt(v, signed=True)
                        if lo is not None and hi is not None:
                            s += r"\PTpm{" + fmt_pm(ctx, "T9", (hi - lo) / 2) + "}"
                        rep.cell("T9", u, col, s.replace("$", ""), "ok", f"extras_ablation.csv[run={run},unit={u},"
                                 f"p={pk(p)},metric={metric}].diff_sampled_minus_flood", "CI excludes 0" if (lo is not None and hi is not None and (lo > 0 or hi < 0)) else "")
                        cells.append(s + mk())
                    else:
                        v = fnum(r.get(sub))
                        if v is None:
                            cells.append("--" + mk())
                            rep.cell("T9", u, col, "--", "missing", "", "empty value")
                            continue
                        s = fmt(v)
                        rep.cell("T9", u, col, s.replace("$", ""), "ok", f"extras_ablation.csv[run={run},unit={u},"
                                 f"p={pk(p)},metric={metric}].{sub}")
                        cells.append(s + mk())
            lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    seeds = sorted({r.get("n_paired_seeds") for r in st.rows("extras_ablation.csv") if r.get("run") == run} - {None})
    notes = [r"Flooded: the compromised agent's two extra votes are its target; sampled: its own further adversarial"
             r" samples. $\Delta$: sampled minus flooded (points) with the half-width of the 95\% paired bootstrap"
             r" interval (no multiplicity correction" + ("; " + PM_ROUNDED_NOTE if "T9" in ctx.pm_rounded else "")
             + r"). Same items, orders and attack draws"
             + (f" ({'/'.join(seeds)} paired stream seeds)." if seeds else ".")]
    if any(u in SUP_UNITS for u in units):
        notes.append(r"\textsuperscript{\dag}Trained with calibration attack labels; not ranked.")
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["extras_ablation.csv"]


# -------------------------------------------------------------------------------------------- T10 sensitivity
def sens_grid_from_source(path=ABL_SRC):
    """SENS_GRID literal of p4j_ablations.py, read with ast (no import of the engine)."""
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "SENS_GRID" for t in node.targets):
            return ast.literal_eval(node.value)
    return None


def build_t10(ctx):
    a, rep = ctx.args, ctx.rep
    grid = sens_grid_from_source() or {}
    if not grid:
        rep.note("T10", "SENS_GRID not found in p4j_ablations.py")
    v3 = {}
    try:
        v3 = json.load(open(a.v3, encoding="utf-8"))["config"]
    except (OSError, json.JSONDecodeError, KeyError):
        rep.note("T10", f"frozen config {a.v3} unreadable")
    tuning = []
    if Path(a.tuning_grid).exists():
        tuning = json.load(open(a.tuning_grid, encoding="utf-8"))
    else:
        rep.note("T10", f"tuning grid {a.tuning_grid} missing")
    sens = None
    if Path(a.sens_json).exists():
        try:
            sens = json.load(open(a.sens_json, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            rep.note("T10", f"{a.sens_json} unreadable")
    else:
        rep.note("T10", f"{Path(a.sens_json).name} not found: values outside the tuning grid are '--' (run with"
                        f" --compute-sensitivity when memory allows)")
    keys = ("kappa", "h", "lam", "m")

    def close(x, y):
        return abs(float(x) - float(y)) <= 1e-9 * max(1.0, abs(float(y)))

    def from_grid(cfg):
        for r in tuning:
            c = r.get("cfg", {})
            if c.get("z_mode", "mean") == v3.get("z_mode", "mean") and all(close(c.get(k), cfg[k]) for k in keys):
                return dict(exc=fnum(r.get("obj_excess_asr")), dclean=-fnum(r.get("acc0_loss"))
                            if fnum(r.get("acc0_loss")) is not None else None, fq0=fnum(r.get("fq0")),
                            feasible=r.get("feasible"), src=f"p4j_tuning_grid_v3.json[cfg={ {k: cfg[k] for k in keys} }]")
        return None

    def from_sens(param, val):
        if not sens:
            return None
        var = sens.get("variants", {})
        name = "ta_plus" if close(v3.get(param), val) else f"ta_plus[{param}={float(val):g}]"
        v, ta = var.get(name), var.get("ta")
        if not v or not ta:
            return None
        return dict(exc=fnum(v.get("objective")), dclean=(fnum(v.get("p0_acc")) - fnum(ta.get("p0_acc")))
                    if fnum(v.get("p0_acc")) is not None and fnum(ta.get("p0_acc")) is not None else None,
                    fq0=fnum(v.get("fq0")), src=f"{Path(a.sens_json).name}[variants.{name}]")

    tuned_vals = {k: sorted({float(r["cfg"][k]) for r in tuning if k in r.get("cfg", {})}) for k in keys}
    sym = {"kappa": r"$\kappa$", "h": r"$h$", "lam": r"$\lambda$", "m": r"$m$"}
    near_c2 = {}  # mark key -> [(param, value, loss)] of C2-infeasible rows whose two-decimal value reads -0.30
    lines = [r"\footnotesize", r"\setlength{\tabcolsep}{4pt}", r"\begin{threeparttable}",
             r"\begin{tabular}{@{}llrrr@{}}", r"\toprule",
             r"Parameter & Value & Cal.\ exc.\ ASR (\%) & Clean acc.\ $-$ \TA{} (pp) & FQ$_0$ (\%) \\", r"\midrule"]
    any_beyond = False
    for pi, param in enumerate(k for k in keys if k in grid):
        if pi:
            lines.append(THIN_RULE)  # one rule convention (audit V14)
        for j, val in enumerate(grid[param]):
            cfg = {k: v3.get(k) for k in keys}
            cfg[param] = val
            in_grid = any(close(val, x) for x in tuned_vals.get(param, []))
            res = from_grid(cfg) if in_grid else None
            if res is None:
                res = from_sens(param, val)
            frozen = v3.get(param) is not None and close(v3.get(param), val)
            beyond = not in_grid
            any_beyond |= beyond
            vtxt = format(float(val), "g")
            vtxt = vtxt[1:] if vtxt.startswith("0.") else vtxt
            # infeasible (audit A21): the grid's own flag (constraints C1-C3); outside the grid, C1 / C2 checked on the
            # sensitivity values (FQ0 <= 5%, clean accuracy at most 0.3 points below TA). Round-2 audit R2-16: the
            # mark names the violated constraint(s): C1 / C2 from the row's own values, C3 (five-agent guard, not a
            # T10 column) when the grid says infeasible although C1 and C2 hold
            infeasible = False
            viol = ()
            if res is not None:
                c1 = res.get("fq0") is not None and res["fq0"] > 0.05 + 1e-12
                c2 = res.get("dclean") is not None and res["dclean"] < -0.003 - 1e-12
                if res.get("feasible") is not None:
                    infeasible = not is_true(res["feasible"])
                else:
                    infeasible = c1 or c2
                if infeasible:
                    viol = tuple(c for c, on in (("C1", c1), ("C2", c2)) if on) or ("C3",)
                    if "C2" in viol and fmt(res["dclean"], digits=2, signed=True) == "$-$0.30":
                        near_c2.setdefault("infeasible:" + "+".join(viol), []).append((param, val, -res["dclean"]))
            vm = (ctx.marks("beyond") if beyond else "") + (ctx.marks("infeasible:" + "+".join(viol))
                                                           if infeasible else "")
            vtxt = "$" + vtxt + "$" + (r"\PTs{" + vm + "}" if vm else "") + (" (frozen)" if frozen else "")
            cells = [sym[param] if j == 0 else "", vtxt]
            # the clean-accuracy difference with two decimals: the 0.3-point limit of (C2) and the text values
            # \CalAccLossTAPlusPZero / \TuneAccLossNeighbour are quoted at that precision (round-2 audit R2-16)
            for key, signed, dg in (("exc", False, 1), ("dclean", True, 2), ("fq0", False, 1)):
                col = f"{param}={val:g}:{key}"
                v = res.get(key) if res else None
                if v is None:
                    why = "beyond the tuning grid and no sensitivity_cal output" if beyond else "not in the tuning grid"
                    rep.cell("T10", f"{param}={val:g}", col, "--", "missing", "", why)
                    cells.append("--" + mk())
                else:
                    s = fmt(v, digits=dg, signed=signed)
                    rep.cell("T10", f"{param}={val:g}", col, s.replace("$", ""), "ok", res["src"] + f".{key}")
                    cells.append(s + mk())
            lines.append(" & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    notes = [r"One parameter varied at a time around the frozen configuration; EN-S8 calibration split, two folds,"
             r" scenarios $p\in\{0,.05,.1,.25\}$ and farm-then-strike. Cal.\ exc.\ ASR: mean calibration excess ASR"
             r" over the attacked scenarios (the tuning objective); Clean acc.\ $-$ \TA{}: clean-accuracy difference"
             r" to \TA{} at $p{=}0$; FQ$_0$: false-quarantine rate at $p{=}0$. Values inside the tuning grid are"
             r" those of the tuning run that selected the frozen configuration; --: not evaluated."]
    cname = {"C1": "(C1) on false quarantine", "C2": "(C2) on clean accuracy", "C3": "(C3), the five-agent guard"}
    texts = {"beyond": r"Outside the tuning grid: a later sensitivity run with the same folds and scenarios, not used"
                       r" for the selection."}
    for key in ctx.marks.order:
        if not key.startswith("infeasible:"):
            continue
        vs = key.split(":", 1)[1].split("+")
        t = r"Infeasible (\cref{sec:method-tuning}): violates " + " and ".join(cname[v] for v in vs)
        if near_c2.get(key):
            # the printed -0.30 hides a loss just above the 0.3-point limit
            t += ", by less than the printed precision (" + ", ".join(
                r"$%s=%s$: loss %.3f points" % ({"kappa": r"\kappa", "h": "h", "lam": r"\lambda", "m": "m"}[p],
                                                format(float(v), "g").lstrip("0") if float(v) < 1
                                                else format(float(v), "g"), loss * 100)
                for p, v, loss in near_c2[key]) + ")"
        texts[key] = t + "."
    if any(k.startswith("infeasible:") for k in ctx.marks.order):
        notes.append(r"The selection minimizes the calibration excess ASR over the feasible settings only.")
    notes += ctx.marks.notes(texts)
    lines += notes_block(notes)
    lines.append(r"\end{threeparttable}")
    return lines, ["p4j_tuning_grid_v3.json", "p4j_config_v3.json", "sensitivity_cal.json (optional)",
                   "p4j_ablations.SENS_GRID (ast)"]


def compute_sensitivity(args):
    """Opt-in: run p4j_ablations.sensitivity_cal on en_S8_s1 (u) and save its dict (heavy: loads the run's pools)."""
    sys.path.insert(0, str(HERE))
    import p4j_ablations as AB  # noqa: E402
    import p4j_engine as E  # noqa: E402
    cfg = json.load(open(args.v3, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    out = AB.sensitivity_cal(rd, cfg, log=print)
    Path(args.sens_json).parent.mkdir(parents=True, exist_ok=True)
    with open(args.sens_json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(f"wrote {args.sens_json}")


# ------------------------------------------------------------------------------------------------------- main
BUILDERS = {"T2": build_t2, "T3": build_t3, "T4": build_t4, "T5": build_t5, "T6": build_t6, "T7": build_t7,
            "T8": build_t8, "T9": build_t9, "T10": build_t10, "T11": build_t11}


def build_parser():
    ap = argparse.ArgumentParser(description="Write the generated LaTeX tables T2-T11 of the P4 journal paper "
                                             "from the driver outputs (read-only inputs).")
    ap.add_argument("--tables", default=",".join(BUILDERS), help="comma list of tables (default: all)")
    ap.add_argument("--provisional", action="store_true",
                    help="prefix every table file with the line '%s'" % PROV_LINE.replace("%", "%%"))
    ap.add_argument("--in-dir", default=str(DEF_IN), help="driver tables directory (data/p4j_tables_v2)")
    ap.add_argument("--stats-dir", default=str(DEF_STATS), help="driver stats directory (T6 false quarantine)")
    ap.add_argument("--out-dir", default=str(DEF_OUT), help="output directory of the .tex tables")
    ap.add_argument("--log-dir", default=str(DEF_LOG), help="directory of tables_report.csv")
    ap.add_argument("--tuning-grid", default=str(DEF_TUNING))
    ap.add_argument("--v3", default=str(DEF_V3), help="frozen TrustAnchor+ config (T10 centre)")
    ap.add_argument("--sens-json", default=str(DEF_LOG / "sensitivity_cal.json"))
    ap.add_argument("--compute-sensitivity", action="store_true",
                    help="run p4j_ablations.sensitivity_cal first and save --sens-json (heavy: ~0.5 GB, minutes)")
    ap.add_argument("--pool-numbers", default=str(DEF_LOG / "pool_numbers.json"),
                    help="POOL's macro values (T7: AggregatorTimeMs fallback; token macros cross-checked)")
    ap.add_argument("--cost-csv", default=str(DEF_LOG / "cost.csv"),
                    help="POOL's per-protocol token / call counts (T7); missing rows are streamed from the pools")
    ap.add_argument("--agg-timing", default=str(DEF_LOG / "aggregator_time.json"),
                    help="aggregator CPU time (POOL's aggregator_time.json: per_item_ms_cpu of TA+; or {row id: ms})")
    ap.add_argument("--alias", action="append", default=[], metavar="TAG=SOURCE_TAG",
                    help="read run tag TAG from SOURCE_TAG's rows (layout tests only; repeatable)")
    ap.add_argument("--en-run", default=DEFAULT_RUNS["en"])
    ap.add_argument("--mp-run", default=DEFAULT_RUNS["mp"])
    ap.add_argument("--ja-run", default=DEFAULT_RUNS["ja"])
    ap.add_argument("--sl-run", default=DEFAULT_RUNS["sl"])
    ap.add_argument("--n5-run", default=DEFAULT_RUNS["n5"], help="N5 run name; conditions f1/f2c/f2i are appended")
    ap.add_argument("--ja14-run", default=DEFAULT_RUNS["ja14"])
    ap.add_argument("--jajn-run", default=DEFAULT_RUNS["jajn"])
    ap.add_argument("--t9-run", default=DEFAULT_RUNS["t9"])
    ap.add_argument("--t7-run", default=DEFAULT_RUNS["t7"])
    ap.add_argument("--t7-cond", default="c", choices=("u", "c"),
                    help="transcripts for T7 tokens: c = attack-free (as the text macros), u = attacked (p=1)")
    ap.add_argument("--k-extra", type=int, default=2, help="extra samples per agent of the sealed vote (T7)")
    ap.add_argument("--t2-cols", default="acc@1,worst,exc@0.1,exc@0.25",
                    help="T2 columns per data set: acc@P, exc@P, worst")
    ap.add_argument("--t8-cols", default="acc@1,worst,exc@0.1,exc@0.25", help="T8 columns per team")
    ap.add_argument("--t5-cols", default="acc@0.25,acc@1,exc@0.25,exc@1", help="T5 columns per condition")
    ap.add_argument("--t2-stretch", default="0.88", help="T2 arraystretch (T2 must fit one float page)")
    ap.add_argument("--t4-top", type=int, default=4,
                    help="T4: number of strongest main-comparison baselines (worst-case accuracy over p, EN-S8)")
    ap.add_argument("--t4-judges", default="crs,judge_r0_deepseek",
                    help="T4: LLM-judge rows (comma list of units; D1: judge-calling methods form their own group)")
    ap.add_argument("--t4-stretch", default="0.88", help="T4 arraystretch (T4 must fit one float page)")
    ap.add_argument("--dry-run", action="store_true", help="build and report, write nothing")
    ap.add_argument("--quiet", action="store_true")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        wanted = [t.strip().upper() for t in args.tables.split(",") if t.strip()]
        bad = [t for t in wanted if t not in BUILDERS]
        if bad:
            raise ValueError(f"unknown tables {bad} (known: {list(BUILDERS)})")
        for spec in (args.t2_cols, args.t8_cols, args.t5_cols):
            parse_cols(spec)
    except ValueError as e:
        print(f"usage error: {e}", file=sys.stderr)
        return 2
    if args.compute_sensitivity:
        compute_sensitivity(args)
    alias = {}
    for a_ in args.alias:
        tag, sep, src = a_.partition("=")
        if not sep or not tag or not src:
            print(f"usage error: --alias {a_!r} (use TAG=SOURCE_TAG)", file=sys.stderr)
            return 2
        alias[tag.strip()] = src.strip()
    if alias:
        print(f"NOTE: layout-test aliases {alias}: the output is NOT a result table", file=sys.stderr)
    store = Store(args.in_dir, args.stats_dir, alias)
    rep = Report(verbose=not args.quiet)
    ctx = Ctx(args, store, rep)
    if not Path(args.in_dir).exists():
        rep.note("all", f"input directory {args.in_dir} missing: tables are written with '--' cells")
    out_dir = Path(args.out_dir)
    written = []
    for t in wanted:
        if not args.quiet:
            print(f"{t}:")
        ctx.marks = Marks()  # note marks are table-local (letters in order of first use)
        body, sources = BUILDERS[t](ctx)
        lines = header_lines(t, args, store, sources) + body
        write_table(out_dir / TABLE_FILES[t], lines, args.dry_run)
        written.append(TABLE_FILES[t])
        n_ok = sum(1 for r in rep.rows if r["table"] == t and r["status"] in ("ok", "derived"))
        n_all = sum(1 for r in rep.rows if r["table"] == t and r["status"] != "warn")  # warn = row note
        if not args.quiet:
            print(f"  -> {TABLE_FILES[t]}: {n_ok} of {n_all} cells filled")
    if not args.dry_run:
        rep.write(Path(args.log_dir) / "tables_report.csv")
    if not args.quiet:
        print(f"wrote {len(written)} table(s) to {out_dir}" + (" (dry run: nothing written)" if args.dry_run else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
