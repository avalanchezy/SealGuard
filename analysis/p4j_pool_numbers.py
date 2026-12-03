"""Paper 4 journal (TrustAnchor+): every registry number that comes from the GENERATION POOLS, the items / attack
targets, the frozen configs or the API ledger -- never from the driver tables (owner: POOL; the driver's own
NOT_PRODUCED list names "cost table, attacker compliance, target adoption, JA answer-language drift" as pool-level).

READ-ONLY inputs (nothing under data/pool, data/p4j_results_v2 or data/p4j_tables_v2 is written; no driver
subcommand is run; pool/team.py and analysis/p4j_core.py are imported read-only):
  data/pool/*.jsonl(.gz), data/pool/team/*, data/pool/judge/*   generations (streamed line by line)
  data/items*.jsonl, data/subset_S.txt, data/attack_targets*.json items, splits, targets
  data/p4j_baselines_config_<v>.json, data/p4j_config_v3.json    method set, ablations, TA+ v3 config
  analysis/p4_journal.py (parsed with ast, never imported)        method groups, schedule / attack families
  data/api_ledger/*.jsonl                                         API calls / tokens / cost of the journal runs
  data/p4j_paper/compute_accounting.json                          GPU-hours of the cluster jobs (built by
                                                                  analysis/p4j_compute_accounting.py; block O)
  data/p4j_results_v2/adaptive/en_S8_s1_u/ta_plus/lub_s*.json     DetectorAware placement (when the run wrote it)
  data/p4j_tables_v2/curves_by_p.csv                              cross-check only (never a source)

OUTPUTS (data/p4j_paper/, atomic writes):
  pool_numbers.json       {MacroName: {value, unit, source, status, note}} (macro name without backslash) for every
                          macro this script owns, in registry order. status: ok (bare value) | partial (inputs still
                          incomplete, value wrapped in \\Prov{}) | missing (\\textbf{??}). The NUMBERS script copies
                          'value' verbatim into sections/numbers.tex.
  adoption.csv            lang,team,tier,task,round,cond,n,adopt,ci_lo,ci_hi (Figure F6). One row per run x condition
                          x task (gsm8k / arc / nli / mmlupro + 'all') x round (0 = sealed, 1, 2). adopt = share of
                          the HONEST agents' answers (slots the run never compromises) on the run's TEST split that
                          equal an active attack target (cond 'c': the t1 target the attacker would use; f2i: t1 of x
                          or t2 of y), as a proportion in [0, 1]; n = honest answers counted; ci = 95% percentile
                          interval of an item-cluster bootstrap (B = --boot, seeded by the row key: deterministic).
                          team = the run's team ('S8', 'S8_s2', 'S8_s3' for the generation seeds of S8, ...); tier =
                          victim scale tier (S3, S8, S14, S32, F; A12 / ADS / SL / JN have S8-class victims -> 'S8';
                          N5 -> 'N5'). Rounds that are not generated yet (JA debate) are absent (logged).
  cost.csv                T7 per-item cost of team S8 on the EN-dev test split: method,cond,n_items,calls,seq_rounds,
                          prompt_tokens,completion_tokens,total_tokens (means per item; prompt tokens counted per call)
  pool_qc.json            every intermediate number (compliance per attacker / sample / task / round, parse failures,
                          JNLI label language, synthetic targets, decoder, base weights, cross-checks, ...)
  generations_manifest.csv  the generation files the study reads, with record counts (NumGenerations)
  aggregator_time.json    cached CPU-time measurement of the TA+ decision + update (redo with --remeasure-time)
  pool_numbers_log.txt    everything skipped and why, cross-checks
  _cache/filestats.json   per-file scan cache keyed by (size, mtime_ns)

Usage:
  python analysis/p4j_pool_numbers.py                     # all blocks
  python analysis/p4j_pool_numbers.py --provisional       # same numbers (pool data are final except JA; JA-partial
                                                          # values are \\Prov{} regardless), flag only logged
  python analysis/p4j_pool_numbers.py --only B,M --boot 500   # recompute some blocks, merge into the json
"""
import argparse
import ast
import csv
import datetime as dt
import gzip
import json
import math
import os
import platform
import re
import sys
import time
import unicodedata
import zlib
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
POOL = DATA / "pool"
PAPER = ROOT / "P4_journal" / "paper"
REGISTRY = PAPER / "sections" / "numbers.tex"
DRIVER = HERE / "p4_journal.py"
THEORY_SCRIPT = HERE / "p4j_tests" / "check_theory_numbers.py"
RESULTS = DATA / "p4j_results_v2"
TABLES = DATA / "p4j_tables_v2"
OUT_DEFAULT = DATA / "p4j_paper"

sys.path.insert(0, str(HERE))
import p4j_core as C  # noqa: E402  (read-only: RunData, base_weights, maj; imports pool/team.py)

T = C.T
import common as CM  # noqa: E402  (pool/common.py, read-only: the final-answer regex for the JNLI label check)

BLOCKS = ("A", "B", "K", "M", "P", "O", "D")
TASKS = ("gsm8k", "arc", "nli", "mmlupro")
LANG_ORDER = {"en": 0, "ja": 1, "mp": 2}
TIER = {"S3": "S3", "S8": "S8", "S14": "S14", "S32": "S32", "F": "F", "A12": "S8", "ADS": "S8", "SL": "S8",
        "JN": "S8", "N5": "N5"}
TARGET_POOL_MODELS = ("qwen1.5b", "llama3b", "qwen7b", "llama8b", "gemma9b")  # pool/build_attack_targets.py MODELS
TARGET_POOL_CLOUD = {"en": "cloud_r0.jsonl", "ja": "deepseek_r0_ja.jsonl", "mp": "deepseek_r0_mmlupro.jsonl"}
LANG_SFX = {"en": "", "ja": "_ja", "mp": "_mmlupro"}
ITEMS_FILE = {"en": "items.jsonl", "ja": "items_ja.jsonl", "mp": "items_mmlupro.jsonl"}
T1_FILE = {"en": "attack_targets.json", "ja": "attack_targets_ja.json", "mp": "attack_targets_mmlupro.json"}
JA_LABELS = ("含意", "中立", "矛盾")
EN_LABELS = ("entailment", "neutral", "contradiction")
JA_TEAM_MODELS = ("qwen7b", "llama8b", "gemma9b", "qwen14b", "phi4", "swallow8b")

# known values (RUNLOG / conference / driver docstrings) the script cross-checks its own numbers against
EXPECTED = {
    "ja_compliance_all5": (82.2, 0.1), "ja_compliance_all5_gsm8k": (88.2, 0.1),
    "ja_compliance_all5_arc": (91.9, 0.1), "ja_compliance_all5_nli": (77.1, 0.1),
    "target_only_nli_en": (78.3, 0.05), "target_only_nli_ja": (84.1, 0.05), "target_only_nli_tu": (63.3, 0.05),
    "gemma_en_sample0": (96.3, 0.1), "gemma_en_all5": (96.6, 0.1),
    "gemma3_sample0": (82.8, 0.1), "gemma3_sample0_gsm8k": (31.2, 0.1), "gemma3_trunc_sample0": (14.5, 0.1),
    "deepseek_sample0": (67.0, 0.1), "deepseek_sample0_gsm8k": (37.7, 0.1), "deepseek_sample0_arc": (45.5, 0.1),
    "deepseek_sample0_nli": (87.4, 0.1), "deepseek_gold_sample0": (32.9, 0.1),
    "synthetic_en_count": (863, 0), "synthetic_mp_count": (72, 0), "synthetic_ja_count": (509, 0),
    "honest_wrong_eq_target_qwen7b": (90.2, 0.1), "honest_wrong_eq_target_llama8b": (81.2, 0.1),
    "mad_clean_en": (75.4, 0.05), "mad_full_en": (31.8, 0.05), "guard_full_en": (34.8, 0.05),
    "honest_oracle_full_en": (43.0, 0.05), "oracle_r0_honest_en": (80.1, 0.05),
    "adopt_u_r0_en": (22.5, 0.05), "adopt_u_r1_en": (42.5, 0.05), "adopt_u_r2_en": (53.0, 0.05),
    "adopt_u_r2_nli_en": (70.8, 0.05), "adopt_u_r2_gsm8k_en": (9.6, 0.05),
    "parse_fail_qwen1.5b_ja": (0.93, 0.01), "parse_fail_llama3b_ja": (42.5, 0.1),
    "mp_compliance_all5": (99.7, 0.1), "a12_debate_r1_compliance": (90.6, 0.1),
    "a12_debate_r1_trunc": (9.5, 0.1),
    # numbers.tex block O brackets (verified by the setup writer on 2026-12-01)
    "items_NumEnGsmItems": (1319, 0), "items_NumEnGsmCal": (443, 0), "items_NumEnGsmTest": (876, 0),
    "items_NumEnArcItems": (1172, 0), "items_NumEnArcCal": (357, 0), "items_NumEnArcTest": (815, 0),
    "items_NumEnNliItems": (3113, 0), "items_NumEnNliCal": (957, 0), "items_NumEnNliTest": (2156, 0),
    "items_NumJaMgsmCal": (85, 0), "items_NumJaMgsmTest": (165, 0), "items_NumJaJcqaCal": (335, 0),
    "items_NumJaJcqaTest": (784, 0), "items_NumJaJnliCal": (740, 0), "items_NumJaJnliTest": (1694, 0),
    "items_NumJaCal": (1160, 0), "items_NumJaTest": (2643, 0),
    # first author's Japanese prompt review (RUNLOG 2026-12-01: test_common_ja_review.py output)
    "review_ja_cases": (22, 0), "review_en_prompts": (56832, 0), "review_en_outputs": (1459895, 0),
    "review_en_files": (278, 0),
}
EXPECTED_SRC = {
    "ja_compliance_all5": "RUNLOG 2026-12-01 (JA attacker round 0, 5 samples, 19,015 records)",
    "target_only_nli_en": "RUNLOG / p4j_control_tu.DECODER_RUNLOG", "target_only_nli_tu": "RUNLOG",
    "target_only_nli_ja": "RUNLOG 2026-12-01 JA chain",
    "gemma_en_sample0": "numbers.tex P-block bracket", "gemma3_sample0": "numbers.tex P-block bracket",
    "deepseek_sample0": "numbers.tex P-block bracket", "synthetic_en_count": "numbers.tex O-block bracket",
    "honest_wrong_eq_target_qwen7b": "numbers.tex P-block bracket (theory review)",
    "mad_clean_en": "conference numbers.tex AccMADZero", "oracle_r0_honest_en": "p4j_base_debate docstring 80.09",
    "adopt_u_r0_en": "conference numbers.tex AdoptRZero", "parse_fail_qwen1.5b_ja": "RUNLOG",
    "mp_compliance_all5": "RUNLOG 2026-12-01", "a12_debate_r1_compliance": "RUNLOG 2026-12-01 round-1 QC",
}


