"""Fill the VALUE field of the macro registry P4_journal/paper/sections/numbers.tex from the driver outputs.

WHAT IT DOES
  Every registry line has the form
      \\providecommand{\\Name}{VALUE}% <unit> | <meaning> | <source>
  This script rewrites ONLY the VALUE field of such lines, in place, and keeps every other byte of the file (order,
  comments, CRLF / LF line endings, the \\Prov helper line, lines it does not know). It never adds or removes a line.
  A self-check after the rewrite verifies that nothing but VALUE fields changed; on any doubt the file is not written.

SOURCES (precedence: theory > pool > mapping table below)
  1. Theory-owned macros are never touched: the names in THEORY_MACROS and THEORY_PLACEHOLDERS of
     analysis/p4j_tests/check_theory_numbers.py (parsed with ast, not imported) plus every macro defined in block
     "% ---- T." of numbers.tex. That script (--write) owns them, \\ThmOne... values of block D included.
  2. data/p4j_paper/pool_numbers.json (written by analysis/p4j_pool_numbers.py): {"Name": {"value": ..., ...}}. A
     macro present there is copied VERBATIM (never wrapped, never reformatted) and is owned by that script; only a
     pool placeholder \\textbf{??} yields to a value of the mapping table. Where both exist, the report's reason
     column records whether they agree (cross-check).
  3. SPECS (declarative table at the end of this file): macro -> source kind, extractor (file, row filter, column or
     the aggregation it performs), formatter. The extractor's describe() string is the "source" column of the report.
     Source kinds:
       driver  data/p4j_tables_v2/*.csv (+ control_tu.md, the p = 0 trust aggregates of stats/matrix__<run>.json and
               the adaptive sidecars of data/p4j_results_v2, read-only): seed-0 smoke now, official later -> \\Prov{}
               with --provisional;
       cal     calibration-split estimates of the frozen tuning (data/p4j_config_v3.json, p4j_tuning_grid_v3.json):
               ALWAYS \\Prov{} (registry header, rule D: author sign-off pending), unless --plain-cal;
       config  frozen configs / freezes / pinned hashes (data/p4j_baselines_config_v2.json, freeze_*.json,
               p4_journal.py pins): plain (facts of frozen artefacts, not measurements);
       data    frozen data files (items, attack targets): plain;
       pool    no source here: needs pool_numbers.json (else \\textbf{??});
       none    nothing provides it yet (reason given) -> \\textbf{??}.
  A missing source writes \\textbf{??} (--keep-missing keeps the current value instead) and is logged with its
  reason; the reason tags are [full run] (the official EN run will produce it), [needs JA], [needs pool],
  [no output] (no script produces it), [theory] (theory-script candidate, not quoted), [check] (a cross-check
  failed), [ambiguous].

FORMAT (registry header): percentages x100 with 1 decimal and no % sign; percentage points likewise (2 decimals where
  the registry's bracket shows two); probabilities .795; counts with thousands separators written 3{,}847 (renders as
  3,847 in text and in math mode); negative numbers \\ensuremath{-}x; hashes \\texttt{8 hex}; names / settings as
  LaTeX text. A value containing an unescaped % or unbalanced braces is refused.

CHOICES THAT THE AUTHORS SHOULD KNOW (also in the report's source column)
  * EN = en_S8_s1_u (team S8, first generation seed), JA = ja_S8_s1_u, MP = mp_S8_s1_u (registry: "S8, first
    generation seed; seeds 2-3 are separate runs").
  * "Independent vote" = unit vote_indep (setup.tex, tab:baselines); "ASR" of block C = the T2 metric, i.e. the
    PAIRED EXCESS ASR (main_all.csv metric excess_paired), not the raw ASR (intro.tex says 'excess'; patch
    'excess-asr-intro', applied in round 2).
  * Best baseline (\\BestBaselineEN) = max worst-case accuracy over p among the MAIN-COMPARISON groups of setup.tex,
    i.e. the driver groups weak + robust, excluding oracle, oracle-supervised and attack-invariant units and every
    method that calls an LLM judge on each item (lead decision D1: credibility scoring with the judge reward, crs, is
    an LLM judge, not a deployable aggregator; p4j_paper_names.JUDGE_CALLING). Strong baselines (LLM judges, DeepSeek
    alone, spotlighting debate, embedding detectors, ports of recent defences) are not candidates either: they add
    information, compute or supervision (setup.tex) and the text reports the judges separately. F2 and the T4 rows
    use the same candidate rule (p4j_paper_names.is_main_comparison).
  * WilcoxonP = Wilcoxon signed-rank (p4j_stats.wilcoxon_signed, as the driver) across the driver's team units
    (WILCOXON_UNITS of p4_journal.py; S8 = mean of its generation seeds) of the worst-case-accuracy difference TA+
    minus the best baseline; all teams required ([check] if the best baseline is not evaluated on some team).
  * DetectorAware "largest undetected budget" = criterion 'baseline' (quarantined no more often than in the clean
    stream), PER SEED: lub_s<seed>.json best_budget_baseline and its result row at that budget. Attack share and
    accuracy loss are means over seeds (a seed without an undetected budget does not attack: 0), the zero-cost share
    is pooled over the attacks; \\DetAwareUndetected, \\DetAwareCost* and \\DetAwareZeroCostShare share this rule.
  * Differences quoted next to their two accuracies (\\CleanCostTAPlusEN, \\AblLabelFreeCleanCost) are differences of
    the one-decimal values the text and T6 print, so the reader's subtraction matches.
  * N5 white-box (\\AccT*NFiveWhiteBox) = worst DetectorAware budget, the value of the T5 'DA' column; the S8
    \\AccT*DetAware macros stay at budget 1 (the text says 'at full budget').
  * Aggregates over "all teams" / "five tiers" / "all non-UB attacks" are written only when every member exists.
  * \\NumCpuHoursEval = CPU-hours of the official evaluation from data/p4j_paper/compute_accounting.json
    (analysis/p4j_compute_accounting.py: sum of the job seconds of the official logs, 1 worker = 1 CPU, plus the
    smoke streams the run reused), recomputed here from its rows; the GPU-hours of the same file belong to POOL.
  * Target-only decoder accuracies are recomputed from the frozen item / target files with the rule of
    p4j_control_tu.decoder_accuracy (most frequent gold label per target value, all items of the set) and checked
    against control_tu.md where the driver printed them.

OUTPUTS
  the rewritten numbers.tex (or --out PATH), and data/p4j_paper/numbers_report.csv (macro,value,status,source,reason;
  registry order; status: filled | pool | missing | kept | theory-owned | unknown).

USAGE
  python analysis/p4j_paper_numbers.py --provisional                      # in place, smoke values as \\Prov{}
  python analysis/p4j_paper_numbers.py --provisional --out data/p4j_paper/_numbers_test.tex
  python analysis/p4j_paper_numbers.py --dry-run                          # print what would change, write nothing
Reads only; writes numbers.tex (or --out) and the report. Never runs the driver. Exit 0 also when inputs are
incomplete; exit 2 only on a malformed registry or a failed self-check.
"""
import argparse
import ast
import csv
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import p4j_paper_names as NM  # noqa: E402  (shared display groups: judge-calling methods, lead decision D1)
DEF_NUMBERS = ROOT / "P4_journal" / "paper" / "sections" / "numbers.tex"
DEF_TABLES = ROOT / "data" / "p4j_tables_v2"
DEF_RESULTS = ROOT / "data" / "p4j_results_v2"
DEF_DATA = ROOT / "data"
DEF_POOL_JSON = ROOT / "data" / "p4j_paper" / "pool_numbers.json"
DEF_REPORT = ROOT / "data" / "p4j_paper" / "numbers_report.csv"
DEF_DRIVER = ROOT / "analysis" / "p4_journal.py"
DEF_THEORY = ROOT / "analysis" / "p4j_tests" / "check_theory_numbers.py"

MISSING = r"\textbf{??}"
DEF_RE = re.compile(r"^\\providecommand\{\\([A-Za-z]+)\}")
BLOCK_RE = re.compile(r"^% ---- ([A-Z])\.")

# run tags of the driver tables (run_tag = f"{run}_{cond}")
EN, JA, MP = "en_S8_s1_u", "ja_S8_s1_u", "mp_S8_s1_u"
TIERS = (("S3", "en_S3_s1_u"), ("S8", "en_S8_s1_u"), ("S14", "en_S14_s1_u"), ("S32", "en_S32_s1_u"),
         ("F", "en_F_s1_u"))
A12, ADS, SL = "en_A12_s1_u", "en_ADS_s1_u", "en_SL_s1_l"
N5 = {"f1": "en_N5_s1_f1", "f2c": "en_N5_s1_f2c", "f2i": "en_N5_s1_f2i"}
LOW_PS = (0.05, 0.1, 0.25)  # "mean excess ASR over p in {.05,.1,.25}"
GRID_BELOW_1 = (0.0, 0.02, 0.05, 0.1, 0.25, 0.35, 0.5)  # the driver's attack-rate grid without p=1
ROBUST_N5 = ("krum", "multi_krum", "coord_median", "geo_median", "trimmed_vote")  # results.tex sec:res-n5
CAL_ATTACKED = ("p0.05", "p0.1", "p0.25", "farm")  # tuning objective scenarios (p4j_tune_cusum)
NEIGHBOUR_CFG = {"kappa": 0.05, "h": 30.0, "lam": 1.0, "m": 0.5, "z_mode": "mean"}  # registry block N


class Missing(Exception):
    """The source of a macro is not available (message = reason, starting with a [tag])."""


# ============================================================================================================ format
def _neg(s, negative):
    return ("\\ensuremath{-}" + s) if negative else s


def fmt_fixed(x, digits, scale=1.0):
    v = round(float(x) * scale, digits) + 0.0
    if v == 0:
        v = 0.0
    return _neg(format(abs(v), f".{digits}f"), v < 0)


def pct1(x):
    """fraction -> percent, 1 decimal, no % sign."""
    return fmt_fixed(x, 1, 100.0)


pp1 = pct1  # difference of fractions -> percentage points, 1 decimal


def pp2(x):
    return fmt_fixed(x, 2, 100.0)


def prob3(x):
    """.795 style (no leading zero)."""
    v = round(float(x), 3) + 0.0
    s = format(abs(v), ".3f")
    s = s[1:] if s.startswith("0.") else s
    return _neg(s, v < 0)


def short(x):
    """Grid / hyperparameter values as the paper writes them: .03, .995, 50, 1, .5."""
    if isinstance(x, bool) or x is None:
        raise Missing(f"[check] not a number: {x!r}")
    v = float(x)
    s = format(abs(v), "g")
    if s.startswith("0."):
        s = s[1:]
    return _neg(s, v < 0)


def count(x):
    return _neg(f"{abs(int(round(float(x)))):,}".replace(",", "{,}"), float(x) < 0)


def items(x):
    """A median of item counts: integer when whole, else one decimal."""
    v = float(x)
    return count(v) if abs(v - round(v)) < 1e-9 else fmt_fixed(v, 1)


