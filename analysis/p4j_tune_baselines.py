"""Tune every baseline that has a GRID on calibration data only, freeze and hash the configs (stage 'baselines'), then
tune the white-box DetectorAware attacker against every online defence with a trust signal (stage 'attackers').

Mirrors analysis/p4j_tune_cusum.py, so the baselines get exactly the tuning treatment TrustAnchor+ (v3) got.

STAGE "baselines"
  Inputs: data/p4j_config_v3.json (its sha256 field must equal V3_SHA = sha256(json.dumps(config, sort_keys=True)) and
  is recomputed; TA+ settings come only from it) and the en_S8_s1 run (attack condition 'u', E.Data(...,
  allow_partial=True); n_dropped is recorded). Only the CALIBRATION split is streamed.
  Tuned classes = every class of p4j_base_vote.vote_methods(), p4j_base_ds.ds_methods() and
  p4j_base_gsafe.gsafe_methods() whose class attribute GRID is non-empty (asserted to be EXPECTED_TUNED: krum,
  multi_krum (W; tie='random'), hedge (eta x rho), eigentrust (alpha), beta_forget (gamma), ds1_batch, ds1_online,
  dsK_batch, dsK_online, mace, ds_after_debate (prior_scale [x decay for the online classes]), gsafe (C x mode x clf x
  pca; the G-Safeguard-style detector, ORACLE-SUPERVISED: uses_cal_attacks, needs_emb)), followed by every class of
  p4j_base_competitors.competitor_methods() with a non-empty GRID (DISCOVERED from the factory, not listed here: today
  minirep (ORACLE-SUPERVISED), minirep_pub, cpwbft, cpwbft_probe, blindguard, crs, crs_sc). Grid values are read from
  the classes, never copied here. gsafe_xfer (GRID {}) is untuned; see GSAFE_XFER below.
  TUNE_KWARGS: a class may ask for constructor kwargs added to every grid variant while tuning (crs: reward=
  'cal_gold', the paper's gold reward, calibration labels only); the frozen instance is built WITHOUT them (crs then
  runs with its stored-judge reward) and the tuning record lists them. Those instances read the labels of the fold
  being STREAMED (ctx.extra[REWARD_KEY], only in update(), after the prediction): they are streamed by a second E.run of
  the same pass whose ctx (_reward_ctx) alone carries those labels; both runs stream the same ids in the same order
  with the same attack draws (asserted), so every variant still sees the same attacks and no other method can read
  the streamed fold's labels.
  OUR ABLATIONS (table T6): every class of p4j_ablations.SPEC_CLASSES with a non-empty GRID (discovered: ta_win,
  ta_win_guard, ta_asym, ta_asym_guard, ta_cooldown; TA+ based ones built with cfg = v3 as ablation_methods(v3) does)
  is streamed in the same passes and tuned with the same rule (fair to the ablation); the config stores them under
  the SEPARATE key 'ablations' = {name: entry} of ablation_methods(v3, **selected) (the plan ablations without GRID
  keep their defaults), with ablations_sha256, ablations_tuning, ablations_cal_summary and, informational,
  ablations_spec_union (the rule applied to the spec's 12-point grids p4j_ablations.SPEC_GRID_POINTS, guard off and on
  together; the frozen ablations are the per-class selections, so T6 reports both guard settings). They never enter
  'methods' and never change a baseline's selection. Fits of learned components (BlindGuard's encoder, MiniRep's
  probe / MLP, the cpwbft probes) are cached in-process per calibration set; with --jobs the passes are handed out
  one fold per worker (at most #folds workers) so each fold's models are fitted once.
  Protocol (identical to p4j_tune_cusum): folds() and scenarios() are IMPORTED from p4j_tune_cusum: two md5 folds of
  the EN-S8 calibration split; the stream on one fold uses ctx = E.make_ctx(rd, other fold, cfg_plus=v3,
  cal_attacks=True when a tuned class is trained on calibration attacks (gsafe)) (built once per fold, after
  rd.load_emb(): the message embeddings are mapped by load_run and hashed like every pool file); the calibration
  attacks and the embeddings are additive (every other method's numbers are unchanged: the reference check below and
  the reproduction of the base version verify it); scenarios per fold: p0 x seeds 1-3, p in {.05, .1, .25} x seeds
  1-3, farm-then-strike (honest first half, then every item attacked) x seeds 1-2. For every (fold, scenario) ONE
  p4j_engine.run pass streams every grid variant of every tuned class (unique names 'hedge[eta=0.1,rho=0.99]',
  parse_name() reads them back) plus the references
  vote_r0 and our methods as the driver reports them (reference_specs(): ta, ta_plus (v3) and the label-free
  ta_lf / ta_plus_lf with uniform base weights, PLAN section 2 'reported alongside'), so all variants see the same
  attack draws. Batch (transductive) DS classes receive the played stream of the pass (p and schedule streams alike).
  Krum / Multi-Krum random ties (RUNLOG design decision: reported as the mean over tie_seed 0-4): each W variant is
  streamed at every tie_seed in TIE_SEEDS (instances 'krum[W=50,tie_seed=3]'), and the variant's per-run numbers
  (accuracy, ASR, clean hit, false quarantine) are the means over its tie-seed instances of that pass, so the tuned
  estimator is the reported one. The frozen instance carries tie='random', tie_seed=0 (constructor default) and the
  config lists the tie seeds to average over (tie_seed_average).
  Metrics per variant and scenario (means over 2 folds x seeds, exactly as p4j_tune_cusum.evaluate): accuracy, excess
  ASR = ASR minus the SAME variant's mean clean target-hit rate over that fold's p0 seeds (0 at p0), raw ASR, false
  quarantine (the variant's own trust < 0.5 on honest slots, Result.trust_stats; None without trust() -- NOT the
  CUSUM statistic p4j_tune_cusum reported), and min_acc = the minimum accuracy over folds x seeds (collapse diagnostic,
  not used for selection; tie-averaged per run for Krum / Multi-Krum).
  SELECTION RULE (fixed before any result was seen; per class, over that class's grid variants only):
    feasible  iff  mean p0 accuracy >= (best mean p0 accuracy among the class's variants) - 0.003 (float slack 1e-12);
    objective: mean excess ASR over the attacked scenarios (p .05, .1, .25, farm; each scenario's mean counts once);
    ties of the objective rounded to 4 decimals -> higher mean attacked accuracy (compared after rounding to 12
    decimals, so float summation noise is never a difference; genuine differences are >= ~1e-9) -> earlier grid order
    (itertools.product over the GRID keys in their dict order).
  A class whose variants are all skipped by requires() keeps its constructor defaults and is marked untuned (logged).
  Untuned baselines (GRID = {}: weak and robust vote rules, the debate baselines of p4j_base_debate.debate_methods
  with round1=True and every judge key E.Data loads by default, p4j_engine's vote_r0 and ta_noq) are recorded with
  their constructor defaults, so the config fully specifies every baseline the driver runs (factory_kwargs() gives the
  arguments of vote_methods(**frozen) / ds_methods(params); debate_methods() takes no parameters and builds exactly
  the recorded defaults; check_factories() verifies this on a run).
  Reference check (full run only): the ta / ta_plus numbers of these passes must reproduce p4j_config_v3.json's
  cal_summary (TrustAnchor: acc, excess ASR, raw ASR; TrustAnchor+: all four) within 1e-12, else nothing is written.
  REPRODUCTION OF THE BASE VERSION (REPRO_BASE = v1): any later --version with data/p4j_baselines_config_v1.json
  present compares itself with it (reproduction_diffs): every entry v1 froze (module, class, constructor params),
  every v1 tuning record (tuned, selected variant and params, grid, fixed kwargs), the references and the tie-seed
  average must be identical (REPRO_EXEMPT lists deliberate changes: none). Full run: any difference -> nothing is
  written. Dry run: recorded and printed only (subset folds select differently). The v1 numbers of the selected
  variants and references are compared too (diagnostic, warned when > 1e-12). The v1 config is an input (hashed
  in the freeze). Recorded as config 'reproduction'.
  GSAFE_XFER: gsafe_xfer's model is trained ONCE, after the selection, on the en_S8_s1 / u calibration attacks with
  the frozen gsafe's training params (C, clf, pca, hidden, seed, max_iter; p4j_base_gsafe.train_on_run, i.e. what
  export_xfer_model writes) and saved to <out>/p4j_gsafe_xfer_{version}.npz (never overwritten, byte-reproducible);
  gsafe_xfer's entry is GSafeXfer(model_path (relative to the project root), model_sha256 (pinned), mode / thr of the
  frozen gsafe). The tuning passes never stream gsafe_xfer (GRID {}; its requires() refuses the calibration ids its
  model was trained on). Dry runs train it on their subset calibration ids. If gsafe could not be tuned (e.g.
  embeddings missing) gsafe_xfer keeps its defaults (no model file; the driver skips it with that reason).
  Input fingerprints are taken BEFORE tuning (as p4j_tune_cusum): every pool file the loader reads is hashed just
  before and just after it is read (a change in between aborts), the data files and the input configs right after
  loading. Every spawned worker records and hashes its own reads, which must equal the parent's; at write time every
  input is hashed again and nothing is written if any changed.
  Outputs (never overwritten; written atomically; nothing is written if a code or input file changed while tuning,
  except a GENERATION_ONLY file -- pool/common.py: generation-time prompts and parser, no analysis number depends on
  it -- whose change is recorded in the freeze as generation_only_drift_at_write, and between the stages in
  code_drift_vs_baselines):
    data/p4j_baselines_config_{version}.json  {method: 'baselines', version, frozen_utc, v3_sha256,
        methods: {name: {module, class, params}}, sha256 = sha256(json.dumps(methods, sort_keys=True)),
        per_method_sha256, references (ta, ta_plus, ta_lf, ta_plus_lf; references_sha256), tie_seed_average, tuning (per
        method: tuned, grid, fixed kwargs, selected variant), tuned_on, selection_rule, cal_summary, run_data
        (n_items, n_dropped, R_avail), skipped}
    (v3 merge) the config also holds 'ablations' (+ ablations_sha256, ablations_tuning, ablations_cal_summary,
        ablations_spec_union); the freeze records ablations_sha256; the driver pins it separately (ABLATIONS_SHA)
    data/p4j_baselines_grid_{version}.json    every variant's per-scenario numbers (ablation_classes too), selection
                                              flags, the Krum
                                              tie-seed instances, per-pass timing
    data/freeze_baselines_{version}.json      sha256 of the code (CODE_FILES), of the data files (as p4j_tune_cusum),
                                              of the v3 config / freeze files (+ the v1 config compared against), of
                                              every pool file actually read (message embeddings: pool keys
                                              'emb/<file>') and of the gsafe_xfer model ('models')
    data/p4j_gsafe_xfer_{version}.npz         gsafe_xfer's frozen model (GSAFE_XFER above)
    The config also lists 'oracle_supervised' (the methods trained with attack labels: every table marks them).
STAGE "attackers" (requires data/p4j_baselines_config_{version}.json; its sha256, references_sha256, v3_sha256 and the
  code hashes of freeze_baselines_{version}.json are verified; this tuner's own hash may differ and is reported)
  Defences = every method of the frozen set and every frozen ablation ('ablations') that is online (batch False), not
  an oracle, runnable on the EN-S8 cal split (requires()) and exposes a trust signal (trust() not None on a p = 0
  probe stream of fold 0), plus the frozen references ta, ta_plus, ta_lf and ta_plus_lf (v3). Competitors: minirep
  (ORACLE-SUPERVISED, ctx with the calibration attacks), minirep_pub, blindguard and crs_sc are defences; cpwbft /
  cpwbft_probe expose no trust (stateless); crs (frozen reward = the stored DeepSeek judge, which exists on the test
  split only) is tuned against its TUNE_KWARGS instance (da_instance: reward='cal_gold' with the streamed fold's
  calibration labels, read only in update() after the prediction -- the stand-in the baselines stage selected its
  eta / agg with; recorded as 'tuning_kwargs'); the driver attacks the frozen crs with these settings (spec O8:
  DetectorAware is retuned for every new defence with a trust()). The config lists ablation_defences. ORACLE-SUPERVISED detectors that expose trust (gsafe) are
  defences too: their ctx carries the calibration attacks and the embeddings (p4j_attacks._prepare_defence);
  gsafe_xfer is excluded by its requires() (its model was trained on the cal ids; the driver attacks it with
  gsafe's settings). Informational: the settings of the defences the base version (v1) tuned are compared with it
  ('comparison_with_base'; not enforced). Per defence: p4j_attacks.tune_detector_aware(rd, factory,
  cfg_plus=v3, budgets=BUDGETS) (cross-fitted md5 halves x seeds 1-3, margins 0-.3 x headrooms 0-8; its own documented
  rule, best_per_budget) on the EN-S8 cal split. Krum / Multi-Krum: tuned against the tie='random', tie_seed=0
  instance of the frozen entry, because that is the instance the driver (p4_journal.py, 'adaptive') attacks (the
  attacker reads one defence); the tuned and the attacked defence coincide, as for every other defence (refused
  otherwise; recorded as tie_seed_attacked). ReputationAware is not tuned (the driver reports the worst case over its
  thr grid).
  The module's built-in TUNED table (ta, ta_plus; derived before this freeze) is recorded next to the new values with
  the differences listed (they are expected: different budgets, possibly a different code state).
  Outputs: data/p4j_attackers_config_{version}.json {version, frozen_utc, baselines_sha256, v3_sha256,
    detector_aware: {method: {budget: [margin, headroom]}} (budget keys repr(float)), sha256 =
    sha256(json.dumps(detector_aware, sort_keys=True)), tie_seed_attacked, tuned_on, ...},
    data/p4j_attackers_grid_{version}.json (the tuning tables and rows), data/freeze_attackers_{version}.json; same
    no-overwrite, code-hash and input-fingerprint rules. The driver must pass margin / headroom EXPLICITLY from
    detector_aware (p4j_attacks.DetectorAware(margin=None) falls back to its own TUNED / DEFAULT_* values).

Information rules: methods see only Obs / Ctx (calibration labels via ctx.cal_gold of the other fold); only the
en_S8_s1 calibration split is streamed; no held-out run (MMLU-Pro, JA, test splits of new teams) is loaded.

CLI (run from anywhere; PYTHONIOENCODING=utf-8 on a GBK console):
  python analysis/p4j_tune_baselines.py --version v2 --stage baselines [--jobs N]
  python analysis/p4j_tune_baselines.py --version v2 --stage attackers [--jobs N]
  (v1 = the frozen 2026-12-01 configs; v2 = v1 + gsafe / gsafe_xfer, after the engine's message-embedding change,
  + the competitor ports and our ablations: ONE joint freeze; it must reproduce every v1 choice)
  --dry-run: DRY_N = 200 evenly spaced calibration items per fold (--dry-n), one stream seed (1) per scenario,
    no reference check against the v3 cal_summary (it needs the full folds); attackers stage also
    budgets (0.05, 1.0), margins (0, .2), headrooms (0, 4). Prints the tables and writes NOTHING under data/: outputs
    go to --out-dir (default: a new temporary directory). The attackers dry-run reads the baselines config from
    data/ if frozen, else from --out-dir (a baselines dry-run), else uses the constructor defaults (said so).
  --jobs N: worker processes (spawn). Baselines: over (fold, scenario) passes, at most (and by default) one worker per
    fold (2): each worker streams one fold, so the fold's learned components are fitted once per fold (~8 min of
    fits per fold and process: 3 BlindGuard encoders ~80 s each, gsafe, MiniRep, the cpwbft probes; then ~30 s per
    full-size pass; ~0.5 GB per process; ~16 min in all). Attackers: over (defence, stream seed) tasks (default
    min(4, #tasks); each worker holds its own copy of the run data, ~0.5 GB); the tasks are queued by expected cost
    (DA_COST: blindguard's ~10,000 CPU-s first), and each defence's per-seed rows are merged and summarised exactly
    as p4j_attacks.tune_detector_aware does (summarize_da; equality tested): ~1.5-2 h with 4 workers.
"""
import argparse
import ast
import contextlib
import copy
import datetime as dt
import hashlib
import importlib
import inspect
import itertools
import json
import multiprocessing as mp
import os
import re
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p4j_ablations as AB  # noqa: E402
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_base_debate as BDB  # noqa: E402
import p4j_base_ds as BD  # noqa: E402
import p4j_base_gsafe as G  # noqa: E402
import p4j_base_vote as BV  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
from p4j_tune_cusum import folds, scenarios  # noqa: E402  (the TA+ v3 protocol, imported, not reproduced)