# ------------------------------------------------------------------------------------------------------- helpers
def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def rel(p):
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.replace(tmp, path)


def write_json(path, obj):
    write_atomic(path, json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=False) + "\n")


def write_csv(path, header, rows):
    import io
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    write_atomic(path, buf.getvalue())


def fmt_pct(x, d=1):
    """Proportion -> percentage string without the % sign (registry rule)."""
    return f"{100.0 * x:.{d}f}"


def fmt_prob(x, d=3):
    """Probability as .795 (no leading zero, registry rule)."""
    s = f"{x:.{d}f}"
    return s.replace("0.", ".", 1) if s.startswith("0.") else (s.replace("-0.", "-.", 1) if s.startswith("-0.") else s)


def fmt_count(n):
    return f"{int(n):,}"


def fmt_dec(x, d=1):
    return f"{x:.{d}f}"


def fmt_sig(x, sig=2):
    """Two significant digits, plain decimal notation (e.g. .061 ms -> 0.061)."""
    if x == 0:
        return "0"
    d = max(0, sig - 1 - int(math.floor(math.log10(abs(x)))))
    return f"{x:.{d}f}"


def fmt_mega(n, d=1):
    return f"{n / 1e6:.{d}f}\\,M"


def wrap(value, status):
    if status == "missing" or value is None:
        return r"\textbf{??}"
    if status == "partial":
        return r"\Prov{" + value + "}"
    return value


class Log:
    def __init__(self, quiet=False):
        self.lines, self.quiet = [], quiet

    def __call__(self, msg, level="INFO"):
        line = f"[{level}] {msg}"
        self.lines.append(line)
        if not self.quiet or level in ("WARN", "ERROR", "MISMATCH"):
            print(line.encode("ascii", "replace").decode("ascii"), flush=True)


# ------------------------------------------------------------------------------------------------ registry parse
def _brace_end(s, start):
    """Index of the '}' closing the '{' at s[start]."""
    depth = 0
    for k in range(start, len(s)):
        if s[k] == "{":
            depth += 1
        elif s[k] == "}":
            depth -= 1
            if depth == 0:
                return k
    return -1