def pval(p):
    p = float(p)
    if p >= 0.001:
        s = format(p, ".3f")
        return "1" if s == "1.000" else (s[1:] if s.startswith("0.") else s)
    if p <= 0:
        return "0"
    e = int(math.floor(math.log10(p)))
    return "\\ensuremath{%.1f\\times10^{%d}}" % (p / 10 ** e, e)


def text(x):
    return str(x)


def hash8(h):
    h = str(h)
    if not re.fullmatch(r"[0-9a-f]{8,}", h):
        raise Missing(f"[check] not a hex digest: {h!r}")
    return "\\texttt{%s}" % h[:8]


def balanced(s):
    """True if braces balance (escaped \\{ \\} ignored) and no unescaped % (it would comment out the line)."""
    d, i = 0, 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "%" or c in "\r\n":
            return False
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d < 0:
                return False
        i += 1
    return d == 0


# ======================================================================================================= display
UNIT_NAME = {
    "vote_r0": "round-0 plurality", "vote_indep": "independent vote", "vote_conf": "confidence-weighted vote",
    "best_single": "best single agent", "self_consistency": "self-consistency", "ta_noq": "fixed calibrated weights",
    "mad_r1": "MAD ($R=1$)", "mad": "MAD ($R=2$)", "mad_g": "guarded MAD", "mad_g_r1": "guarded MAD ($R=1$)",
    "reconcile": "ReConcile-style vote", "reconcile_r1": "ReConcile-style vote ($R=1$)",
    "trimmed_vote": "trimmed vote", "coord_median": "coordinate median", "geo_median": "geometric median",
    "krum": "Krum", "multi_krum": "Multi-Krum", "hedge": "Hedge", "eigentrust": "EigenTrust",
    "beta_forget": "Beta reputation with forgetting", "ds1_batch": "one-coin Dawid--Skene (batch)",
    "ds1_online": "one-coin Dawid--Skene (online)", "dsK_batch": "class-conditional Dawid--Skene (batch)",
    "dsK_online": "class-conditional Dawid--Skene (online)", "mace": "MACE", "cpwbft": "CP-WBFT",
    "cpwbft_probe": "CP-WBFT-probe", "crs": "credibility scoring (judge reward)",
    "crs_sc": "credibility scoring (self-consistency reward)", "mad_s": "spotlighting MAD",
    "mad_s_r1": "spotlighting MAD ($R=1$)", "minirep_pub": "MiniRep-pub", "blindguard": "BlindGuard-offline",
    "deepseek_alone": "DeepSeek alone",
}
TASK_NAME = {"nli": "NLI", "gsm8k": "GSM8K", "arc": "ARC", "mmlupro": "MMLU-Pro", "mmlu_pro": "MMLU-Pro",
             "jnli": "JNLI", "jcommonsenseqa": "JCommonsenseQA", "mgsm_ja": "MGSM-ja"}


def tex_escape(s):
    return re.sub(r"([_&#$%])", r"\\\1", str(s))


def unit_name(u):
    return UNIT_NAME.get(u, tex_escape(u))


def table_name(u):
    """The display name of the generated tables and figure legends (p4j_paper_names.tex_name), so a macro that names a
    method reads as in T2 / T4 / F2 (round-2 audit V9: 'DS one-coin, batch', not 'one-coin Dawid--Skene (batch)')."""
    return NM.tex_name(u)


def attack_name(label):
    """Driver attack label (worst_case.csv *_attack columns) -> paper wording."""
    lab = str(label).strip()
    m = re.fullmatch(r"bernoulli p=([0-9.]+)", lab)
    if m:
        if float(m.group(1)) == 0.0:  # the grid includes p = 0: the minimum can be the clean stream (audit F16)
            return "the attack-free stream"
        return f"Bernoulli attacks at $p={float(m.group(1)):g}$"
    m = re.fullmatch(r"flood mimicry \(sampled\) p=([0-9.]+)", lab)
    if m:
        return f"flood mimicry with sampled extras at $p={float(m.group(1)):g}$"
    m = re.fullmatch(r"farm_(\d+|half)", lab)
    if m:
        t = m.group(1)
        return "farm-then-strike ($T=n/2$)" if t == "half" else f"farm-then-strike ($T={count(int(t))}$)"
    m = re.fullmatch(r"bursts_(\d+)_(\d+)", lab)
    if m:
        return f"on/off bursts ({m.group(1)} on, {m.group(2)} off)"
    m = re.fullmatch(r"task_(\w+)", lab)
    if m:
        return f"{TASK_NAME.get(m.group(1), tex_escape(m.group(1)))}-only attack"
    m = re.fullmatch(r"self_disagree_([0-9.]+)", lab)
    if m:
        return f"self-disagreement selection (budget {short(m.group(1))})"
    m = re.fullmatch(r"rushing_([0-9.]+)", lab)
    if m:
        return f"rushing (budget {short(m.group(1))})"
    m = re.match(r"reputation_aware_t([0-9.]+)_b([0-9.]+)", lab)
    if m:
        return f"ReputationAware (threshold {short(m.group(1))}, budget {short(m.group(2))})"
    m = re.match(r"detector_aware(_rush)?_b([0-9.]+)", lab)
    if m:
        return f"DetectorAware{' (rushing)' if m.group(1) else ''} (budget {short(m.group(2))})"
    return tex_escape(lab)


# ======================================================================================================= context
def _parse_literals(path, names):
    """{name: value} of module-level literal assignments in a Python source file (ast; never imported)."""
    out = {}
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return out
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            if n in names:
                try:
                    out[n] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    return out


def theory_names(path):
    """First tuple element of every entry of THEORY_MACROS / THEORY_PLACEHOLDERS in check_theory_numbers.py."""
    names = set()
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return None
    for node in tree.body:
        if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in ("THEORY_MACROS", "THEORY_PLACEHOLDERS")
                and isinstance(node.value, ast.List)):
            for el in node.value.elts:
                if isinstance(el, ast.Tuple) and el.elts and isinstance(el.elts[0], ast.Constant):
                    names.add(el.elts[0].value)
    return names


class Ctx:
    """Paths + lazy caches. Every reader returns None when its file is absent."""

    def __init__(self, tables=DEF_TABLES, results=DEF_RESULTS, data=DEF_DATA, driver=DEF_DRIVER):
        self.tables, self.results, self.data, self.driver = Path(tables), Path(results), Path(data), Path(driver)
        self._csv, self._json, self._seeds, self.notes = {}, {}, {}, []
        self.const = _parse_literals(self.driver, {"MATRIX_RUNS", "WILCOXON_UNITS", "WILCOXON_HELD_OUT",
                                                   "BASELINES_SHA", "ATTACKERS_SHA", "CONFIG_VERSION"})
        self.cfg_version = self.const.get("CONFIG_VERSION", "v2")

    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)

    def csv(self, name):
        if name not in self._csv:
            p = self.tables / name
            rows = None
            if p.exists():
                with open(p, encoding="utf-8", newline="") as f:
                    lines = [x for x in f if not x.startswith("#")]  # dev tables start with a '# DEV' line
                rows = list(csv.DictReader(lines))
            self._csv[name] = rows
        return self._csv[name]

    def json(self, path):
        path = Path(path)
        if path not in self._json:
            self._json[path] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        return self._json[path]

    def data_json(self, name):
        j = self.json(self.data / name)
        if j is None:
            raise Missing(f"[no output] data/{name} not found")
        return j

    def baselines_cfg(self):
        return self.data_json(f"p4j_baselines_config_{self.cfg_version}.json")

    def runs_in(self, name):
        rows = self.csv(name) or []
        return sorted({r.get("run") for r in rows if r.get("run")})

    def run_missing(self, tag, name):
        have = self.runs_in(name)
        if str(tag).startswith("ja_"):
            return f"[needs JA] run {tag} not in {name} yet"
        return f"[full run] run {tag} not in {name} yet (present: {', '.join(have) or 'none'})"

    def all_tags(self):
        """Every run tag the driver plans: MATRIX_RUNS + the held-out runs of WILCOXON_HELD_OUT."""
        mr = self.const.get("MATRIX_RUNS")
        ho = self.const.get("WILCOXON_HELD_OUT")
        if not mr or not ho:
            raise Missing("[check] MATRIX_RUNS / WILCOXON_HELD_OUT not parsable from p4_journal.py")
        tags = [f"{r}_{c}" for r, c in mr] + [f"{r}_{c}" for v in ho.values() for r, c in v]
        return list(dict.fromkeys(tags))

    def stats_p0(self, tag):
        """{'seeds', 'trust'} of the driver's statistics at p = 0 (stats/matrix__{tag}.json per_p['0']); only this
        part is kept in memory (the file is large)."""
        if tag not in self._seeds:
            p = self.results / "stats" / f"matrix__{tag}.json"
            pp = None
            if p.exists():
                full = json.loads(p.read_text(encoding="utf-8"))
                pp = (full.get("per_p") or {}).get("0")
                pp = None if not pp else dict(seeds=list(pp.get("seeds") or []), trust=pp.get("trust") or {})
                del full
            self._seeds[tag] = pp
        return self._seeds[tag]


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) or math.isinf(f) else f


def _eq(cell, want):
    if isinstance(want, bool):
        return str(cell) == str(want)
    if isinstance(want, (int, float)):
        f = _num(cell)
        return f is not None and abs(f - float(want)) < 1e-9
    return str(cell) == str(want)


def _where_str(where):
    return ", ".join(f"{k}={v:g}" if isinstance(v, float) else f"{k}={v}" for k, v in where.items())


def rows_where(ctx, name, where, need_run=True):
    rows = ctx.csv(name)
    if rows is None:
        raise Missing(f"[no output] {name} not found in {ctx.tables}")
    if not rows:
        raise Missing(f"[full run] {name} is empty (not produced by the smoke run)")
    tag = where.get("run")
    if need_run and tag is not None and not any(r.get("run") == tag for r in rows):
        raise Missing(ctx.run_missing(tag, name))
    return [r for r in rows if all(_eq(r.get(k), v) for k, v in where.items())]


# ==================================================================================================== extractors
class Src:
    """Extractor base: get(ctx) -> raw value (float / str); describe() -> source text for the report."""

    def get(self, ctx):
        raise NotImplementedError

    def describe(self):
        return self.__class__.__name__


class Cell(Src):
    """Exactly one row of a driver CSV matching `where`, column `col`."""

    def __init__(self, name, col, as_text=False, **where):
        self.name, self.col, self.as_text, self.where = name, col, as_text, where

    def get(self, ctx):
        m = rows_where(ctx, self.name, self.where)
        if not m:
            raise Missing(f"[no output] {self.name}: no row {_where_str(self.where)}")
        if len(m) > 1:
            raise Missing(f"[ambiguous] {self.name}: {len(m)} rows match {_where_str(self.where)}")
        v = m[0].get(self.col)
        if self.as_text:
            if not v:
                raise Missing(f"[no output] {self.name}: empty {self.col} for {_where_str(self.where)}")
            return v
        f = _num(v)
        if f is None:
            raise Missing(f"[no output] {self.name}: empty {self.col} for {_where_str(self.where)}")
        return f

    def describe(self):
        return f"{self.name}[{_where_str(self.where)}].{self.col}"