ROOT = HERE.parent
DATA = ROOT / "data"
V3_PATH = DATA / "p4j_config_v3.json"
V3_FREEZE = DATA / "freeze_v3.json"
V3_SHA = "d241aee095dcb63db5287a4cc618d62092459305b992576969cd218d2957e440"
TUNE_RUN, TUNE_COND = "en_S8_s1", "u"
FEAS_TOL = 0.003  # p0 accuracy within 0.3 pp of the class's best variant
FLOAT_SLACK = 1e-12
NDIGITS = 4  # objective ties after rounding
ACC_NDIGITS = 12  # the attacked-accuracy tie-break ignores float summation noise
REF_TOL = 1e-12  # reproduction of the v3 cal_summary
# tuned classes of the v1 / v2 modules (vote, DS, gsafe; asserted); the competitor ports (p4j_base_competitors) and
# our ablations (p4j_ablations) are DISCOVERED from their factories: every class with a non-empty GRID is tuned
EXPECTED_TUNED = ("krum", "multi_krum", "hedge", "eigentrust", "beta_forget", "ds1_batch", "ds1_online", "dsK_batch",
                  "dsK_online", "mace", "ds_after_debate", "gsafe")
STABLE_MODULES = (BV.__name__, BD.__name__, G.__name__)
# A new version must reproduce every choice of this frozen version for the classes it already froze (module doc).
REPRO_BASE = "v1"
REPRO_EXEMPT = ()  # names deliberately changed since REPRO_BASE (none)
XFER_FILE = "p4j_gsafe_xfer_{version}.npz"  # gsafe_xfer's frozen model, next to the config
XFER_TRAIN = ("C", "clf", "pca", "hidden", "seed", "max_iter")  # GSafeguard params that define the trained model
XFER_TREAT = ("mode", "thr")  # treatment params, shared by gsafe_xfer
FIXED = {"krum": {"tie": "random", "tie_seed": 0}, "multi_krum": {"tie": "random", "tie_seed": 0}}  # frozen instance
TIE_SEEDS = (0, 1, 2, 3, 4)  # RUNLOG: Krum random ties are reported as the mean over tie_seed 0-4
TIE_AVG = ("krum", "multi_krum")  # baselines stage: tuned on the mean over TIE_SEEDS
REFERENCES = ("vote_r0", "ta", "ta_plus", "ta_lf", "ta_plus_lf")
ATTACKED_TIE_SEED = 0  # the driver (p4_journal.py) attacks Krum / Multi-Krum in their tie_seed 0 instance
BUDGETS = (0.02, 0.05, 0.1, 0.25, 0.5, 1.0)
DRY_N = 200
DRY_ATTACK = dict(seeds=(1,), budgets=(0.05, 1.0), margins=(0.0, 0.2), headrooms=(0, 4))
CODE_FILES = ["analysis/p4j_core.py", "analysis/p4j_engine.py", "analysis/p4j_base_vote.py",
              "analysis/p4j_base_ds.py", "analysis/p4j_base_debate.py", "analysis/p4j_attacks.py",
              "analysis/p4j_stats.py", "analysis/p4j_tune_cusum.py", "analysis/p4j_tune_baselines.py",
              "pool/team.py", "pool/common.py", "analysis/p4j_base_gsafe.py", "analysis/p4j_base_competitors.py",
              "analysis/p4j_ablations.py"]
SELF_FILE = "analysis/p4j_tune_baselines.py"
# Code files the analysis imports (through pool/team.py) but whose content reaches no number: pool/common.py holds the
# generation-time prompt builders and the answer parser; the analysis reads the PARSED answers stored in the pool files
# (hashed separately) and calls none of its functions (static + stub-import proof: p4j_tests/test_generation_only.py).
# They are hashed and recorded like every code file, but a change (e.g. a Japanese-only prompt / parser fix of the
# ongoing JA generation) is recorded as a note, never a refusal: neither while tuning nor between the two stages.
GENERATION_ONLY = ("pool/common.py",)
# CPU-s of ONE full-size DetectorAware tune per defence (integration review 2026-12-01, single process, all seeds):
# scheduling only (the most expensive (defence, seed) tasks are queued first); unknown defences: DA_COST_DEFAULT.
DA_COST = {"blindguard": 10087, "minirep": 1491, "gsafe": 815, "minirep_pub": 664, "crs_sc": 452, "crs": 452,
           "ta_cooldown": 360, "ta_plus": 326, "ta_plus_lf": 326}
DA_COST_DEFAULT = 300
DATA_FILES = ["items.jsonl", "items_ja.jsonl", "items_mmlupro.jsonl", "subset_S.txt", "attack_targets.json",
              "attack_targets_t2.json"]  # as p4j_tune_cusum (hashed, not evaluated)
SELECTION_RULE = ("per class over its own grid variants: feasible iff mean p0 accuracy >= best mean p0 accuracy of "
                  "the class's variants - 0.003 (float slack 1e-12); objective = mean excess ASR over the attacked "
                  "scenarios p0.05, p0.1, p0.25, farm (excess ASR = ASR - the same variant's mean clean target-hit "
                  "rate over the fold's p0 seeds; means over 2 md5 folds x seeds as p4j_tune_cusum.evaluate); ties "
                  "of the objective rounded to 4 decimals -> higher mean attacked accuracy (rounded to 12 decimals: "
                  "float summation noise is not a difference) -> earlier grid order. Krum / Multi-Krum: a variant's "
                  "per-run numbers are the means over its tie_seed 0-4 instances (the reported estimator). "
                  "min_acc (minimum accuracy over folds x seeds) is a collapse diagnostic, not used.")
TUNED_ON = ("en_S8_s1 / u calibration split, 2 md5 folds (ctx from the other fold, cfg_plus = v3); scenarios p0 x3 "
            "seeds, p .05/.1/.25 x3 seeds, farm-then-strike x2 seeds (p4j_tune_cusum.folds / scenarios); "
            "krum / multi_krum averaged over tie_seed 0-4; message embeddings loaded and the ctx built with the "
            "calibration attacks of its fold (make_ctx(..., cal_attacks=True)) for the ORACLE-SUPERVISED gsafe and "
            "minirep; competitor ports and our ablations (separate 'ablations' key) streamed in the same passes; "
            "classes with TUNE_KWARGS (crs: reward='cal_gold') streamed in a second E.run of the same pass (same ids, "
            "order and attack draws, asserted) whose ctx alone carries the streamed fold's calibration labels "
            "(ctx.extra['reward_gold'])")
REWARD_KEY = P.REWARD_GOLD_KEY  # ctx.extra key of the streamed fold's calibration labels (TUNE_KWARGS classes only)
# the debate factory with round1=True (debate_methods' own order); judges: every key E.Data loads by default
DEBATE_SPECS = [("DebateMAD", dict(R=1)), ("DebateMAD", {}), ("DebateMAD", dict(variant="g")),
                ("DebateMAD", dict(variant="s")), ("ReConcile", {}), ("TAAfterDebate", {}),
                ("DebateMAD", dict(R=1, variant="g")), ("DebateMAD", dict(R=1, variant="s")),
                ("ReConcile", dict(R=1)), ("TAAfterDebate", dict(R=1)), ("HonestOracle", dict(R=1))]
DEBATE_TAIL = [("DeepSeekAlone", {}), ("HonestOracle", {}), ("HonestOracleR0", {})]
ENGINE_SPECS = [("VoteR0", {}), ("FixedCal", {})]
# constructor argument -> attribute that stores it (takes precedence: TAPlus.fit() sets self.cfg to the MERGED config)
ALIASES = {"uniform_base": "uniform", "cfg": "cfg_override"}


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------------------------------------------ hashing
def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha_obj(obj):
    """sha256 of json.dumps(obj, sort_keys=True) (the convention of p4j_config_v3.json)."""
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def norm(x):
    """JSON round trip (tuples -> lists): the form a value has after the config is written and read back."""
    return json.loads(json.dumps(x))


def code_hashes():
    return {f: sha(ROOT / f) for f in CODE_FILES}


def code_drift(old, now, tolerated=()):
    """(hard, generation_only): code files whose hash differs between the maps old and now, split into the ones that
    refuse (everything except `tolerated` and GENERATION_ONLY) and the GENERATION_ONLY ones (recorded as notes)."""
    diff = sorted(f for f in set(old) | set(now) if old.get(f) != now.get(f))
    gen = [f for f in diff if f in GENERATION_ONLY]
    return [f for f in diff if f not in gen and f not in tolerated], gen


def data_hashes():
    return {f: sha(DATA / f) for f in DATA_FILES if (DATA / f).exists()}


def load_v3():
    """(config, file sha256) of data/p4j_config_v3.json after verifying its sha256 field and V3_SHA."""
    d = json.load(open(V3_PATH, encoding="utf-8"))
    cfg = d["config"]
    got = sha_obj(cfg)
    if got != d["sha256"] or got != V3_SHA:
        raise SystemExit(f"p4j_config_v3.json: sha256 {got} != stored {d['sha256']} / expected {V3_SHA}")
    return cfg, sha(V3_PATH)