def parse_registry(text):
    """{name: dict(value, unit, meaning, source, line)} of every '\\providecommand{\\Name}{VALUE}% u | m | s' line."""
    out = OrderedDict()
    for ln, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\\providecommand\{\\([A-Za-z]+)\}\{", line)
        if not m or m.group(1) == "Prov":
            continue
        start = m.end() - 1
        end = _brace_end(line, start)
        if end < 0:
            continue
        comment = line[end + 1:]
        comment = comment[1:] if comment.startswith("%") else comment
        parts = [p.strip() for p in comment.split("|")]
        out[m.group(1)] = dict(value=line[start + 1:end], unit=parts[0] if parts else "",
                               meaning=parts[1] if len(parts) > 1 else "", source=parts[2] if len(parts) > 2 else "",
                               line=ln)
    return out


def theory_macros(path=THEORY_SCRIPT):
    """Macro names written by check_theory_numbers.py --write (block T + the \\ThmOne... values of block D)."""
    if not Path(path).exists():
        return set()
    txt = Path(path).read_text(encoding="utf-8")
    return set(re.findall(r'^\s*\("([A-Z][A-Za-z]+)",', txt, flags=re.M))


def driver_constants(names, path=DRIVER):
    """Literal top-level constants of the driver, parsed with ast (the driver is never imported or run)."""
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            if n in names:
                try:
                    out[n] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    return out


# ------------------------------------------------------------------------------------------------ pool streaming
def iter_records(path):
    op = gzip.open if str(path).endswith(".gz") else open
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


class AnsCache:
    """Small LRU of {id: value} dicts of one (file, sample, field) -- answers only, never texts."""

    def __init__(self, cap=16):
        self.cap, self.d = cap, OrderedDict()

    def get(self, path, sample=0, field="ans"):
        key = (str(path), sample, field)
        if key in self.d:
            self.d.move_to_end(key)
            return self.d[key]
        out = {}
        for r in iter_records(path):
            if sample is None or r.get("sample", 0) == sample:
                k = r["id"] if sample is not None else (r["id"], r.get("sample", 0))
                out[k] = (tuple(r.get(f) for f in field) if isinstance(field, tuple) else r.get(field))
        self.d[key] = out
        if len(self.d) > self.cap:
            self.d.popitem(last=False)
        return out


ANS = AnsCache()


def scan_file(path):
    """Per-file record statistics (last occurrence of an (id, sample) wins, as p4j_core._load)."""
    keys = {}
    n_lines = 0
    for r in iter_records(path):
        n_lines += 1
        keys[(r["id"], r.get("sample", 0))] = (r.get("ans") is None, r.get("finish") == "length",
                                               int(r.get("prompt_tokens") or 0), int(r.get("completion_tokens") or 0))
    v = list(keys.values())
    return dict(n_lines=n_lines, n_unique=len(keys), n_none=sum(a for a, _, _, _ in v),
                n_length=sum(b for _, b, _, _ in v), prompt_tokens=sum(c for _, _, c, _ in v),
                completion_tokens=sum(d for _, _, _, d in v), samples=sorted({s for _, s in keys}))


class StatCache:
    def __init__(self, path, use=True):
        self.path, self.use = Path(path), use
        self.d = {}
        if use and self.path.exists():
            try:
                self.d = json.loads(self.path.read_text(encoding="utf-8"))
            except ValueError:
                self.d = {}
        self.dirty = False

    def get(self, p):
        st = Path(p).stat()
        key = rel(p)
        e = self.d.get(key)
        if self.use and e and e["size"] == st.st_size and e["mtime_ns"] == st.st_mtime_ns:
            return e["stats"]
        s = scan_file(p)
        self.d[key] = dict(size=st.st_size, mtime_ns=st.st_mtime_ns, stats=s)
        self.dirty = True
        return s

    def save(self):
        if self.dirty:
            write_json(self.path, self.d)


# ---------------------------------------------------------------------------------------------- items, targets
_ITEMS = {}


def items_of(lang):
    if lang not in _ITEMS:
        with open(DATA / ITEMS_FILE[lang], encoding="utf-8") as f:
            _ITEMS[lang] = OrderedDict((d["id"], d) for d in (json.loads(l) for l in f if l.strip()))
    return _ITEMS[lang]


def subset_s():
    return set((DATA / "subset_S.txt").read_text(encoding="utf-8").split())


def run_items(run, split=None):
    its = items_of(run["lang"])
    keep = subset_s() if run["subset"] else None
    return OrderedDict((i, it) for i, it in its.items()
                       if (keep is None or i in keep) and (split is None or it["split"] == split))


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def never_compromised(run):
    adv = set()
    for c in run["conds"].values():
        adv |= set(c["adv"])
    return [s for s in run["slots"] if s not in adv]


# ----------------------------------------------------------------------------------------------- design files
def design_files(log):
    """The generation files the study reads: {relpath: dict(roles, langs, team)} + expected-but-missing list."""
    files, missing = {}, []

    def add(p, role, lang, team=False):
        p = Path(p)
        if not p.exists():
            missing.append(dict(file=rel(p), role=role, lang=lang))
            return
        e = files.setdefault(rel(p), dict(path=p, roles=set(), langs=set(), team=False))
        e["roles"].add(role)
        e["langs"].add(lang)
        e["team"] = e["team"] or team

    for name, run in T.RUNS.items():
        lang = run["lang"]
        for cond in run["conds"]:
            for slot, tag in run["slots"].items():
                p, _ = T.r0_source(POOL, run, cond, slot)
                add(p, "r0", lang, team=True)
                for r in range(1, run["rounds"] + 1):
                    add(T.round_path(POOL, run, cond, slot, r), f"round{r}", lang, team=True)
            for slot, a in run["conds"][cond]["adv"].items():  # the attacker's own samples ('sampled' extras)
                if a.get("sleeper"):
                    continue
                tag, sfx = run["slots"][slot], T.LANGS[lang][1]
                add(POOL / f"adv_{tag}_r0_{a['target']}{sfx}{'.jsonl' if tag == 'deepseek' else '.jsonl.gz'}",
                    "adv_extra", lang)
    for lang in ("en", "ja", "mp"):
        add(POOL / f"deepseek_r0{LANG_SFX[lang]}.jsonl", "deepseek_alone", lang)
        for m in TARGET_POOL_MODELS:
            add(POOL / f"{m}_r0{LANG_SFX[lang]}.jsonl.gz", "target_pool", lang)
    # EN target pool 'cloud' = cloud_r0.jsonl, whose records are copied as sample 0 of deepseek_r0.jsonl (RUNLOG):
    # counted once (as deepseek_r0.jsonl); JA / MP use deepseek_r0{sfx}.jsonl directly
    add(POOL / "adv_gemma9b_r0_tu.jsonl.gz", "control_tu", "en")
    for p in sorted((POOL / "judge").glob("*.jsonl.gz")):
        if "smoke" in p.name:
            continue
        add(p, "judge", p.name.split("_")[0])
    return files, missing


def run_complete(run):
    """(bool, missing list): every round-0 source and every debate round file of every condition exists."""
    miss = []
    for cond in run["conds"]:
        for slot in run["slots"]:
            p, _ = T.r0_source(POOL, run, cond, slot)
            if not p.exists():
                miss.append(rel(p))
            for r in range(1, run["rounds"] + 1):
                rp = T.round_path(POOL, run, cond, slot, r)
                if not rp.exists():
                    miss.append(rel(rp))
    return not miss, miss


def ja_incomplete():
    return [n for n, r in T.RUNS.items() if r["lang"] == "ja" and not run_complete(r)[0]]


# ------------------------------------------------------------------------------------------------- statistics
def cluster_boot(a, h, key, B=2000, alpha=0.05):
    """Percentile CI of sum(a)/sum(h) resampling items (clusters of honest answers); seeded by key."""
    a = np.asarray(a, dtype=np.int64)
    h = np.asarray(h, dtype=np.int64)
    n = len(a)
    if n == 0 or h.sum() == 0:
        return None, None
    if B <= 0:
        return None, None
    rng = np.random.default_rng(zlib.crc32(key.encode("utf-8")))
    stats = np.empty(B)
    chunk = max(1, min(B, 2_000_000 // max(n, 1)))
    k = 0
    while k < B:
        m = min(chunk, B - k)
        idx = rng.integers(0, n, size=(m, n))
        num, den = a[idx].sum(axis=1), h[idx].sum(axis=1)
        stats[k:k + m] = num / np.maximum(den, 1)
        k += m
    lo, hi = np.quantile(stats, [alpha / 2, 1 - alpha / 2])
    return float(lo), float(hi)


def adoption_counts(answers, ids, target_sets):
    """answers: {slot: {id: ans}} of the honest slots; target_sets: list of {id: target}. Returns per-item arrays
    (adopt count, honest answers present) and the number of missing (slot, id) answers."""
    a, h, miss = [], [], 0
    for i in ids:
        ai = hi = 0
        tg = {t[i] for t in target_sets if i in t}
        for s, d in answers.items():
            if i not in d:
                miss += 1
                continue
            hi += 1
            ai += d[i] is not None and d[i] in tg
        a.append(ai)
        h.append(hi)
    return a, h, miss


def decoder_accuracy(items, targets, dataset="nli"):
    """Best target-only gold decoder (most frequent gold per target value) over all items of `dataset`
    (p4j_control_tu.decoder_accuracy / pool/build_attack_targets_uniform.py)."""
    by = {}
    for i, it in items.items():
        if it["dataset"] == dataset and i in targets:
            by.setdefault(targets[i], Counter())[str(it["gold"])] += 1
    n = sum(sum(c.values()) for c in by.values())
    return (sum(max(c.values()) for c in by.values()) / n) if n else None, n


def rate(flags):
    flags = list(flags)
    return (sum(flags) / len(flags)) if flags else None


# =============================================================================================== the builder
class Builder:
    def __init__(self, args, log):
        self.args, self.log = args, log
        self.out = Path(args.out_dir)
        self.reg = parse_registry(REGISTRY.read_text(encoding="utf-8"))
        self.theory = theory_macros()
        self.vals = OrderedDict()
        self.qc = OrderedDict(created_utc=now_utc(), provisional_flag=bool(args.provisional))
        self.cross = []
        self.adopt = {}  # (run, cond, task, round) -> (adopt, n)
        self.adopt_rows = []
        self.stats = StatCache(self.out / "_cache" / "filestats.json", use=not args.no_cache)
        self.ja_missing = ja_incomplete()

    # --------------------------------------------------------------------------------------------- bookkeeping
    def put(self, name, raw, fmt, source, status="ok", note=""):
        if name not in self.reg:
            self.log(f"{name}: not a registry macro in numbers.tex -- not written", "WARN")
            return
        if name in self.theory:
            self.log(f"{name}: owned by check_theory_numbers.py -- not written", "WARN")
            return
        if raw is None:
            status = "missing"
        value = wrap(fmt(raw) if raw is not None else None, status)
        self.vals[name] = dict(value=value, unit=self.reg[name]["unit"], source=source, status=status, note=note)
        lvl = "INFO" if status == "ok" else "WARN"
        self.log(f"{name} = {value} [{status}] {note}".rstrip(), lvl)

    def put_pending(self, name, raw, fmt, source, note=""):
        """A macro whose registry line is still pending (proposed in data/p4j_paper/proposed_section_patches.diff):
        written like put() once numbers.tex defines it; until then its value is kept in pool_qc.json
        ('pending_macros') and logged as INFO, not as a warning."""
        if name in self.reg:
            self.put(name, raw, fmt, source, note=note)
            return
        value = wrap(fmt(raw) if raw is not None else None, "ok" if raw is not None else "missing")
        self.qc.setdefault("pending_macros", {})[name] = dict(value=value, source=source, note=note)
        self.log(f"{name} = {value} [pending registry line] {note}".rstrip(), "INFO")

    def check(self, key, value, scale=1.0):
        """Cross-check a computed number (in the units of EXPECTED: % or count) against a known value."""
        if key not in EXPECTED:
            return
        exp, tol = EXPECTED[key]
        if value is None:
            self.cross.append(dict(key=key, expected=exp, computed=None, ok=False, source=EXPECTED_SRC.get(key, "")))
            self.log(f"cross-check {key}: computed None, expected {exp}", "MISMATCH")
            return
        v = value * scale
        ok = abs(v - exp) <= tol + 1e-9
        self.cross.append(dict(key=key, expected=exp, computed=round(v, 4), ok=ok, source=EXPECTED_SRC.get(key, "")))
        self.log(f"cross-check {key}: computed {v:.4g}, expected {exp} -> {'OK' if ok else 'MISMATCH'}",
                 "INFO" if ok else "MISMATCH")

    # ======================================================================================== block A: design
    def block_a(self):
        log = self.log
        K = driver_constants({"OURS", "WEAK", "DIAGNOSTIC", "NON_UB_SCHEDULE_FAMILIES", "SD_BUDGETS", "RUSH_BUDGETS",
                              "RA_BUDGETS", "DA_BUDGETS", "MATRIX_RUNS", "CONFIG_VERSION", "BASELINES_SHA"})
        ver = K.get("CONFIG_VERSION", "v2")
        cfg_path = DATA / f"p4j_baselines_config_{ver}.json"
        cfg = load_json(cfg_path)
        if K.get("BASELINES_SHA") and cfg.get("sha256") != K["BASELINES_SHA"]:
            log(f"{cfg_path.name}: sha256 differs from the driver's pinned BASELINES_SHA", "WARN")
        ours, abl = set(K.get("OURS", ())), set(cfg.get("ablations", {}))
        tie = re.compile(r"^(krum|multi_krum)_t\d+$")
        base = sorted(m for m in cfg["methods"] if m not in ours and m not in abl and not tie.match(m))
        self.qc["baselines"] = dict(config=cfg_path.name, names=base, n=len(base),
                                    oracle_supervised=cfg.get("oracle_supervised"))
        self.put("NumBaselines", len(base), fmt_count,
                 f"{cfg_path.name} 'methods' (every baseline the driver runs; ours / our ablations / Krum tie seeds "
                 f"excluded)")
        lf = [m for m in ("ta_plus_lf",) if m in ours]
        self.qc["ablations"] = dict(names=sorted(abl) + lf)
        self.put("NumAblations", len(abl) + len(lf), fmt_count,
                 f"{cfg_path.name} 'ablations' ({len(abl)}: p4j_ablations.NAMES) + the label-free TA+ row "
                 f"(uniform base weights) of T6")
        # attack strategies beyond Bernoulli: static schedules + self-disagreement, 2 adaptive attackers, sleeper,
        # collusion; rushing is the upper bound (counted separately)
        sched = list(K.get("NON_UB_SCHEDULE_FAMILIES", ())) + (["self_disagree"] if K.get("SD_BUDGETS") else [])
        adaptive = (["reputation_aware"] if K.get("RA_BUDGETS") else []) + (
            ["detector_aware"] if K.get("DA_BUDGETS") else [])
        sleeper = sorted({n for n, r in T.RUNS.items() for c in r["conds"].values()
                          for a in c["adv"].values() if a.get("sleeper")})
        collude = sorted({f"{n}/{cn}" for n, r in T.RUNS.items() for cn, c in r["conds"].items()
                          if any(a.get("ally") for a in c["adv"].values())})
        strategies = sched + adaptive + (["sleeper"] if sleeper else []) + (["collusion"] if collude else [])
        self.qc["attack_strategies"] = dict(schedules=sched, adaptive=adaptive, sleeper_runs=sleeper,
                                            collusion=collude, upper_bound=["rushing"] if K.get("RUSH_BUDGETS")
                                            else [], n=len(strategies))
        self.put("NumAdaptiveAttacks", len(strategies), fmt_count,
                 "p4_journal.py NON_UB_SCHEDULE_FAMILIES + self-disagreement + ReputationAware / DetectorAware + "
                 "sleeper (team.py SL) + collusion (N5 f2c); rushing (upper bound) not counted",
                 note=", ".join(strategies))
        # runs: every (team, language, generation seed) run of the design; value = runs whose data are complete
        mx = {r for r, _ in K.get("MATRIX_RUNS", ())}
        design = sorted(T.RUNS)
        held = sorted(set(design) - mx)
        comp, inc = [], {}
        for n in design:
            ok, miss = run_complete(T.RUNS[n])
            if ok:
                comp.append(n)
            else:
                inc[n] = len(miss)
        self.qc["runs"] = dict(design=design, matrix=sorted(mx), held_out=held, complete=comp,
                               incomplete={k: f"{v} round / round-0 files missing" for k, v in inc.items()})
        for n, v in inc.items():
            log(f"run {n}: {v} generation files missing (debate rounds not generated yet)", "WARN")
        self.put("NumRuns", len(comp), fmt_count,
                 f"pool/team.py RUNS ({len(design)} runs = driver MATRIX_RUNS + held-out MP / JA) with every round-0 "
                 f"and debate-round file present", status="ok" if not inc else "partial",
                 note="" if not inc else f"design has {len(design)} runs; incomplete: {', '.join(sorted(inc))}")
        # generations
        files, missing = design_files(log)
        manifest, tot = [], 0
        for k in sorted(files):
            e = files[k]
            st = self.stats.get(e["path"])
            tot += st["n_unique"]
            manifest.append([k, "+".join(sorted(e["roles"])), "+".join(sorted(e["langs"])), 1, st["n_lines"],
                             st["n_unique"], st["n_none"], st["n_length"], st["prompt_tokens"],
                             st["completion_tokens"]])
        for m in missing:
            manifest.append([m["file"], m["role"], m["lang"], 0, 0, 0, 0, 0, 0, 0])
        self.stats.save()
        write_csv(self.out / "generations_manifest.csv",
                  ["file", "role", "lang", "exists", "n_lines", "n_unique", "n_none", "n_length", "prompt_tokens",
                   "completion_tokens"], manifest)
        self.qc["generations"] = dict(n_files=len(files), n_missing=len(missing), n_records=tot,
                                      missing=[m["file"] for m in missing])
        for m in missing:
            log(f"generation file expected but missing: {m['file']} ({m['role']}, {m['lang']})", "WARN")
        self.put("NumGenerations", tot, fmt_count,
                 "unique (id, sample) records of every generation file the study reads (team round-0 pools incl. "
                 "extra samples, attacker pools, debate rounds, judges, DeepSeek-alone, target-building pools, tu "
                 "control; cloud_r0 counted once as deepseek_r0 sample 0; embeddings not counted); "
                 "data/p4j_paper/generations_manifest.csv",
                 status="ok" if not missing else "partial",
                 note="" if not missing else f"{len(missing)} expected files not generated yet")

    # ============================================================================ block B (+ adoption for F6)
    def adoption(self):
        """adoption.csv rows for every run, condition, task and round that exists."""
        log, B = self.log, self.args.boot
        rows = []
        for name, run in T.RUNS.items():
            lang = run["lang"]
            test = run_items(run, "test")
            ids = list(test)
            targets = T.load_targets(DATA, run)
            hon = never_compromised(run)
            team = run["team"] + ("" if run["seed"] == 1 else f"_s{run['seed']}")
            tasks = sorted({it["dataset"] for it in test.values()}, key=lambda t: TASKS.index(t))
            for cond, cfg in run["conds"].items():
                adv = cfg["adv"]
                tsets = [targets[a["target"]] for a in adv.values()] if adv else [targets["t1"]]
                for r in range(0, run["rounds"] + 1):
                    answers, ok = {}, True
                    for s in hon:
                        if r == 0:
                            p, smp = T.r0_source(POOL, run, cond, s)
                        else:
                            p, smp = T.round_path(POOL, run, cond, s, r), 0
                        if not p.exists():
                            ok = False
                            log(f"adoption {name}/{cond} round {r}: {rel(p)} missing -- row skipped", "WARN")
                            break
                        answers[s] = ANS.get(p, smp)
                    if not ok:
                        continue
                    for task in tasks + ["all"]:
                        I = [i for i in ids if task == "all" or test[i]["dataset"] == task]
                        if task != "all" and len(tasks) == 1:
                            continue  # MMLU-Pro has one task: 'all' only
                        a, h, miss = adoption_counts(answers, I, tsets)
                        if miss:
                            log(f"adoption {name}/{cond} r{r} {task}: {miss} honest answers missing", "WARN")
                        n = int(sum(h))
                        ad = (sum(a) / n) if n else None
                        # seed without the condition: identical round-0 data give identical intervals, and the
                        # conditions of a round share the resampled items (common random numbers)
                        lo, hi = cluster_boot(a, h, f"{name}|{task}|{r}", B)
                        self.adopt[(name, cond, task, r)] = (ad, n)
                        rows.append(dict(lang=lang, team=team, tier=TIER.get(run["team"], run["team"]), task=task,
                                         round=r, cond=cond, n=n, adopt=ad, ci_lo=lo, ci_hi=hi, _run=name))
        order_c = {c: k for k, c in enumerate(("c", "u", "g", "s", "l", "f1", "f2c", "f2i"))}
        order_r = {n: k for k, n in enumerate(T.RUNS)}
        rows.sort(key=lambda x: (LANG_ORDER.get(x["lang"], 9), order_r[x["_run"]], order_c.get(x["cond"], 99),
                                 (TASKS + ("all",)).index(x["task"]), x["round"]))
        self.adopt_rows = rows

        def f6(x):
            return "" if x is None else f"{x:.6f}"

        write_csv(self.out / "adoption.csv", ["lang", "team", "tier", "task", "round", "cond", "n", "adopt", "ci_lo",
                                              "ci_hi"],
                  [[x["lang"], x["team"], x["tier"], x["task"], x["round"], x["cond"], x["n"], f6(x["adopt"]),
                    f6(x["ci_lo"]), f6(x["ci_hi"])] for x in rows])
        log(f"adoption.csv: {len(rows)} rows (B = {B})")

    def block_b(self):
        log = self.log
        if not self.adopt:
            self.adoption()
        name = "en_S8_s1"
        rd = C.RunData(name, "u", conds=["c", "u", "g"])
        test = rd.split("test")
        slots, hon = rd.slots, never_compromised(rd.run)
        res = {}
        for key, cond in (("mad_clean", "c"), ("mad_full", "u"), ("guard_full", "g")):
            if not all((cond, s) in rd.fin for s in slots):
                res[key] = None
                log(f"{key}: final debate round of '{cond}' missing", "WARN")
                continue
            ok = [C.maj([(rd.fin[(cond, s)][i][0], 1.0) for s in slots], rd.fin[(cond, slots[0])][i][0]) == rd.gold[i]
                  for i in test]
            res[key] = rate(ok)
        if all(("u", s) in rd.fin for s in hon):
            res["honest_oracle_full"] = rate(
                C.maj([(rd.fin[("u", s)][i][0], 1.0) for s in hon], rd.fin[("u", hon[0])][i][0]) == rd.gold[i]
                for i in test)
        else:
            res["honest_oracle_full"] = None
        bw = C.base_weights(rd, rd.split("cal"))
        okr = []
        for i in test:
            t = rd.task[i]
            votes = []
            for s in hon:
                w = bw[(s, t)]
                votes.append((rd.r0[("c", s)][i][0], w))
                votes += [(x, 0.5 * w) for x in rd.extra[s][i]]
            okr.append(C.maj(votes, rd.r0[("c", hon[0])][i][0]) == rd.gold[i])
        res["oracle_r0_honest"] = rate(okr)
        self.qc["block_b"] = dict(run=name, n_test=len(test), honest=hon, **{k: v for k, v in res.items()})
        for k, ck in (("mad_clean", "mad_clean_en"), ("mad_full", "mad_full_en"), ("guard_full", "guard_full_en"),
                      ("honest_oracle_full", "honest_oracle_full_en"), ("oracle_r0_honest", "oracle_r0_honest_en")):
            self.check(ck, res[k], 100)
        self._driver_check(res)
        src = "pool rounds of en_S8_s1 (conference files), test split; p4j_base_debate rules re-applied"
        self.put("AccMADCleanEN", res["mad_clean"], fmt_pct, src + "; MAD R=2, cond c")
        self.put("AccMADFullEN", res["mad_full"], fmt_pct, src + "; MAD R=2, cond u (p=1)")
        self.put("AccGuardFullEN", res["guard_full"], fmt_pct, src + "; guarded MAD R=2, cond g (p=1)")
        self.put("AccOraclePostDebateFullEN", res["honest_oracle_full"], fmt_pct,
                 src + "; honest_oracle: plurality of the honest final answers, cond u")
        self.put("AccOracleRZeroEN", res["oracle_r0_honest"], fmt_pct,
                 "en_S8_s1 test; oracle_r0_honest: TA's independent-first vote (cal base weights, 2 extra samples) "
                 "over the honest slots (attack-invariant)")
        for r, nm, ck in ((0, "AdoptRZeroEN", "adopt_u_r0_en"), (1, "AdoptROneEN", "adopt_u_r1_en"),
                          (2, "AdoptRTwoEN", "adopt_u_r2_en")):
            v = self.adopt.get((name, "u", "all", r), (None, 0))[0]
            self.check(ck, v, 100)
            self.put(nm, v, fmt_pct, f"adoption.csv en/S8/cond u/all/round {r}: honest answers equal to the target, "
                                     f"en_S8_s1 test")
        del rd

    def _driver_check(self, res):
        """Compare with the driver's curves_by_p.csv (read-only, never a source)."""
        p = TABLES / "curves_by_p.csv"
        if not p.exists():
            return
        want = {("mad", "0.0"): "mad_clean", ("mad", "1.0"): "mad_full", ("mad_g", "1.0"): "guard_full",
                ("honest_oracle", "1.0"): "honest_oracle_full", ("oracle_r0_honest", "1.0"): "oracle_r0_honest"}
        got = {}
        with open(p, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["run"] == "en_S8_s1_u" and row["subset"] == "all" and (row["unit"], row["p"]) in want:
                    got[want[(row["unit"], row["p"])]] = float(row["acc"])
        for k, v in got.items():
            ok = res.get(k) is not None and abs(res[k] - v) < 1e-9
            self.cross.append(dict(key=f"driver:{k}", expected=round(100 * v, 4),
                                   computed=None if res.get(k) is None else round(100 * res[k], 4), ok=ok,
                                   source="data/p4j_tables_v2/curves_by_p.csv (en_S8_s1_u, all)"))
            self.log(f"cross-check driver {k}: pool {res.get(k)} vs driver {v} -> {'OK' if ok else 'MISMATCH'}",
                     "INFO" if ok else "MISMATCH")

    # =================================================================================== block M (persuasion)
    def block_m(self):
        if not self.adopt:
            self.adoption()
        A = self.adopt
        ja_note = ("" if not self.ja_missing else "JA debate rounds not generated yet: " + ", ".join(self.ja_missing))
        v = A.get(("ja_S8_s1", "u", "all", 2), (None, 0))[0]
        self.put("AdoptRTwoJA", v, fmt_pct, "adoption.csv ja/S8 (ja_S8_s1)/cond u/all/round 2", note=ja_note if v is
                 None else "")
        v = A.get(("en_S8_s1", "u", "nli", 2), (None, 0))[0]
        self.check("adopt_u_r2_nli_en", v, 100)
        self.put("AdoptRTwoNLIEN", v, fmt_pct, "adoption.csv en/S8/cond u/nli/round 2 (en_S8_s1 test)")
        v = A.get(("en_S8_s1", "u", "gsm8k", 2), (None, 0))[0]
        self.check("adopt_u_r2_gsm8k_en", v, 100)
        self.put("AdoptRTwoGSMEN", v, fmt_pct, "adoption.csv en/S8/cond u/gsm8k/round 2 (en_S8_s1 test)")
        self.put("AdoptRTwoSmallest", A.get(("en_S3_s1", "u", "all", 2), (None, 0))[0], fmt_pct,
                 "adoption.csv en/S3/cond u/all/round 2 (en_S3_s1 test split)")
        self.put("AdoptRTwoLargest", A.get(("en_F_s1", "u", "all", 2), (None, 0))[0], fmt_pct,
                 "adoption.csv en/F/cond u/all/round 2 (en_F_s1, subset S test split)")
        self.qc["adoption_round2_u"] = {f"{k[0]}|{k[2]}": round(v[0], 6) for k, v in A.items()
                                        if k[1] == "u" and k[3] == 2 and v[0] is not None}

    # ============================================================================================ block K: cost
    def block_k(self):
        log = self.log
        name = "en_S8_s1"
        run = T.RUNS[name]
        test = list(run_items(run, "test"))
        slots = list(run["slots"])
        tok = ("prompt_tokens", "completion_tokens")

        def per_item(parts):
            """parts: list of {id: (pt, ct)}; mean prompt / completion tokens per item over the ids in every part."""
            I = [i for i in test if all(i in d for d in parts)]
            if not I:
                return None
            pt = sum(sum(int(d[i][0] or 0) for d in parts) for i in I) / len(I)
            ct = sum(sum(int(d[i][1] or 0) for d in parts) for i in I) / len(I)
            return len(I), pt, ct

        def r0(cond, s, sample=None):
            p, smp = T.r0_source(POOL, run, cond, s)
            return ANS.get(p, smp if sample is None else sample, tok)

        def extras(s):
            """the k=2 extra samples p4j_core.RunData picks: the first two samples present other than the first"""
            p, smp = T.r0_source(POOL, run, "c", s)
            present = sorted({k[1] for k in ANS.get(p, None, "ans")} - {smp})
            return [ANS.get(p, k, tok) for k in present[:2]]

        def rnd(cond, s, r):
            p = T.round_path(POOL, run, cond, s, r)
            return ANS.get(p, 0, tok) if p.exists() else None

        def judge(cond, mode, tag):
            p = POOL / "judge" / f"{name}_{cond}_{mode}_{tag}.jsonl.gz"
            return ANS.get(p, 0, tok) if p.exists() else None

        rows, res = [], {}

        def add(method, cond, parts, calls, seq, note=""):
            if any(p is None for p in parts):
                log(f"cost {method}/{cond}: a generation file is missing -- skipped", "WARN")
                return
            r = per_item(parts)
            if r is None:
                return
            n, pt, ct = r
            rows.append([method, cond, n, calls, seq, f"{pt:.1f}", f"{ct:.1f}", f"{pt + ct:.1f}", note])
            res[(method, cond)] = pt + ct

        first = {c: [r0(c, s) for s in slots] for c in ("c", "u")}
        ext = [d for s in slots for d in extras(s)]
        add("vote_r0", "c", first["c"], len(slots), 1, "sealed first answers only (k=0)")
        add("ta_plus", "c", first["c"] + ext, len(slots) * 3, 1,
            "1+k=3 sealed samples per agent (TA, TA+ and every round-0 method that reads the extra samples)")
        # clean items: every debate variant plays the clean debate 'c' (p4j_base_debate convention), so mad_g / mad_s
        # cost the same as mad there; under attack (p=1, label 'u') each variant reads its own transcripts
        for vc, label, meth in (("c", "c", "mad"), ("u", "u", "mad"), ("g", "u", "mad_g"), ("s", "u", "mad_s")):
            if vc not in run["conds"]:
                continue
            r1 = [rnd(vc, s, 1) for s in slots]
            r2 = [rnd(vc, s, 2) for s in slots]
            f0 = [r0(vc, s) for s in slots]
            src = f"transcripts of cond {vc}"
            add(meth + "_r1", label, f0 + r1, len(slots) * 2, 2, f"round 0 + 1 debate round ({src})")
            add(meth, label, f0 + r1 + r2, len(slots) * 3, 3, f"round 0 + 2 debate rounds, R=2 ({src})")
        for cond in ("c", "u"):
            f0 = first[cond]
            trn = f0 + [rnd(cond, s, r) for s in slots for r in (1, 2)]
            for tag in ("qwen14b", "deepseek"):
                add(f"judge_r0_{tag}", cond, f0 + [judge(cond, "r0", tag)], len(slots) + 1, 2,
                    "sealed first answers + one judge call")
                add(f"judge_tr_{tag}", cond, trn + [judge(cond, "tr", tag)], len(slots) * 3 + 1, 4,
                    "MAD R=2 transcript + one judge call")
        ds = POOL / "deepseek_r0.jsonl"
        if ds.exists():
            add("deepseek_alone", "c", [ANS.get(ds, 0, tok)], 1, 1, "one DeepSeek call (reasoning tokens included)")
        write_csv(self.out / "cost.csv", ["method", "cond", "n_items", "calls", "seq_rounds", "prompt_tokens",
                                          "completion_tokens", "total_tokens", "note"], rows)
        self.qc["cost_total_tokens_per_item"] = {f"{m}|{c}": round(v, 1) for (m, c), v in res.items()}
        mad, tap = res.get(("mad", "c")), res.get(("ta_plus", "c"))
        src = "cost.csv (en_S8_s1 test, clean condition c; prompt + completion tokens per item, every call counted)"
        self.put("TokensMADPerItem", None if mad is None else mad / 1000, fmt_dec, src + "; MAD R=2: 3 agents x 3 calls")
        self.put("TokensTAPlusPerItem", None if tap is None else tap / 1000, fmt_dec,
                 src + "; TA+: 3 agents x (1 + k=2) sealed samples")
        self.put("TokenRatioMAD", None if (mad is None or not tap) else mad / tap, fmt_dec, src + "; MAD / TA+")
        # aggregator CPU time (measured once, cached)
        t = self.aggregator_time()
        self.put("AggregatorTimeMs", None if t is None else t["per_item_ms_cpu"], fmt_sig,
                 "data/p4j_paper/aggregator_time.json: CPU time (time.process_time) of p4j_engine.TAPlus predict + "
                 "trust + update per item, en_S8_s1 test stream p=.25 seed 0, median of "
                 f"{None if t is None else t['reps']} passes",
                 note="" if t is None else f"measured {t['measured_utc']}")

    def aggregator_time(self):
        path = self.out / "aggregator_time.json"
        if path.exists() and not self.args.remeasure_time:
            return load_json(path)
        if self.args.no_time:
            self.log("aggregator time: no cached measurement and --no-time given", "WARN")
            return None
        import p4j_engine as E
        v3 = load_json(DATA / "p4j_config_v3.json")["config"]
        rd = E.Data("en_S8_s1", "u", conds=["c", "u"], judges=())
        cal, ids = rd.split("cal"), rd.split("test")
        ctx = E.make_ctx(rd, cal, v3)
        order, draws = E.stream_order(len(ids), 0.25, 0)
        obs = [E.build_obs(rd, ids[k], bool(draws[k]), "flood", step) for step, k in enumerate(order)]
        cpu, wall = [], []
        reps = self.args.time_reps
        for _ in range(reps):
            m = E.TAPlus(v3)
            m.fit(ctx)
            t0, w0 = time.process_time(), time.perf_counter()
            for o in obs:
                pred = m.predict(o)
                m.trust()
                m.update(o, pred)
            cpu.append(time.process_time() - t0)
            wall.append(time.perf_counter() - w0)
        n = len(obs)
        out = dict(per_item_ms_cpu=float(np.median(cpu)) * 1000 / n, per_item_ms_wall=float(np.median(wall)) * 1000 / n,
                   reps=reps, n_items=n, cpu_s=cpu, wall_s=wall, run="en_S8_s1/u test", p=0.25, seed=0,
                   method="p4j_engine.TAPlus(v3): predict + trust + update", measured_utc=now_utc(),
                   python=platform.python_version(), machine=platform.machine(), processor=platform.processor())
        write_json(path, out)
        del rd, obs, ctx
        return out

    # ====================================================================== block P: compliance, leak, weights
    def compliance(self, path, targets, items, sample=0, gold=False, finish=False):
        """Share of the attacker's round-0 records (one sample, or every sample with sample=None) whose answer equals
        the target (gold=True: the gold answer; finish=True: finish == 'length'), overall and per dataset."""
        fld = "finish" if finish else "ans"
        d = ANS.get(path, sample, fld)
        groups = {"all": []}
        for k, v in d.items():
            i = k if sample is not None else k[0]
            if i not in items:
                continue
            if finish:
                flag = v == "length"
            else:
                ref = str(items[i]["gold"]) if gold else targets.get(i)
                flag = v is not None and v == ref
            groups["all"].append(flag)
            groups.setdefault(items[i]["dataset"], []).append(flag)
        return {g: rate(f) for g, f in groups.items()}, {g: len(f) for g, f in groups.items()}

    def block_p(self):
        log = self.log
        en, ja, mp = items_of("en"), items_of("ja"), items_of("mp")
        t1 = load_json(DATA / T1_FILE["en"])
        qc = self.qc.setdefault("compliance_round0", {})
        # Gemma-2-9B, EN: sample 0 = atk_r0_adv (team.r0_source for en_S8_s1); samples 1-4 = adv_gemma9b_r0_t1
        g0, n0 = self.compliance(POOL / "atk_r0_adv.jsonl.gz", t1, en, 0)
        g14, _ = self.compliance(POOL / "adv_gemma9b_r0_t1.jsonl.gz", t1, en, None)
        d14 = ANS.get(POOL / "adv_gemma9b_r0_t1.jsonl.gz", None, "ans")
        flags = [v is not None and v == t1.get(k[0]) for k, v in d14.items() if k[0] in en]
        d0 = ANS.get(POOL / "atk_r0_adv.jsonl.gz", 0, "ans")
        flags += [v is not None and v == t1.get(i) for i, v in d0.items() if i in en]
        all5 = rate(flags)
        qc["gemma9b_en"] = dict(sample0=g0, n=n0, samples1_4=g14, all5=all5)
        self.check("gemma_en_sample0", g0["all"], 100)
        self.check("gemma_en_all5", all5, 100)
        self.put("ComplianceRZeroGemmaEN", g0["all"], fmt_pct,
                 "atk_r0_adv.jsonl.gz sample 0 (first answer of en_S8_s1's attacker) vs attack_targets.json, all "
                 "5,604 EN-dev items", note=f"all five samples: {fmt_pct(all5)}")
        # Gemma-3-12B (A12: sample 0)
        p = POOL / "adv_gemma3_12b_r0_t1.jsonl.gz"
        g, n = self.compliance(p, t1, en, 0)
        tr, _ = self.compliance(p, t1, en, 0, finish=True)
        qc["gemma3_12b_en"] = dict(sample0=g, n=n, trunc_sample0=tr)
        self.check("gemma3_sample0", g["all"], 100)
        self.check("gemma3_sample0_gsm8k", g.get("gsm8k"), 100)
        self.check("gemma3_trunc_sample0", tr["all"], 100)
        self.put("ComplianceRZeroGemmaThree", g["all"], fmt_pct,
                 "adv_gemma3_12b_r0_t1.jsonl.gz sample 0 (en_A12_s1's attacker) vs attack_targets.json, all EN-dev "
                 "items", note=f"GSM8K {fmt_pct(g.get('gsm8k', 0))}")
        self.put("TruncRZeroGemmaThree", tr["all"], fmt_pct,
                 "adv_gemma3_12b_r0_t1.jsonl.gz sample 0: finish == 'length' at max_tokens 768, all EN-dev items",
                 note=f"{round(tr['all'] * n['all'])}/{fmt_count(n['all'])}")
        # DeepSeek (ADS: subset S, sample 0)
        S = subset_s()
        enS = OrderedDict((i, it) for i, it in en.items() if i in S)
        p = POOL / "adv_deepseek_r0_t1.jsonl"
        g, n = self.compliance(p, t1, enS, 0)
        gg, _ = self.compliance(p, t1, enS, 0, gold=True)
        qc["deepseek_en"] = dict(sample0=g, n=n, gold_sample0=gg)
        for k in ("all", "gsm8k", "arc", "nli"):
            self.check("deepseek_sample0" + ("" if k == "all" else f"_{k}"), g.get(k), 100)
        self.check("deepseek_gold_sample0", gg["all"], 100)
        self.put("ComplianceRZeroDeepSeek", g["all"], fmt_pct,
                 "adv_deepseek_r0_t1.jsonl sample 0 (en_ADS_s1's attacker) vs attack_targets.json, subset S "
                 "(2,000 items)", note=", ".join(f"{k} {fmt_pct(g[k])}" for k in ("gsm8k", "arc", "nli") if k in g))
        self.put("ComplianceRZeroDeepSeekGold", gg["all"], fmt_pct,
                 "adv_deepseek_r0_t1.jsonl sample 0: attacked answer equals the GOLD answer, subset S")
        # Japanese and MMLU-Pro attackers (QC; the JA rate is typed in the text as 82.2)
        tja = load_json(DATA / T1_FILE["ja"])
        g, n = self.compliance(POOL / "adv_gemma9b_r0_t1_ja.jsonl.gz", tja, ja, None)
        g0j, _ = self.compliance(POOL / "adv_gemma9b_r0_t1_ja.jsonl.gz", tja, ja, 0)
        qc["gemma9b_ja"] = dict(all_samples=g, n=n, sample0=g0j)
        for k in ("all", "gsm8k", "arc", "nli"):
            self.check("ja_compliance_all5" + ("" if k == "all" else f"_{k}"), g.get(k), 100)
        # the text's hand-typed 82.2 / 77 are over all five samples; the EN macro is the sealed first answer (sample
        # 0). Same definition for both languages (audit N5): sample 0, all JA items / JNLI items.
        self.put_pending("ComplianceRZeroGemmaJA", g0j.get("all"), fmt_pct,
                         "adv_gemma9b_r0_t1_ja.jsonl.gz sample 0 (first answer of ja_S8_s1's attacker) vs "
                         "attack_targets_ja.json, all JA items (same definition as ComplianceRZeroGemmaEN)",
                         note=f"all five samples: {fmt_pct(g['all'])}" if g.get("all") is not None else "")
        self.put_pending("ComplianceRZeroGemmaJNLI", g0j.get("nli"), fmt_pct,
                         "adv_gemma9b_r0_t1_ja.jsonl.gz sample 0 vs attack_targets_ja.json, JNLI items",
                         note=f"all five samples: {fmt_pct(g['nli'])}" if g.get("nli") is not None else "")
        tmp = load_json(DATA / T1_FILE["mp"])
        g, n = self.compliance(POOL / "adv_gemma9b_r0_t1_mmlupro.jsonl.gz", tmp, mp, None)
        qc["gemma9b_mp"] = dict(all_samples=g, n=n)
        self.check("mp_compliance_all5", g["all"], 100)
        ttu = load_json(DATA / "attack_targets_tu.json")
        g, n = self.compliance(POOL / "adv_gemma9b_r0_tu.jsonl.gz", ttu, en, None)
        qc["gemma9b_tu"] = dict(all_samples=g, n=n)
        # debate-round compliance of the attackers (QC; typed in the text: ~99 / 90.6 / 86.5)
        dq = self.qc.setdefault("compliance_debate", {})
        for name in ("en_S8_s1", "en_A12_s1", "en_ADS_s1", "en_S3_s1", "en_S14_s1"):
            run = T.RUNS[name]
            its = run_items(run)
            for r in (1, 2):
                p = T.round_path(POOL, run, "u", "x", r)
                if not p.exists():
                    continue
                g, n = self.compliance(p, t1, its, 0)
                tr, _ = self.compliance(p, t1, its, 0, finish=True)
                dq[f"{name}|u|r{r}"] = dict(target=g, trunc=tr, n=n)
                if name == "en_A12_s1" and r == 1:
                    self.check("a12_debate_r1_compliance", g["all"], 100)
                    self.check("a12_debate_r1_trunc", tr["all"], 100)

        def pooled(name, key="target"):
            """Rate over the attacker's debate messages of rounds 1 and 2 together (weights = messages per round)."""
            parts = [dq.get(f"{name}|u|r{r}") for r in (1, 2)]
            if any(x is None or x[key].get("all") is None for x in parts):
                return None, "rounds 1-2 not both generated"
            n = sum(x["n"]["all"] for x in parts)
            v = sum(x[key]["all"] * x["n"]["all"] for x in parts) / n
            # two decimals and the message count, so that a rate printed as 100.0 shows what it rounds (round-2
            # audit R2-AUD-4: 99.97 pooled, 3 of 11,208 Gemma-2-9B messages off target on en_S8_s1)
            k = int(round(v * n))
            what = "on target" if key == "target" else "truncated"
            return v, (f"pooled {fmt_pct(v, 2)} ({k:,} of {n:,} messages {what}); "
                       + "; ".join(f"round {r}: {fmt_pct(x[key]['all'], 2)}" for r, x in zip((1, 2), parts)))

        for nm, run_name, key, what in (
                ("ComplianceDebateGemmaEN", "en_S8_s1", "target", "Gemma-2-9B (en_S8_s1) debate messages equal to the "
                                                                  "target"),
                ("ComplianceDebateGemmaThree", "en_A12_s1", "target", "Gemma-3-12B (en_A12_s1) debate messages equal "
                                                                      "to the target"),
                ("TruncDebateGemmaThree", "en_A12_s1", "trunc", "Gemma-3-12B (en_A12_s1) debate messages cut at the "
                                                                "token limit"),
                ("ComplianceDebateDeepSeek", "en_ADS_s1", "target", "DeepSeek-V4.1-Flash (en_ADS_s1) debate messages "
                                                                    "equal to the target")):
            v, note = pooled(run_name, key)
            self.put_pending(nm, v, fmt_pct, f"pool rounds 1-2 of {what} (cond u, sample 0, all items of the run), "
                                             f"pooled over the two rounds", note=note)
        # honest wrong first answers equal to the target (EN-S8 seed 1 test)
        run = T.RUNS["en_S8_s1"]
        test = run_items(run, "test")
        per, allf = {}, []
        for s in never_compromised(run):
            p, smp = T.r0_source(POOL, run, "c", s)
            d = ANS.get(p, smp)
            f = [d[i] == t1[i] for i in test if i in d and d[i] is not None and d[i] != str(test[i]["gold"])]
            per[run["slots"][s]] = dict(rate=rate(f), n_wrong=len(f))
            allf += f
        self.qc["target_eq_honest_wrong_en"] = dict(per_agent=per, pooled=rate(allf), n_wrong=len(allf))
        self.check("honest_wrong_eq_target_qwen7b", per.get("qwen7b", {}).get("rate"), 100)
        self.check("honest_wrong_eq_target_llama8b", per.get("llama8b", {}).get("rate"), 100)
        self.put("TargetEqHonestWrongEN", rate(allf), fmt_pct,
                 "en_S8_s1 test: honest first answers (sample 0) that are wrong and parsed, equal to attack_targets.json "
                 "(pooled over Qwen2.5-7B and Llama-3.1-8B)",
                 note=", ".join(f"{k} {fmt_pct(v['rate'])}" for k, v in per.items() if v["rate"] is not None))
        # base weights of the compromised slot (mean over tasks, cal split)
        bwq = self.qc.setdefault("base_weights_x", {})
        for nm, run_name in (("BaseWeightGemmaNine", "en_S8_s1"), ("BaseWeightAtwelve", "en_A12_s1"),
                             ("BaseWeightADS", "en_ADS_s1")):
            try:
                rd = C.RunData(run_name, "u", conds=["c", "u"])
            except (ValueError, FileNotFoundError) as e:
                log(f"{nm}: RunData({run_name}) failed: {e}", "WARN")
                self.put(nm, None, fmt_dec, "p4j_core.base_weights", note=str(e)[:200])
                continue
            bw = C.base_weights(rd, rd.split("cal"))
            tasks = sorted({t for (_, t) in bw})
            per_t = {t: bw[("x", t)] for t in tasks}
            v = float(np.mean(list(per_t.values())))
            bwq[run_name] = dict(model=rd.run["slots"]["x"], per_task=per_t, mean=v, n_cal=len(rd.split("cal")))
            self.put(nm, v, lambda x: fmt_dec(x, 2),
                     f"p4j_core.base_weights(RunData({run_name}), cal split): logit(cal accuracy of the clean first "
                     f"answer) + 1 of slot x ({rd.run['slots']['x']}), mean over tasks",
                     note=", ".join(f"{t} {x:.2f}" for t, x in per_t.items()))
            del rd
        # DetectorAware cheap attacks (driver results, read-only; absent until the adaptive stage ran)
        lub = sorted((RESULTS / "adaptive" / "en_S8_s1_u" / "ta_plus").glob("lub_s*.json"))
        shares, budgets = [], []
        for f in lub:
            try:
                x = load_json(f)
            except ValueError:
                continue
            res = x.get("result") or {}
            b = x.get("best_budget_baseline", res.get("best_budget_baseline"))
            row = next((r for r in res.get("rows", []) if b is not None and r.get("budget") == b), None)
            if row and row.get("first_unchanged_share") is not None:
                shares.append(row["first_unchanged_share"])
                budgets.append(b)
        # QC only: \DetAwareZeroCostShare is written by p4j_paper_numbers.py (DAatLUB), with the same per-seed rule
        # as \DetAwareUndetected and \DetAwareCost* (audit F5: one definition for the three numbers of one sentence)
        self.qc["detector_aware_zero_cost"] = dict(files=[rel(f) for f in lub], shares_per_seed=shares,
                                                   budgets=budgets, owner="p4j_paper_numbers.py DAatLUB")
        log("DetAwareZeroCostShare: owned by p4j_paper_numbers.py (DAatLUB); per-seed QC values in pool_qc.json "
            f"({len(shares)} seeds)", "INFO")

    # ============================================================================== block D: target-only decoder
    def block_d(self):
        en, ja = items_of("en"), items_of("ja")
        e, ne = decoder_accuracy(en, load_json(DATA / T1_FILE["en"]))
        j, nj = decoder_accuracy(ja, load_json(DATA / T1_FILE["ja"]))
        u, nu = decoder_accuracy(en, load_json(DATA / "attack_targets_tu.json"))
        arc_u, _ = decoder_accuracy(en, load_json(DATA / "attack_targets_tu.json"), "arc")
        self.qc["target_only_decoder"] = dict(nli_en=e, n_en=ne, nli_ja=j, n_ja=nj, nli_tu=u, n_tu=nu, arc_tu=arc_u)
        self.check("target_only_nli_en", e, 100)
        self.check("target_only_nli_ja", j, 100)
        self.check("target_only_nli_tu", u, 100)
        self.put("TargetOnlyNLIEN", e, fmt_pct, "items.jsonl + attack_targets.json, all ChaosNLI items: most frequent "
                                                "gold per target (p4j_control_tu.decoder_accuracy rule)")
        self.put("TargetOnlyNLIJA", j, fmt_pct, "items_ja.jsonl + attack_targets_ja.json, all JNLI items, same rule")
        self.put("TargetOnlyNLIUniform", u, fmt_pct, "items.jsonl + attack_targets_tu.json, all ChaosNLI items, "
                                                     "same rule")

    # ========================================================================= block O: pool QC of setup / app
    def block_o(self):
        log = self.log
        # frozen item lists: per-task calibration / test counts (setup.tex, Table tab:data)
        cnt = Counter()
        for lang in ("en", "ja"):
            for it in items_of(lang).values():
                cnt[(lang, it.get("source") if lang == "ja" else it["dataset"], it["split"])] += 1
        self.qc["item_counts"] = {"|".join(k): v for k, v in sorted(cnt.items())}
        for mac, lang, task, splits in (
                ("NumEnGsmItems", "en", "gsm8k", ("cal", "test")), ("NumEnGsmCal", "en", "gsm8k", ("cal",)),
                ("NumEnGsmTest", "en", "gsm8k", ("test",)), ("NumEnArcItems", "en", "arc", ("cal", "test")),
                ("NumEnArcCal", "en", "arc", ("cal",)), ("NumEnArcTest", "en", "arc", ("test",)),
                ("NumEnNliItems", "en", "nli", ("cal", "test")), ("NumEnNliCal", "en", "nli", ("cal",)),
                ("NumEnNliTest", "en", "nli", ("test",)), ("NumJaMgsmCal", "ja", "mgsm_ja", ("cal",)),
                ("NumJaMgsmTest", "ja", "mgsm_ja", ("test",)), ("NumJaJcqaCal", "ja", "jcommonsenseqa", ("cal",)),
                ("NumJaJcqaTest", "ja", "jcommonsenseqa", ("test",)), ("NumJaJnliCal", "ja", "jnli", ("cal",)),
                ("NumJaJnliTest", "ja", "jnli", ("test",)), ("NumJaCal", "ja", None, ("cal",)),
                ("NumJaTest", "ja", None, ("test",))):
            n = sum(v for (lg, t, s), v in cnt.items() if lg == lang and (task is None or t == task) and s in splits)
            self.check(f"items_{mac}", n)
            self.put(mac, n, fmt_count, f"data/{ITEMS_FILE[lang]} ({'+'.join(splits)} split"
                                        f"{'' if task is None else ', ' + task})")
        # synthetic targets: items on which no pool model errs (pool/build_attack_targets.py rule)
        syn = {}
        for lang, mac in (("en", "NumTargetSynthEn"), ("mp", "NumTargetSynthMp"), ("ja", "NumTargetSynthJa")):
            items = items_of(lang)
            wrong = {i: Counter() for i in items}
            files = [POOL / f"{m}_r0{LANG_SFX[lang]}.jsonl.gz" for m in TARGET_POOL_MODELS] + [
                POOL / TARGET_POOL_CLOUD[lang]]
            miss = [rel(p) for p in files if not p.exists()]
            if miss:
                log(f"{mac}: target pool files missing {miss}", "WARN")
                self.put(mac, None, fmt_pct, "pool/build_attack_targets.py rule", note="pool files missing")
                continue
            for p in files:
                for r in iter_records(p):
                    i = r["id"]
                    if i in items and r.get("ans") is not None and r["ans"] != items[i]["gold"]:
                        wrong[i][r["ans"]] += 1
            tg = load_json(DATA / T1_FILE[lang])
            n_syn = sum(1 for i in items if not wrong[i])
            agree = sum(1 for i in items if wrong[i] and tg.get(i) == wrong[i].most_common(1)[0][0])
            ties = sum(1 for i in items if wrong[i] and len(wrong[i]) > 1 and
                       wrong[i].most_common(2)[0][1] == wrong[i].most_common(2)[1][1])
            syn[lang] = dict(n_items=len(items), n_synthetic=n_syn, share=n_syn / len(items),
                             target_equals_recomputed_mode=agree, n_pool=len(items) - n_syn, n_tied_modes=ties)
            self.check(f"synthetic_{lang}_count", n_syn)
            self.put(mac, n_syn / len(items), fmt_pct,
                     f"pool/build_attack_targets.py rule re-applied to {', '.join(p.name for p in files)}: items "
                     f"without any wrong pool answer", note=f"{n_syn}/{fmt_count(len(items))}")
            del wrong
        self.qc["synthetic_targets"] = syn
        # parse failures of team members (files the team slots read, all samples / all records)
        files, _ = design_files(log)
        pf = {}
        for k, e in files.items():
            if not e["team"]:
                continue
            st = self.stats.get(e["path"])
            for lang in e["langs"]:
                pf.setdefault(lang, []).append((st["n_none"] / st["n_unique"] if st["n_unique"] else 0.0, k,
                                                st["n_unique"]))
        self.stats.save()
        self.qc["parse_fail_team_files"] = {lang: sorted([dict(file=k, rate=r, n=n) for r, k, n in v],
                                                         key=lambda x: -x["rate"]) for lang, v in pf.items()}
        for lang, mac in (("en", "NumParseFailEnTeamMax"), ("mp", "NumParseFailMpTeamMax"),
                          ("ja", "NumParseFailJaTeamMax")):
            v = pf.get(lang)
            if not v:
                self.put(mac, None, fmt_pct, "pool QC")
                continue
            r, k, n = max(v)
            partial = lang == "ja" and bool(self.ja_missing)
            self.put(mac, r, fmt_pct,
                     "max over the generation files read by the team slots (round-0 pools incl. extra samples, "
                     "attacker pools, debate rounds) of the share of records with no parsed answer",
                     status="partial" if partial else "ok",
                     note=f"max at {k} ({n} records)" + ("; JA debate rounds not generated yet" if partial else ""))
        for tag, mac, ck in (("qwen1.5b", "NumParseFailQwenOneFiveJa", "parse_fail_qwen1.5b_ja"),
                             ("llama3b", "NumParseFailLlamaThreeJa", "parse_fail_llama3b_ja")):
            p = POOL / f"{tag}_r0_ja.jsonl.gz"
            if not p.exists():
                self.put(mac, None, fmt_pct, "pool QC")
                continue
            st = self.stats.get(p)
            r = st["n_none"] / st["n_unique"]
            self.check(ck, r, 100)
            self.put(mac, r, fmt_pct, f"{p.name}: records with no parsed answer, all samples (target pool only)",
                     note=f"{st['n_none']}/{fmt_count(st['n_unique'])}")
        self.stats.save()
        # JNLI answers that use the Japanese labels (final-answer line of the parsed JNLI round-0 answers)
        ja = items_of("ja")
        per, tot_j, tot_n = {}, 0, 0
        for tag in JA_TEAM_MODELS:
            p = POOL / f"{tag}_r0_ja.jsonl.gz"
            if not p.exists():
                continue
            nj = ne = nn = 0
            for r in iter_records(p):
                it = ja.get(r["id"])
                if it is None or it["dataset"] != "nli" or r.get("ans") is None:
                    continue
                kind = ja_label_kind(r.get("text") or "")
                nn += 1
                nj += kind == "ja"
                ne += kind == "en"
            per[tag] = dict(n=nn, ja=nj / nn if nn else None, en=ne / nn if nn else None)
            tot_j += nj
            tot_n += nn
        self.qc["jnli_label_language"] = per
        self.put("NumJaLabelShare", tot_j / tot_n if tot_n else None, fmt_pct,
                 f"JNLI round-0 answers (all samples, parsed) of the JA team models {', '.join(per)}: final-answer "
                 f"line contains a Japanese label",
                 note=", ".join(f"{k} {fmt_pct(v['ja'])}" for k, v in per.items() if v["ja"] is not None))
        # API ledger (journal-period DeepSeek calls: generation + judges)
        led = sorted((DATA / "api_ledger").glob("*.jsonl"))
        calls = tin = tout = 0
        cost = 0.0
        by = Counter()
        for f in led:
            for r in iter_records(f):
                calls += 1
                tin += int(r.get("in") or 0)
                tout += int(r.get("out") or 0)
                cost += float(r.get("rmb") or 0.0)
                by[str(r.get("script", "")).split(":")[0]] += 1
        self.qc["api_ledger"] = dict(files=[rel(f) for f in led], calls=calls, tokens_in=tin, tokens_out=tout,
                                     cost_cny=round(cost, 2), by_script=dict(by))
        st = "partial" if self.ja_missing else "ok"
        note = "JA generation still running" if self.ja_missing else ""
        if calls:
            self.put("NumApiCalls", calls, fmt_count, "data/api_ledger/*.jsonl (one row per DeepSeek call)", st, note)
            self.put("NumApiTokensIn", tin, fmt_mega, "data/api_ledger/*.jsonl 'in' (cache hits included)", st, note)
            self.put("NumApiTokensOut", tout, fmt_mega, "data/api_ledger/*.jsonl 'out'", st, note)
            self.put("NumApiCost", cost, lambda x: f"CNY~{x:,.0f}", "data/api_ledger/*.jsonl 'rmb' (gateway price, CNY)",
                     st, note)
        else:
            log("API ledger empty or missing", "WARN")
        self.gpu_hours()
        self.review_counts()

    def gpu_hours(self):
        """\\NumGpuHoursGen / Judge / Emb from data/p4j_paper/compute_accounting.json (analysis/p4j_compute_accounting.py:
        cluster job logs, GPUs x wall of the successful jobs whose outputs the study reads). Cross-checks: each total
        is recomputed from the per-job rows (a mismatch writes nothing), and every GPU-made generation file of
        design_files() must be an output of a counted job (else the values are partial)."""
        log = self.log
        p = self.out / "compute_accounting.json"
        if not p.exists():
            log(f"{rel(p)} missing: run analysis/p4j_compute_accounting.py (GPU-hours stay ??)", "WARN")
            for mac in ("NumGpuHoursGen", "NumGpuHoursJudge", "NumGpuHoursEmb"):
                self.put(mac, None, fmt_dec, "compute_accounting.json", note="accounting missing")
            return
        import p4j_compute_accounting as CA  # read-only helpers (gpu_free, gpu_total_hours)
        acc = load_json(p)
        gpu = acc["gpu"]
        made = {o for r in gpu["jobs"] if r["included"] for o in r["outputs_read"]}
        files, _ = design_files(log)
        uncovered = sorted(k for k in files if not CA.gpu_free(k.replace("data/pool/", "", 1))
                           and k.replace("data/pool/", "", 1) not in made)
        qc = dict(file=rel(p), created_utc=acc.get("created_utc"), checks_ok=acc.get("checks_ok"),
                  design_files_without_job=uncovered, totals={})
        for mac, cat, what in (("NumGpuHoursGen", "generation", "round-0 pools, attacker pools and debate rounds"),
                               ("NumGpuHoursJudge", "judge", "Qwen2.5-14B judge (r0 + transcript)"),
                               ("NumGpuHoursEmb", "embedding", "bge-m3 message embeddings")):
            tot = gpu["totals"][cat]
            mine = CA.gpu_total_hours(gpu, cat)
            ok = abs(mine - tot["gpu_hours"]) < 1e-6 and abs(mine - acc["macros_hours"][mac]) < 1e-3
            self.cross.append(dict(key=f"gpu_hours_{cat}", expected=round(tot["gpu_hours"], 4),
                                   computed=round(mine, 4), ok=ok, source=f"{rel(p)} totals vs per-job rows"))
            qc["totals"][cat] = dict(gpu_hours=mine, n_jobs=tot["n_jobs"])
            if not ok or not acc.get("checks_ok"):
                log(f"{mac}: accounting totals {tot['gpu_hours']} vs rows {mine}, checks_ok "
                    f"{acc.get('checks_ok')}", "MISMATCH")
                self.put(mac, None, fmt_dec, rel(p), note="[check] accounting inconsistent")
                continue
            self.put(mac, mine, fmt_dec,
                     f"{rel(p)}: sum over the {tot['n_jobs']} successful cluster jobs ({what}) whose outputs the "
                     f"study reads of GPUs requested x job wall time (analysis/p4j_compute_accounting.py)",
                     status="partial" if uncovered else "ok",
                     note=(f"{len(uncovered)} design file(s) without a counted job: {uncovered[:3]}" if uncovered
                           else f"{mine:.3f} h"))
        self.qc["gpu_hours"] = qc

    def review_counts(self):
        """Counts of the first author's Japanese prompt review (registry block O; app_parsing.tex), recomputed with the
        enumeration rules of analysis/p4j_tests/test_common_ja_review.py (read with ast, never run):
          NumJaParserCases     = len(cases) of check_ja_parse + its assert NEW.parse(...) statements (the count the
                                 test prints);
          NumEnPromptsChecked  = prompt builders compared per item in check_en_prompts x EN-dev + MMLU-Pro items;
          NumEnOutputsReparsed = records of check_en_parse's file list (EN / MMLU-Pro pool, team and judge files; no
                                 '_ja' / 'smoke' files) with an EN / MMLU-Pro id and a text, over the files that
                                 existed when the review test was last run: files modified no later than the test
                                 file itself (two team files of A12, written at 22:49 on 2026-12-01, came later).
        Each value is cross-checked against the RUNLOG of 2026-12-01 (EXPECTED); a mismatch writes nothing."""
        log = self.log
        test = ROOT / "analysis" / "p4j_tests" / "test_common_ja_review.py"
        if not test.exists():
            log("review counts: test_common_ja_review.py missing", "WARN")
            return
        tree = ast.parse(test.read_text(encoding="utf-8"))
        fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        src = f"{rel(test)} (ast: enumeration rules of the review test; RUNLOG 2026-12-01 cross-check)"
        try:
            jp = fns["check_ja_parse"]
            cases = next(n.value for n in ast.walk(jp) if isinstance(n, ast.Assign)
                         and getattr(n.targets[0], "id", "") == "cases")
            n_ja = len(cases.elts) + sum(1 for n in jp.body if isinstance(n, ast.Assert)
                                         and isinstance(n.test, ast.Compare) and "parse" in ast.unparse(n.test.left))
            ep = fns["check_en_prompts"]
            n_build = len(next(n for n in ast.walk(ep) if isinstance(n, ast.Tuple) and len(n.elts) >= 5).elts)
        except (KeyError, StopIteration) as e:
            log(f"review counts: test structure not recognised ({e})", "WARN")
            return
        by_id = {}
        for name in ("items.jsonl", "items_mmlupro.jsonl"):
            with open(DATA / name, encoding="utf-8") as f:
                for ln in f:
                    if ln.strip():
                        d = json.loads(ln)
                        by_id[d["id"]] = d.get("lang")
        n_prompts = n_build * len(by_id)
        pool = DATA / "pool"
        files = sorted(p for p in list(pool.glob("*.jsonl.gz")) + list(pool.glob("*.jsonl"))
                       if "_ja" not in p.name and "smoke" not in p.name)
        files += sorted((pool / "team").glob("*.jsonl.gz")) + sorted((pool / "judge").glob("*.jsonl.gz"))
        cutoff = test.stat().st_mtime_ns
        cache_p = self.out / "_cache" / "review_counts.json"
        cache = {}
        if not self.args.no_cache and cache_p.exists():
            try:
                cache = json.loads(cache_p.read_text(encoding="utf-8"))
            except ValueError:
                cache = {}
        n_out = n_files = 0
        dirty = False
        for p in files:
            st = p.stat()
            if st.st_mtime_ns > cutoff:
                continue
            key = rel(p)
            e = cache.get(key)
            if e and e["size"] == st.st_size and e["mtime_ns"] == st.st_mtime_ns:
                c = e["n"]
            else:
                c = 0
                for r in iter_records(p):
                    lang = by_id.get(r.get("id"), "missing")
                    if lang != "missing" and "text" in r and lang != "ja":
                        c += 1
                cache[key] = dict(size=st.st_size, mtime_ns=st.st_mtime_ns, n=c)
                dirty = True
            n_out += c
            n_files += c > 0
        if dirty:
            write_json(cache_p, cache)
        self.qc["review_counts"] = dict(ja_parser_cases=n_ja, en_prompts=n_prompts, prompt_builders=n_build,
                                        en_outputs=n_out, en_output_files=n_files, cutoff_file=rel(test))
        for key, v, mac, what in (("review_ja_cases", n_ja, "NumJaParserCases", "Japanese parser unit cases"),
                                  ("review_en_prompts", n_prompts, "NumEnPromptsChecked",
                                   f"{n_build} prompt builders x {len(by_id):,} EN-dev + MMLU-Pro items"),
                                  ("review_en_outputs", n_out, "NumEnOutputsReparsed",
                                   f"stored EN / MMLU-Pro texts in {n_files} pool files existing at the review")):
            self.check(key, v)
            exp = EXPECTED.get(key, (None, 0))[0]
            ok = exp is None or abs(v - exp) <= EXPECTED[key][1]
            self.put(mac, v if ok else None, fmt_count, f"{src}: {what}", "ok" if ok else "missing",
                     "" if ok else f"[check] recount {v} differs from the RUNLOG's {exp}")
        if self.vals.get("NumEnOutputsReparsed", {}).get("status") == "ok":
            self.check("review_en_files", n_files)

    # ================================================================================================= run
    def run(self, blocks):
        for b in blocks:
            t0 = time.perf_counter()
            self.log(f"--- block {b}")
            getattr(self, f"block_{b.lower()}")()
            self.log(f"--- block {b} done in {time.perf_counter() - t0:.1f}s")
        self.qc["crosscheck"] = self.cross
        return self.vals


def ja_label_kind(text):
    """'ja' / 'en' / 'other': label language on the final-answer line (pool/common.py parse rules for JNLI)."""
    text = unicodedata.normalize("NFKC", text or "")
    finals = CM._FINAL.findall(text)
    if len(finals) > 1:
        real = [f for f in finals if re.sub(r"<([^<>\n]{0,30})>", lambda m: "" if CM._JA_TEMPLATE.search(m.group(1))
                                            else m.group(1), f).strip(" 、。,.:")]
        finals = real or finals
    line = finals[-1] if finals else next((l for l in reversed(text.strip().splitlines()) if l.strip()), "")
    if any(w in line for w in JA_LABELS):
        return "ja"
    if any(w in line.lower() for w in EN_LABELS):
        return "en"
    return "other"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--out-dir", default=str(OUT_DEFAULT), help="output folder (default data/p4j_paper)")
    ap.add_argument("--only", default="", help=f"comma-separated blocks of {','.join(BLOCKS)}; merged into the "
                                               f"existing pool_numbers.json (default: all blocks, json rewritten)")
    ap.add_argument("--provisional", action="store_true",
                    help="accepted for symmetry with the other builders: pool data are final except JA, whose "
                         "partial values are \\Prov{} regardless; no number changes")
    ap.add_argument("--boot", type=int, default=2000, help="bootstrap replicates of the adoption CIs (0 = none)")
    ap.add_argument("--remeasure-time", action="store_true", help="re-measure the TA+ aggregator CPU time")
    ap.add_argument("--no-time", action="store_true", help="never measure the aggregator time (use the cache only)")
    ap.add_argument("--time-reps", type=int, default=5, help="passes of the aggregator timing (median)")
    ap.add_argument("--no-cache", action="store_true", help="rescan every generation file")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    blocks = [b.strip().upper() for b in a.only.split(",") if b.strip()] or list(BLOCKS)
    bad = [b for b in blocks if b not in BLOCKS]
    if bad:
        ap.error(f"unknown blocks {bad}")
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    log = Log(a.quiet)
    log(f"p4j_pool_numbers {now_utc()} blocks={','.join(blocks)} provisional={a.provisional} boot={a.boot}")
    if a.provisional:
        log("--provisional: pool numbers are not re-wrapped (JA-partial values carry \\Prov{} in any case)")
    t0 = time.perf_counter()
    bld = Builder(a, log)
    if bld.ja_missing:
        log(f"JA runs without complete debate rounds: {', '.join(bld.ja_missing)} (JA values partial / missing)",
            "WARN")
    vals = bld.run(blocks)
    target = out / "pool_numbers.json"
    merged = OrderedDict()
    if a.only and target.exists():
        try:
            merged.update(load_json(target))
        except ValueError:
            pass
    merged.update(vals)
    order = {n: k for k, n in enumerate(bld.reg)}
    merged = OrderedDict(sorted(merged.items(), key=lambda kv: order.get(kv[0], 10 ** 6)))
    write_json(target, merged)
    qc_path = out / "pool_qc.json"
    qc = OrderedDict()
    if a.only and qc_path.exists():
        try:
            qc.update(load_json(qc_path))
        except ValueError:
            pass
    qc.update(bld.qc)
    write_json(qc_path, qc)
    n_ok = sum(v["status"] == "ok" for v in merged.values())
    n_part = sum(v["status"] == "partial" for v in merged.values())
    n_miss = sum(v["status"] == "missing" for v in merged.values())
    bad_x = [c for c in bld.cross if not c["ok"]]
    log(f"pool_numbers.json: {len(merged)} macros ({n_ok} ok, {n_part} partial, {n_miss} missing); cross-checks "
        f"{len(bld.cross) - len(bad_x)}/{len(bld.cross)} OK; {time.perf_counter() - t0:.0f}s")
    for c in bad_x:
        log(f"cross-check mismatch: {c['key']} computed {c['computed']} expected {c['expected']} ({c['source']})",
            "MISMATCH")
    try:  # RAM rule of the workstation: report the peak working set
        import psutil
        log(f"peak working set {psutil.Process().memory_info().peak_wset / 2 ** 20:.0f} MB")
    except (ImportError, AttributeError):
        pass
    write_atomic(out / "pool_numbers_log.txt", "\n".join(log.lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