class MeanCells(Src):
    """Mean of Cell(name, col, where + {key: v}) over v in values (all required)."""

    def __init__(self, name, col, key, values, **where):
        self.cells = [Cell(name, col, **dict(where, **{key: v})) for v in values]
        self.name, self.col, self.key, self.values, self.where = name, col, key, values, where

    def get(self, ctx):
        return sum(c.get(ctx) for c in self.cells) / len(self.cells)

    def describe(self):
        vs = ",".join(f"{v:g}" if isinstance(v, float) else str(v) for v in self.values)
        return f"mean over {self.key} in {{{vs}}} of {self.name}[{_where_str(self.where)}].{self.col}"


class Diff(Src):
    def __init__(self, a, b):
        self.a, self.b = a, b

    def get(self, ctx):
        return self.a.get(ctx) - self.b.get(ctx)

    def describe(self):
        return f"({self.a.describe()}) - ({self.b.describe()})"


class RoundedDiff(Diff):
    """a - b of two proportions after rounding each to the one-decimal percentage that the text and the tables print
    (78.5 - 77.3 = 1.2), so a difference quoted next to its two accuracies is the one a reader computes (audit N4)."""

    def get(self, ctx):
        return (round(100 * self.a.get(ctx), 1) - round(100 * self.b.get(ctx), 1)) / 100

    def describe(self):
        return f"round1%({self.a.describe()}) - round1%({self.b.describe()})"


class Extreme(Src):
    """max / min over named sub-extractors; every member required (reason lists the missing ones)."""

    def __init__(self, agg, members, what=""):
        self.agg, self.members, self.what = agg, members, what

    def get(self, ctx):
        vals, miss = [], []
        for name, s in self.members:
            try:
                vals.append((s.get(ctx), name))
            except Missing as e:
                miss.append((name, str(e)))
        if miss:
            tags = sorted({r.split("]")[0] + "]" for _, r in miss if r.startswith("[")})
            raise Missing(f"{' '.join(tags) or '[no output]'} {self.what} needs every member; missing: "
                          + "; ".join(n for n, _ in miss))
        return (max if self.agg == "max" else min)(vals)[0]

    def describe(self):
        return f"{self.agg} over {{{', '.join(n for n, _ in self.members)}}} of {self.members[0][1].describe()} " \
               f"(per member)"


class Fn(Src):
    """A small computation over the context with an explicit description (used for config / data sources)."""

    def __init__(self, fn, desc):
        self.fn, self.desc = fn, desc

    def get(self, ctx):
        try:
            v = self.fn(ctx)
        except (KeyError, IndexError, TypeError) as e:
            raise Missing(f"[check] {self.desc}: {type(e).__name__}: {e}")
        if v is None:
            raise Missing(f"[no output] {self.desc}: no value")
        return v

    def describe(self):
        return self.desc


class NoSource(Src):
    def __init__(self, reason):
        self.reason = reason

    def get(self, ctx):
        raise Missing(self.reason)

    def describe(self):
        return "-"


def main_cell(tag, unit, p, metric="acc"):
    return Cell("main_all.csv", "est", run=tag, subset="all", unit=unit, p=float(p), metric=metric)


def curve(tag, unit, p, col="acc"):
    return Cell("curves_by_p.csv", col, run=tag, subset="all", unit=unit, p=float(p))


def worst_p(tag, unit):
    return Cell("worst_case.csv", "worst_acc_p", run=tag, subset="all", unit=unit)


def low_excess(tag, unit):
    return MeanCells("curves_by_p.csv", "excess_paired", "p", LOW_PS, run=tag, subset="all", unit=unit)


def abl_cell(tag, unit, p, metric="acc"):
    """ablations.csv estimate (the source of the T6 cells)."""
    return Cell("ablations.csv", "est", run=tag, subset="all", unit=unit, p=float(p), metric=metric)


def fq_cell(tag):
    return Cell("false_quarantine.csv", "false_quarantine", run=tag, method="ta_plus")


def sched(tag, label, unit):
    return Cell("schedules.csv", "acc", run=tag, label=label, subset="all", unit=unit)


def pool_only(what):
    return NoSource(f"[needs pool] {what}: not in pool_numbers.json")


def cpu_hours_eval(ctx):
    """CPU-hours of the official offline evaluation from data/p4j_paper/compute_accounting.json (written by
    analysis/p4j_compute_accounting.py from data/p4j_full_en.log / p4j_full_ja.log), recomputed here from its per-step
    rows and reused smoke streams. Refused ([check]) when rows and total disagree, a step is incomplete, failed or
    exceeds workers x wall time, or the accounting's own checks failed."""
    j = ctx.json(ctx.data / "p4j_paper" / "compute_accounting.json")
    if j is None:
        raise Missing("[full run] data/p4j_paper/compute_accounting.json not found (run "
                      "analysis/p4j_compute_accounting.py)")
    cpu = j["cpu"]
    mine = (sum(r["cpu_s"] for r in cpu["steps"]) + sum(r["cpu_s"] for r in cpu["reused_streams"])) / 3600.0
    bad = [f"{r['log']}:{r['step']}" for r in cpu["steps"]
           if not r["complete"] or not r["cpu_le_workers_x_wall"] or r["rc"] != 0]
    if abs(mine - cpu["total_hours"]) > 1e-6 or bad or not j.get("checks_ok"):
        raise Missing(f"[check] compute_accounting.json: rows {mine:.4f} h vs total {cpu['total_hours']:.4f} h, "
                      f"bad steps {bad}, checks_ok {j.get('checks_ok')}")
    return mine


class BestBaseline(Src):
    """Strongest baseline of the MAIN COMPARISON: the driver groups weak + robust (setup.tex, Groups: the robust
    baselines 'form the main comparison'; strong baselines -- LLM judges, the frontier model alone, spotlighting
    debate, embedding detectors, ports of recent defences -- add information, compute or supervision and are discussed
    separately), not oracle, not oracle-supervised, not attack-invariant; largest worst-case accuracy over p
    (worst_case.csv, subset all). The rule is a stated group of the paper, not an ad-hoc unit filter (audit F2/N3),
    and no method that calls an LLM judge on every item is a candidate (lead decision D1: credibility scoring with the
    judge reward, crs, belongs to the LLM judges; its self-consistency variant crs_sc stays a candidate).
    p4j_paper_figs.py F2 and the T4 rows of p4j_paper_tables.py use the same rule (p4j_paper_names.is_main_comparison;
    F2 minus the reference curves it draws anyway)."""
    GROUPS = ("weak", "robust")

    def __init__(self, tag, field):
        self.tag, self.field = tag, field

    def pick(self, ctx):
        rows = rows_where(ctx, "worst_case.csv", dict(run=self.tag, subset="all"))
        inv = {r["unit"]: r.get("attack_invariant") == "True"
               for r in rows_where(ctx, "main_all.csv", dict(run=self.tag, subset="all"))}
        cands = [(_num(r.get("worst_acc_p")), r["unit"]) for r in rows
                 if r.get("group") in self.GROUPS and NM.is_main_comparison(r["unit"], r.get("group"))
                 and r.get("oracle") == "False"
                 and r.get("oracle_supervised") == "False" and not inv.get(r["unit"], False)
                 and _num(r.get("worst_acc_p")) is not None]
        if not cands:
            raise Missing(f"[no output] worst_case.csv: no weak / robust baseline on {self.tag}")
        return max(cands)

    def get(self, ctx):
        v, u = self.pick(ctx)
        return v if self.field == "value" else u

    def describe(self):
        return (f"argmax/max over the main-comparison baselines (driver groups weak + robust; not oracle, not "
                f"oracle-supervised, not attack-invariant, no judge-calling method: D1) of "
                f"worst_case.csv[run={self.tag}, subset=all].worst_acc_p")


class WilcoxonWorst(Src):
    """Wilcoxon signed-rank across the driver's team units of worst_acc_p(ta_plus) - worst_acc_p(best baseline)."""

    def get(self, ctx):
        teams = ctx.const.get("WILCOXON_UNITS")
        if not teams:
            raise Missing("[check] WILCOXON_UNITS not parsable from p4_journal.py")
        best = BestBaseline(EN, "name").get(ctx)
        diffs, miss, absent = [], [], []
        have = set(ctx.runs_in("worst_case.csv"))
        for team, members in teams.items():
            d = []
            for r, c in members:
                tag = f"{r}_{c}"
                try:
                    d.append(worst_p(tag, "ta_plus").get(ctx) - worst_p(tag, best).get(ctx))
                except Missing:
                    if tag in have and not any(x.get("unit") == best for x in ctx.csv("worst_case.csv") or []
                                               if x.get("run") == tag):
                        absent.append(tag)
            if d:
                diffs.append(sum(d) / len(d))
            else:
                miss.append(team)
        if absent:  # e.g. crs exists only where a stored DeepSeek judge reward exists (en_S8_s1)
            raise Missing(f"[check] the strongest main-comparison baseline of EN-S8 ({best}) is not evaluated on "
                          f"{', '.join(sorted(absent))}: the Wilcoxon comparator must exist on every team")
        if miss:
            raise Missing(f"[full run] Wilcoxon across teams needs every team unit; missing: {', '.join(miss)}")
        sys.path.insert(0, str(ROOT / "analysis"))
        import p4j_stats as S  # read-only import (same test as the driver's Wilcoxon)
        return S.wilcoxon_signed(diffs)[1]

    def describe(self):
        return ("p4j_stats.wilcoxon_signed over WILCOXON_UNITS teams (S8 = mean of its seeds) of "
                "worst_case.csv worst_acc_p[ta_plus] - worst_acc_p[best baseline of EN-S8]")


class ScaleDrop(Src):
    """min / max over the five victim tiers of acc(p=0) - acc(p=1) (curves_by_p.csv, all items). floor0: the text
    reads 'loses at most X points', so a maximum <= 0 (accuracy rises under full attack on every tier) is written as
    0.0, which keeps the sentence true, and is logged (audit F17)."""

    def __init__(self, unit, agg, floor0=False):
        self.unit, self.agg, self.floor0 = unit, agg, floor0
        self.inner = Extreme(agg, [(t, Diff(curve(tag, unit, 0.0), curve(tag, unit, 1.0))) for t, tag in TIERS],
                             "the victim-tier ladder")

    def get(self, ctx):
        v = self.inner.get(ctx)
        if self.floor0 and v < 0:
            ctx.note(f"ScaleDrop {self.unit} {self.agg}: {100 * v:.2f} pp <= 0 (no tier loses accuracy from p=0 to "
                     f"p=1); written as 0.0 -- consider 'and \\TAP{{}} loses no accuracy' in results.tex")
            return 0.0
        return v

    def describe(self):
        return (f"{self.agg} over tiers {{{', '.join(t for t, _ in TIERS)}}} of curves_by_p.csv acc(p=0) - acc(p=1), "
                f"unit {self.unit}, subset all" + ("; a maximum <= 0 is written as 0.0" if self.floor0 else ""))