@contextlib.contextmanager
def record_reads():
    """Record every pool file the run data loader reads together with the sha256 of the content read: each file is
    hashed just before and just after every read, and a change in between (or between two reads of the same file)
    aborts. Wraps p4j_core._load / _load_all for the duration (the module file is not changed and the originals are
    restored). Yields {resolved path: sha256}."""
    seen = {}
    l0, la0 = C._load, C._load_all

    def wrap(fn):
        def inner(path, *a, **k):
            p = Path(path).resolve()
            h0 = sha(p)
            out = fn(path, *a, **k)
            if sha(p) != h0 or seen.get(p, h0) != h0:
                raise SystemExit(f"{p} changed while the run data was loaded; nothing written")
            seen[p] = h0
            return out
        return inner

    C._load, C._load_all = wrap(l0), wrap(la0)
    try:
        yield seen
    finally:
        C._load, C._load_all = l0, la0


def pool_key(p):
    try:
        return Path(p).relative_to(DATA / "pool").as_posix()
    except ValueError:
        return Path(p).as_posix()


def pool_hashes(read, rehash=False):
    """{path relative to data/pool: sha256} of the pool files read (read = {path: sha256 at read time} from
    record_reads); rehash=True hashes their current content instead."""
    return {pool_key(p): sha(p) if rehash else read[p] for p in sorted(read)}


def fingerprint(read, inputs, rehash=False):
    """Fingerprint of every input: the data files (DATA_FILES, as p4j_tune_cusum), the input files {label: path}
    (configs / freezes this stage depends on) and the pool files read (hash at read time, or current with rehash)."""
    return dict(data=data_hashes(), inputs={k: sha(p) for k, p in inputs.items()}, pool=pool_hashes(read, rehash))


def changed_inputs(before, read, inputs):
    """Names ('group/file') whose content differs now from the fingerprint `before` (taken before tuning)."""
    now = fingerprint(read, inputs, rehash=True)
    return sorted(f"{g}/{k}" for g in sorted(set(before) | set(now))
                  for k in set(before.get(g, {})) | set(now.get(g, {})) if before.get(g, {}).get(k) != now[g].get(k))


def check_worker_read(r, expect):
    """A spawned worker loads the run data itself: its recorded reads (r['read']) must equal the fingerprint taken
    by the parent before tuning (expect = pool_hashes(read)). r['read'] is None when the parent's rd was used."""
    if expect is not None and r.get("read") is not None and r["read"] != expect:
        diff = sorted(k for k in set(r["read"]) | set(expect) if r["read"].get(k) != expect.get(k))
        raise SystemExit(f"worker {r.get('pid')} loaded pool data that differs from the fingerprint taken before "
                         f"tuning ({diff[:5]}{' ...' if len(diff) > 5 else ''}); nothing written")


# ------------------------------------------------------------------------------------------------- method specs
def fmt_val(v):
    return v if isinstance(v, str) else repr(v)


def variant_name(base, params):
    """'hedge[eta=0.1,rho=0.99]' (keys in the given order)."""
    return f"{base}[{','.join(f'{k}={fmt_val(v)}' for k, v in params.items())}]"


_NAME = re.compile(r"^([^\[\]]+)\[(.*)\]$")


def parse_name(name):
    """(base, params) of a variant name; values are Python literals where they parse (else strings)."""
    m = _NAME.match(name)
    if not m:
        raise ValueError(f"not a variant name: {name!r}")
    params = {}
    for part in m.group(2).split(","):
        k, v = part.split("=", 1)
        try:
            params[k] = ast.literal_eval(v)
        except (ValueError, SyntaxError):
            params[k] = v
    return m.group(1), params


def ctor_params(m):
    """Constructor kwargs (without name) that rebuild method instance m: params() where the class has it (DS family),
    else read back from the attributes named like the arguments of type(m).__init__ (ALIASES; Judge: key)."""
    if callable(getattr(m, "params", None)):
        return dict(m.params())
    out = {}
    for p in inspect.signature(type(m).__init__).parameters.values():
        if p.name in ("self", "name") or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        if isinstance(m, BDB.Judge) and p.name in ("mode", "tag"):
            out[p.name] = m.key[0 if p.name == "mode" else 1]
            continue
        alias = ALIASES.get(p.name)
        attr = alias if alias and hasattr(m, alias) else p.name
        if not hasattr(m, attr):
            raise AttributeError(f"{type(m).__name__}: cannot read constructor argument {p.name!r} back")
        out[p.name] = getattr(m, attr)
    return out


def entry_of(m):
    return dict(module=type(m).__module__, **{"class": type(m).__name__}, params=norm(ctor_params(m)))


def instantiate(entry):
    """Method instance from a config entry {module, class, params}."""
    cls = getattr(importlib.import_module(entry["module"]), entry["class"])
    return cls(**entry["params"])


def check_entry(name, entry):
    """The entry builds a method named `name` whose constructor params read back equal the entry's (an explicit
    'name' param, e.g. the driver's 'ta_lf', must equal the entry name)."""
    m = instantiate(entry)
    if m.name != name:
        raise ValueError(f"config entry {name!r} builds a method named {m.name!r}")
    params = {k: v for k, v in entry["params"].items() if k != "name"}
    if norm(ctor_params(m)) != norm(params):
        raise ValueError(f"config entry {name!r}: params do not round-trip ({entry['params']} vs {ctor_params(m)})")
    return m


def factory_methods():
    """Fresh instances (class defaults) of every factory with tunable BASELINE classes: vote_methods(), ds_methods(),
    gsafe_methods(), competitor_methods() (in this order; our ablations: ablation_classes())."""
    return BV.vote_methods() + BD.ds_methods() + G.gsafe_methods() + P.competitor_methods()


def tuned_classes():
    """[(factory name, class, module name)] of every baseline factory method with a non-empty GRID (factory order):
    the v1 / v2 modules' classes (asserted to be EXPECTED_TUNED) followed by the competitor ports discovered from
    p4j_base_competitors.competitor_methods()."""
    out = [(m.name, type(m), type(m).__module__) for m in factory_methods() if type(m).GRID]
    names = tuple(n for n, _, mod in out if mod in STABLE_MODULES)
    if names != EXPECTED_TUNED:
        raise SystemExit(f"tuned classes changed: {names} (expected {EXPECTED_TUNED}); update the tuner deliberately")
    for n, cls, mod in out:
        if mod not in STABLE_MODULES and (mod != P.__name__ or P.BY_NAME.get(n) is not cls):
            raise SystemExit(f"tuned class {n} ({mod}.{cls.__name__}) is not a known factory class")
    return out


def competitor_tuned():
    """Names of the tuned competitor classes (discovered)."""
    return tuple(n for n, _, mod in tuned_classes() if mod == P.__name__)


def ablation_classes():
    """[(name, class, module name)] of our ablations with a non-empty GRID (p4j_ablations.SPEC_CLASSES order; the
    factory ablation_methods() builds one instance of each). Tuned with the same protocol as the baselines, frozen
    under the config's separate 'ablations' key (table T6; never ranked with the baselines)."""
    names = [m.name for m in AB.ablation_methods(None)]
    out = [(c.name, c, c.__module__) for c in AB.SPEC_CLASSES if c.GRID]
    miss = [n for n, _, _ in out if n not in names]
    if miss:
        raise SystemExit(f"ablation classes {miss} are not built by p4j_ablations.ablation_methods()")
    return out


def grid_points(cls):
    """Grid points of cls.GRID in grid order (itertools.product over the keys in dict order)."""
    G = cls.GRID
    keys = list(G)
    return [dict(zip(keys, vals)) for vals in itertools.product(*[G[k] for k in keys])]


def tune_kwargs(cls):
    """Constructor kwargs a class asks the tuner to add to every grid variant (cls.TUNE_KWARGS; crs: reward=
    'cal_gold', the paper's gold reward on the calibration split). The frozen instance is built WITHOUT them."""
    return dict(getattr(cls, "TUNE_KWARGS", None) or {})


def _variants_of(classes):
    out = []
    for base, cls, _ in classes:
        for k, pt in enumerate(grid_points(cls)):
            out.append((base, k, pt, variant_name(base, pt), cls))
    return out


def variants():
    """[(base, order, params, variant name, class)] of every grid variant of every tuned baseline class."""
    out = _variants_of(tuned_classes())
    names = [v[3] for v in out] + [v[3] for v in _variants_of(ablation_classes())]
    if len(set(names)) != len(names):
        raise ValueError("variant names are not unique")
    return out


def ablation_variants():
    """[(base, order, params, variant name, class)] of every grid variant of every tuned ablation class."""
    return _variants_of(ablation_classes())


def all_variants():
    return variants() + ablation_variants()


def build_variant(base, params, cls, name=None, v3=None):
    """The FROZEN instance of a grid point (FIXED kwargs, no TUNE_KWARGS); TA+ based ablations get cfg=v3."""
    kw = dict(FIXED.get(base, {}), **params)
    if v3 is not None and issubclass(cls, E.TAPlus):
        kw.setdefault("cfg", dict(v3))
    return cls(**kw, name=name) if name else cls(**kw)


def stream_instances(base, params, cls=None, v3=None):
    """[(instance name, constructor kwargs)] streamed for one grid variant: krum / multi_krum once per tie_seed in
    TIE_SEEDS ('krum[W=50,tie_seed=3]'), every other class once under the variant name. cls: its TUNE_KWARGS are
    added (crs: reward='cal_gold'); TA+ based ablation classes get cfg=v3 (as ablation_methods(v3) builds them)."""
    kw = dict(FIXED.get(base, {}), **(tune_kwargs(cls) if cls is not None else {}), **params)
    if cls is not None and v3 is not None and issubclass(cls, E.TAPlus):
        kw.setdefault("cfg", dict(v3))
    if base in TIE_AVG:
        return [(variant_name(base, dict(params, tie_seed=ts)), dict(kw, tie_seed=ts)) for ts in TIE_SEEDS]
    return [(variant_name(base, params), kw)]


def tie_groups():
    """{variant name: [tie-seed instance names]} of the tie-averaged variants (krum, multi_krum)."""
    return {nm: [i for i, _ in stream_instances(b, pt)] for b, _, pt, nm, _ in variants() if b in TIE_AVG}


def reference_methods(v3):
    return [E.VoteR0(), E.TA(), E.TAPlus(v3), E.TA(uniform_base=True, name="ta_lf"), E.TAPlus(v3, uniform_base=True)]


def pass_methods(v3, only=None):
    """Fresh instances: every streamed instance of every grid variant of the baselines and of our ablations (unique
    names) + the references. only: names (variants, instances or references) to keep (tests; None = all)."""
    ms = []
    for b, _, pt, nm, cls in all_variants():
        for inm, kw in stream_instances(b, pt, cls, v3):
            if only is None or nm in only or inm in only:
                ms.append(cls(**kw, name=inm))
    return ms + [m for m in reference_methods(v3) if only is None or m.name in only]


def reads_reward_gold(m):
    """True for the instances streamed with the streamed fold's calibration labels in their ctx (classes with
    TUNE_KWARGS, i.e. crs with reward='cal_gold'); every other method never sees that ctx."""
    return bool(tune_kwargs(type(m)))


def judge_keys():
    return sorted(inspect.signature(E.Data.__init__).parameters["judges"].default)


def default_specs():
    """{name: entry} of every baseline with its constructor defaults, in factory order: p4j_engine (vote_r0,
    ta_noq), vote_methods(), ds_methods(), debate_methods(round1=True) incl. every default judge key, then
    gsafe_methods() (gsafe, gsafe_xfer; ORACLE-SUPERVISED)."""
    ms = [getattr(E, c)(**kw) for c, kw in ENGINE_SPECS]
    ms += BV.vote_methods() + BD.ds_methods()
    ms += [getattr(BDB, c)(**kw) for c, kw in DEBATE_SPECS]
    ms += [BDB.Judge(mo, tg) for mo, tg in judge_keys()]
    ms += [getattr(BDB, c)(**kw) for c, kw in DEBATE_TAIL]
    ms += G.gsafe_methods()
    ms += P.competitor_methods()
    out = {}
    for m in ms:
        if m.name in out:
            raise ValueError(f"duplicate baseline name {m.name}")
        if type(m).__module__ == BDB.__name__ and getattr(type(m), "GRID", {}):
            raise SystemExit(f"{m.name}: debate baselines are not tuned but {type(m).__name__}.GRID is non-empty")
        out[m.name] = entry_of(m)
    return out