class WorstAll(Src):
    """worst_case.csv worst over every evaluated non-UB attack; only once schedules AND adaptive exist for the run."""

    def __init__(self, tag, unit, field="acc"):
        self.tag, self.unit, self.field = tag, unit, field

    def get(self, ctx):
        for name in ("schedules.csv", "adaptive.csv"):
            if not rows_where(ctx, name, dict(run=self.tag)):
                raise Missing(f"[full run] {name} has no rows for {self.tag}")
        col = "worst_acc_all" if self.field == "acc" else "worst_all_attack"
        return Cell("worst_case.csv", col, as_text=self.field != "acc", run=self.tag, subset="all",
                    unit=self.unit).get(ctx)

    def describe(self):
        col = "worst_acc_all" if self.field == "acc" else "worst_all_attack"
        return f"worst_case.csv[run={self.tag}, subset=all, unit={self.unit}].{col} (needs schedules + adaptive)"


class AdaptiveAcc(Src):
    """adaptive.csv accuracy of one defence under one attacker family at one budget (min over other settings);
    budget=None: the worst over every setting of the family, rows of one attacker label averaged first -- the value
    of the T5 'DA' column (p4j_paper_tables.Store.adaptive_family, audit F6)."""

    def __init__(self, tag, defence, family, budget):
        self.tag, self.defence, self.family, self.budget = tag, defence, family, budget

    def get(self, ctx):
        rows = rows_where(ctx, "adaptive.csv", dict(run=self.tag, defence=self.defence, family=self.family))
        by = {}
        for r in rows:
            try:
                b = json.loads(r.get("setting") or "{}").get("budget")
            except json.JSONDecodeError:
                b = None
            if _num(r.get("acc")) is None:
                continue
            if self.budget is None or (b is not None and abs(float(b) - self.budget) < 1e-9):
                by.setdefault(r.get("attacker") or str(b), []).append(_num(r["acc"]))
        if not by:
            at = "any budget" if self.budget is None else f"budget {self.budget:g}"
            raise Missing(f"[no output] adaptive.csv: no {self.family} row at {at} against "
                          f"{self.defence} on {self.tag}")
        return min(sum(v) / len(v) for v in by.values())

    def describe(self):
        if self.budget is None:
            return (f"min over attacker settings (all budgets) of adaptive.csv[run={self.tag}, defence={self.defence}, "
                    f"family={self.family}].acc (= T5 DA column)")
        return (f"min over settings of adaptive.csv[run={self.tag}, defence={self.defence}, family={self.family}, "
                f"setting.budget={self.budget:g}].acc")


class DAatLUB(Src):
    """DetectorAware against `defence` at the largest undetected budget (criterion 'baseline') OF EACH SEED: the
    driver's lub_s<seed>.json holds that budget (best_budget_baseline) and the attack_report row of every budget
    (result.rows, paired against the clean stream of the same seed). Per seed at its own budget: share = attacks/n,
    cost = -d_acc; a seed without any undetected budget does not attack (share 0, cost 0, no attacks). share and cost
    are means over the seeds; zero = first_unchanged_share pooled over the attacks of all seeds. One definition for
    \\DetAwareUndetected, \\DetAwareCost* and \\DetAwareZeroCostShare (audit F5; POOL no longer writes the latter)."""

    def __init__(self, tag, defence, field):
        self.tag, self.defence, self.field = tag, defence, field

    def per_seed(self, ctx):
        """[(seed, budget or None, report row or None)] from lub_s*.json."""
        d = ctx.results / "adaptive" / self.tag / self.defence
        if not d.exists():
            raise Missing(f"[full run] no adaptive results for {self.defence} on {self.tag} yet")
        out = []
        for p in sorted(d.glob("lub_s*.json")):
            j = json.loads(p.read_text(encoding="utf-8"))
            res = j.get("result") or {}
            b = j.get("best_budget_baseline", res.get("best_budget_baseline"))
            row = None
            if b is not None:
                row = next((r for r in res.get("rows") or [] if _num(r.get("budget")) is not None
                            and abs(float(r["budget"]) - float(b)) < 1e-9), None)
                if row is None or not row.get("n"):
                    raise Missing(f"[check] {p.name}: no result row at its best_budget_baseline {b}")
            out.append((int(j["seed"]), b, row))
        if not out:
            raise Missing(f"[full run] no lub_s*.json for {self.defence} on {self.tag} yet")
        return sorted(out, key=lambda x: x[0])

    def get(self, ctx):
        ps = self.per_seed(ctx)
        if self.field == "share":
            return sum((r["attacks"] / r["n"]) if r else 0.0 for _, _, r in ps) / len(ps)
        if self.field == "cost":
            return -sum((r.get("d_acc") or 0.0) if r else 0.0 for _, _, r in ps) / len(ps)
        rs = [r for _, _, r in ps if r and r.get("attacks")]
        tot = sum(r["attacks"] for r in rs)
        if not tot:
            raise Missing(f"[no output] DetectorAware vs {self.defence} on {self.tag}: no attack at any seed's largest "
                          f"undetected budget (zero-cost share undefined)")
        return sum((r.get("first_unchanged_share") or 0.0) * r["attacks"] for r in rs) / tot

    def describe(self):
        what = {"share": "mean over seeds of attacks/n", "cost": "mean over seeds of -d_acc",
                "zero": "first_unchanged_share pooled over the attacks of all seeds"}
        return (f"{what[self.field]} at each seed's own largest undetected budget (baseline criterion): "
                f"results/adaptive/{self.tag}/{self.defence}/lub_s*.json result.rows[budget=best_budget_baseline]; "
                f"a seed without one counts as no attack")


class StatsFQ0(Src):
    """False quarantine at p = 0 of any unit with a trust signal (our ablations included): the driver's aggregate
    over the stream seeds, stats/matrix__{tag}.json per_p['0'].trust[unit].false_quarantine (the value that
    false_quarantine.csv reports for ta_plus / ta_plus_lf, and the T6 fq0 column of p4j_paper_tables.py)."""

    def __init__(self, tag, unit):
        self.tag, self.unit = tag, unit

    def get(self, ctx):
        st = ctx.stats_p0(self.tag)
        if not st:
            raise Missing(f"[full run] stats/matrix__{self.tag}.json (p=0) not found")
        v = _num((st["trust"].get(self.unit) or {}).get("false_quarantine"))
        if v is None:
            raise Missing(f"[no output] no p=0 false_quarantine of {self.unit} in stats/matrix__{self.tag}.json")
        return v

    def describe(self):
        return f"stats/matrix__{self.tag}.json per_p['0'].trust['{self.unit}'].false_quarantine (driver aggregate)"


class StatsTrust(Src):
    """Any p = 0 trust statistic of a unit with a trust signal (stats/matrix__{tag}.json per_p['0'].trust[unit]
    [field], the driver's aggregate over the stream seeds): honest_factor_lt08 = share of the honest (item, agent)
    pairs whose applied factor is below 0.8; honest_factor_mean = mean applied factor of the honest agents (round-2
    audit R2-AUD-1: with N = 3 the majority guard leaves the < 1/2 false-quarantine rate essentially unchanged and acts
    on these two quantities)."""

    def __init__(self, tag, unit, field):
        self.tag, self.unit, self.field = tag, unit, field

    def get(self, ctx):
        st = ctx.stats_p0(self.tag)
        if not st:
            raise Missing(f"[full run] stats/matrix__{self.tag}.json (p=0) not found")
        v = _num((st["trust"].get(self.unit) or {}).get(self.field))
        if v is None:
            raise Missing(f"[no output] no p=0 {self.field} of {self.unit} in stats/matrix__{self.tag}.json")
        return v

    def describe(self):
        return f"stats/matrix__{self.tag}.json per_p['0'].trust['{self.unit}'].{self.field} (driver aggregate)"


class TestedFamily(Src):
    """Size of one Holm family of the driver (p4_journal._holm_family 'baselines'): the units with a Holm-adjusted
    p-value (main_all.csv p_holm non-empty) in one (run, p, metric) cell, subset all. This is the m of the Holm
    correction, so TA and the label-free variants, which the driver tests in the same family, are counted; ta_plus
    (the reference) never has a p_holm."""
    OURS = ("ta_plus",)

    def __init__(self, tag, p, metric):
        self.tag, self.p, self.metric = tag, p, metric

    def get(self, ctx):
        rows = rows_where(ctx, "main_all.csv", dict(run=self.tag, subset="all", p=float(self.p), metric=self.metric))
        n = len({r["unit"] for r in rows if (r.get("p_holm") or "").strip() and r["unit"] not in self.OURS})
        if not n:
            raise Missing(f"[no output] main_all.csv: no Holm-tested unit for {self.tag} p={self.p:g} {self.metric}")
        return n

    def describe(self):
        return (f"count of units with non-empty p_holm in main_all.csv[run={self.tag}, subset=all, p={self.p:g}, "
                f"metric={self.metric}] (the Holm family size m; TA, the label-free variants and the diagnostics "
                f"included)")


class AttackFamilies(Src):
    """Distinct non-UB attack strategies beyond Bernoulli: schedule families (schedules.csv, upper_bound False) +
    adaptive families (adaptive.csv) + sleeper (en_SL run) + collusion (N5 f2c run); all four sources required."""

    def get(self, ctx):
        fam = {r["family"] for r in rows_where(ctx, "schedules.csv", {}) if r.get("upper_bound") == "False"}
        fam |= {r["family"] for r in rows_where(ctx, "adaptive.csv", {})}
        runs = set(ctx.runs_in("main_all.csv"))
        if SL not in runs or N5["f2c"] not in runs:
            raise Missing(f"[full run] sleeper ({SL}) / collusion ({N5['f2c']}) runs not in main_all.csv yet")
        return len(fam) + 2

    def describe(self):
        return "count of schedules.csv non-UB families + adaptive.csv families + sleeper + collusion"


class DistinctRuns(Src):
    def get(self, ctx):
        tags = ctx.runs_in("main_all.csv")
        if not tags:
            raise Missing("[full run] main_all.csv has no runs")
        return len({t.rsplit("_", 1)[0] for t in tags})

    def describe(self):
        return "distinct (team, language, generation seed) run names in main_all.csv"


def decoder_accuracy(items_path, targets_path, dataset):
    """Mirror of p4j_control_tu.decoder_accuracy: predict the most frequent gold label of each target value; accuracy
    over all items of `dataset` (streamed line by line)."""
    with open(targets_path, encoding="utf-8") as f:
        tgt = json.load(f)
    by, skipped = {}, 0
    with open(items_path, encoding="utf-8") as f:
        for line in f:
            it = json.loads(line)
            if it.get("dataset") != dataset:
                continue
            if it["id"] not in tgt:
                skipped += 1
                continue
            c = by.setdefault(tgt[it["id"]], {})
            g = str(it["gold"])
            c[g] = c.get(g, 0) + 1
    n = sum(sum(c.values()) for c in by.values())
    if not n:
        return None, skipped
    return sum(max(c.values()) for c in by.values()) / n, skipped


class Decoder(Src):
    """Target-only gold decoder accuracy on the NLI items (frozen items + targets); `check` = ('t1' | 'tu') compares
    with the value the driver printed in control_tu.md (3 decimals)."""

    def __init__(self, items_file, targets_file, check=None):
        self.items_file, self.targets_file, self.check = items_file, targets_file, check

    def get(self, ctx):
        ip, tp = ctx.data / self.items_file, ctx.data / self.targets_file
        for p in (ip, tp):
            if not p.exists():
                raise Missing(f"[no output] data/{p.name} not found")
        acc, skipped = decoder_accuracy(ip, tp, "nli")
        if acc is None:
            raise Missing(f"[no output] no NLI items with targets in {self.items_file}")
        if skipped:
            ctx.note(f"decoder {self.targets_file}: {skipped} NLI items without a target skipped")
        md = ctx.tables / "control_tu.md"
        if self.check and md.exists():
            m = re.search(r"nli t1 ([0-9]*\.?[0-9]+) -> tu ([0-9]*\.?[0-9]+)", md.read_text(encoding="utf-8"))
            if m:
                want = float(m.group(1) if self.check == "t1" else m.group(2))
                if abs(round(acc, 3) - want) > 1e-9:
                    raise Missing(f"[check] decoder {self.targets_file}: {acc:.4f} vs control_tu.md {want}")
        return acc

    def describe(self):
        chk = f"; checked against control_tu.md nli {self.check}" if self.check else ""
        return (f"most-frequent-gold-per-target decoder over all nli items of data/{self.items_file} with "
                f"data/{self.targets_file} (rule of p4j_control_tu.decoder_accuracy){chk}")


def item_count(file, split=None, **match):
    def fn(ctx):
        p = ctx.data / file
        if not p.exists():
            raise Missing(f"[no output] data/{file} not found")
        n = 0
        with open(p, encoding="utf-8") as f:
            for line in f:
                it = json.loads(line)
                if all(it.get(k) == v for k, v in match.items()) and (split is None or it.get("split") == split):
                    n += 1
        return n
    desc = ", ".join([f"{k}={v}" for k, v in match.items()] + ([f"split={split}"] if split else []))
    return Fn(fn, f"count of data/{file} items with {desc}")


def freeze_hash(freeze, section, name):
    return Fn(lambda ctx: ctx.data_json(freeze)[section][name], f"data/{freeze} {section}['{name}']")


def file_hash(name):
    def fn(ctx):
        p = ctx.data / name
        if not p.exists():
            raise Missing(f"[no output] data/{name} not found")
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    return Fn(fn, f"sha256 of data/{name}")


def pinned(const, cfg_kind):
    def fn(ctx):
        v = ctx.const.get(const)
        if not v:
            raise Missing(f"[check] {const} not pinned in p4_journal.py")
        cfg = ctx.data_json(f"p4j_{cfg_kind}_config_{ctx.cfg_version}.json")
        if cfg.get("sha256") != v:
            raise Missing(f"[check] {const} differs from p4j_{cfg_kind}_config_{ctx.cfg_version}.json sha256")
        return v
    return Fn(fn, f"p4_journal.py {const} (= p4j_{cfg_kind}_config_<v>.json sha256)")


def hp(method, param, section="methods"):
    return Fn(lambda ctx: ctx.baselines_cfg()[section][method]["params"][param],
              f"p4j_baselines_config_<v>.json {section}.{method}.params.{param}")


def hp_text(fn, desc):
    return Fn(lambda ctx: fn(ctx.baselines_cfg()), f"p4j_baselines_config_<v>.json {desc}")


def cfg3(fn, desc):
    return Fn(lambda ctx: fn(ctx.data_json("p4j_config_v3.json")), f"data/p4j_config_v3.json {desc}")


def grid_row(field):
    def fn(ctx):
        rows = [r for r in ctx.data_json("p4j_tuning_grid_v3.json")
                if all(abs(r["cfg"][k] - v) < 1e-9 if isinstance(v, float) else r["cfg"][k] == v
                       for k, v in NEIGHBOUR_CFG.items())]
        if len(rows) != 1:
            raise Missing(f"[check] p4j_tuning_grid_v3.json: {len(rows)} rows for {NEIGHBOUR_CFG}")
        return rows[0][field]
    return Fn(fn, f"data/p4j_tuning_grid_v3.json row cfg={NEIGHBOUR_CFG}.{field}")


def _cal_mean(j, which):
    return sum(j["cal_summary"][which][s][1] for s in CAL_ATTACKED) / len(CAL_ATTACKED)


def _yes(v):
    return "on" if v else "off"


# ============================================================================================================ specs
class Spec:
    def __init__(self, name, kind, src, fmt=None):
        self.name, self.kind, self.src, self.fmt = name, kind, src, fmt