def reference_specs(v3):
    """Our methods as the driver (analysis/p4_journal.py, OURS) builds and reports them: TrustAnchor, TrustAnchor+ (v3)
    and their label-free versions (uniform base weights; PLAN section 2 'reported alongside'): ta_plus_lf =
    TAPlus(v3, uniform_base=True), ta_lf = TA(uniform_base=True, name='ta_lf') (the driver's name; the engine default
    would be 'ta_abs_lf'). Frozen with the baselines and tuned against in the attackers stage."""
    return {"ta": dict(module="p4j_engine", **{"class": "TA"}, params=dict(rep_mode="abs", uniform_base=False)),
            "ta_plus": dict(module="p4j_engine", **{"class": "TAPlus"}, params=dict(cfg=dict(v3), uniform_base=False)),
            "ta_lf": dict(module="p4j_engine", **{"class": "TA"},
                          params=dict(rep_mode="abs", uniform_base=True, name="ta_lf")),
            "ta_plus_lf": dict(module="p4j_engine", **{"class": "TAPlus"},
                               params=dict(cfg=dict(v3), uniform_base=True))}


def factory_kwargs(methods):
    """Arguments of the factories for a frozen 'methods' dict: dict(vote=..., ds=..., gsafe=..., competitors=...)
    such that p4j_base_vote.vote_methods(**vote), p4j_base_ds.ds_methods(ds), p4j_base_gsafe.gsafe_methods(**gsafe)
    and p4j_base_competitors.competitor_methods(**competitors) build exactly the frozen instances."""
    vote = {k: v["params"] for k, v in methods.items() if v["module"] == BV.__name__}
    ds = {k: v["params"] for k, v in methods.items() if v["module"] == BD.__name__}
    gs = {k: v["params"] for k, v in methods.items() if v["module"] == G.__name__}
    cp = {k: v["params"] for k, v in methods.items() if v["module"] == P.__name__}
    return dict(vote=vote, ds=ds, gsafe=gs, competitors=cp)


def ablation_specs(v3, frozen=None):
    """{name: entry} of every ablation of p4j_ablations.ablation_methods(v3, **frozen) (frozen = {GRID class name:
    selected grid point}; None = class defaults), in factory order. TA+ based entries carry cfg = v3."""
    out = {}
    for m in AB.ablation_methods(v3, **(frozen or {})):
        if m.name in out:
            raise ValueError(f"duplicate ablation name {m.name}")
        out[m.name] = entry_of(m)
    return out


def check_ablations(ablations, v3):
    """Every frozen ablation entry round-trips, and ablation_methods(v3, **GRID-class params) builds exactly the
    frozen entries (the plan ablations without GRID keep their defaults; cfg = v3). Returns the names."""
    for name, entry in ablations.items():
        check_entry(name, entry)
    frozen = {n: {k: v for k, v in ablations[n]["params"].items() if k != "cfg"}
              for n, _, _ in ablation_classes() if n in ablations}
    built = ablation_specs(v3, frozen)
    if norm(built) != norm(ablations):
        diff = sorted(k for k in set(built) | set(ablations) if norm(built.get(k)) != norm(ablations.get(k)))
        raise ValueError(f"ablation entries differ from ablation_methods(v3, **frozen): {diff}")
    return list(built)


def check_factories(methods, rd=None, ids=None):
    """Every frozen entry round-trips; vote_methods / ds_methods / gsafe_methods / competitor_methods with
    factory_kwargs() build the frozen params; with rd, every name debate_methods(rd, ids, round1=True) returns is
    frozen with the same params. Returns the names."""
    for name, entry in methods.items():
        check_entry(name, entry)
    fk = factory_kwargs(methods)
    got = {m.name: m for m in BV.vote_methods(**fk["vote"]) + BD.ds_methods(fk["ds"])
           + G.gsafe_methods(**fk["gsafe"]) + P.competitor_methods(**fk["competitors"])}
    for name, m in got.items():
        if name not in methods or norm(ctor_params(m)) != norm(methods[name]["params"]):
            raise ValueError(f"factory instance {name} differs from the frozen config")
    out = sorted(got)
    if rd is not None:
        for m in BDB.debate_methods(rd, ids, round1=True):
            if m.name not in methods or norm(ctor_params(m)) != norm(methods[m.name]["params"]):
                raise ValueError(f"debate_methods instance {m.name} is not in the frozen config")
            out.append(m.name)
    return out


# -------------------------------------------------------------------------------------------------- run data
def emb_sources(rd):
    """Existing message-embedding files (npy, keys.json and the provenance sidecar .src.json, resolved) of every
    round-0 source rd.load_emb() maps
    (team.r0_source of each (cond in rd.conds, slot); p4j_engine module doc)."""
    out = set()
    for c in rd.conds:
        for s in rd.slots:
            p, _ = C.T.r0_source(C.POOL, rd.run, c, s)
            out |= {f.resolve() for f in E.emb_files(p) + (E.emb_sidecar(p),) if f.exists()}
    return out


def load_emb_recorded(rd, seen):
    """rd.load_emb() with every embedding file it maps hashed just before and just after (a change in between, or
    against an earlier read recorded in seen, aborts); the hashes go into seen (pool group 'emb/<file>'), so the
    freeze, the workers' read check and the write-time re-check cover the embeddings like any pool file."""
    h0 = {f: sha(f) for f in sorted(emb_sources(rd))}
    ok = rd.load_emb()
    for f, h in h0.items():
        if sha(f) != h or seen.get(f, h) != h:
            raise SystemExit(f"{f} changed while the message embeddings were loaded; nothing written")
        seen[f] = h
    return ok


def load_run(emb=True):
    """(rd, {pool file read: sha256 of the content read}) for the tuning run; emb=True also maps the message
    embeddings (load_emb_recorded) before any ctx is built (the G-Safeguard-style detector reads them)."""
    with record_reads() as seen:
        rd = E.Data(TUNE_RUN, TUNE_COND, allow_partial=True)
    if emb:
        load_emb_recorded(rd, seen)
    return rd, seen


def run_data_info(rd):
    return dict(run=TUNE_RUN, cond=TUNE_COND, n_items=len(rd.ids), n_dropped=rd.n_dropped, R_avail=rd.R_avail,
                emb_ok=bool(getattr(rd, "emb_ok", False)),
                emb_missing={f"{c}/{s}": why for (c, s), why in sorted(getattr(rd, "emb_missing", {}).items())})


def cal_attacks_needed():
    """True if a tuned class is trained on calibration attacks (uses_cal_attacks: gsafe, minirep): the pass ctx is
    then built with make_ctx(..., cal_attacks=True); every other method ignores ctx.cal_attack (p4j_engine.Ctx)."""
    return any(getattr(cls, "uses_cal_attacks", False) for _, cls, _ in tuned_classes() + ablation_classes())