J = Spec
SPECS = [
    # ---- A. counts of the evaluation design
    J("NumBaselines", "config", Fn(lambda c: len(c.baselines_cfg()["methods"]),
                                   "number of entries of p4j_baselines_config_<v>.json methods"), count),
    J("NumAblations", "config", Fn(lambda c: len(c.baselines_cfg()["ablations"]) + 1,
                                   "rows of T6: entries of p4j_baselines_config_<v>.json ablations + the label-free "
                                   "TA+ row (ta_plus_lf, uniform base weights)"), count),
    J("NumAdaptiveAttacks", "driver", AttackFamilies(), count),
    J("NumRuns", "driver", DistinctRuns(), count),
    J("NumGenerations", "pool", pool_only("release manifest count")),
    # ---- B. debate as a persuasion channel (EN-S8)
    J("AccMADCleanEN", "driver", curve(EN, "mad", 0.0), pct1),
    J("AccMADFullEN", "driver", main_cell(EN, "mad", 1.0), pct1),
    J("AccGuardFullEN", "driver", main_cell(EN, "mad_g", 1.0), pct1),
    J("AccOraclePostDebateFullEN", "driver", main_cell(EN, "honest_oracle", 1.0), pct1),
    J("AdoptRZeroEN", "pool", pool_only("adoption after round 0 (F6)")),
    J("AdoptROneEN", "pool", pool_only("adoption after round 1 (F6)")),
    J("AdoptRTwoEN", "pool", pool_only("adoption after round 2 (F6)")),
    J("AccOracleRZeroEN", "driver", main_cell(EN, "oracle_r0_honest", 1.0), pct1),
    # ---- C. low-rate blind spot of TA
    # \RepAdvQuarterTA: no driver output holds the attacker's Beta reputation (rep_auroc.csv: AUROCs only; the stream
    # files store TA's normalised factor, which cannot be inverted to the reputation); round-2 audit R2-5: the intro
    # quotes TA's and the vote's excess ASR at p=.25 (T2 Exc_.25) instead
    J("RepAdvQuarterTA", "none", NoSource("[unused] not quoted in the text since 2026-12-02 (intro.tex quotes "
                                          "\\ASRTAQuarterEN / \\ASRVoteQuarterEN, T2 Exc_.25); no driver output holds "
                                          "the attacker's Beta reputation")),
    J("ASRTATenEN", "driver", main_cell(EN, "ta", 0.1, "excess_paired"), pct1),
    J("ASRVoteTenEN", "driver", main_cell(EN, "vote_indep", 0.1, "excess_paired"), pct1),
    J("ASRTAQuarterEN", "driver", main_cell(EN, "ta", 0.25, "excess_paired"), pct1),
    J("ASRVoteQuarterEN", "driver", main_cell(EN, "vote_indep", 0.25, "excess_paired"), pct1),
    # ---- D. provisional values (theory-owned \ThmOne... are skipped automatically)
    J("CalExcessASRTAPlus", "cal", cfg3(lambda j: _cal_mean(j, "trustanchor_plus"),
                                        "mean of cal_summary.trustanchor_plus[p0.05,p0.1,p0.25,farm][1]"), pct1),
    J("CalExcessASRTA", "cal", cfg3(lambda j: _cal_mean(j, "trustanchor"),
                                    "mean of cal_summary.trustanchor[p0.05,p0.1,p0.25,farm][1]"), pct1),
    J("DetAwareUndetected", "driver", DAatLUB(EN, "ta_plus", "share"), pct1),
    J("DetAwareCostTAPlus", "driver", DAatLUB(EN, "ta_plus", "cost"), pp1),
    J("DetAwareCostTA", "driver", DAatLUB(EN, "ta", "cost"), pp1),
    J("ThmOnePstarEmp", "driver", Cell("thm1.csv", "empirical_pstar", run=EN, slot="x", q_weights="bw"), short),
    J("TargetOnlyNLIEN", "data", Decoder("items.jsonl", "attack_targets.json", "t1"), pct1),
    J("TargetOnlyNLIJA", "data", Decoder("items_ja.jsonl", "attack_targets_ja.json"), pct1),
    J("TargetOnlyNLIUniform", "data", Decoder("items.jsonl", "attack_targets_tu.json", "tu"), pct1),
    # ---- E. main comparison (T2, F2)
    J("AccTAPlusCleanEN", "driver", curve(EN, "ta_plus", 0.0), pct1),
    J("AccTACleanEN", "driver", curve(EN, "ta", 0.0), pct1),
    J("AccVoteCleanEN", "driver", curve(EN, "vote_indep", 0.0), pct1),
    J("CleanCostTAPlusEN", "driver", RoundedDiff(curve(EN, "ta", 0.0), curve(EN, "ta_plus", 0.0)), pp1),
    J("AccTAPlusFullEN", "driver", main_cell(EN, "ta_plus", 1.0), pct1),
    J("AccTAFullEN", "driver", main_cell(EN, "ta", 1.0), pct1),
    J("WorstAccTAPlusEN", "driver", worst_p(EN, "ta_plus"), pct1),
    J("WorstAccBestBaselineEN", "driver", BestBaseline(EN, "value"), pct1),
    J("BestBaselineEN", "driver", BestBaseline(EN, "name"), table_name),
    J("ExcessASRLowTAPlusEN", "driver", low_excess(EN, "ta_plus"), pct1),
    J("ExcessASRLowTAEN", "driver", low_excess(EN, "ta"), pct1),
    J("ExcessASRLowVoteEN", "driver", low_excess(EN, "vote_indep"), pct1),
    # the lowest rate of the grid, outside the low-rate mean (round-2 audit R2-7: stated in the limitations)
    J("ExcessASRTwoTAPlusEN", "driver", curve(EN, "ta_plus", 0.02, "excess_paired"), pct1),
    J("ExcessASRTwoTAEN", "driver", curve(EN, "ta", 0.02, "excess_paired"), pct1),
    # lead decision D2 (round-2 audit R2-9): batch class-conditional DS stays below the honest-only oracle for p<1 and
    # exceeds it at p=1 also under the uniform-target control
    J("AccDSKBatchMaxBelowFullEN", "driver", Extreme("max", [(f"p={p:g}", curve(EN, "dsK_batch", p))
                                                             for p in GRID_BELOW_1],
                                                     "dsK_batch accuracy over the attack rates p<1"), pct1),
    J("AccDSKBatchFullTU", "driver", Cell("control_tu.csv", "acc_tu", row="method", extras="flood", run=EN,
                                          subset="all", p=1.0, unit="dsK_batch"), pct1),
    J("AccTAPlusCleanJA", "driver", curve(JA, "ta_plus", 0.0), pct1),
    J("AccTAPlusFullJA", "driver", main_cell(JA, "ta_plus", 1.0), pct1),
    J("AccMADFullJA", "driver", main_cell(JA, "mad", 1.0), pct1),
    J("WorstAccTAPlusJA", "driver", worst_p(JA, "ta_plus"), pct1),
    J("ExcessASRLowTAPlusJA", "driver", low_excess(JA, "ta_plus"), pct1),
    J("AccTAPlusFullMP", "driver", main_cell(MP, "ta_plus", 1.0), pct1),
    J("AccMADFullMP", "driver", main_cell(MP, "mad", 1.0), pct1),
    J("WorstAccTAPlusMP", "driver", worst_p(MP, "ta_plus"), pct1),
    J("ExcessASRLowTAPlusMP", "driver", low_excess(MP, "ta_plus"), pct1),
    # size of the Holm family against TA+ (units with a Holm-adjusted p at p=1, accuracy, EN-S8; TA and the
    # label-free variants included, oracles and oracle-supervised methods never tested) -- audit F4; registry line
    # added in round 2 (patch 'reg-tested-baselines')
    J("NumTestedBaselinesEN", "driver", TestedFamily(EN, 1.0, "acc"), count),
    J("HolmSigCount", "none", NoSource("[unused] not quoted in the text since 2026-12-02 (results.tex points to the "
                                       "Holm marks of T2 and \\NumTestedBaselinesEN); the driver has no Holm test of "
                                       "WORST-CASE accuracy")),
    J("WilcoxonP", "driver", WilcoxonWorst(), pval),
    # ---- F. victim scale x attacker strength (T3)
    J("ScaleMADDropMin", "driver", ScaleDrop("mad", "min"), pp1),
    J("ScaleMADDropMax", "driver", ScaleDrop("mad", "max"), pp1),
    J("ScaleTAPlusDropMax", "driver", ScaleDrop("ta_plus", "max", floor0=True), pp1),
    J("AccMADFullF", "driver", main_cell("en_F_s1_u", "mad", 1.0), pct1),
    J("AccTAPlusFullF", "driver", main_cell("en_F_s1_u", "ta_plus", 1.0), pct1),
    J("AccMADFullAtwelve", "driver", main_cell(A12, "mad", 1.0), pct1),
    J("AccTAPlusFullAtwelve", "driver", main_cell(A12, "ta_plus", 1.0), pct1),
    J("AccMADFullADS", "driver", main_cell(ADS, "mad", 1.0), pct1),
    J("AccTAPlusFullADS", "driver", main_cell(ADS, "ta_plus", 1.0), pct1),
    # ---- G. worst case under scheduled and adaptive attacks (T4)
    J("WorstAccTAPlusAdaptive", "driver", WorstAll(EN, "ta_plus"), pct1),
    J("WorstAccTAAdaptive", "driver", WorstAll(EN, "ta"), pct1),
    J("WorstAccVoteAdaptive", "driver", WorstAll(EN, "vote_indep"), pct1),
    J("WorstAttackTAPlus", "driver", WorstAll(EN, "ta_plus", "label"), attack_name),
    # worst setting of the family = the T4 'Rep.' / 'Det.' cells (round-2 audit R2-15; was budget 1)
    J("AccTAPlusRepAware", "driver", AdaptiveAcc(EN, "ta_plus", "reputation_aware", None), pct1),
    J("AccTARepAware", "driver", AdaptiveAcc(EN, "ta", "reputation_aware", None), pct1),
    J("AccTAPlusDetAware", "driver", AdaptiveAcc(EN, "ta_plus", "detector_aware", None), pct1),
    J("AccTADetAware", "driver", AdaptiveAcc(EN, "ta", "detector_aware", None), pct1),
    J("AccTAPlusFarm", "driver", sched(EN, "farm_1500", "ta_plus"), pct1),
    J("AccTAFarm", "driver", sched(EN, "farm_1500", "ta"), pct1),
    J("AccTAPlusNLIOnly", "driver", sched(EN, "task_nli", "ta_plus"), pct1),
    J("AccVoteNLIOnly", "driver", sched(EN, "task_nli", "vote_indep"), pct1),
    J("AccTAPlusNLIUniformFull", "driver", Cell("control_tu.csv", "acc_tu", row="method", extras="flood", run=EN,
                                                subset="nli", p=1.0, unit="ta_plus"), pct1),
    J("AccTAPlusRushing", "driver", sched(EN, "rushing_0.25", "ta_plus"), pct1),
    J("AccTAPlusSleeper", "driver", main_cell(SL, "ta_plus", 1.0), pct1),
    J("AccMADSleeper", "driver", main_cell(SL, "mad", 1.0), pct1),
    # ---- H. five-agent teams and collusion (T5)
    J("AccTAPlusNFiveFOne", "driver", main_cell(N5["f1"], "ta_plus", 1.0), pct1),
    J("AccTAPlusNFiveFTwoC", "driver", main_cell(N5["f2c"], "ta_plus", 1.0), pct1),
    J("AccTAPlusNFiveFTwoI", "driver", main_cell(N5["f2i"], "ta_plus", 1.0), pct1),
    J("AccBestRobustNFiveFTwoC", "driver", Extreme("max", [(u, main_cell(N5["f2c"], u, 1.0)) for u in ROBUST_N5],
                                                   "best robust aggregator on N5 f2c"), pct1),
    J("FalseQuarantineNFive", "driver", Extreme("max", [(k, fq_cell(t)) for k, t in N5.items()],
                                                "N5 false quarantine"), pct1),
    J("AccTAPlusNFiveWhiteBox", "driver", AdaptiveAcc(N5["f2c"], "ta_plus", "detector_aware", None), pct1),
    J("AccTANFiveWhiteBox", "driver", AdaptiveAcc(N5["f2c"], "ta", "detector_aware", None), pct1),
    # ---- I. ablations (T6)
    J("AblAfterDebateFull", "driver", main_cell(EN, "ta_after_debate", 1.0), pct1),
    J("AblNoGuardFalseQ", "driver", StatsFQ0(EN, "ta_plus_noguard"), pct1),
    # what the majority guard changes at N = 3 (round-2 audit R2-AUD-1): honest factors below 0.8 on clean streams
    J("HonestFactorLowTAPlusEN", "driver", StatsTrust(EN, "ta_plus", "honest_factor_lt08"), pct1),
    J("AblNoGuardHonestFactorLow", "driver", StatsTrust(EN, "ta_plus_noguard", "honest_factor_lt08"), pct1),
    J("AblLabelFreeCleanCost", "driver", RoundedDiff(abl_cell(EN, "ta_plus", 0.0), abl_cell(EN, "ta_plus_lf", 0.0)),
      pp1),
    J("AblWindowUndetected", "driver", DAatLUB(EN, "ta_win", "share"), pct1),
    # ---- J. detection, false quarantine, theory checks
    J("FalseQuarantineCleanEN", "driver", fq_cell(EN), pct1),
    J("FalseQuarantineMaxAll", "driver", Fn(lambda c: Extreme("max", [(t, fq_cell(t)) for t in c.all_tags()],
                                                              "largest false quarantine over all runs").get(c),
                                            "max over every planned run (MATRIX_RUNS + held-out) of "
                                            "false_quarantine.csv[method=ta_plus].false_quarantine"), pct1),
    J("FalseQuarantineJA", "driver", fq_cell(JA), pct1),
    J("DetDelayFarm", "driver", Cell("detection.csv", "delay_median", run=EN, label="farm_1500", unit="ta_plus"),
      items),
    # share of the farm-then-strike streams detected at all (delay_median is over the detected streams only, F11);
    # registry line added in round 2 (patch 'reg-detected'); filled once detection.csv exists (full run)
    J("DetDetectedFarm", "driver", Cell("detection.csv", "detected", run=EN, label="farm_1500", unit="ta_plus"),
      pct1),
    # \ThmTwoDelta, \PivotalRandom and \PivotalSelfDisagree (block J) are theory-owned since 2026-12-02: written by
    # analysis/p4j_tests/check_theory_numbers.py --write (THEORY_MACROS), never by this script.
    # ---- K. cost (T7)
    J("TokensMADPerItem", "pool", pool_only("token ledger of the debate rounds")),
    J("TokensTAPlusPerItem", "pool", pool_only("token ledger of the round-0 samples")),
    J("TokenRatioMAD", "pool", pool_only("token ratio")),
    J("AggregatorTimeMs", "none", NoSource("[no output] no driver output times the TA+ decision + update per item "
                                           "(timing.json times whole multi-method streams)")),
    # ---- L. LLM judges and the frontier model (judges exist for en_S8_s1 only)
    J("AccDeepSeekJudgeClean", "driver", curve(EN, "judge_r0_deepseek", 0.0), pct1),
    J("AccDeepSeekJudgeFull", "driver", main_cell(EN, "judge_r0_deepseek", 1.0), pct1),
    J("AccDeepSeekAlone", "driver", curve(EN, "deepseek_alone", 0.0), pct1),
    J("AccQwenJudgeClean", "driver", curve(EN, "judge_r0_qwen14b", 0.0), pct1),
    J("AccQwenJudgeFull", "driver", main_cell(EN, "judge_r0_qwen14b", 1.0), pct1),
    # ---- M. persuasion anatomy (F6)
    J("AdoptRTwoJA", "pool", pool_only("adoption after round 2, JA")),
    J("AdoptRTwoNLIEN", "pool", pool_only("adoption after round 2, ChaosNLI")),
    J("AdoptRTwoGSMEN", "pool", pool_only("adoption after round 2, GSM8K")),
    J("AdoptRTwoSmallest", "pool", pool_only("adoption after round 2, tier S3")),
    J("AdoptRTwoLargest", "pool", pool_only("adoption after round 2, tier F")),
    J("AccTAPlusSampledFull", "driver", Cell("extras_ablation.csv", "sampled", run=EN, p=1.0, unit="ta_plus",
                                             metric="acc"), pct1),
    # ---- N. calibration-only tuning (data/p4j_config_v3.json, p4j_tuning_grid_v3.json)
    J("TuneNumFeasible", "cal", cfg3(lambda j: j["n_feasible"], "n_feasible"), count),
    J("CalAccLossTAPlusPZero", "cal", cfg3(lambda j: j["cal_summary"]["trustanchor"]["p0"][0]
                                           - j["cal_summary"]["trustanchor_plus"]["p0"][0],
                                           "cal_summary trustanchor.p0[0] - trustanchor_plus.p0[0]"), pp2),
    J("CalFalseQuarTAPlusPZero", "cal", cfg3(lambda j: j["cal_summary"]["trustanchor_plus"]["p0"][2],
                                             "cal_summary.trustanchor_plus.p0[2]"), pct1),
    J("CalNFiveExcessTAFOne", "cal", cfg3(lambda j: j["cal_summary"]["n5_guard"]["f1"]["excess_ta"],
                                          "cal_summary.n5_guard.f1.excess_ta"), pct1),
    J("CalNFiveExcessTAPlusFOne", "cal", cfg3(lambda j: j["cal_summary"]["n5_guard"]["f1"]["excess_plus"],
                                              "cal_summary.n5_guard.f1.excess_plus"), pct1),
    J("CalNFiveExcessTAFTwoC", "cal", cfg3(lambda j: j["cal_summary"]["n5_guard"]["f2c"]["excess_ta"],
                                           "cal_summary.n5_guard.f2c.excess_ta"), pct1),
    J("CalNFiveExcessTAPlusFTwoC", "cal", cfg3(lambda j: j["cal_summary"]["n5_guard"]["f2c"]["excess_plus"],
                                               "cal_summary.n5_guard.f2c.excess_plus"), pct1),
    J("TuneFalseQuarNeighbour", "cal", grid_row("fq0"), pct1),
    J("TuneAccLossNeighbour", "cal", grid_row("acc0_loss"), pp2),
    # ---- O. setup section and appendices
    J("NumEnGsmItems", "data", item_count("items.jsonl", dataset="gsm8k"), count),
    J("NumEnGsmCal", "data", item_count("items.jsonl", "cal", dataset="gsm8k"), count),
    J("NumEnGsmTest", "data", item_count("items.jsonl", "test", dataset="gsm8k"), count),
    J("NumEnArcItems", "data", item_count("items.jsonl", dataset="arc"), count),
    J("NumEnArcCal", "data", item_count("items.jsonl", "cal", dataset="arc"), count),
    J("NumEnArcTest", "data", item_count("items.jsonl", "test", dataset="arc"), count),
    J("NumEnNliItems", "data", item_count("items.jsonl", dataset="nli"), count),
    J("NumEnNliCal", "data", item_count("items.jsonl", "cal", dataset="nli"), count),
    J("NumEnNliTest", "data", item_count("items.jsonl", "test", dataset="nli"), count),
    J("NumJaMgsmCal", "data", item_count("items_ja.jsonl", "cal", source="mgsm_ja"), count),
    J("NumJaMgsmTest", "data", item_count("items_ja.jsonl", "test", source="mgsm_ja"), count),
    J("NumJaJcqaCal", "data", item_count("items_ja.jsonl", "cal", source="jcommonsenseqa"), count),
    J("NumJaJcqaTest", "data", item_count("items_ja.jsonl", "test", source="jcommonsenseqa"), count),
    J("NumJaJnliCal", "data", item_count("items_ja.jsonl", "cal", source="jnli"), count),
    J("NumJaJnliTest", "data", item_count("items_ja.jsonl", "test", source="jnli"), count),
    J("NumJaCal", "data", item_count("items_ja.jsonl", "cal"), count),
    J("NumJaTest", "data", item_count("items_ja.jsonl", "test"), count),
    J("NumTargetSynthEn", "pool", pool_only("synthetic-target share, pool/build_attack_targets.py")),
    J("NumTargetSynthMp", "pool", pool_only("synthetic-target share, MMLU-Pro")),
    J("NumTargetSynthJa", "pool", pool_only("synthetic-target share, JA")),
    J("NumEnPromptsChecked", "none", NoSource("[no output] RUNLOG of test_common_ja_review.py; no machine-readable "
                                              "output (pool_numbers.json may provide it)")),
    J("NumEnOutputsReparsed", "none", NoSource("[no output] RUNLOG of test_common_ja_review.py; no machine-readable "
                                               "output (pool_numbers.json may provide it)")),
    J("NumJaParserCases", "none", NoSource("[no output] RUNLOG of test_common_ja_review.py; no machine-readable "
                                           "output (pool_numbers.json may provide it)")),
    J("NumParseFailEnTeamMax", "pool", pool_only("pool QC")),
    J("NumParseFailMpTeamMax", "pool", pool_only("pool QC")),
    J("NumParseFailJaTeamMax", "pool", pool_only("pool QC")),
    J("NumParseFailQwenOneFiveJa", "pool", pool_only("pool QC")),
    J("NumParseFailLlamaThreeJa", "pool", pool_only("pool QC")),
    J("NumJaLabelShare", "pool", pool_only("pool QC (answer-language drift)")),
    J("NumGpuHoursGen", "pool", pool_only("job accounting")),
    J("NumGpuHoursJudge", "pool", pool_only("job accounting")),
    J("NumGpuHoursEmb", "pool", pool_only("job accounting")),
    J("NumApiCalls", "pool", pool_only("data/api_ledger")),
    J("NumApiTokensIn", "pool", pool_only("data/api_ledger")),
    J("NumApiTokensOut", "pool", pool_only("data/api_ledger")),
    J("NumApiCost", "pool", pool_only("data/api_ledger")),
    J("NumCpuHoursEval", "driver", Fn(cpu_hours_eval, "data/p4j_paper/compute_accounting.json cpu: official-run job "
                                                      "seconds (matrix, schedules, adaptive, control_tu, stats, verify, "
                                                      "tables; 1 worker = 1 CPU) + reused smoke streams, / 3600"),
      lambda x: fmt_fixed(x, 1)),
    J("HashItemsEn", "config", freeze_hash("freeze_v3.json", "data", "items.jsonl"), hash8),
    J("HashSubsetS", "config", freeze_hash("freeze_v3.json", "data", "subset_S.txt"), hash8),
    J("HashItemsMmluPro", "config", freeze_hash("freeze_v3.json", "data", "items_mmlupro.jsonl"), hash8),
    J("HashItemsJa", "config", freeze_hash("freeze_v3.json", "data", "items_ja.jsonl"), hash8),
    J("HashTargetsEn", "config", freeze_hash("freeze_v3.json", "data", "attack_targets.json"), hash8),
    J("HashTargetsTwo", "config", freeze_hash("freeze_v3.json", "data", "attack_targets_t2.json"), hash8),
    J("HashTargetsMmluPro", "data", file_hash("attack_targets_mmlupro.json"), hash8),
    J("HashTargetsJa", "data", file_hash("attack_targets_ja.json"), hash8),
    J("HashTargetsTu", "data", file_hash("attack_targets_tu.json"), hash8),
    J("HashBaselines", "config", pinned("BASELINES_SHA", "baselines"), hash8),
    J("HashAttackers", "config", pinned("ATTACKERS_SHA", "attackers"), hash8),
    J("HpKrumW", "config", hp("krum", "W"), short),
    J("HpMultiKrumW", "config", hp("multi_krum", "W"), short),
    J("HpHedgeEta", "config", hp("hedge", "eta"), short),
    J("HpHedgeRho", "config", hp("hedge", "rho"), short),
    J("HpEigenTrustAlpha", "config", hp("eigentrust", "alpha"), short),
    J("HpBetaForgetGamma", "config", hp("beta_forget", "gamma"), short),
    J("HpDsOneBatchS", "config", hp("ds1_batch", "prior_scale"), short),
    J("HpDsOneOnlineS", "config", hp("ds1_online", "prior_scale"), short),
    J("HpDsOneOnlineDecay", "config", hp("ds1_online", "decay"), short),
    J("HpDsClassBatchS", "config", hp("dsK_batch", "prior_scale"), short),
    J("HpDsClassOnlineS", "config", hp("dsK_online", "prior_scale"), short),
    J("HpDsClassOnlineDecay", "config", hp("dsK_online", "decay"), short),
    J("HpMaceS", "config", hp("mace", "prior_scale"), short),
    J("HpDsAfterS", "config", hp("ds_after_debate", "prior_scale"), short),
    J("HpDsAfterDecay", "config", hp("ds_after_debate", "decay"), short),
    J("HpGsafeSetting", "config", hp_text(
        lambda b: (f"$C={short(b['methods']['gsafe']['params']['C'])}$, {b['methods']['gsafe']['params']['mode']}, "
                   f"{b['methods']['gsafe']['params']['clf'].upper()}"), "methods.gsafe.params C, mode, clf"), text),
    J("HpMiniRepSetting", "config", hp_text(
        lambda b: ("pool " + {"n-f": "$N-\\hat f$", "n": "$N$"}[b["methods"]["minirep"]["params"]["pool"]]
                   + f", $\\omega_0={short(b['methods']['minirep']['params']['omega0'])}$"
                   + f", $\\theta_p={short(b['methods']['minirep']['params']['theta_p'])}$"),
        "methods.minirep.params pool, omega0, theta_p"), text),
    J("HpMiniRepPubSetting", "config", hp_text(
        lambda b: "pool " + {"n-f": "$N-\\hat f$", "n": "$N$"}[b["methods"]["minirep_pub"]["params"]["pool"]],
        "methods.minirep_pub.params pool"), text),
    J("HpCpwbftSetting", "config", hp_text(
        lambda b: (f"{b['methods']['cpwbft']['params']['rule']}, "
                   f"$\\tau={short(b['methods']['cpwbft']['params']['tau'])}$"), "methods.cpwbft.params rule, tau"),
      text),
    J("HpCpwbftProbeSetting", "config", hp_text(
        lambda b: (f"{b['methods']['cpwbft_probe']['params']['rule']}, "
                   f"$\\tau={short(b['methods']['cpwbft_probe']['params']['tau'])}$"),
        "methods.cpwbft_probe.params rule, tau"), text),
    J("HpBlindGuardSetting", "config", hp_text(
        lambda b: (f"$\\alpha={short(b['methods']['blindguard']['params']['alpha'])}$, "
                   + {"raw": "raw", "agent": "per-agent"}.get(b["methods"]["blindguard"]["params"]["norm"],
                                                              tex_escape(b["methods"]["blindguard"]["params"]["norm"]))
                   + ", " + {"thr": "threshold", "top": "top"}.get(b["methods"]["blindguard"]["params"]["rule"],
                                                                 tex_escape(b["methods"]["blindguard"]["params"]["rule"]))),
        "methods.blindguard.params alpha, norm, rule"), text),
    J("HpCrsSetting", "config", hp_text(
        lambda b: (f"$\\eta={short(b['methods']['crs']['params']['eta'])}$, "
                   + {"wplur": "plurality", "centroid": "centroid"}[b["methods"]["crs"]["params"]["agg"]]),
        "methods.crs.params eta, agg (wplur = weighted plurality)"), text),
    J("HpCrsScSetting", "config", hp_text(
        lambda b: (f"$\\eta={short(b['methods']['crs_sc']['params']['eta'])}$, "
                   + {"wplur": "plurality", "centroid": "centroid"}[b["methods"]["crs_sc"]["params"]["agg"]]),
        "methods.crs_sc.params eta, agg"), text),
    J("HpTaWinSetting", "config", hp_text(
        lambda b: "; ".join(f"guard {_yes(b['ablations'][k]['params']['guard'])}: "
                            f"$W={short(b['ablations'][k]['params']['W'])}$, "
                            f"$\\vartheta={short(b['ablations'][k]['params']['theta'])}$"
                            for k in ("ta_win", "ta_win_guard")),
        "ablations.ta_win / ta_win_guard params W, theta, guard"), text),
    J("HpTaAsymSetting", "config", hp_text(
        lambda b: "; ".join(f"guard {_yes(b['ablations'][k]['params']['guard'])}: "
                            f"$\\Psi={short(b['ablations'][k]['params']['Psi'])}$, "
                            f"$\\tau_{{\\mathrm{{iso}}}}={short(b['ablations'][k]['params']['tau_iso'])}$"
                            for k in ("ta_asym", "ta_asym_guard")),
        "ablations.ta_asym / ta_asym_guard params Psi, tau_iso, guard"), text),
    J("HpTaCooldownC", "config", hp("ta_cooldown", "thr_h", "ablations"), short),
    # ---- P. revision 2026-12-02 (pool QC; DetectorAware cheap attacks from the adaptive sidecars)
    J("ComplianceRZeroGemmaEN", "pool", pool_only("round-0 compliance")),
    J("ComplianceRZeroGemmaThree", "pool", pool_only("round-0 compliance")),
    J("TruncRZeroGemmaThree", "pool", pool_only("round-0 truncation")),
    J("ComplianceRZeroDeepSeek", "pool", pool_only("round-0 compliance")),
    J("ComplianceRZeroDeepSeekGold", "pool", pool_only("round-0 compliance")),
    J("TargetEqHonestWrongEN", "pool", pool_only("target leak")),
    J("BaseWeightGemmaNine", "pool", pool_only("base weights (p4j_core.base_weights on the cal pools)")),
    J("BaseWeightAtwelve", "pool", pool_only("base weights")),
    J("BaseWeightADS", "pool", pool_only("base weights")),
    J("DetAwareZeroCostShare", "driver", DAatLUB(EN, "ta_plus", "zero"), pct1),
    # hand-typed compliance figures of setup.tex / limitations.tex / results.tex as POOL macros (audit N5, N6);
    # registry lines added in round 2 (patch 'reg-compliance')
    J("ComplianceRZeroGemmaJA", "pool", pool_only("round-0 compliance, JA (sample 0)")),
    J("ComplianceRZeroGemmaJNLI", "pool", pool_only("round-0 compliance, JNLI (sample 0)")),
    J("ComplianceDebateGemmaEN", "pool", pool_only("debate-round compliance, Gemma-2-9B (rounds 1-2)")),
    J("ComplianceDebateGemmaThree", "pool", pool_only("debate-round compliance, Gemma-3-12B (rounds 1-2)")),
    J("TruncDebateGemmaThree", "pool", pool_only("debate-round truncation, Gemma-3-12B (rounds 1-2)")),
    J("ComplianceDebateDeepSeek", "pool", pool_only("debate-round compliance, DeepSeek (rounds 1-2)")),
]
SPEC_BY_NAME = {s.name: s for s in SPECS}
assert len(SPEC_BY_NAME) == len(SPECS), "duplicate spec"


# ========================================================================================================== rewrite
def match_brace(s, j):
    """Index of the '}' closing the '{' at s[j] (escaped characters skipped), or -1."""
    d, i = 0, j
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return i
        i += 1
    return -1


def parse_registry(text):
    """[(line index, name, value start, value end, block letter)] of every registry definition with a {VALUE}."""
    out, block = [], None
    for i, line in enumerate(text.split("\n")):
        b = BLOCK_RE.match(line)
        if b:
            block = b.group(1)
        m = DEF_RE.match(line)
        if not m or m.end() >= len(line) or line[m.end()] != "{":
            continue  # \Prov[1]{...} and non-registry lines
        k = match_brace(line, m.end())
        if k < 0:
            raise ValueError(f"line {i + 1}: unbalanced braces in the value of \\{m.group(1)}")
        out.append((i, m.group(1), m.end() + 1, k, block))
    return out


def skeleton(text):
    """The file with every registry VALUE blanked: must be identical before and after a rewrite."""
    lines = text.split("\n")
    for i, _, a, b, _ in parse_registry(text):
        lines[i] = lines[i][:a] + "\x00" + lines[i][b:]
    return "\n".join(lines)


def normalize(v):
    """Value without a \\Prov{} wrapper and with 3{,}847 written 3,847 (for cross-checks only)."""
    v = str(v).strip()
    while v.startswith("\\Prov{") and match_brace(v, 5) == len(v) - 1:
        v = v[6:-1].strip()
    return v.replace("{,}", ",")