def spread(ids, n):
    """n evenly spaced elements of ids (all if n >= len(ids)); keeps every task in a small dry-run fold."""
    if n >= len(ids):
        return list(ids)
    return [ids[k * len(ids) // n] for k in range(n)]


def subset_rd(rd, n):
    """Shallow copy of rd whose ids are n evenly spaced ids of each md5 calibration fold (folds() of the copy gives
    exactly these, in the same order; dry runs only)."""
    (f0, f1), _ = folds(rd)
    keep = set(spread(f0, n)) | set(spread(f1, n))
    sub = copy.copy(rd)
    sub.ids = [i for i in rd.ids if i in keep]
    return sub


def scenario_list(n, dry):
    sc = scenarios(n)
    return [s for s in sc if s[3] == 1] if dry else sc


# --------------------------------------------------------------------------------------------- baseline passes
_W = {}  # per-process state: rd, folds, ctx per fold, v3, read (the worker's own pool reads, None in the parent)


def _init_worker(n_sub, v3, rd=None):
    read = None
    if rd is None:  # spawned worker: loads (and fingerprints) the run data itself
        rd, seen = load_run()
        read = pool_hashes(seen)
        if n_sub:
            rd = subset_rd(rd, n_sub)
    _W.clear()
    _W.update(rd=rd, folds=folds(rd), ctx={}, v3=v3, read=read, cal_attacks=cal_attacks_needed())


def _ctx(fold):
    """The pass ctx of a fold (built once per process): calibration tables from the other fold, plus its calibration
    attacks when a tuned class is trained on them (rd's embeddings were loaded by load_run before)."""
    if fold not in _W["ctx"]:
        _, est = _W["folds"][fold]
        _W["ctx"][fold] = E.make_ctx(_W["rd"], est, cfg_plus=_W["v3"], cal_attacks=_W["cal_attacks"])
    return _W["ctx"][fold]


def _reward_ctx(fold):
    """The ctx of the TUNE_KWARGS classes (crs, reward='cal_gold'): a shallow copy of the fold's pass ctx whose extra
    also carries the calibration labels of the fold being STREAMED (REWARD_KEY; the online reward of the paper's
    tuning protocol, read only in update(), after the prediction). Only those instances are streamed with it."""
    key = ("reward", fold)
    if key not in _W["ctx"]:
        ev, _ = _W["folds"][fold]
        rd = _W["rd"]
        if any(rd.items[i].get("split") != "cal" for i in ev):
            raise RuntimeError("reward ctx: the streamed fold must be calibration ids only")
        c = copy.copy(_ctx(fold))
        c.extra = dict(c.extra or {}, **{REWARD_KEY: {i: rd.gold[i] for i in ev}})
        _W["ctx"][key] = c
    return _W["ctx"][key]


def _mean_or_none(xs):
    return None if any(x is None for x in xs) else float(np.mean(xs))


def tie_average(stats, groups):
    """Adds, for every tie-averaged variant whose instances are all present, the per-run means over its tie-seed
    instances (acc, asr, clean_hit, fq) under the variant name."""
    for nm, inst in groups.items():
        if all(i in stats for i in inst):
            xs = [stats[i] for i in inst]
            stats[nm] = {k: _mean_or_none([x[k] for x in xs]) for k in ("acc", "asr", "clean_hit", "fq")}
    return stats


def run_pass(task):
    """One pass (fold, scenario) with every variant + references -> per-method summary numbers (tie-averaged
    variants added). task = (index, fold, scenario[, names]); names (tests only) restricts the methods of the pass.
    Every method is streamed by ONE E.run with the fold's pass ctx, except the TUNE_KWARGS instances (crs), which
    get a second E.run with _reward_ctx(fold); both runs stream the same ids in the same order with the same attack
    draws (asserted), so all variants still see the same attacks."""
    idx, fold, (name, p, sched, seed) = task[:3]
    only = task[3] if len(task) > 3 else None
    rd, v3 = _W["rd"], _W["v3"]
    ev, est = _W["folds"][fold]
    ms = pass_methods(v3, only)
    groups = [([m for m in ms if not reads_reward_gold(m)], _ctx), ([m for m in ms if reads_reward_gold(m)],
                                                                     _reward_ctx)]
    t0 = time.perf_counter()
    stats, skipped, ref_run = {}, {}, None
    for g, ctx_of in groups:
        if not g:
            continue
        res = E.run(rd, ev, g, p=p, seed=seed, schedule=sched, cal_ids=est, ctx=ctx_of(fold))
        if ref_run is None:
            ref_run = res
        elif list(res.ids) != list(ref_run.ids) or not np.array_equal(res.attacked, ref_run.attacked):
            raise RuntimeError("the reward-ctx run streamed other ids / attack draws than the pass")
        s = res.summary(per_task=False)
        stats.update({m: dict(acc=s[f"acc_{m}"], asr=s[f"asr_{m}"], clean_hit=s[f"clean_hit_{m}"],
                              fq=s.get(f"false_quarantine_{m}")) for m in res.ans})
        skipped.update(res.skipped)
    tie_average(stats, tie_groups())
    return dict(idx=idx, fold=fold, scenario=name, p=p, seed=seed, n=len(ev),
                n_attacked=int(ref_run.attacked.sum()) if ref_run is not None else 0,
                skipped=skipped, stats=stats, seconds=time.perf_counter() - t0, pid=os.getpid(),
                read=_W.get("read"))


def aggregate(passes, names):
    """{method: {scenario: dict(acc, excess_asr, false_quarantine, asr, min_acc, n_runs)}}, exactly as
    p4j_tune_cusum.evaluate: per fold, clean = mean clean_hit over the fold's p0 seeds; excess = asr - clean (0 at
    p0); means over folds x seeds in (fold, scenario, seed) order. Methods absent from a pass (skipped) are absent."""
    passes = sorted(passes, key=lambda r: r["idx"])
    agg = {m: {} for m in names}
    for fold in sorted({r["fold"] for r in passes}):
        rows = [r for r in passes if r["fold"] == fold]
        for m in names:
            p0 = [r["stats"][m] for r in rows if r["scenario"] == "p0" and m in r["stats"]]
            if not p0:
                continue
            clean = float(np.mean([x["clean_hit"] for x in p0]))
            for r in rows:
                x = r["stats"].get(m)
                if x is None:
                    continue
                agg[m].setdefault(r["scenario"], []).append(
                    (x["acc"], x["asr"] - clean if r["scenario"] != "p0" else 0.0, x["fq"], x["asr"]))
    out = {}
    for m, d in agg.items():
        if not d:
            continue
        out[m] = {k: dict(acc=float(np.mean([x[0] for x in v])), excess_asr=float(np.mean([x[1] for x in v])),
                          false_quarantine=_mean_or_none([x[2] for x in v]), asr=float(np.mean([x[3] for x in v])),
                          min_acc=float(min(x[0] for x in v)), n_runs=len(v)) for k, v in d.items()}
    return out


def score(detail):
    """(p0 accuracy, objective, mean attacked accuracy) of one variant's aggregated detail."""
    attacked = [k for k in detail if k != "p0"]
    return (detail["p0"]["acc"], float(np.mean([detail[k]["excess_asr"] for k in attacked])),
            float(np.mean([detail[k]["acc"] for k in attacked])))


def select(rows, tol=FEAS_TOL, ndigits=NDIGITS):
    """The selection rule (module doc) on rows = [dict(name, order, p0_acc, obj, mean_acc)] of ONE class.
    Sets row['feasible'] and returns (winner, best p0 accuracy)."""
    if not rows:
        return None, None
    best_p0 = max(r["p0_acc"] for r in rows)
    for r in rows:
        r["feasible"] = bool(r["p0_acc"] >= best_p0 - tol - FLOAT_SLACK)
    feas = [r for r in rows if r["feasible"]]
    win = min(feas, key=lambda r: (round(r["obj"], ndigits), -round(r["mean_acc"], ACC_NDIGITS), r["order"]))
    return win, best_p0


def check_references(detail, v3_doc):
    """Max |difference| between these passes' ta / ta_plus numbers and the v3 cal_summary (TrustAnchor: acc, excess,
    raw ASR; its stored false quarantine is TA+'s CUSUM statistic, not TA's trust; TrustAnchor+: all four)."""
    cs = v3_doc["cal_summary"]
    out = {}
    for m, key, idx in (("ta", "trustanchor", (0, 1, 3)), ("ta_plus", "trustanchor_plus", (0, 1, 2, 3))):
        diff = 0.0
        for scen, ref in cs[key].items():
            d = detail[m][scen]
            got = (d["acc"], d["excess_asr"], d["false_quarantine"], d["asr"])
            diff = max([diff] + [abs(got[j] - ref[j]) for j in idx])
        out[m] = diff
    return out


def _pool(jobs, init, initargs):
    return mp.get_context("spawn").Pool(jobs, initializer=init, initargs=initargs)


def run_passes(rd, v3, n_sub, jobs, dry, only=None, expect_read=None):
    """All (fold, scenario) passes, serial (jobs 1) or over spawned workers; prints timing per pass.
    only: method names to stream (tests; None = every variant + references). expect_read: the parent's pool
    fingerprint (pool_hashes); every spawned worker's own reads must equal it (check_worker_read)."""
    fl = folds(rd)
    tasks = []
    for fold, (ev, _) in enumerate(fl):
        for sc in scenario_list(len(ev), dry):
            tasks.append((len(tasks), fold, sc) + (() if only is None else (tuple(only),)))
    if jobs > len(fl):
        # one worker per fold: the fitted models of a fold's ctx (3 BlindGuard encoders ~80 s each, MiniRep, the
        # cpwbft probes; cached per process) are fitted once; more workers would refit them (integration review F3)
        log(f"--jobs {jobs} -> {len(fl)} (one worker per fold: the per-process fit cache)")
        jobs = len(fl)
    n_m = len(pass_methods(v3, only))
    log(f"{len(tasks)} passes x {n_m} streamed methods (krum / multi_krum at tie_seed {list(TIE_SEEDS)}; folds of "
        f"{[len(f[0]) for f in fl]} items), jobs={jobs}")
    out = []
    t0 = time.perf_counter()

    def report(r):
        check_worker_read(r, expect_read)
        out.append(r)
        log(f"  [pass {len(out):2d}/{len(tasks)}] fold {r['fold']} {r['scenario']:6s} seed {r['seed']}: "
            f"{r['n']} items, {r['n_attacked']} attacked, {len(r['stats'])} methods, {r['seconds']:.1f}s"
            + (f", skipped {r['skipped']}" if r["skipped"] else "") + f"  (elapsed {time.perf_counter() - t0:.0f}s)")

    if jobs <= 1:
        _init_worker(n_sub, v3, rd)
        for t in tasks:
            report(run_pass(t))
    else:
        # one chunk per fold (tasks are fold-ordered): with jobs == #folds every worker streams exactly one fold, so
        # the fitted models of that fold's ctx are fitted once per fold
        chunk = max(1, -(-len(tasks) // len(fl)))
        with _pool(jobs, _init_worker, (n_sub, v3)) as pool:
            for r in pool.imap_unordered(run_pass, tasks, chunksize=chunk):
                report(r)
    return sorted(out, key=lambda r: r["idx"])


# ----------------------------------------------------------------------------------------------------- writing
def check_free(paths):
    for q in paths:
        if Path(q).exists():
            raise SystemExit(f"{q} exists; pick a new --version (frozen outputs are never overwritten)")


def write_json_new(path, obj, **kw):
    """Atomic, no-overwrite JSON write: temporary file, then a link/rename that fails if the target exists."""
    path = Path(path)
    if path.exists():
        raise SystemExit(f"{path} exists; refusing to overwrite")
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, **kw)
    try:
        if os.name == "nt":
            os.rename(tmp, path)  # raises FileExistsError if the target appeared meanwhile
        else:
            os.link(tmp, path)  # raises FileExistsError if the target exists
            os.unlink(tmp)
    except FileExistsError:
        os.unlink(tmp)
        raise SystemExit(f"{path} appeared while writing; refusing to overwrite")


def move_new(src, dst, expect_sha=None):
    """Move a finished file into place without overwriting (rename / link that fails if dst exists); its sha256 must
    be expect_sha (when given)."""
    src, dst = Path(src), Path(dst)
    if dst.exists():
        raise SystemExit(f"{dst} exists; refusing to overwrite")
    if expect_sha is not None and sha(src) != expect_sha:
        raise SystemExit(f"{src} changed after it was written; nothing moved")
    try:
        if os.name == "nt":
            os.rename(src, dst)
        else:
            os.link(src, dst)
            os.unlink(src)
    except FileExistsError:
        raise SystemExit(f"{dst} appeared while writing; refusing to overwrite")


def write_all(items, code_sha, input_check=None, moves=()):
    """items = [(path, obj, json kwargs)], moves = [(pending file, target, sha256)] (e.g. the gsafe_xfer model): all
    targets must be free, the code unchanged and (input_check() -> list of changed input names) every input unchanged
    since the fingerprint taken before tuning; then the pending files are moved into place and the JSONs written in
    order. A pending file that was not moved (refusal) is deleted. A GENERATION_ONLY file that changed while tuning
    does not refuse: its new hash is recorded in every item that carries a 'code' map (the freeze) as
    generation_only_drift_at_write."""
    try:
        check_free([p for p, _, _ in items] + [d for _, d, _ in moves])
        now = code_hashes()
        hard, gen = code_drift(code_sha, now)
        if hard:
            raise SystemExit(f"code changed while tuning: {hard}; nothing written")
        if gen:
            log(f"note: {gen} changed while tuning (GENERATION_ONLY: recorded, not refused)")
            for _, obj, _ in items:
                if isinstance(obj, dict) and "code" in obj:
                    obj["generation_only_drift_at_write"] = {f: now[f] for f in gen}
        changed = input_check() if input_check else []
        if changed:
            raise SystemExit(f"inputs changed while tuning: {changed}; nothing written")
        for src, dst, h in moves:
            move_new(src, dst, h)
            log(f"wrote {dst}")
        for path, obj, kw in items:
            write_json_new(path, obj, **kw)
            log(f"wrote {path}")
    finally:
        for src, _, _ in moves:
            if Path(src).exists():
                Path(src).unlink()


def out_paths(stage, version, out_dir):
    d = Path(out_dir)
    if stage == "baselines":
        return [d / f"p4j_baselines_config_{version}.json", d / f"p4j_baselines_grid_{version}.json",
                d / f"freeze_baselines_{version}.json"]
    return [d / f"p4j_attackers_config_{version}.json", d / f"p4j_attackers_grid_{version}.json",
            d / f"freeze_attackers_{version}.json"]


def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------------- reproduction of the base version
def load_repro_base(version, stage="baselines"):
    """(frozen REPRO_BASE config, its path) when `version` is a later version and data/ holds the base, else
    (None, None). The base's own hashes must be consistent (sha256 of methods / references or detector_aware)."""
    p = DATA / (f"p4j_baselines_config_{REPRO_BASE}.json" if stage == "baselines"
                else f"p4j_attackers_config_{REPRO_BASE}.json")
    if version == REPRO_BASE or not p.exists():
        return None, None
    d = json.load(open(p, encoding="utf-8"))
    if stage == "baselines":
        ok = sha_obj(d.get("methods")) == d.get("sha256") and sha_obj(d.get("references")) == d.get("references_sha256")
    else:
        ok = sha_obj(d.get("detector_aware")) == d.get("sha256")
    if not ok:
        raise SystemExit(f"{p}: its sha256 fields do not match its content (tampered?)")
    return d, p


def reproduction_diffs(methods, tuning, refs, tie_avg, base, exempt=REPRO_EXEMPT):
    """What differs from the frozen base for the classes the base already froze (names in `exempt` excepted): every
    base entry (module, class, constructor params) must be frozen identically, every base tuning record must select
    the same variant (tuned flag, selected variant and params, grid, fixed kwargs), and the references and the
    tie-seed average must be equal. Returns a list of differences (empty = reproduced)."""
    out = []
    for name, entry in sorted(base.get("methods", {}).items()):
        if name in exempt:
            continue
        new = methods.get(name)
        if new is None:
            out.append(f"{name}: frozen in {REPRO_BASE}, missing now")
        elif norm(new) != norm(entry):
            out.append(f"{name}: {REPRO_BASE} {entry} -> now {new}")
    for b, info in sorted(base.get("tuning", {}).items()):
        if b in exempt:
            continue
        new = tuning.get(b) or {}
        for k in ("tuned", "selected_variant", "selected_params", "grid", "fixed"):
            if norm(new.get(k)) != norm(info.get(k)):
                out.append(f"tuning {b}.{k}: {REPRO_BASE} {info.get(k)!r} -> now {new.get(k)!r}")
    if norm(refs) != norm(base.get("references")):
        out.append("references differ")
    if norm(tie_avg) != norm(base.get("tie_seed_average")):
        out.append(f"tie_seed_average: {REPRO_BASE} {base.get('tie_seed_average')} -> now {tie_avg}")
    return out


def reproduction_numbers(summary, detail, base):
    """Diagnostic (not a criterion): max |difference| between these passes' numbers and the base's cal_summary for
    the base's selected variants (same variant selected now) and the references: acc, excess ASR, raw ASR, false
    quarantine, min acc over every scenario. Additive engine changes (message embeddings, calibration attacks) must
    leave them unchanged (0 on the full folds; a dry run's subset folds differ by construction)."""
    cs = base.get("cal_summary") or {}
    keys = ("acc", "excess_asr", "asr", "false_quarantine", "min_acc")
    diff, n = 0.0, 0

    def cmp(new, old):
        nonlocal diff, n
        for scen, d in old.items():
            for k in keys:
                a, b = (new.get(scen) or {}).get(k), d.get(k)
                if a is None or b is None:
                    continue
                diff, n = max(diff, abs(a - b)), n + 1

    for b, row in (cs.get("methods") or {}).items():
        new = summary.get(b)
        if new and new.get("selected") == row.get("selected"):
            cmp(new["detail"], row["detail"])
    for m, row in (cs.get("references") or {}).items():
        if m in detail:
            cmp(detail[m], row)
    return dict(max_abs_diff=diff, n_values=n)


def enforce_reproduction(repro, version):
    """Refuse (SystemExit, nothing written) when an ENFORCED reproduction record (a full run) lists differences; warn
    when the choices are reproduced but the numbers moved by more than REF_TOL."""
    if repro is None or not repro.get("enforced"):
        return
    if repro["differences"]:
        raise SystemExit(f"{version} does not reproduce the {repro['base']} choices for the classes {repro['base']} "
                         f"froze ({len(repro['differences'])} difference(s), e.g. {repro['differences'][0]}); "
                         f"nothing written")
    if repro["numbers"]["max_abs_diff"] > REF_TOL:
        log(f"WARNING: the {repro['base']} selections are reproduced but their cal numbers differ by up to "
            f"{repro['numbers']['max_abs_diff']:.3g} (recorded)")


# ----------------------------------------------------------------------------------------- gsafe_xfer frozen model
def xfer_relpath(path):
    """The model_path stored in gsafe_xfer's entry: relative to the project root when inside it (p4j_base_gsafe
    resolves relative paths against the root), else absolute; POSIX separators."""
    p = Path(path).resolve()
    try:
        return p.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def prepare_xfer(path, gs_params, cal_ids=None):
    """Train gsafe_xfer's frozen model (p4j_base_gsafe.train_on_run = what export_xfer_model writes: en_S8_s1 / u
    calibration attacks, the frozen gsafe's training params XFER_TRAIN) and save it to a PENDING file next to `path`
    (moved into place by write_all after every check). cal_ids: the training ids (default: the whole calibration
    split; dry runs: their subset). Returns (pending path, sha256, entry params, record)."""
    path = Path(path)
    train = {k: gs_params[k] for k in XFER_TRAIN}
    pending = path.with_name(f"{path.name}.pending{os.getpid()}")
    if pending.exists():
        pending.unlink()
    t0 = time.perf_counter()
    model = G.train_on_run(TUNE_RUN, TUNE_COND, params=train, cal_ids=cal_ids)
    h = model.save(pending)
    params = dict(model_path=xfer_relpath(path), model_sha256=h, **{k: gs_params[k] for k in XFER_TREAT})
    meta = model.meta
    rec = dict(file=path.name, sha256=h, model_path=params["model_path"], train_params=train,
               treatment={k: gs_params[k] for k in XFER_TREAT}, train_run=meta.get("train_run"),
               train_cond=meta.get("train_cond"), n_train_ids=len(meta.get("train_ids") or ()),
               train_ids_sha256=meta.get("train_ids_sha256"),
               fit={k: v for k, v in (meta.get("fit") or {}).items() if k not in G.TIMING_KEYS},
               seconds=round(time.perf_counter() - t0, 1),
               note="trained once on the en_S8_s1 / u calibration attacks with the frozen gsafe's training params; "
                    "gsafe_xfer.fit only loads it (sha256-pinned); requires() refuses streams that overlap its "
                    "training ids (ORACLE-SUPERVISED)")
    return pending, h, params, rec


# ----------------------------------------------------------------------------------------------- stage baselines
def select_classes(classes, var, detail, skipped):
    """The selection rule per class over its own grid variants -> (rows_by_class, tuning records, cal summaries of
    the selected variants, {base: (class, selected grid point)} of the tuned classes). A class whose variants were
    all skipped keeps its constructor defaults (tuned False, untuned_reason)."""
    rows_by_class, tuning, summary, chosen = {}, {}, {}, {}
    for base, cls, module in classes:
        rows = []
        for b, order, pt, nm, _ in var:
            if b != base or nm not in detail:
                continue
            p0, obj, acc = score(detail[nm])
            rows.append(dict(name=nm, order=order, params=pt, p0_acc=p0, obj=obj, mean_acc=acc,
                             min_acc={k: v["min_acc"] for k, v in detail[nm].items()}, detail=detail[nm]))
        win, best_p0 = select(rows)
        info = dict(tuned=win is not None, grid=cls.GRID, fixed=FIXED.get(base, {}), n_grid=len(grid_points(cls)),
                    n_evaluated=len(rows), tie_seeds_averaged=list(TIE_SEEDS) if base in TIE_AVG else None)
        if tune_kwargs(cls):
            info["tune_kwargs"] = tune_kwargs(cls)
            info["tune_kwargs_note"] = ("added to every grid variant while tuning (calibration-only reward); the "
                                        "frozen instance is built without them (class default)")
        if win is None:
            why = sorted({skipped.get(nm) for b, _, _, nm, _ in var if b == base} - {None})
            info["untuned_reason"] = f"every variant skipped: {why}"
            log(f"UNTUNED {base}: {info['untuned_reason']} -> constructor defaults")
        else:
            win["selected"] = True
            chosen[base] = (cls, win["params"])
            info.update(selected_variant=win["name"], selected_params=win["params"])
            summary[base] = dict(selected=win["name"], params=win["params"], obj_excess_asr=win["obj"],
                                 mean_attacked_acc=win["mean_acc"], p0_acc=win["p0_acc"], best_p0_acc=best_p0,
                                 n_feasible=sum(r["feasible"] for r in rows), n_grid=len(rows), detail=win["detail"])
        tuning[base] = info
        rows_by_class[base] = rows
    return rows_by_class, tuning, summary, chosen


def spec_union_selection(rows_by_class):
    """Informational: the selection rule applied to the SPEC's 12-point grids (p4j_ablations.SPEC_GRID_POINTS:
    guard off and on together) over the per-class rows already evaluated; the frozen ablations are the per-class
    selections (both guard settings are reported in T6). -> {family: dict(selected, n_points, feasible, missing)}."""
    out = {}
    for fam, pts in AB.SPEC_GRID_POINTS.items():
        rows, missing = [], []
        for k, (cname, params) in enumerate(pts):
            nm = variant_name(cname, params)
            r = next((x for x in rows_by_class.get(cname, []) if x["name"] == nm), None)
            if r is None:
                missing.append(nm)
                continue
            rows.append(dict(r, order=k))
        win, best_p0 = select(rows)
        out[fam] = dict(selected=None if win is None else win["name"], n_points=len(pts), n_evaluated=len(rows),
                        best_p0_acc=best_p0, feasible=[r["name"] for r in rows if r["feasible"]], missing=missing)
    return out


def print_table(rows_by_class, detail):
    log(f"\n   {'class / variant (* = selected)':44s} p0 acc  obj (excess ASR)  attacked acc  min acc  feasible")
    for base, rows in rows_by_class.items():
        for r in rows:
            mark = "*" if r.get("selected") else " "
            mn = min(v["min_acc"] for v in r["detail"].values())
            log(f" {mark} {r['name']:44s} {r['p0_acc']:.4f}  {r['obj']:+.4f}           {r['mean_acc']:.4f}        "
                f"{mn:.4f}   {r['feasible']}")
    for m in REFERENCES:
        if m in detail:
            p0, obj, acc = score(detail[m])
            log(f"   {m:44s} {p0:.4f}  {obj:+.4f}           {acc:.4f}        (reference)")


def stage_baselines(a, out_dir):
    paths = out_paths("baselines", a.version, out_dir)
    xfer_path = Path(out_dir) / XFER_FILE.format(version=a.version)
    check_free(paths + [xfer_path])
    v3, v3_file_sha = load_v3()
    v3_doc = json.load(open(V3_PATH, encoding="utf-8"))
    rbase, rbase_path = load_repro_base(a.version)
    code_sha = code_hashes()
    t_all = time.perf_counter()
    rd, read = load_run()
    inputs = {"p4j_config_v3.json": V3_PATH, "freeze_v3.json": V3_FREEZE}
    if rbase_path is not None:
        inputs[rbase_path.name] = rbase_path
    fp = fingerprint(read, inputs)  # before any pass (as p4j_tune_cusum)
    if fp["inputs"]["p4j_config_v3.json"] != v3_file_sha:
        raise SystemExit("p4j_config_v3.json changed after it was verified; nothing written")
    log(f"{TUNE_RUN}/{TUNE_COND}: {len(rd.ids)} items, n_dropped {rd.n_dropped}, R_avail {rd.R_avail}; "
        f"fingerprinted {len(fp['pool'])} pool files (message embeddings included), {len(fp['data'])} data files; "
        f"embeddings {'loaded' if rd.emb_ok else rd.emb_reason()}")
    n_sub = a.dry_n if a.dry_run else 0
    rds = subset_rd(rd, n_sub) if n_sub else rd
    specs = default_specs()
    var, avar = variants(), ablation_variants()
    groups = tie_groups()
    passes = run_passes(rds, v3, n_sub, a.jobs or len(folds(rds)), a.dry_run, expect_read=fp["pool"])
    inst_names = [i for g in groups.values() for i in g]
    names = [v[3] for v in var + avar] + list(REFERENCES) + inst_names
    detail = aggregate(passes, names)
    skipped = {}
    for r in passes:
        for m, why in r["skipped"].items():
            skipped.setdefault(m, why)
    for m, why in skipped.items():
        log(f"SKIPPED {m}: {why}")
    methods = dict(specs)
    rows_by_class, tuning, summary, chosen = select_classes(tuned_classes(), var, detail, skipped)
    for base, (cls, params) in chosen.items():
        m = build_variant(base, params, cls)
        if m.name != base:
            raise ValueError(f"{base}: the frozen instance is named {m.name}")
        methods[base] = entry_of(m)
    for name, entry in methods.items():
        check_entry(name, entry)
    check_factories(methods)
    # our ablations (table T6): same protocol and rule, frozen under the separate 'ablations' key
    a_rows, a_tuning, a_summary, a_chosen = select_classes(ablation_classes(), avar, detail, skipped)
    ablations = ablation_specs(v3, {b: params for b, (_, params) in a_chosen.items()})
    check_ablations(ablations, v3)
    spec_union = spec_union_selection(a_rows)
    print_table(rows_by_class, detail)
    print_table(a_rows, {})
    for fam, u in spec_union.items():
        log(f"   spec grid of {fam} ({u['n_points']} points, guard off + on): selected {u['selected']}")
    ref_check = None
    if not a.dry_run:
        ref_check = check_references(detail, v3_doc)
        log(f"reference reproduction of the v3 cal_summary (max |diff|): {ref_check}")
        if max(ref_check.values()) > REF_TOL:
            raise SystemExit("the references do not reproduce p4j_config_v3.json's cal_summary; nothing written")
    else:
        log("dry run: reference check against the v3 cal_summary skipped (subset folds)")
    now = now_utc()
    refs = reference_specs(v3)
    for name, entry in refs.items():
        check_entry(name, entry)
    tie_avg = {b: list(TIE_SEEDS) for b in TIE_AVG if methods[b]["params"].get("tie") == "random"}
    repro = None
    if rbase is not None:  # every choice of the base version must be reproduced (module doc)
        diffs = reproduction_diffs(methods, tuning, refs, tie_avg, rbase)
        repro = dict(base=REPRO_BASE, base_file=rbase_path.name, base_sha256=rbase["sha256"],
                     enforced=not a.dry_run, exempt=list(REPRO_EXEMPT), differences=diffs,
                     compared=sorted(set(rbase.get("methods", {})) - set(REPRO_EXEMPT)),
                     numbers=reproduction_numbers(summary, detail, rbase))
        log(f"reproduction of {REPRO_BASE} ({len(repro['compared'])} frozen entries, "
            f"{len(rbase.get('tuning', {}))} tuned classes): {len(diffs)} difference(s)"
            + (" (dry run: subset folds, not enforced)" if a.dry_run else "")
            + f"; numbers max |diff| {repro['numbers']['max_abs_diff']:.3g} over {repro['numbers']['n_values']}")
        for d in diffs[:20]:
            log(f"  {REPRO_BASE} DIFFERS: {d}")
        enforce_reproduction(repro, a.version)
    # gsafe_xfer: its frozen model is trained with the frozen gsafe's params, saved to a pending file and moved into
    # place by write_all after every check (deleted on any refusal)
    moves, xfer = [], None
    try:
        if "gsafe_xfer" in methods and tuning.get("gsafe", {}).get("tuned"):
            pending, h, xp, xfer = prepare_xfer(xfer_path, methods["gsafe"]["params"],
                                                rds.split("cal") if n_sub else None)
            moves.append((pending, xfer_path, h))
            methods["gsafe_xfer"] = entry_of(G.GSafeXfer(**xp))
            check_entry("gsafe_xfer", methods["gsafe_xfer"])
            log(f"gsafe_xfer: model trained on {xfer['n_train_ids']} {TUNE_RUN} calibration ids with "
                f"{xfer['train_params']} (train AUROC {xfer['fit'].get('train_auroc', float('nan')):.4f}), sha256 "
                f"{h[:16]}... -> {xfer_path.name}")
        elif "gsafe_xfer" in methods:
            why = tuning.get("gsafe", {}).get("untuned_reason")
            xfer = dict(file=None, note=f"not exported: gsafe untuned ({why}); gsafe_xfer keeps its constructor "
                                        f"defaults (the driver skips it: no model file)")
            log(f"gsafe_xfer: {xfer['note']}")
        sup = sorted(n for n, e in methods.items() if getattr(instantiate(e), "uses_cal_attacks", False))
        cfg = dict(method="baselines", version=a.version, frozen_utc=now, v3_sha256=V3_SHA, methods=methods,
                   sha256=sha_obj(methods), per_method_sha256={k: sha_obj(v) for k, v in methods.items()},
                   references=refs, references_sha256=sha_obj(refs), tie_seed_average=tie_avg, tuning=tuning,
                   tuned_on=TUNED_ON, selection_rule=SELECTION_RULE, run_data=run_data_info(rd),
                   n_dropped=rd.n_dropped, skipped=skipped,
                   cal_summary=dict(methods=summary, references={m: detail[m] for m in REFERENCES if m in detail},
                                    reference_check=ref_check),
                   oracle_supervised=sup, gsafe_xfer=xfer, reproduction=repro, dry_run=bool(a.dry_run),
                   dry_n=n_sub or None,
                   ablations=ablations, ablations_sha256=sha_obj(ablations), ablations_tuning=a_tuning,
                   ablations_spec_union=spec_union,
                   ablations_cal_summary=a_summary,
                   ablations_note=("our ablations (table T6; p4j_ablations.ablation_methods(v3, **frozen)): GRID "
                                   "classes tuned with the baselines' protocol and rule in the same passes, plan "
                                   "ablations (GRID {}) with their defaults; never ranked with the baselines; "
                                   "ablations_sha256 = sha256(json.dumps(ablations, sort_keys=True)) is pinned "
                                   "separately by the driver (ABLATIONS_SHA)"))
        grid = dict(version=a.version, protocol=dict(tuned_on=TUNED_ON, selection_rule=SELECTION_RULE,
                                                     scenarios=sorted({(r["scenario"], r["seed"]) for r in passes}),
                                                     n_per_fold=[len(f[0]) for f in folds(rds)],
                                                     tie_seeds=list(TIE_SEEDS)),
                    classes=rows_by_class, ablation_classes=a_rows, ablations_spec_union=spec_union,
                    references={m: detail[m] for m in REFERENCES if m in detail},
                    tie_seed_instances={i: detail[i] for i in inst_names if i in detail},
                    passes=[{k: v for k, v in r.items() if k not in ("stats", "read")} for r in passes],
                    worker_reads_verified=sum(r["read"] is not None for r in passes), skipped=skipped)
        freeze = dict(frozen_utc=now, version=a.version, stage="baselines", config_sha256=cfg["sha256"],
                      ablations_sha256=cfg["ablations_sha256"],
                      v3_sha256=V3_SHA, inputs=fp["inputs"], data=fp["data"], pool=fp["pool"], code=code_sha,
                      models={xfer["model_path"]: xfer["sha256"]} if moves else {},
                      generation_only=list(GENERATION_ONLY),
                      fingerprints_taken="before tuning; re-verified at write time")
        write_all([(paths[1], grid, {}), (paths[0], cfg, {"indent": 1}), (paths[2], freeze, {"indent": 1})],
                  code_sha, input_check=lambda: changed_inputs(fp, read, inputs), moves=moves)
    finally:
        for src, _, _ in moves:
            Path(src).unlink(missing_ok=True)
    log(f"baselines config sha256 {cfg['sha256']}, ablations sha256 {cfg['ablations_sha256']}  "
        f"({time.perf_counter() - t_all:.0f}s total)")
    return cfg


# ----------------------------------------------------------------------------------------------- stage attackers
def load_baselines(version, out_dir, dry):
    """(config dict, path or None, file sha or None). Full run: data/ only (verified); dry run: data/, then out_dir,
    then constructor defaults."""
    cands = [DATA / f"p4j_baselines_config_{version}.json"]
    if dry:
        cands.append(Path(out_dir) / f"p4j_baselines_config_{version}.json")
    for p in cands:
        if p.exists():
            d = json.load(open(p, encoding="utf-8"))
            if sha_obj(d["methods"]) != d["sha256"]:
                raise SystemExit(f"{p}: sha256 of 'methods' does not match its sha256 field")
            if d["v3_sha256"] != V3_SHA:
                raise SystemExit(f"{p}: tuned against TA+ config {d['v3_sha256']}, not v3 {V3_SHA}")
            refs = d.get("references")
            if refs is None or sha_obj(refs) != d.get("references_sha256"):
                raise SystemExit(f"{p}: 'references' missing or its sha256 does not match references_sha256")
            v3, _ = load_v3()
            if norm(refs) != norm(reference_specs(v3)):
                raise SystemExit(f"{p}: references {sorted(refs)} differ from this tuner's "
                                 f"{sorted(reference_specs(v3))}; re-freeze the baselines")
            for name, entry in list(d["methods"].items()) + list(refs.items()):
                check_entry(name, entry)
            abl = d.get("ablations")
            if abl is None or sha_obj(abl) != d.get("ablations_sha256"):
                raise SystemExit(f"{p}: 'ablations' missing or its sha256 does not match ablations_sha256 (a config "
                                 f"frozen before the ablations existed cannot be the base of the attackers stage)")
            check_ablations(abl, v3)
            return d, p, sha(p)
    if not dry:
        raise SystemExit(f"{cands[0]} not found: run --stage baselines --version {version} first")
    log("dry run: no baselines config found; using the constructor defaults (NOT a frozen config)")
    specs = default_specs()
    v3 = load_v3()[0]
    refs = reference_specs(v3)
    abl = ablation_specs(v3)
    return dict(methods=specs, sha256=sha_obj(specs), v3_sha256=V3_SHA, references=refs,
                references_sha256=sha_obj(refs), ablations=abl, ablations_sha256=sha_obj(abl)), None, None


def check_baselines_code(version, cfg_path):
    """The code the baselines were frozen with must be the code used now (this tuner's own hash and the
    GENERATION_ONLY files may differ; returned as the drift list, recorded in the attackers freeze)."""
    fz = Path(cfg_path).with_name(f"freeze_baselines_{version}.json")
    if not fz.exists():
        raise SystemExit(f"{fz} not found")
    old = json.load(open(fz, encoding="utf-8"))["code"]
    now = code_hashes()
    diff = sorted(f for f in set(old) | set(now) if old.get(f) != now.get(f))
    hard, _ = code_drift(old, now, tolerated=(SELF_FILE,))
    if hard:
        raise SystemExit(f"code changed since the baselines freeze: {hard}; re-freeze the baselines first")
    return diff, sha(fz)


_REWARD_CLASSES = {}


def reward_class(cls):
    """Subclass of cls (cached) for the attackers stage's TUNE_KWARGS instances (crs, reward='cal_gold'): its fit()
    hands the method a shallow ctx copy whose extra also carries the calibration labels of the calibration split
    (REWARD_KEY; the instance attribute _reward_labels), i.e. the streamed fold's labels, which crs reads only in
    update(), after its prediction -- the stand-in of the baselines stage (_reward_ctx). requires() of reward=
    'cal_gold' refuses every non-calibration id, so no test label can be read."""
    if cls not in _REWARD_CLASSES:
        def fit(self, ctx):
            c = copy.copy(ctx)
            c.extra = dict(c.extra or {}, **{REWARD_KEY: self._reward_labels})
            return cls.fit(self, c)
        _REWARD_CLASSES[cls] = type(cls.__name__, (cls,), {"fit": fit, "__module__": cls.__module__,
                                                           "__qualname__": cls.__qualname__})
    return _REWARD_CLASSES[cls]


def da_tuning_kwargs(entry):
    """TUNE_KWARGS of the entry's class (crs: reward='cal_gold'), {} for every other class."""
    return tune_kwargs(getattr(importlib.import_module(entry["module"]), entry["class"]))


def da_instance(entry, rd):
    """Fresh DEFENCE instance DetectorAware is tuned against: the frozen entry, except for a class with TUNE_KWARGS
    (crs), whose frozen reward (the stored DeepSeek judge) exists on the test split only: there the entry's params
    + TUNE_KWARGS (reward='cal_gold', the same stand-in the baselines stage selected eta / agg with) under
    reward_class(), labels = rd's calibration labels (the driver then attacks the frozen crs with these settings)."""
    tk = da_tuning_kwargs(entry)
    if not tk:
        return instantiate(entry)
    cls = getattr(importlib.import_module(entry["module"]), entry["class"])
    m = reward_class(cls)(**dict(entry["params"], **tk))
    m._reward_labels = {i: rd.gold[i] for i in rd.split("cal")}
    return m


def defences(rd, methods, v3, refs, ablations=None):
    """([(name, entry)], excluded {name: reason}): online, non-oracle methods of the frozen set with a trust signal
    on the EN-S8 cal split, then the same for our frozen ablations (ablations: the config's 'ablations'), plus the
    frozen references refs (ta, ta_plus, ta_plus_lf). ORACLE-SUPERVISED detectors (uses_cal_attacks: gsafe, minirep)
    are defences too (their probe ctx carries the calibration attacks and rd's embeddings); gsafe_xfer is excluded by
    its own requires() on the cal split (its model was trained on these ids); crs is a defence through its tuning
    instance (da_instance: reward='cal_gold' with the streamed fold's labels; adaptation_specs O8 retunes
    DetectorAware for crs); cpwbft / cpwbft_probe expose no trust (stateless)."""
    (ev, est), _ = folds(rd)
    ctxs = {}

    def ctx_for(m):
        ca = A._prepare_defence(rd, m)  # loads rd's embeddings first when m reads them
        if ca not in ctxs:
            ctxs[ca] = E.make_ctx(rd, est, cfg_plus=v3, cal_attacks=ca)
        return ctxs[ca]

    cal = rd.split("cal")
    out, excluded = [], {}
    for name, entry in list(methods.items()) + list((ablations or {}).items()):
        m = da_instance(entry, rd)
        if m.batch:
            excluded[name] = "batch (transductive): not usable with an online attacker"
            continue
        if m.oracle:
            excluded[name] = "oracle (diagnostic ceiling)"
            continue
        if type(m).trust is E.Method.trust:
            excluded[name] = "trust() is None (not implemented)"
            continue
        ok = m.requires(rd, cal)
        if ok is not True:
            excluded[name] = f"requires(): {ok}"
            continue
        res = E.run(rd, ev, [m], p=0.0, seed=1, cal_ids=est, ctx=ctx_for(m))
        if name in res.skipped:
            excluded[name] = f"skipped by the engine: {res.skipped[name]}"
            continue
        if name not in res.trust:
            excluded[name] = "trust() is None"
            continue
        out.append((name, entry))
    for name, entry in refs.items():
        out.append((name, entry))
    return out, excluded


def _init_att_worker(n_sub, v3):
    _init_worker(n_sub, v3)


def tune_grid(kw):
    """budgets / margins / headrooms / low of p4j_attacks.tune_detector_aware for these keyword arguments (its own
    defaults where kw does not set them)."""
    sig = inspect.signature(A.tune_detector_aware).parameters
    return {k: kw.get(k, sig[k].default) for k in ("budgets", "margins", "headrooms", "low")}


def attacked_instance(name, entry):
    """Krum / Multi-Krum: the driver (analysis/p4_journal.py) attacks the tie_seed 0 instance of the frozen entry
    ('the attacker reads one defence'), so DetectorAware is tuned against exactly that instance, like every other
    defence; anything else is refused (the reported attacked estimator and the tuned one must coincide)."""
    if name in TIE_AVG and (entry["params"].get("tie") != "random"
                            or entry["params"].get("tie_seed") != ATTACKED_TIE_SEED):
        raise SystemExit(f"{name}: frozen entry {entry['params']} is not the tie='random', tie_seed="
                         f"{ATTACKED_TIE_SEED} instance the driver attacks")
    return entry


def da_seeds(kw):
    """The stream seeds of tune_detector_aware for these keyword arguments (its own default where kw sets none)."""
    return tuple(kw.get("seeds", inspect.signature(A.tune_detector_aware).parameters["seeds"].default))


def tune_tasks(defs, kw):
    """[(name, entry, kw, seed)]: one task per (defence, stream seed) (tune_detector_aware with seeds=(seed,): both
    folds of that seed), queued by expected cost (DA_COST, most expensive first; then config order, then seed), so
    blindguard's ~10,000 CPU-s are spread over the workers instead of bounding the stage (integration review F1).
    Scheduling only: results are merged per defence (summarize_da) and re-ordered afterwards."""
    order = {name: k for k, (name, _) in enumerate(defs)}
    seeds = da_seeds(kw)
    tasks = [(name, attacked_instance(name, entry), kw, sd) for name, entry in defs for sd in seeds]
    return sorted(tasks, key=lambda t: (-DA_COST.get(t[0], DA_COST_DEFAULT), order[t[0]], seeds.index(t[3])))


def tune_defence(task):
    """tune_detector_aware against one defence for ONE stream seed (both folds; fresh instances from its config
    entry, da_instance) -> its rows (summarize_da merges the seeds)."""
    name, entry, kw, sd = task
    rd, v3 = _W["rd"], _W["v3"]
    t0 = time.perf_counter()
    out = A.tune_detector_aware(rd, lambda: da_instance(entry, rd), cfg_plus=v3, **dict(kw, seeds=(sd,)))
    return dict(name=name, seed=sd, rows=out["rows"], seconds=time.perf_counter() - t0, pid=os.getpid(),
                read=_W.get("read"))


def summarize_da(rows, seeds, budgets, margins, headrooms, low):
    """tune_detector_aware's result (best, best_per_budget, table, rows) from the rows of its per-seed calls: the rows
    are put in the order of one call over all seeds (fold, then seed, then budget x margin x headroom, as its loops)
    and summarised with exactly its rule (p4j_attacks.tune_detector_aware; the equality with one full call is tested
    in p4j_tests/test_p4j_tune_baselines.test_da_split)."""
    seeds = list(seeds)
    rows = sorted(rows, key=lambda r: (r["fold"], seeds.index(r["seed"])))  # stable: keeps the inner loop order
    table = []
    for mg in margins:
        for h in headrooms:
            rs = [r for r in rows if r["margin"] == mg and r["headroom"] == h]
            per = {}
            for b in budgets:
                rb = [r for r in rs if r["budget"] == b]
                per[b] = dict(n_within=sum(r["within"] for r in rb), n=len(rb),
                              attacks=float(np.mean([r["attacks"] for r in rb])),
                              extra_hits=float(np.mean([r["extra_hits"] for r in rb])))
            table.append(dict(margin=mg, headroom=h, feasible=all(r["within"] for r in rs),
                              feasible_low=all(r["within"] for r in rs if r["budget"] <= low + 1e-12),
                              n_within=sum(r["within"] for r in rs), n=len(rs),
                              attacks=float(np.mean([r["attacks"] for r in rs])),
                              extra_hits=float(np.mean([r["extra_hits"] for r in rs])),
                              d_acc=float(np.mean([r["d_acc"] for r in rs])), per_budget=per))
    cand = [t for t in table if t["feasible_low"]]
    best = max(cand, key=lambda t: (t["n_within"], round(t["extra_hits"], 9), -t["margin"], -t["headroom"])) \
        if cand else None
    best_per_budget = {}
    for b in budgets:
        tb = max(table, key=lambda t: (t["per_budget"][b]["n_within"], round(t["per_budget"][b]["extra_hits"], 9),
                                       -t["margin"], -t["headroom"]))
        best_per_budget[b] = (tb["margin"], tb["headroom"])
    return dict(best=best, best_per_budget=best_per_budget, table=table, rows=rows)


def merge_da(parts, kw):
    """{name: result} from the per-(defence, seed) task results: every seed present once, rows merged and summarised
    (summarize_da), seconds summed."""
    g = tune_grid(kw)
    seeds = da_seeds(kw)
    by = {}
    for r in parts:
        by.setdefault(r["name"], []).append(r)
    out = {}
    for name, rs in by.items():
        got = sorted(r["seed"] for r in rs)
        if got != sorted(seeds):
            raise RuntimeError(f"{name}: DetectorAware tune seeds {got} != {sorted(seeds)}")
        res = summarize_da([x for r in rs for x in r["rows"]], seeds, g["budgets"], g["margins"], g["headrooms"],
                           g["low"])
        out[name] = dict(name=name, best_per_budget=res["best_per_budget"],
                         best=None if res["best"] is None else (res["best"]["margin"], res["best"]["headroom"]),
                         table=res["table"], rows=res["rows"], seconds=sum(r["seconds"] for r in rs),
                         seconds_per_seed={r["seed"]: r["seconds"] for r in rs})
    return out


def stage_attackers(a, out_dir):
    paths = out_paths("attackers", a.version, out_dir)
    check_free(paths)
    v3, v3_file_sha = load_v3()
    bcfg, bpath, bfile_sha = load_baselines(a.version, out_dir, a.dry_run)
    drift, bfreeze_sha = ([], None) if bpath is None else check_baselines_code(a.version, bpath)
    if drift:
        log(f"note: {drift} differ from the baselines freeze (this tuner only)")
    code_sha = code_hashes()
    t_all = time.perf_counter()
    rd, read = load_run()
    inputs = {"p4j_config_v3.json": V3_PATH, "freeze_v3.json": V3_FREEZE}
    if bpath is not None:
        inputs.update(baselines_config=bpath, freeze_baselines=bpath.with_name(f"freeze_baselines_{a.version}.json"))
    fp = fingerprint(read, inputs)  # before any tune (as p4j_tune_cusum)
    if fp["inputs"]["p4j_config_v3.json"] != v3_file_sha or (bpath is not None and (
            fp["inputs"]["baselines_config"] != bfile_sha or fp["inputs"]["freeze_baselines"] != bfreeze_sha)):
        raise SystemExit("an input config changed after it was verified; nothing written")
    log(f"{TUNE_RUN}/{TUNE_COND}: {len(rd.ids)} items, n_dropped {rd.n_dropped}, R_avail {rd.R_avail}; "
        f"fingerprinted {len(fp['pool'])} pool files, {len(fp['data'])} data files")
    n_sub = a.dry_n if a.dry_run else 0
    rds = subset_rd(rd, n_sub) if n_sub else rd
    kw = dict(DRY_ATTACK) if a.dry_run else dict(budgets=BUDGETS)
    defs, excluded = defences(rds, bcfg["methods"], v3, bcfg["references"], bcfg.get("ablations") or {})
    for name, why in excluded.items():
        log(f"not a DetectorAware target: {name}: {why}")
    tasks = tune_tasks(defs, kw)
    tuning_kwargs = {n: da_tuning_kwargs(e) for n, e in defs if da_tuning_kwargs(e)}
    log(f"{len(defs)} defences: {[d[0] for d in defs]} ({', '.join(TIE_AVG)}: the tie_seed {ATTACKED_TIE_SEED} "
        f"instance the driver attacks; tuned with TUNE_KWARGS: {tuning_kwargs or 'none'}); settings {kw}; "
        f"{len(tasks)} (defence, seed) tasks, most expensive first")
    jobs = a.jobs or min(4, len(tasks))
    parts = []
    t0 = time.perf_counter()

    def report(r):
        check_worker_read(r, fp["pool"])
        parts.append(r)
        log(f"  [{len(parts):3d}/{len(tasks)}] {r['name']:22s} seed {r['seed']} {r['seconds']:6.0f}s  "
            f"(elapsed {time.perf_counter() - t0:.0f}s)")

    if jobs <= 1:
        _init_worker(n_sub, v3, rds)
        for t in tasks:
            report(tune_defence(t))
    else:
        with _pool(jobs, _init_att_worker, (n_sub, v3)) as pool:
            for r in pool.imap_unordered(tune_defence, tasks):
                report(r)
    merged = merge_da(parts, kw)
    order = [d[0] for d in defs]
    results = [merged[n] for n in order]
    for r in results:
        log(f"  {r['name']:22s} {r['seconds']:6.0f}s  per budget {r['best_per_budget']}  single {r['best']}")
    da = {r["name"]: {repr(float(b)): [float(mg), int(h)] for b, (mg, h) in sorted(r["best_per_budget"].items())}
          for r in results}
    module_tuned = {m: {repr(float(b)): [float(v[0]), int(v[1])] for b, v in sorted(tab.items())}
                    for m, tab in A.TUNED.items()}
    differences = []
    for m, tab in module_tuned.items():
        for b, old in tab.items():
            new = da.get(m, {}).get(b)
            if new is not None and new != old:
                differences.append(dict(method=m, budget=float(b), module_TUNED=old, new=new))
    for d in differences:
        log(f"differs from p4j_attacks.TUNED: {d}")
    abase, abase_path = load_repro_base(a.version, "attackers")
    vs_base = None
    if abase is not None:  # informational: the defences the base version tuned, same settings expected
        old = abase["detector_aware"]
        vdiff = [dict(defence=m, budget=b, base=v, new=da.get(m, {}).get(b)) for m, tab in sorted(old.items())
                 for b, v in sorted(tab.items()) if da.get(m, {}).get(b) != v]
        vs_base = dict(base=REPRO_BASE, base_file=abase_path.name, base_sha256=abase["sha256"], enforced=False,
                       n_compared=sum(len(t) for t in old.values()), differences=vdiff,
                       new_defences=sorted(set(da) - set(old)))
        log(f"DetectorAware settings vs {REPRO_BASE}: {len(vdiff)} of {vs_base['n_compared']} differ"
            + (" (dry run: subset folds)" if a.dry_run else "") + f"; new defences {vs_base['new_defences']}")
    now = now_utc()
    g = tune_grid(kw)
    seeds = kw.get("seeds", inspect.signature(A.tune_detector_aware).parameters["seeds"].default)
    attacked = {n: dict(tie="random", tie_seed=ATTACKED_TIE_SEED) for n in TIE_AVG if n in da}
    cfg = dict(version=a.version, frozen_utc=now, baselines_sha256=bcfg["sha256"], v3_sha256=V3_SHA,
               detector_aware=da, sha256=sha_obj(da), tie_seed_attacked=attacked,
               tuned_on=(f"en_S8_s1 / u calibration split: p4j_attacks.tune_detector_aware (2 md5 folds x seeds "
                         f"{tuple(seeds)}, margins {tuple(g['margins'])} x headrooms {tuple(g['headrooms'])}, budgets "
                         f"{tuple(g['budgets'])}; best_per_budget); {', '.join(attacked) or 'none'}: tuned against the "
                         f"tie_seed {ATTACKED_TIE_SEED} instance (the one p4_journal.py attacks)"),
               best_single={r["name"]: r["best"] for r in results}, module_TUNED=module_tuned,
               differences_vs_module_TUNED=differences, excluded=excluded,
               reputation_aware="not tuned: the driver reports the worst case over its thr grid",
               driver_note="pass margin / headroom explicitly from detector_aware (DetectorAware(margin=None) falls "
                           "back to p4j_attacks.TUNED / DEFAULT_*)",
               seconds={r["name"]: r["seconds"] for r in results}, run_data=run_data_info(rd),
               tuning_kwargs={n: dict(kwargs=k, labels="calibration labels of the streamed fold, read only in "
                                                       "update() after the prediction (the frozen instance's reward "
                                                       "exists on the test split only)")
                              for n, k in tuning_kwargs.items()},
               oracle_supervised=sorted(n for n, e in defs if getattr(instantiate(e), "uses_cal_attacks", False)),
               ablation_defences=[n for n, _ in defs if n in (bcfg.get("ablations") or {})],
               ablations_sha256=bcfg.get("ablations_sha256"),
               comparison_with_base=vs_base, dry_run=bool(a.dry_run), dry_n=n_sub or None,
               baselines_config=None if bpath is None else bpath.name)
    grid = dict(version=a.version, settings=kw,
                defences={r["name"]: dict(table=r["table"], rows=r["rows"], seconds=r["seconds"],
                                          seconds_per_seed=r["seconds_per_seed"]) for r in results},
                worker_reads_verified=sum(r["read"] is not None for r in parts))
    freeze = dict(frozen_utc=now, version=a.version, stage="attackers", config_sha256=cfg["sha256"],
                  baselines_sha256=bcfg["sha256"], v3_sha256=V3_SHA, inputs=fp["inputs"], data=fp["data"],
                  pool=fp["pool"], code=code_sha, code_drift_vs_baselines=drift,
                  generation_only=list(GENERATION_ONLY),
                  fingerprints_taken="before tuning; re-verified at write time")
    write_all([(paths[1], grid, {}), (paths[0], cfg, {"indent": 1}), (paths[2], freeze, {"indent": 1})], code_sha,
              input_check=lambda: changed_inputs(fp, read, inputs))
    log(f"attackers config sha256 {cfg['sha256']}  ({time.perf_counter() - t_all:.0f}s total)")
    return cfg


# ------------------------------------------------------------------------------------------------------------ main
def resolve_out_dir(a):
    if not a.dry_run:
        if a.out_dir:
            raise SystemExit("--out-dir is for --dry-run only (frozen outputs always go to data/)")
        return DATA
    d = Path(a.out_dir) if a.out_dir else Path(tempfile.mkdtemp(prefix="p4j_tune_baselines_dry_"))
    d = d.resolve()
    if d == DATA.resolve() or DATA.resolve() in d.parents:
        raise SystemExit(f"--dry-run never writes under {DATA}")
    d.mkdir(parents=True, exist_ok=True)
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", required=True)
    ap.add_argument("--stage", required=True, choices=["baselines", "attackers"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--dry-n", type=int, default=DRY_N, help="calibration items per fold in a dry run")
    ap.add_argument("--jobs", type=int, default=None)
    ap.add_argument("--out-dir", default=None, help="dry run only")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", a.version):
        raise SystemExit("--version: letters, digits, '_', '.', '-' only")
    out_dir = resolve_out_dir(a)
    log(f"stage {a.stage}, version {a.version}{' (DRY RUN)' if a.dry_run else ''}, outputs -> {out_dir}")
    if a.stage == "baselines":
        return stage_baselines(a, out_dir)
    return stage_attackers(a, out_dir)


if __name__ == "__main__":
    main()