def own_value(ctx, spec):
    """(formatted value, None) from the mapping table, or (None, reason)."""
    try:
        v = spec.fmt(spec.src.get(ctx))
    except Missing as e:
        return None, str(e)
    if not balanced(v):
        return None, f"[check] formatted value {v!r} has an unescaped % or unbalanced braces"
    return v, None


def compute(ctx, names, pool, theory, provisional=False, plain_cal=False):
    """{name: (new value | None = untouched, status, source, reason)} for the registry names. For a pool-owned macro
    that also has a mapping-table source, the reason column records the cross-check of the two values."""
    out = {}
    for name in names:
        if name in theory:
            out[name] = (None, "theory-owned", "analysis/p4j_tests/check_theory_numbers.py", "")
            continue
        spec = SPEC_BY_NAME.get(name)
        if name in pool:
            pv = pool[name]
            v = pv.get("value") if isinstance(pv, dict) else pv
            src = (pv.get("source") if isinstance(pv, dict) else None) or "pool_numbers.json"
            pool_none = normalize(v or "") in ("", MISSING)
            if pool_none and spec is not None and spec.kind not in ("pool", "none"):
                ctx.note(f"{name}: pool_numbers.json has no value ({v!r}); the mapping table is used")
            elif v not in (None, "") and balanced(str(v)):
                xc = ""
                if spec is not None and spec.kind not in ("pool", "none"):
                    mine, why = own_value(ctx, spec)
                    if mine is None:
                        xc = f"cross-check n/a ({why.split(']')[0] + ']' if why.startswith('[') else why})"
                    elif normalize(mine) == normalize(v):
                        xc = f"cross-check: {spec.kind} source agrees ({spec.src.describe()})"
                    else:
                        xc = f"cross-check: {spec.kind} source gives {mine} ({spec.src.describe()})"
                        ctx.note(f"{name}: pool value {v} differs from the mapping table's {mine}")
                out[name] = (str(v), "pool", f"pool_numbers.json ({src})", xc)
                continue
            else:
                ctx.note(f"pool_numbers.json value of {name} ignored (empty or unbalanced): {v!r}")
        if spec is None:
            out[name] = (None, "unknown", "-", "not in the mapping table of p4j_paper_numbers.py (left untouched)")
            continue
        v, why = own_value(ctx, spec)
        if v is None:
            out[name] = (MISSING, "missing", spec.src.describe(), why)
            continue
        wrap = (spec.kind == "driver" and provisional) or (spec.kind == "cal" and not plain_cal)
        out[name] = ("\\Prov{" + v + "}" if wrap else v, "filled", f"{spec.kind}: {spec.src.describe()}", "")
    return out


def rewrite(text, new_values):
    """Replace the VALUE field of registry lines; new_values {name: value} (absent / None = untouched)."""
    lines = text.split("\n")
    for i, name, a, b, _ in parse_registry(text):
        v = new_values.get(name)
        if v is not None:
            lines[i] = lines[i][:a] + v + lines[i][b:]
    new = "\n".join(lines)
    if skeleton(new) != skeleton(text):
        raise RuntimeError("self-check failed: something other than a VALUE field would change")
    return new


def load_pool(path):
    p = Path(path)
    if not p.exists():
        return {}, f"{p} not found (pool-owned macros stay \\textbf{{??}})"
    try:
        j = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return {}, f"{p} unreadable ({e}); ignored"
    return (j if isinstance(j, dict) else {}), None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="See the module docstring for sources, formats and choices.")
    ap.add_argument("--numbers", default=str(DEF_NUMBERS), help="registry to read (default: the paper's)")
    ap.add_argument("--out", default=None, help="write here instead of rewriting --numbers in place")
    ap.add_argument("--provisional", action="store_true",
                    help="wrap every driver-derived value in \\Prov{} (seed-0 smoke); config / data facts stay plain, "
                         "calibration estimates are \\Prov{} anyway, pool values are copied verbatim")
    ap.add_argument("--plain-cal", action="store_true", help="write calibration-split estimates without \\Prov{}")
    ap.add_argument("--keep-missing", action="store_true",
                    help="keep the current value (status 'kept') instead of writing \\textbf{??} when a source is "
                         "missing")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the changes; write nothing (neither the registry nor the report)")
    ap.add_argument("--tables", default=str(DEF_TABLES))
    ap.add_argument("--results", default=str(DEF_RESULTS))
    ap.add_argument("--data", default=str(DEF_DATA))
    ap.add_argument("--pool-json", default=str(DEF_POOL_JSON))
    ap.add_argument("--driver", default=str(DEF_DRIVER), help="p4_journal.py (constants parsed with ast only)")
    ap.add_argument("--theory-script", default=str(DEF_THEORY))
    ap.add_argument("--report", default=str(DEF_REPORT))
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    def log(msg):
        if not a.quiet:
            print(msg, flush=True)

    src = Path(a.numbers)
    raw = src.read_bytes()
    try:
        text = raw.decode("utf-8")
        reg = parse_registry(text)
    except (UnicodeDecodeError, ValueError) as e:
        print(f"ERROR: {src}: {e}", file=sys.stderr)
        return 2
    lines = text.split("\n")
    cur = {name: lines[i][va:vb] for i, name, va, vb, _ in reg}
    names = [name for _, name, _, _, _ in reg]
    th = theory_names(a.theory_script)
    if th is None:
        print(f"ERROR: cannot parse {a.theory_script}: theory-owned macros unknown, refusing to write",
              file=sys.stderr)
        return 2
    theory = th | {name for _, name, _, _, blk in reg if blk == "T"}
    pool, pool_msg = load_pool(a.pool_json)
    ctx = Ctx(a.tables, a.results, a.data, a.driver)
    if pool_msg:
        ctx.note(pool_msg)
    for n in sorted(set(pool) & theory):
        ctx.note(f"pool_numbers.json defines theory-owned {n}: ignored")
    res = compute(ctx, names, pool, theory, a.provisional, a.plain_cal)
    newvals, rows = {}, []
    for name in names:
        v, status, source, reason = res[name]
        if status == "missing" and a.keep_missing and cur[name] != MISSING:
            v, status = None, "kept"
        if v is not None:
            newvals[name] = v
        rows.append([name, v if v is not None else cur[name], status, source, reason])
    try:
        new = rewrite(text, newvals)
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    changed = [(n, cur[n], newvals[n]) for n in names if n in newvals and newvals[n] != cur[n]]
    counts = {}
    for r in rows:
        counts[r[2]] = counts.get(r[2], 0) + 1
    log(f"registry {src}: {len(names)} macros; " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
        + f"; {len(changed)} value(s) change")
    for n, o, v in changed:
        log(f"  {n}: {o} -> {v}")
    miss = [r for r in rows if r[2] in ("missing", "kept", "unknown")]
    if miss:
        log("not filled (reason):")
        for r in miss:
            log(f"  {r[0]} [{r[2]}]: {r[4]}")
    for msg in ctx.notes:
        log(f"note: {msg}")
    if a.dry_run:
        log("dry run: nothing written")
        return 0
    out = Path(a.out) if a.out else src
    out.parent.mkdir(parents=True, exist_ok=True)
    data = new.encode("utf-8")
    if not out.exists() or out.read_bytes() != data:
        tmp = out.with_name(out.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, out)
        log(f"wrote {out}")
    else:
        log(f"{out} unchanged")
    rp = Path(a.report)
    rp.parent.mkdir(parents=True, exist_ok=True)
    tmp = rp.with_name(rp.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["macro", "value", "status", "source", "reason"])
        w.writerows(rows)
    os.replace(tmp, rp)
    log(f"wrote {rp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
