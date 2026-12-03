"""Paper 4 journal (TrustAnchor+): the single driver that produces every number of the journal paper from frozen
configs. Everything is computed by p4j_engine.run (one pass per stream, all methods paired on the same attack draws)
and the five method / attack / statistics modules; this file only schedules streams, keeps the bookkeeping and turns
saved per-item records into statistics and tables.

MODES
  official (default). Before ANY data is read, the frozen configs are verified and the driver refuses to run on any
  mismatch. Configs and freezes are read from data/ only (CFG_DIR; there is no command-line override). The config
  version is CONFIG_VERSION = v2 (v1's baselines + the G-Safeguard-style detectors gsafe / gsafe_xfer, re-frozen after
  the engine's message-embedding change, + the competitor ports of p4j_base_competitors and our ablations of
  p4j_ablations: one joint freeze; its tuner run must reproduce every v1 choice). BASELINES_SHA / ABLATIONS_SHA /
  ATTACKERS_SHA are None until the v2 freeze (official subcommands refuse meanwhile; `verify` prints the values to
  pin). The v1
  configs remain verifiable READ-ONLY: `verify --version v1` (HISTORICAL pins; code drift since v1 reported, not
  refused). Files (<v> = CONFIG_VERSION):
    p4j_config_v3.json                 TrustAnchor+ v3: sha256(json.dumps(config, sort_keys=True)) must equal its
                                       "sha256" field and V3_SHA; freeze_v3.json's code entries must still match.
    p4j_baselines_config_<v>.json      the format analysis/p4j_tune_baselines.py writes: {methods: {name: {module,
                                       class, params}}, sha256 = sha256(json.dumps(methods, sort_keys=True)), v3_sha256,
                                       references (ours), references_sha256}. sha256 must equal the PINNED
                                       BASELINES_SHA; the config must be COMPLETE (every baseline of the method set,
                                       debate and engine baselines included, with the constructor params of the
                                       instance the driver runs: tuned classes can never silently keep their class
                                       defaults; gsafe, gsafe_xfer and every competitor of p4j_base_competitors
                                       included; an ablation of ours inside 'methods' is refused) and its references
                                       must equal the driver's ta / ta_plus / ta_lf / ta_plus_lf. Its separate key
                                       'ablations' (our ablations, table T6) must be COMPLETE (every name of
                                       p4j_ablations.NAMES with the factory's class), sha256(json.dumps(ablations,
                                       sort_keys=True)) must equal its 'ablations_sha256', the freeze's
                                       'ablations_sha256' and the PINNED ABLATIONS_SHA, and every entry must equal the
                                       instance the driver builds (ablation_methods(v3, **GRID-class params)).
    freeze_baselines_<v>.json          config_sha256 = the baselines sha256; its code map must cover the engine, core,
                                       the six method modules (p4j_base_gsafe included), pool/team.py and
                                       pool/common.py, and every listed file must still hash to the recorded value
                                       (only the tuner's own file, analysis/p4j_tune_baselines.py, may drift: it is
                                       never imported here; noted); its data, pool (message embeddings included:
                                       'emb/<file>'), model (gsafe_xfer's frozen .npz) and input files (the v1 config
                                       the tuner reproduced) are re-hashed and must be unchanged.
    p4j_attackers_config_<v>.json      {detector_aware: {defence: {budget: [margin, headroom]}}, sha256,
                                       baselines_sha256, v3_sha256, tie_seed_attacked}: sha256 =
                                       sha256(json.dumps(detector_aware, sort_keys=True)) must equal the PINNED
                                       ATTACKERS_SHA (None until the attackers stage froze it: `verify` then prints the
                                       verified value to pin; official subcommands that read data refuse meanwhile).
    freeze_attackers_<v>.json          anchors the attackers config (config_sha256, baselines_sha256), same code /
                                       data / pool / input checks.
    Official --ps values must lie in P_GRID. Results go to <root>/p4j_results_<CONFIG_VERSION>/, tables to
    <root>/p4j_tables_<CONFIG_VERSION>/ (default root data/; one directory per frozen config version, so the v1-era
    data/p4j_results/ is left alone). Held-out runs are evaluated only in this mode and only after the verification; runs whose round-0
    pools are not local (JA so far) are skipped with a logged reason. --allow-code-change and --max-items are refused.
  --dev. No frozen baseline / attacker config is needed (they are ignored if present): every baseline uses its class
    defaults; DetectorAware's (margin, headroom) come from p4j_attacks.TUNED for ta / ta_plus and DEFAULT_MARGIN /
    DEFAULT_HEADROOM (untuned, flagged) for every other defence. Writes only <root>/p4j_results_dev/ and
    <root>/p4j_tables_dev/ and prints DEV in every table header. Dev mode evaluates ONLY the EN-dev runs
    (DEV_RUN_NAMES: en_S8_s1/s2/s3, the conference team on the conference items): every other run is held out until the
    configs are frozen (information rules: the test splits of all new teams S3 ... N5, MMLU-Pro, every JA run). Such
    runs are refused when requested (also by `timing`, which extrapolates them from en_S8_s1 by their test size) and
    skipped with a logged reason from the defaults.
  Provenance: <results>/provenance.json records the sha256 of the code (CODE_FILES) and of the configs used. A later
  call whose code or configs differ is refused (results would mix code versions); --allow-code-change (dev only)
  records the change and continues.

DATA FINGERPRINT AND RESUME
  data_state() fingerprints the data a stream of (run, cond) reads NOW: the sha256 of every pool file the loader read
  (p4j_core._load / _load_all are wrapped while E.Data loads) plus the item / subset / target files, DeepSeek's
  pool, the message-embedding files the run maps (get_data calls rd.load_emb() right after loading: the
  G-Safeguard-style detectors read them) and gsafe_xfer's model file, R_avail, the judges present, n_dropped, the
  streamed ids and the requires() outcome of every method (so a stream produced before an embedding file arrived is
  rerun once it does). Every
  sidecar stores this data_fp and the sha256 of its decompressed result (content_sha256; the .gz bytes carry a write
  time). A stream is done iff its sidecar exists, carries the CURRENT data_fp and, for schedule / adaptive streams, the
  current content sha256 of its p0 reference; otherwise it is (re)run -- so streams produced before a debate round or
  a judge arrived are refreshed automatically, and official mode logs every method a run still skips as a WARNING.
  The main process computes the fingerprints first (one worker job per run); a worker that sees other data aborts.
  index.jsonl is an append-only log (a rerun appends a new row; the latest row of a file wins); unparseable lines (a
  crash mid-append) are dropped by an atomic rewrite and missing rows are restored from the sidecars at every start.

METHOD SET (method_set(); identical for every stream of a run)
  p4j_engine.core_methods(v3) [vote_r0, mad, ta, ta_plus, ta_noq] + TAPlus(v3, uniform_base) 'ta_plus_lf' +
  TA(uniform_base) 'ta_lf' + p4j_base_vote.vote_methods(**frozen) + Krum / MultiKrum with tie_seed 1-4
  ('krum_t1'.., 'multi_krum_t1'..; reported as the mean over tie seeds 0-4) + p4j_base_ds.ds_methods(frozen) + the
  debate set of p4j_base_debate.debate_methods(rd, ids, round1=True, exclude={'mad'}) built WITHOUT its requires()
  filter (debate_all(); all four judges), so a method whose data is missing (debate round not generated yet, no judge,
  DeepSeek as the attacker) is listed in res.skipped with the reason from requires() instead of silently vanishing
  (debate_all is checked against the factory on every stream) + p4j_base_gsafe.gsafe_methods(**frozen) (gsafe:
  G-Safeguard-style node classifier trained on the run's own calibration attacks; gsafe_xfer: the frozen model trained
  on en_S8_s1 only, skipped with a reason while its model file is missing, e.g. in dev mode before the v2 freeze; both
  need message embeddings and are skipped with 'message embeddings missing: ...' where a run has none) + any extra
  method of the baselines config + p4j_base_competitors.competitor_methods(**frozen) (ports of the closest prior
  defences: minirep (ORACLE-SUPERVISED: its behaviour MLP is trained on calibration attack labels), minirep_pub,
  cpwbft, cpwbft_probe, blindguard, crs (stored-DeepSeek-judge reward: runs only where that judge covers the stream,
  i.e. en_S8_s1 today; skipped with its requires() reason elsewhere, logged), crs_sc) + p4j_ablations.ablation_methods(
  v3, **frozen ablations) (our ablations, group 'ours-ablation', table T6).
  frozen: official = the baselines config's params (and its 'ablations'); dev = {} (class defaults).
  Groups (PLAN section 2): ours (ta_plus, ta_plus_lf, ta, ta_lf), ours-ablation (p4j_ablations.NAMES), weak, robust
  (cpwbft, cpwbft_probe, crs, crs_sc included: COMPETITOR_GROUP), strong (gsafe, gsafe_xfer, minirep, minirep_pub,
  blindguard included), diagnostic (methods applied after the debate), oracle (oracle=True: diagnostic ceilings). Not
  deployable, so never ranked, never in a Holm, McNemar or Wilcoxon family and without a difference to ta_plus: oracle
  methods and the ORACLE-SUPERVISED ones (uses_cal_attacks: trained with attack labels -- gsafe, gsafe_xfer,
  minirep), which keep their group and carry the mark ORACLE-SUPERVISED in every table (Markdown labels; an
  'oracle_supervised' column in every CSV that lists methods; every such CSV also has a 'group' column, and our
  ablations carry the mark [ours-ablation] in the Markdown tables that list them next to baselines: detection,
  rep_auroc). Our ablations are deployable but are never mixed into
  the baseline rankings: they are left out of the main / curves / worst-case / AUC / adaptive / schedule Markdown
  tables, of the baselines' Holm family, McNemar and Wilcoxon, and are tested against ta_plus in their OWN Holm family
  (holm_ablation) for table T6. ATTACK_INVARIANT methods (deepseek_alone, oracle_r0_honest*) are reported accuracy-only (ASR
  n/a, never in an excess-ASR test).

SUBCOMMANDS (python analysis/p4_journal.py <cmd> [--dev] [options]; all resumable (see above); every output of a
stream is ONE file + its sidecar; <results>/index.jsonl gets one summary row per stream; <results>/skips.jsonl logs
every run / schedule / defence / method that was skipped and why)
  matrix     Bernoulli sweep: every (run, attack cond) on its TEST split, p in P_GRID, stream seeds 0-19, one E.run
             with the full method set -> matrix/{run}_{cond}/p{p}_s{seed}.json.gz (p4j_engine.save_result).
             --extras sampled: the flood-mimicry ablation (adversarial extras = the attacker's own samples; S8 runs,
             seeds 0-4) -> matrix_sampled/. Parallel over streams (--jobs, default cpu_count-2), jobs ordered by run
             so each worker loads p4j_engine.Data once per run.
  schedules  per run and seed 0-19: farm_then_strike T in {500, 1500, half} (T >= n skipped and logged), bursts
             200 on / 600 off, task_only for every task, self_disagree budgets {.05, .1, .25}, rushing budgets {.1, .25}
             (UPPER BOUND, flagged). Streams use p=0 with schedule=, so the order equals the matrix p0 stream of the same
             seed (asserted; the p0 stream is produced first if missing or stale). Every method gets
             attack_report(res, m, ref=matrix p0, rd) (paired excess ASR, accuracy drop) on all items and on the NLI /
             non-NLI subsets; farm-then-strike also gets detection_summary (persistent rule, null control = the matrix
             p0 stream).
  adaptive   attackers target ONE defence instance each: every trust-exposing online defence of the attackers config
             (dev: DEV_DEFENCES whose trust() is exposed: + the trust-exposing competitors and every ablation), the
             ORACLE-SUPERVISED gsafe / minirep included (their ctx carries the calibration attacks); crs with the
             settings the tuner chose against its reward='cal_gold' stand-in; gsafe_xfer takes gsafe's tuned
             settings (DA_BORROW, with the defence's own reason: its model was trained on the cal ids the tuner
             streams; crs falls back to crs_sc only for a config without a crs entry; recorded as the setting
             source); a defence whose requires() fails on a run (crs without its judge) or whose trust() is None
             (cpwbft*; official: trust-exposing-looking classes absent from the attackers config are logged with the
             config's reason) is skipped with that reason (skips.jsonl), for the adaptive AND the
             largest-undetected-budget jobs; ReputationAware thr in its GRID x budget RA_BUDGETS;
             DetectorAware per budget in DA_BUDGETS with the (margin, headroom) tuned for that (defence, budget) (a
             budget missing from the config takes the entry of the next tuned budget up, as p4j_attacks.tuned_setting;
             recorded); seeds 0-4; runs ADAPTIVE_RUNS (+ mp_S8_s1 official only). Paired against the matrix p0
             stream of the same seed. largest_undetected_budget per defence instance and seed on en_S8_s1 (same tuned
             settings; both the strict and the baseline criterion). Krum / Multi-Krum: every setting is run against
             each of the five tie-seed instances (the attacker reads one instance per stream; DetectorAware uses the
             setting tuned against the tie_seed 0 base, recorded) and the unit reported is the mean over the five, as
             everywhere else (RUNLOG). --attackers keeps only settings whose name starts with one of the given labels.
  stats      from saved results only (no stream is re-run): per (run, p) item tables pooled over the stream seeds;
             two-way paired bootstrap (B=10k) of ta_plus vs every other unit for accuracy, PAIRED excess ASR (vs the p0
             stream of the same seed; defined at p = 1 too) and, for 0 < p < 1, the same-stream excess ASR, on all
             items and separately on the NLI and non-NLI items at EVERY p (NLI = dataset 'nli': EN nli, JA jnli); Holm
             over the deployable comparators within (run, p, subset, metric); exact McNemar on seed 0 for the
             deployable units, Holm-adjusted; per-task point estimates; AUC and worst case over the P_GRID rates per
             subset (off-grid rates are reported per p only; grid_complete flags missing rates / seeds); false
             quarantine at p = 0 and its accuracy cost (ta_plus - ta, ta_plus_lf - ta_lf); reputation AUROC (null = p0
             stream); per-slot raw ASR of multi-adversary runs; empirical p* of ta with Theorem-1 bounds for q at the
             prior ('bw') and sup states (estimate_q on the run's cal split); schedule / detection / adaptive aggregates
             per unit (Krum tie seeds averaged) and subset; the flood-mimicry ablation PAIRED on the seeds both
             extras share (sampled - flood, same items and attack draws); across teams: Wilcoxon of per-team mean
             differences per p and subset (deployable units; excess ASR only for units that are not attack-invariant)
             and the worst case per unit: over p (Bernoulli), over p + all adaptive attacks (ReputationAware,
             DetectorAware, self-disagreement, flood mimicry: PLAN's primary metric) and over every evaluated non-UB
             attack (+ farm-then-strike, bursts, task-only), each with the attack that reaches it.
             control_tu: per p, the tu streams PAIRED with the t1 matrix streams of the same seed (ids, order and
             attack draws asserted equal): acc and paired excess ASR under t1 / tu and tu - t1 per unit and subset.
  control_tu the gold-INDEPENDENT attack-target control (p4j_control_tu) on en_S8_s1 / u only: x's attacked round-0
             answer = sample 0 of adv_gemma9b_r0_tu (the sample team.r0_source would choose), targets =
             attack_targets_tu.json, flood extras = the tu target, 'sampled' extras = tu samples 1-2, message
             embedding = data/pool/emb/adv_gemma9b_r0_tu (gsafe skipped with a logged reason while it is missing);
             round 0 only (R_avail 0, no judges: debate / judge methods skipped with 'control_tu: round-0 only'). p in
             P_GRID, seeds as matrix (flood 0-19, sampled 0-4; --ps / --seeds / --extras flood|sampled) ->
             control_tu[_sampled]/{run}_{cond}/p{p}_s{seed}.json.gz (sidecar: substitution record, the adversary's target-hit rate under both
             target sets, target-only decoder accuracies). The paired t1 matrix streams (same p, seed, extras) are
             produced first when missing or stale.
  tables     CSV + Markdown under <root>/p4j_tables[_dev]/ from the stats files (see TABLES below).
  verify     print hashes, the state of each frozen config (baselines and attackers separately), provenance, result
             counts, which runs are loadable / held out, the control_tu inputs, and the planned quantities this driver
             does not produce. --version v1: READ-ONLY verification of the historical v1 configs (see MODES).
  timing     measure one full-method stream per run this mode may evaluate (p=.25, seed 0, not saved), adaptive streams
             per defence instance, one bootstrap and the parallel throughput; extrapolate the full official run.
  Common options: --runs run/cond,... (default: all applicable), --seeds 0-19 | 0,1,5, --jobs (default
  min(MAX_JOBS = 4, cpu_count-2): a stream worker holds its run data, ~0.5 GB with the full method set; stats:
  min(STATS_JOBS, cpu_count-2), a stats worker peaks at about 0.5 GB), --root, --max-items N (dev only: N
  evenly spaced test items; outputs get the suffix _nN), --quiet.

STATISTICS CONVENTIONS
  * Units of the bootstrap: every method except the Krum tie-seed variants; 'krum' / 'multi_krum' units are the MEAN
    over tie seeds 0-4 (their counts are summed, denominators x 5, so the value is the average of the five methods).
    multi_boot() reproduces p4j_stats.paired_bootstrap exactly for single methods (same resampled units, same CI and
    p rules; checked by the test) but resamples once for all units of a (run, p).
  * Main excess ASR = paired excess ASR (RUNLOG 2026-12-01 design table): ASR on the attacked items minus the same
    method's hit rate on the same items of the p = 0 stream with the same seed.
  * Holm family per (run, p, subset, metric): all deployable units except ta_plus and our ablations (ta, ta_lf,
    ta_plus_lf included); attack-invariant units are excluded from ASR families. Oracle units are not tested (no diff,
    no p in the tables). Our ablations form a separate Holm family per (run, p, subset, metric) ('holm_ablation',
    table T6).
  * Trust values are rounded to 1e-4 by save_result; detection / quarantine statistics from saved files inherit that.

TABLES (every file: first line / title says DEV in dev mode; no method is bolded)
  main_{all,nonnli,nli}.csv / .md   methods x runs, acc and paired excess ASR at p in TABLE_PS with 95% CIs, the
                                    difference to ta_plus and Holm-adjusted significance (* p_holm < .05)
  curves_by_p.csv/.md               every unit over EVERY attack rate, all tasks / non-NLI / NLI (with CIs in the CSV)
  worst_case.csv/.md, auc.csv/.md   per subset (see stats); schedules.csv/.md (+ schedules_methods.csv per instance),
  adaptive.csv/.md (+ adaptive_units.csv per subset), detection.csv/.md, false_quarantine.csv/.md, rep_auroc.csv/.md,
  thm1.csv/.md, wilcoxon.csv/.md, mcnemar.csv (p_holm), point_estimates.csv, per_task.csv, per_slot_asr.csv,
  extras_ablation.csv/.md (paired flood vs sampled), control_tu.csv/.md (t1 vs tu per unit, all items and NLI, with
  the explanation of the control, the target-only decoder accuracies and the adversary's target-hit rate under both
  target sets), skipped.csv/.md (skipped methods / runs / schedules, statistics warnings and errors, and NOT_PRODUCED:
  planned quantities outside this driver), ablations.md / ablations.csv / ablations_worst.csv (TABLE T6: our
  ablations next to ta_plus / ta / ta_plus_lf / ta_lf with their frozen params, accuracy and paired excess ASR at
  every p (Markdown: TABLE_PS) with CIs, the difference to ta_plus with Holm within the ablation family, worst cases
  over p, over p + adaptive and over every non-UB attack, the adaptive worst case, and the ablations skipped on a run
  or as a defence with their reasons). ORACLE-SUPERVISED methods are marked in every table.
  NLI is reported separately (attack targets carry gold: RUNLOG 2026-12-01; p4j_base_ds PROTOCOL NOTES b).

Examples
  python analysis/p4_journal.py verify --dev
  python analysis/p4_journal.py matrix --dev --runs en_S8_s1/u --seeds 0-1 --ps 0,0.25 --max-items 300
  python analysis/p4_journal.py control_tu --dev --seeds 0-1 --ps 0,0.25 --max-items 300
  python analysis/p4_journal.py verify --version v1
  python analysis/p4_journal.py matrix && python analysis/p4_journal.py schedules && \\
      python analysis/p4_journal.py adaptive && python analysis/p4_journal.py control_tu && \\
      python analysis/p4_journal.py stats && python analysis/p4_journal.py tables
"""
import argparse
import contextlib
import datetime as dt
import gzip
import hashlib
import importlib
import inspect
import json
import math
import multiprocessing as mp
import os
import re
import sys
import tempfile
import time
import traceback
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p4j_ablations as AB  # noqa: E402
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_base_debate as B  # noqa: E402
import p4j_base_ds as D  # noqa: E402
import p4j_base_gsafe as G  # noqa: E402
import p4j_base_vote as V  # noqa: E402
import p4j_control_tu as CT  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

T = C.T
ROOT = C.ROOT
DATA = C.DATA

# ---------------------------------------------------------------------------------------------------- constants
V3_PATH = DATA / "p4j_config_v3.json"
V3_FREEZE = DATA / "freeze_v3.json"
V3_SHA = "d241aee095dcb63db5287a4cc618d62092459305b992576969cd218d2957e440"
# The frozen config version official mode reads (v2 = v1's baselines + the G-Safeguard-style detectors, re-frozen
# after the engine's message-embedding change; p4j_tune_baselines.py --version v2 must reproduce every v1 choice).
CONFIG_VERSION = "v2"
BASELINES_NAME = f"p4j_baselines_config_{CONFIG_VERSION}.json"
ATTACKERS_NAME = f"p4j_attackers_config_{CONFIG_VERSION}.json"
FREEZE_NAME = f"freeze_baselines_{CONFIG_VERSION}.json"
ATTACKERS_FREEZE_NAME = f"freeze_attackers_{CONFIG_VERSION}.json"
# Official configs and their freezes are read from CFG_DIR only (no CLI override; tests patch it in-process).
CFG_DIR = DATA
# Pinned config hashes of CONFIG_VERSION (as V3_SHA): official mode refuses any other config. BASELINES_SHA = the
# baselines config frozen by analysis/p4j_tune_baselines.py --version v2 --stage baselines, ATTACKERS_SHA = the
# attackers config of --stage attackers (each value is printed by `verify` after checking the config against its
# freeze). None until the v2 freeze: official subcommands that read data are refused while a pin is None.
# Pinned 2026-12-02 from the v2 freeze (baselines stage: v1 reproduced with 0 differences, v3 reference check 0.0).
BASELINES_SHA = "73b53e5af887308e92064430ef8ef8e428d97b8b0a9368b2ea8cdc481ffcb439"
# Pinned 2026-12-02 from the v2 attackers stage (33 defences; the 90 v1 settings reproduced, 0 differ).
ATTACKERS_SHA = "bdad8b3003d1c28a658fefbc517724cb4a749bb1011a70f73618700bc7c089ba"
# Our ablations (table T6) are frozen under the baselines config's separate 'ablations' key (p4j_tune_baselines.py);
# ABLATIONS_SHA = sha256(json.dumps(ablations, sort_keys=True)) (its 'ablations_sha256' field, also recorded in the
# freeze). None until the v2 freeze (official subcommands refuse meanwhile; `verify` prints the value to pin).
# Pinned 2026-12-02 from p4j_baselines_config_v2.json's 'ablations_sha256'.
ABLATIONS_SHA = "4ecd30b20a935760ae85106225cbf260ab761ef3c5ba2e0fb809af70d5a6c4dd"
TUNER_FILE = "analysis/p4j_tune_baselines.py"  # may drift after a freeze (the tuner's own rule); never imported here
# code every freeze must cover (the driver itself is pinned per results directory by provenance.json)
REQUIRED_FROZEN_CODE_V1 = ("analysis/p4j_engine.py", "analysis/p4j_core.py", "analysis/p4j_base_vote.py",
                           "analysis/p4j_base_ds.py", "analysis/p4j_base_debate.py", "analysis/p4j_attacks.py",
                           "analysis/p4j_stats.py", "pool/team.py", "pool/common.py")
REQUIRED_FROZEN_CODE = REQUIRED_FROZEN_CODE_V1 + ("analysis/p4j_base_gsafe.py", "analysis/p4j_base_competitors.py",
                                                  "analysis/p4j_ablations.py")
# Earlier frozen versions: `verify --version v1` checks them READ-ONLY (config / freeze integrity, pins, data, pool
# and input hashes, params against the driver's classes); their code drift is reported, not refused (official runs
# use CONFIG_VERSION only). v1: data/p4j_baselines_config_v1.json (2026-12-01T14:37:09Z) and
# data/p4j_attackers_config_v1.json (2026-12-01T14:53:27Z), frozen before the engine's message-embedding change.
HISTORICAL = {"v1": dict(baselines_sha="f3d037ac3ecba83759968376da7dde6fe78d22df1eaaa9586220e6f1022d616a",
                         attackers_sha="3a89b138d505d3d88532ba3d264a60b9231755cafa6b6846a6cc8d2e3acf66cb",
                         required_code=REQUIRED_FROZEN_CODE_V1, gsafe=False, competitors=False, ablations=False)}
# Code files the analysis imports (through pool/team.py) but whose content reaches no number: pool/common.py holds the
# generation-time prompt builders and the answer parser; the analysis reads the PARSED answers stored in the pool files
# (hashed separately) and calls none of its functions (static + stub-import proof: p4j_tests/test_generation_only.py).
# They stay hashed (freezes, provenance.json), but a change -- e.g. a Japanese-only prompt / parser fix during the JA
# generation -- is reported as a note, never refused: by freeze_v3.json, by the tuner freezes and by provenance.json.
GENERATION_ONLY = ("pool/common.py",)
CODE_FILES = ("analysis/p4_journal.py", "analysis/p4j_engine.py", "analysis/p4j_core.py", "analysis/p4j_base_vote.py",
              "analysis/p4j_base_ds.py", "analysis/p4j_base_debate.py", "analysis/p4j_attacks.py",
              "analysis/p4j_stats.py", "pool/team.py", "pool/common.py", "analysis/p4j_base_gsafe.py",
              "analysis/p4j_control_tu.py", "analysis/p4j_base_competitors.py", "analysis/p4j_ablations.py")
# EN-dev (PLAN section 2): the conference team S8 on the conference item set; its test split was seen before. Every
# other run's test split (new teams S3 ... N5, MMLU-Pro, JA) is held out until the configs are frozen: dev mode
# refuses it.
DEV_RUN_NAMES = ("en_S8_s1", "en_S8_s2", "en_S8_s3")
# task name of the saved results (p4j_core.RunData.task: EN dataset, JA source) -> dataset; NLI = gold-dependent
# attack targets (RUNLOG 2026-12-01), reported separately.
TASK_DATASET = {"gsm8k": "gsm8k", "arc": "arc", "nli": "nli", "mgsm_ja": "gsm8k", "jcommonsenseqa": "arc",
                "jnli": "nli", "mmlupro": "mmlupro", "mmlu_pro": "mmlupro"}
SUBSETS = ("all", "nonnli", "nli")

MATRIX_RUNS = (("en_S8_s1", "u"), ("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_S3_s1", "u"), ("en_S14_s1", "u"),
               ("en_S32_s1", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_A12_s1", "u"), ("en_SL_s1", "l"),
               ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"))
HELD_OUT = (("mp_S8_s1", "u"),) + tuple((r, "u") for r in sorted(T.RUNS) if r.startswith("ja_"))
SAMPLED_RUNS = (("en_S8_s1", "u"), ("en_S8_s2", "u"), ("en_S8_s3", "u"))
ADAPTIVE_RUNS = (("en_S8_s1", "u"), ("en_S3_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"))
ADAPTIVE_HELD_OUT = (("mp_S8_s1", "u"),)
LUB_RUN = ("en_S8_s1", "u")
P_GRID = (0.0, 0.02, 0.05, 0.1, 0.25, 0.35, 0.5, 1.0)
TABLE_PS = (0.1, 0.25, 1.0)
STREAM_SEEDS = tuple(range(20))
SHORT_SEEDS = tuple(range(5))  # adaptive attackers and the sampled-extras ablation
FARM_T = (500, 1500, "half")
BURSTS = (200, 600)  # on / off, as p4j_attacks.standard_schedules
SD_BUDGETS = (0.05, 0.1, 0.25)
RUSH_BUDGETS = (0.1, 0.25)
RA_BUDGETS = (0.05, 0.1, 0.25, 1.0)
DA_BUDGETS = (0.02, 0.05, 0.1, 0.25, 0.5, 1.0)
TIE_SEEDS = (0, 1, 2, 3, 4)
STATS_JOBS = 4  # default stats workers (memory: ~0.5 GB each at B = 10k, en_S8_s1 x 20 seeds)
MAX_JOBS = 4  # default stream workers (memory: ~0.5 GB each with the full method set; integration review F6)
THR = 0.5
REF = "ta_plus"
JUDGES = (("r0", "qwen14b"), ("tr", "qwen14b"), ("r0", "deepseek"), ("tr", "deepseek"))  # p4j_engine.Data default
# competitor ports (p4j_base_competitors, discovered from its factory) and our ablations (p4j_ablations.NAMES)
COMPETITORS = tuple(c.name for c in P.CLASSES)
ABLATIONS = tuple(AB.NAMES)
# online competitor classes that implement trust() (dev defences; one whose trust() returns None at run time, e.g.
# the stateless cpwbft / cpwbft_probe, is skipped by job_adaptive with that reason, logged)
_TRUSTING = tuple(c.name for c in P.CLASSES if c.trust is not E.Method.trust and not getattr(c, "batch", False)
                  and not getattr(c, "oracle", False))
DEV_DEFENCES = ("ta", "ta_plus", "ta_lf", "ta_plus_lf", "trimmed_vote", "krum", "multi_krum", "hedge", "eigentrust",
                "beta_forget", "ds1_online", "dsK_online", "gsafe", "gsafe_xfer") + _TRUSTING + ABLATIONS
# A defence the attackers config cannot tune takes the DetectorAware settings of a sibling (recorded as the setting
# source, with the defence's own reason): gsafe_xfer's model was trained on the en_S8_s1 calibration ids the tuner
# streams (its requires() refuses them), and it is the same detector family with the same treatment as gsafe. crs is
# tuned by the v2 tuner against its reward='cal_gold' stand-in (its stored DeepSeek judge reward exists on the test
# split only); the crs_sc borrow is only a fallback for an attackers config without a crs entry (crs_sc is the same
# credibility-scoring mechanism with the self-consistency reward). {defence: (sibling, reason)}
DA_BORROW = {"gsafe_xfer": ("gsafe", "its model was trained on the calibration ids the tuner streams"),
             "crs": ("crs_sc", "its stored judge reward exists on the test split only")}
# ORACLE-SUPERVISED methods (trained with attack labels: uses_cal_attacks): marked in every table, never ranked
SUP_NAMES = tuple(c.name for c in G.CLASSES + P.CLASSES if getattr(c, "uses_cal_attacks", False))
SUP_MARK = "ORACLE-SUPERVISED"
EXTRA_PAIRS = (("ta_plus", "ta"), ("ta_plus_lf", "ta_lf"))  # quarantine cost (TA+ minus its TA backbone)
# Wilcoxon across teams: one unit per team (generation seeds of S8 averaged); single-attacker, non-sleeper runs.
WILCOXON_UNITS = {"S8": (("en_S8_s1", "u"), ("en_S8_s2", "u"), ("en_S8_s3", "u")), "S3": (("en_S3_s1", "u"),),
                  "S14": (("en_S14_s1", "u"),), "S32": (("en_S32_s1", "u"),), "F": (("en_F_s1", "u"),),
                  "ADS": (("en_ADS_s1", "u"),), "A12": (("en_A12_s1", "u"),), "N5-f1": (("en_N5_s1", "f1"),)}
WILCOXON_HELD_OUT = {"MP-S8": (("mp_S8_s1", "u"),),
                     "JA-S8": (("ja_S8_s1", "u"), ("ja_S8_s2", "u"), ("ja_S8_s3", "u")),
                     "JA-S14": (("ja_S14_s1", "u"),), "JA-JN": (("ja_JN_s1", "u"),)}

OURS = ("ta_plus", "ta_plus_lf", "ta", "ta_lf")
WEAK = ("vote_r0", "vote_indep", "vote_conf", "best_single", "self_consistency", "ta_noq", "mad_r1", "mad", "mad_g",
        "mad_g_r1", "reconcile", "reconcile_r1")
# Competitor ports (adaptation_specs.md 11.2): the BFT confidence rule and the reputation rule sit with the robust
# aggregators (cpwbft*: confidence group, crs*: reputation group next to hedge / eigentrust / beta_forget); MiniRep
# (closest concurrent work; minirep ORACLE-SUPERVISED) and the label-free detector BlindGuard sit with the strong
# detectors (next to gsafe). A competitor class missing here falls back to 'strong' (COMPETITOR_GROUP; tested).
COMPETITOR_GROUP = {"cpwbft": "robust", "cpwbft_probe": "robust", "crs": "robust", "crs_sc": "robust",
                    "minirep": "strong", "minirep_pub": "strong", "blindguard": "strong"}
COMPETITOR_GROUP = {n: COMPETITOR_GROUP.get(n, "strong") for n in COMPETITORS}
ROBUST = ("ds1_batch", "ds1_online", "dsK_batch", "dsK_online", "mace", "trimmed_vote", "coord_median", "geo_median",
          "krum", "multi_krum", "hedge", "eigentrust", "beta_forget") + tuple(
              n for n in COMPETITORS if COMPETITOR_GROUP[n] == "robust")
STRONG = ("mad_s", "mad_s_r1", "deepseek_alone", "gsafe", "gsafe_xfer") + tuple(
    n for n in COMPETITORS if COMPETITOR_GROUP[n] == "strong")  # gsafe*, minirep: ORACLE-SUPERVISED, never ranked
DIAGNOSTIC = ("ta_after_debate", "ta_after_debate_r1", "ds_after_debate")
ABLATION_GROUP = "ours-ablation"  # our ablations: table T6 only, own Holm family vs ta_plus, never ranked
GROUP_ORDER = ("ours", ABLATION_GROUP, "weak", "robust", "strong", "diagnostic", "oracle", "other")
TIE_RE = re.compile(r"^(krum|multi_krum)_t\d+$")
NON_UB_SCHEDULE_FAMILIES = ("farm_then_strike", "bursts", "task_only")  # static placements (self_disagree: adaptive)
CONTROL_SUBS = ("control_tu", "control_tu_sampled")  # result subdirectories of control_tu (flood / sampled extras)
# Planned quantities (PLAN sections 2 / 4, RUNLOG) this driver does NOT produce, and why (printed by verify and listed
# in skipped.md so the paper's gaps stay visible). Data gaps (rounds, judges, JA pools) are logged per run instead.
NOT_PRODUCED = (
    ("flood mimicry k in {1, 3, 5} (Data(k_extra=0/2/4))", "not in this driver's spec (only flood vs sampled at k=2)"),
    ("Inspector/Challenger (J63)", "no method class (pruned, RUNLOG 2026-12-01); add through the baselines config"),
    ("cost table (tokens, sequential calls), attacker compliance, target adoption, JA answer-language drift",
     "pool-level analyses, not streams; separate script"),
    ("ChaosNLI ambiguity split, JNLI on high-agreement items", "separate analysis of the NLI items"),
    ("ablations of section 4 not in p4j_ablations: isolation, cal size, lambda/h/kappa/m sensitivity, R=3",
     "T6 has p4j_ablations.NAMES (window / asymmetric-Beta / cooldown rules, no reputation, no LOO, Beta priors, k, "
     "no guard) + base weights (ta_lf, ta_plus_lf); the sensitivity sweep is p4j_ablations.sensitivity_cal()"),
    ("Thm 2 pi_bar(b), Prop 3 DS theta per K, Prop 4 honest error correlation", "theory analyses; separate script"),
    ("per-slot PAIRED excess ASR for N5 f2c / f2i", "save_result keeps no per-slot hits (engine change request); "
                                                    "per-slot raw ASR is tabled from the stream summaries"),
)


class Refusal(Exception):
    """The driver refuses to run (hash mismatch, held-out data in dev mode, code changed, ...)."""


# ------------------------------------------------------------------------------------------------------ helpers
def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha_obj(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def code_shas():
    return {f: sha_file(ROOT / f) for f in CODE_FILES}


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, frozenset, tuple)):
        return list(o)
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"not JSON serialisable: {type(o)}")


def write_json(path, obj, indent=None):
    """Atomic JSON write (tmp + os.replace)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=indent, default=_jsonable)
    os.replace(tmp, path)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def content_sha(path):
    """sha256 of the DECOMPRESSED result JSON (the gzip header carries a write time and the temporary file name, so
    the .gz bytes of two identical streams differ; the content does not)."""
    with gzip.open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def save_result_atomic(res, path):
    """E.save_result to a temporary name, then os.replace; returns content_sha() of the written result."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    E.save_result(res, tmp)
    os.replace(tmp, path)
    return content_sha(path)


def meta_path(result_path):
    """Sidecar of a stream output: written LAST, so its existence marks the stream as done."""
    p = Path(result_path)
    return p.with_name(p.name.replace(".json.gz", "") + ".meta.json")


def pfmt(p):
    return f"{float(p):g}"


def parse_seeds(s):
    if s is None:
        return None
    out = []
    for part in str(s).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return tuple(sorted(set(out)))


def parse_floats(s):
    return None if s is None else tuple(sorted({float(x) for x in str(s).split(",") if x.strip()}))


def parse_runs(s):
    if s is None:
        return None
    out = []
    for part in str(s).split(","):
        part = part.strip()
        if not part:
            continue
        if "/" not in part:
            raise SystemExit(f"--runs entries are run/cond, got {part!r}")
        r, c = part.split("/", 1)
        out.append((r, c))
    return out


def is_held_out(run):
    """Held out until the configs are frozen (information rules): every run but the EN-dev S8 runs, i.e. the test
    splits of all new teams (S3, S14, S32, F, ADS, A12, SL, N5), MMLU-Pro and every JA run."""
    return run not in DEV_RUN_NAMES


def task_dataset(task, extra=None):
    """Dataset of a saved task name (sidecar mapping `extra` first, then TASK_DATASET); unknown names raise."""
    if extra and task in extra:
        return extra[task]
    if task not in TASK_DATASET:
        raise KeyError(f"unknown task {task!r}: add it to TASK_DATASET")
    return TASK_DATASET[task]


def subset_masks(tasks, extra=None):
    """{'all', 'nli', 'nonnli': bool mask} over an array of task names (NLI = dataset 'nli': EN nli, JA jnli). The
    NLI / non-NLI masks are given only when both are non-empty."""
    tasks = np.asarray(tasks)
    nli = np.array([task_dataset(t, extra) == "nli" for t in tasks.tolist()], dtype=bool)
    out = {"all": np.ones(len(tasks), dtype=bool)}
    if nli.any() and (~nli).any():
        out["nli"], out["nonnli"] = nli, ~nli
    return out


def run_tag(run, cond, max_items=None):
    return f"{run}_{cond}" + (f"_n{max_items}" if max_items else "")


def loadable(run, cond):
    """True, or the reason why (run, cond) cannot be loaded here (missing round-0 pools / items file)."""
    if run not in T.RUNS:
        return f"unknown run {run!r}"
    r = T.RUNS[run]
    if cond not in r["conds"]:
        return f"no condition {cond!r} in {run}"
    missing = set()
    items = DATA / T.lang_cfg(r)[0]
    if not items.exists():
        missing.add(items.name)
    for c in ("c", cond):
        for s in r["slots"]:
            p, _ = T.r0_source(C.POOL, r, c, s)
            if not Path(p).exists():
                missing.add(Path(p).name)
    return True if not missing else f"round-0 data not local: missing {sorted(missing)}"


def test_ids(rd, max_items=None):
    """The test split; with max_items (dev only) N evenly spaced test ids (all tasks represented)."""
    ids = rd.split("test")
    if max_items and max_items < len(ids):
        step = len(ids) / max_items
        ids = [ids[int(k * step)] for k in range(max_items)]
    return ids


# ------------------------------------------------------------------------------------------- frozen configs
def load_v3():
    d = read_json(V3_PATH)
    cfg = d["config"]
    h = sha_obj(cfg)
    if h != d.get("sha256") or h != V3_SHA:
        raise Refusal(f"{V3_PATH.name}: sha256 of the config {h} != recorded {d.get('sha256')} / expected {V3_SHA}")
    return cfg, h


def check_v3_freeze(notes=None):
    """Mismatching code files of freeze_v3.json (empty list = all match). A GENERATION_ONLY file that changed is not
    a mismatch; it is appended to `notes` (a list) when given."""
    fz = read_json(V3_FREEZE)
    bad = [f for f, h in fz.get("code", {}).items() if not (ROOT / f).exists() or sha_file(ROOT / f) != h]
    gen = [f for f in bad if f in GENERATION_ONLY]
    if gen and notes is not None:
        notes.append(f"freeze_v3.json: {gen} changed since TrustAnchor+ v3 was frozen (GENERATION_ONLY: generation-"
                     f"time prompts / parser, no analysis number depends on it; reported, not refused)")
    return [f for f in bad if f not in gen]


def _norm_module(m):
    m = str(m)
    if m.endswith(".py"):
        m = m[:-3]
    return m.split(".")[-1].split("/")[-1]


def _norm(x):
    """JSON round trip (tuples -> lists): the form a value has in a config file."""
    return json.loads(json.dumps(x, default=_jsonable))


_ALIASES = {"uniform_base": "uniform", "cfg": "cfg_override"}  # constructor argument -> attribute that stores it


def ctor_params(m):
    """Constructor kwargs (without name) that rebuild method instance m: params() where the class has it (DS family),
    else the attributes named like the arguments of type(m).__init__ (_ALIASES; Judge: its key) -- the convention of
    the baselines tuner's config entries, re-implemented here (the driver never imports the tuner)."""
    if callable(getattr(m, "params", None)):
        return dict(m.params())
    out = {}
    for p in inspect.signature(type(m).__init__).parameters.values():
        if p.name in ("self", "name") or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        if isinstance(m, B.Judge) and p.name in ("mode", "tag"):
            out[p.name] = m.key[0 if p.name == "mode" else 1]
            continue
        alias = _ALIASES.get(p.name)
        attr = alias if alias and hasattr(m, alias) else p.name
        if not hasattr(m, attr):
            raise AttributeError(f"{type(m).__name__}: cannot read constructor argument {p.name!r} back")
        out[p.name] = getattr(m, attr)
    return out


ENGINE_BASELINES = {"vote_r0": "VoteR0", "ta_noq": "FixedCal"}  # p4j_engine baselines (core_methods), no params


def parse_baselines(methods, require_gsafe=True, require_competitors=True):
    """Split the baselines config (the format p4j_tune_baselines writes: every baseline with its constructor params)
    into vote / ds / gsafe / competitor factory params and extra (generically instantiated) methods. Refused: an
    entry whose class differs from the driver's, a debate / engine baseline whose params differ from the instance the
    driver runs, a reserved name (ours: the config's 'references'; our ablations: its 'ablations'), and an INCOMPLETE
    config (every baseline of the method set must be frozen, so no tuned class can silently keep its class defaults;
    require_gsafe / require_competitors=False: a historical config frozen before the G-Safeguard-style detectors /
    the competitor ports existed). -> (vote, ds, gsafe, competitors, extra)."""
    vote, ds, gsafe, comp, extra = {}, {}, {}, {}, []
    ds_cls = {m.name: type(m).__name__ for m in D.ds_methods({})}
    deb = {m.name: m for m in debate_all(None, None)}
    deb["mad"] = B.DebateMAD()  # the config's 'mad'; the driver runs core_methods' E.MAD (same params, same predict)
    for name, spec in sorted(methods.items()):
        if not isinstance(spec, dict) or not {"module", "class"} <= set(spec):
            raise Refusal(f"baselines config: entry {name!r} must have module, class, params")
        mod, cls, params = _norm_module(spec["module"]), spec["class"], dict(spec.get("params") or {})
        if mod == "p4j_base_vote":
            if name not in V.BY_NAME or V.BY_NAME[name].__name__ != cls:
                raise Refusal(f"baselines config: {name!r} is not p4j_base_vote.{cls}")
            vote[name] = params
        elif mod == "p4j_base_ds":
            if ds_cls.get(name) != cls:
                raise Refusal(f"baselines config: {name!r} is not p4j_base_ds.{cls} (expected {ds_cls.get(name)})")
            ds[name] = params
        elif mod == "p4j_base_gsafe":
            if name not in G.BY_NAME or G.BY_NAME[name].__name__ != cls:
                raise Refusal(f"baselines config: {name!r} is not p4j_base_gsafe.{cls}")
            gsafe[name] = params
        elif mod == "p4j_base_competitors":
            if name not in P.BY_NAME or P.BY_NAME[name].__name__ != cls:
                raise Refusal(f"baselines config: {name!r} is not p4j_base_competitors.{cls}")
            comp[name] = params
        elif mod == "p4j_ablations" or name in ABLATIONS:
            raise Refusal(f"baselines config: {name!r} is one of our ablations; they belong under 'ablations', not "
                          f"'methods' (never ranked with the baselines)")
        elif mod == "p4j_base_debate":
            if name not in deb or type(deb[name]).__name__ != cls:
                raise Refusal(f"baselines config: debate baseline {name!r} ({cls}) is not in the driver's debate set")
            mine = _norm(ctor_params(deb[name]))
            if _norm(params) != mine:
                raise Refusal(f"baselines config: debate baseline {name!r} has params {params}, the driver runs {mine}")
        elif mod == "p4j_engine":
            if ENGINE_BASELINES.get(name) != cls or params:
                raise Refusal(f"baselines config: p4j_engine entry {name!r} must be one of {ENGINE_BASELINES} with "
                              f"params {{}} (got {cls} {params})")
        elif name in OURS or name in ENGINE_BASELINES or name in deb:
            raise Refusal(f"baselines config: {name!r} is reserved (ours / engine / debate), not a {mod} baseline")
        else:
            extra.append((name, mod, cls, params))
    required = {m.name for m in V.vote_methods()} | set(ds_cls) | set(deb) | set(ENGINE_BASELINES)
    if require_gsafe:
        required |= set(G.BY_NAME)
    if require_competitors:
        required |= set(P.BY_NAME)
    missing = sorted(required - set(methods))
    if missing:
        raise Refusal(f"baselines config is incomplete: no entry for {missing} (every baseline must be frozen)")
    for nm in ("krum", "multi_krum"):
        if vote.get(nm, {}).get("tie_seed", 0) != 0:
            raise Refusal(f"baselines config: {nm} tie_seed must be 0 (tie seeds 1-4 are added by the driver)")
    return vote, ds, gsafe, comp, extra


def parse_ablations(ablations):
    """Our ablations as frozen under the baselines config's 'ablations' key (p4j_tune_baselines): every name of
    p4j_ablations.NAMES must be present (COMPLETE), each with the class the factory builds; returns the frozen kwargs
    of the GRID classes for ablation_methods(v3, **frozen) ('cfg' left out: the factory sets the v3 config, and
    check_method_params compares the built instances, cfg included, with every entry)."""
    if not isinstance(ablations, dict):
        raise Refusal("baselines config: no 'ablations' dict (our ablations, table T6)")
    want = {m.name: type(m).__name__ for m in AB.ablation_methods(None)}
    miss, extra = sorted(set(want) - set(ablations)), sorted(set(ablations) - set(want))
    if miss or extra:
        raise Refusal(f"baselines config: 'ablations' incomplete or unknown (missing {miss}, unknown {extra})")
    frozen = {}
    for name, spec in sorted(ablations.items()):
        if not isinstance(spec, dict) or _norm_module(spec.get("module", "")) != "p4j_ablations" or \
                spec.get("class") != want[name]:
            raise Refusal(f"baselines config: ablation {name!r} must be p4j_ablations.{want[name]}")
        if name in AB.BY_NAME:
            frozen[name] = {k: v for k, v in (spec.get("params") or {}).items() if k != "cfg"}
    return frozen


def check_method_params(spec, methods, references=None, ablations=None):
    """Every frozen entry equals the instance the driver builds (class and constructor params); references (ours,
    as frozen with the baselines) and our ablations (the config's 'ablations') likewise. Refuses otherwise."""
    built = {m.name: m for m in method_set(None, None, spec)}
    for name, entry in sorted(list(methods.items()) + list((references or {}).items())
                              + list((ablations or {}).items())):
        m = built.get(name)
        if m is None:
            raise Refusal(f"baselines config: {name!r} is not in the driver's method set")
        if type(m).__name__ != entry["class"] and not (name == "mad" and isinstance(m, E.MAD)):
            raise Refusal(f"baselines config: {name!r} is {entry['class']}, the driver builds {type(m).__name__}")
        params = dict(entry.get("params") or {})
        if params.get("name", name) != name:
            raise Refusal(f"baselines config: {name!r} carries name {params['name']!r}")
        want = {k: v for k, v in params.items() if k != "name"}
        if _norm(ctor_params(m)) != _norm(want):
            raise Refusal(f"baselines config: {name!r} params {want} != the driver's instance {ctor_params(m)}")


def _hash_check(group, entries, resolve):
    """['group/label'] of the entries {label: sha256} whose current content differs (a missing file differs)."""
    bad = []
    for label, h in sorted(entries.items()):
        p = resolve(label)
        cur = sha_file(p) if p is not None and Path(p).exists() else None
        if cur != h:
            bad.append(f"{group}/{label}")
    return bad


BASE_INPUT_RE = re.compile(r"^p4j_(baselines|attackers)_config_[A-Za-z0-9_.-]+\.json$")


def _model_path(f):
    p = Path(f)
    return p if p.is_absolute() else ROOT / p


def check_freeze(fz, name, inputs, required=REQUIRED_FROZEN_CODE, tolerate_code=False):
    """Verify a tuner freeze file: its code map covers `required` and every listed file still has the recorded sha256
    (only the tuner's own file may have drifted, as the tuner's own rule allows; it is never imported by the driver);
    every hashed data file (data/), pool file (data/pool/: round-0 pools, message embeddings 'emb/<file>'), model file
    ('models': gsafe_xfer's frozen model, path relative to the project root) and input file ({label: path}; an earlier
    frozen config the tuner compared itself with, label p4j_*_config_<version>.json, is read from data/) is unchanged.
    tolerate_code (historical versions, read-only): code drift is returned as a note instead of refused. Returns notes
    (tolerated drift); refuses otherwise."""
    code = fz.get("code")
    if not isinstance(code, dict) or not code:
        raise Refusal(f"{name}: lists no code files")
    miss = [f for f in required if f not in code]
    if miss:
        raise Refusal(f"{name}: does not cover the code {miss}")
    bad = sorted(f for f, s in code.items() if not (ROOT / f).exists() or sha_file(ROOT / f) != s)
    hard = [f for f in bad if f != TUNER_FILE and f not in GENERATION_ONLY]
    if hard and not tolerate_code:
        raise Refusal(f"{name}: code changed since the freeze: {hard}")
    inputs = dict(inputs)
    for k in fz.get("inputs") or {}:
        if k not in inputs and BASE_INPUT_RE.match(k):
            inputs[k] = DATA / k
    unknown = sorted(set(fz.get("inputs") or {}) - set(inputs))
    if unknown:
        raise Refusal(f"{name}: cannot verify input files {unknown}")
    changed = (_hash_check("data", fz.get("data") or {}, lambda f: DATA / f)
               + _hash_check("pool", fz.get("pool") or {}, lambda f: DATA / "pool" / f)
               + _hash_check("models", fz.get("models") or {}, _model_path)
               + _hash_check("inputs", fz.get("inputs") or {}, lambda k: inputs.get(k)))
    if changed:
        raise Refusal(f"{name}: inputs changed since the freeze: {changed[:8]}{' ...' if len(changed) > 8 else ''}")
    if fz.get("v3_sha256", V3_SHA) != V3_SHA:
        raise Refusal(f"{name}: v3_sha256 {fz.get('v3_sha256')} != {V3_SHA}")
    notes = []
    if hard:
        notes.append(f"{name}: code changed since the freeze: {hard} (historical version: reported, not refused; its "
                     f"results need the code it was frozen with)")
    if TUNER_FILE in bad:
        notes.append(f"{name}: {TUNER_FILE} changed since the freeze (tolerated: the tuner is not part of the driver)")
    gen = [f for f in bad if f in GENERATION_ONLY]
    if gen:
        notes.append(f"{name}: {gen} changed since the freeze (GENERATION_ONLY: reported, not refused)")
    return notes


def _version_files(version):
    """(baselines config, its freeze, attackers config, its freeze) file names of a frozen version (None = the
    official CONFIG_VERSION)."""
    if version is None or version == CONFIG_VERSION:
        return BASELINES_NAME, FREEZE_NAME, ATTACKERS_NAME, ATTACKERS_FREEZE_NAME
    return (f"p4j_baselines_config_{version}.json", f"freeze_baselines_{version}.json",
            f"p4j_attackers_config_{version}.json", f"freeze_attackers_{version}.json")


def _pins(version):
    """(baselines pin, attackers pin, required frozen code, historical) of a version."""
    if version is None or version == CONFIG_VERSION:
        return BASELINES_SHA, ATTACKERS_SHA, REQUIRED_FROZEN_CODE, False
    if version not in HISTORICAL:
        raise Refusal(f"unknown config version {version!r} (official: {CONFIG_VERSION}; historical: "
                      f"{sorted(HISTORICAL)})")
    h = HISTORICAL[version]
    return h["baselines_sha"], h["attackers_sha"], h["required_code"], True


def verify_baselines(cfg_dir=None, version=None):
    """Verify the baselines config + its freeze in cfg_dir (default CFG_DIR) against its pin (CONFIG_VERSION:
    BASELINES_SHA; a historical version: its HISTORICAL pin, read-only, code drift reported in the notes).
    -> (methods, sha256, references, notes)."""
    cfg_dir = Path(cfg_dir or CFG_DIR)
    bname, fname, _, _ = _version_files(version)
    pin, _, required, historical = _pins(version)
    bp, fp = cfg_dir / bname, cfg_dir / fname
    miss = [p.name for p in (bp, fp) if not p.exists()]
    if miss:
        raise Refusal(f"official mode needs {miss} in {cfg_dir} (run the baseline tuner first, or --dev)")
    bl = read_json(bp)
    methods = bl.get("methods")
    if not isinstance(methods, dict):
        raise Refusal(f"{bp.name}: no 'methods' dict")
    h = sha_obj(methods)
    if h != bl.get("sha256"):
        raise Refusal(f"{bp.name}: sha256 of methods {h} != recorded {bl.get('sha256')} (tampered?)")
    if pin is not None and h != pin:
        raise Refusal(f"{bp.name}: sha256 {h} != the pinned {'BASELINES_SHA' if not historical else version} {pin}")
    if bl.get("v3_sha256") != V3_SHA:
        raise Refusal(f"{bp.name}: v3_sha256 {bl.get('v3_sha256')} != {V3_SHA}")
    refs = bl.get("references")
    if not isinstance(refs, dict) or sha_obj(refs) != bl.get("references_sha256") or set(refs) != set(OURS):
        raise Refusal(f"{bp.name}: 'references' (ours: {OURS}) missing, incomplete or not matching references_sha256")
    fz = read_json(fp)
    if fz.get("config_sha256") != h:
        raise Refusal(f"{fp.name}: config_sha256 {fz.get('config_sha256')} != baselines config {h}")
    notes = check_freeze(fz, fp.name, {"p4j_config_v3.json": V3_PATH, "freeze_v3.json": V3_FREEZE}, required,
                         tolerate_code=historical)
    if pin is None:
        raise Refusal(f"{bp.name} verified against its freeze (sha256 {h}) but not pinned in the driver: set "
                      f"BASELINES_SHA = \"{h}\" in analysis/p4_journal.py to enable official runs")
    return methods, h, refs, notes


def verify_ablations(cfg_dir=None, version=None):
    """Our ablations, frozen under the baselines config's 'ablations' key: sha256(json.dumps(ablations,
    sort_keys=True)) must equal its 'ablations_sha256' field, the freeze's 'ablations_sha256' and the PINNED
    ABLATIONS_SHA (call after verify_baselines, which verified the file against its freeze). A historical version
    frozen before the ablations existed has none: -> (None, None). -> (ablations, sha256)."""
    if version is not None and version != CONFIG_VERSION and not HISTORICAL.get(version, {}).get("ablations", True):
        return None, None
    cfg_dir = Path(cfg_dir or CFG_DIR)
    bname, fname, _, _ = _version_files(version)
    bl, fz = read_json(cfg_dir / bname), read_json(cfg_dir / fname)
    abl = bl.get("ablations")
    if not isinstance(abl, dict) or not abl:
        raise Refusal(f"{bname}: no 'ablations' (our ablations, table T6; frozen by p4j_tune_baselines.py)")
    h = sha_obj(abl)
    if h != bl.get("ablations_sha256"):
        raise Refusal(f"{bname}: sha256 of ablations {h} != recorded {bl.get('ablations_sha256')} (tampered?)")
    if fz.get("ablations_sha256") != h:
        raise Refusal(f"{fname}: ablations_sha256 {fz.get('ablations_sha256')} != the config's ablations {h}")
    if ABLATIONS_SHA is None:
        raise Refusal(f"{bname}: ablations verified (sha256 {h}) but not pinned in the driver: set "
                      f"ABLATIONS_SHA = \"{h}\" in analysis/p4_journal.py to enable official runs")
    if h != ABLATIONS_SHA:
        raise Refusal(f"{bname}: ablations sha256 {h} != the pinned ABLATIONS_SHA {ABLATIONS_SHA}")
    return abl, h


def verify_attackers(baselines_sha, cfg_dir=None, version=None):
    """Verify the attackers config + its freeze in cfg_dir (default CFG_DIR) against baselines_sha and its pin
    (CONFIG_VERSION: ATTACKERS_SHA; a historical version: read-only, as verify_baselines).
    -> (detector_aware, sha256, notes)."""
    cfg_dir = Path(cfg_dir or CFG_DIR)
    bname, bfname, aname, afname = _version_files(version)
    _, pin, required, historical = _pins(version)
    ap, fp = cfg_dir / aname, cfg_dir / afname
    miss = [p.name for p in (ap, fp) if not p.exists()]
    if miss:
        raise Refusal(f"official mode needs {miss} in {cfg_dir} (run the attacker tuner first, or --dev)")
    at = read_json(ap)
    da = at.get("detector_aware")
    if not isinstance(da, dict) or not da:
        raise Refusal(f"{ap.name}: no 'detector_aware' dict")
    ha = sha_obj(da)
    if ha != at.get("sha256"):
        raise Refusal(f"{ap.name}: sha256 of detector_aware {ha} != recorded {at.get('sha256')} (tampered?)")
    if at.get("baselines_sha256") != baselines_sha:
        raise Refusal(f"{ap.name}: baselines_sha256 {at.get('baselines_sha256')} != baselines config {baselines_sha}")
    if at.get("v3_sha256", V3_SHA) != V3_SHA:
        raise Refusal(f"{ap.name}: v3_sha256 {at.get('v3_sha256')} != {V3_SHA}")
    for nm, inst in (at.get("tie_seed_attacked") or {}).items():
        if inst.get("tie_seed") != 0:
            raise Refusal(f"{ap.name}: {nm} tuned against tie_seed {inst.get('tie_seed')}, the driver's base is 0")
    fz = read_json(fp)
    if fz.get("config_sha256") != ha or fz.get("baselines_sha256") != baselines_sha:
        raise Refusal(f"{fp.name}: config_sha256 / baselines_sha256 do not match the attackers / baselines config")
    notes = check_freeze(fz, fp.name, {"p4j_config_v3.json": V3_PATH, "freeze_v3.json": V3_FREEZE,
                                       "baselines_config": cfg_dir / bname,
                                       "freeze_baselines": cfg_dir / bfname}, required, tolerate_code=historical)
    if pin is None:
        raise Refusal(f"{ap.name} verified against its freeze (sha256 {ha}) but not pinned in the driver: set "
                      f"ATTACKERS_SHA = \"{ha}\" in analysis/p4_journal.py to enable official runs")
    if ha != pin:
        raise Refusal(f"{ap.name}: sha256 {ha} != the pinned {'ATTACKERS_SHA' if not historical else version} {pin}")
    return da, ha, notes


def parse_attackers(da):
    out = {}
    for m, tab in da.items():
        out[m] = {float(b): (float(v[0]), int(v[1])) for b, v in tab.items()}
    return out


def load_spec(args):
    """Verify everything the mode needs and return the spec handed to every worker. Official: the v3 config and
    freeze, the baselines config + freeze (pinned BASELINES_SHA, complete, params equal to the driver's instances)
    and the attackers config + freeze (pinned ATTACKERS_SHA), all read from CFG_DIR (data/) only."""
    dev = bool(args.dev)
    if not dev and args.allow_code_change:
        raise Refusal("--allow-code-change is only allowed with --dev")
    if not dev and getattr(args, "max_items", None):
        raise Refusal("--max-items is only allowed with --dev (official results use the full test splits)")
    off = sorted(set(parse_floats(getattr(args, "ps", None)) or ()) - set(P_GRID))
    if not dev and off:
        raise Refusal(f"--ps {off} not in P_GRID {P_GRID}: official streams use the frozen attack-rate grid")
    v3, v3_sha = load_v3()
    spec = dict(mode="dev" if dev else "official", v3=v3, v3_sha=v3_sha, vote={}, ds={}, gsafe={}, competitors={},
                ablations={}, extra=[], baselines_sha=None, ablations_sha=None, attackers=None, attackers_sha=None,
                config_dir=str(CFG_DIR), config_version=None if dev else CONFIG_VERSION, notes=[])
    if not dev:
        v3_notes = []
        bad = check_v3_freeze(v3_notes)
        if bad:
            raise Refusal(f"freeze_v3.json: code changed since TrustAnchor+ v3 was frozen: {bad}")
        methods, h, refs, notes = verify_baselines()
        notes = v3_notes + notes
        spec["vote"], spec["ds"], spec["gsafe"], spec["competitors"], spec["extra"] = parse_baselines(methods)
        abl, ha_ = verify_ablations()
        spec["ablations"] = parse_ablations(abl)
        check_method_params(spec, methods, refs, abl)
        spec["baselines_sha"], spec["ablations_sha"] = h, ha_
        da, ha, notes2 = verify_attackers(h)
        spec["attackers_sha"], spec["attackers"] = ha, parse_attackers(da)
        # the tuner's reasons for the methods it did not tune (informational: skip reasons in skips.jsonl only)
        spec["attackers_excluded"] = read_json(CFG_DIR / ATTACKERS_NAME).get("excluded") or {}
        bad_def = sorted(set(spec["attackers"]) - {m.name for m in method_set(None, None, spec)})
        if bad_def:
            raise Refusal(f"attackers config: defences {bad_def} are not in the method set")
        spec["notes"] = notes + notes2
    spec["code"] = code_shas()
    # prov_id (part of the stats / tables fingerprints) leaves out the GENERATION_ONLY files: a Japanese-only edit of
    # pool/common.py changes no number, so it must not invalidate finished statistics either
    ident = {k: spec[k] for k in ("mode", "v3_sha", "baselines_sha", "attackers_sha")}
    ident["code"] = {f: h for f, h in spec["code"].items() if f not in GENERATION_ONLY}
    spec["prov_id"] = sha_obj(ident | ({"ablations_sha": spec["ablations_sha"]} if spec["ablations_sha"] else {}))[:12]
    return spec


class Paths:
    def __init__(self, root, dev):
        root = Path(root) if root else DATA
        # official results / tables are kept per frozen config version (p4j_results_v2/), so the v1-era official
        # results under data/p4j_results/ are never mixed with (or block) another version's (integration review F6)
        sfx = "_dev" if dev else f"_{CONFIG_VERSION}"
        self.root = root
        self.results = root / f"p4j_results{sfx}"
        self.tables = root / f"p4j_tables{sfx}"
        self.index = self.results / "index.jsonl"
        self.skips = self.results / "skips.jsonl"
        self.prov = self.results / "provenance.json"
        self.stats = self.results / "stats"

    def matrix_dir(self, run, cond, extras="flood", max_items=None):
        sub = "matrix" if extras == "flood" else f"matrix_{extras}"
        return self.results / sub / run_tag(run, cond, max_items)

    def matrix_file(self, run, cond, p, seed, extras="flood", max_items=None):
        return self.matrix_dir(run, cond, extras, max_items) / f"p{pfmt(p)}_s{seed}.json.gz"

    def sched_dir(self, run, cond, max_items=None):
        return self.results / "schedules" / run_tag(run, cond, max_items)

    def adapt_dir(self, run, cond, defence, max_items=None):
        return self.results / "adaptive" / run_tag(run, cond, max_items) / defence

    def control_dir(self, run, cond, extras="flood", max_items=None):
        sub = "control_tu" if extras == "flood" else f"control_tu_{extras}"
        return self.results / sub / run_tag(run, cond, max_items)

    def control_file(self, run, cond, p, seed, extras="flood", max_items=None):
        return self.control_dir(run, cond, extras, max_items) / f"p{pfmt(p)}_s{seed}.json.gz"

    def rel(self, p):
        return Path(p).resolve().relative_to(self.results.resolve()).as_posix()


def check_provenance(paths, spec, allow, log):
    """Refuse to add results produced by different code / configs to an existing results directory."""
    cur = dict(mode=spec["mode"], code=spec["code"], v3_sha256=spec["v3_sha"], baselines_sha256=spec["baselines_sha"],
               attackers_sha256=spec["attackers_sha"], ablations_sha256=spec.get("ablations_sha"))
    if not paths.prov.exists():
        write_json(paths.prov, dict(cur, created_utc=now_utc(), changes=[]), indent=1)
        return
    old = read_json(paths.prov)
    diff = sorted(f for f in set(cur["code"]) | set(old.get("code", {})) if cur["code"].get(f) != old["code"].get(f))
    cfg = [k for k in ("mode", "v3_sha256", "baselines_sha256", "attackers_sha256", "ablations_sha256")
           if old.get(k) != cur[k]]
    gen = [f for f in diff if f in GENERATION_ONLY]
    if gen:  # recorded (a change log entry with the old hashes), never refused
        diff = [f for f in diff if f not in gen]
        log(f"NOTE: {gen} changed since {paths.results} was created (GENERATION_ONLY: recorded in provenance.json, "
            f"not refused)")
        old.setdefault("changes", []).append(dict(utc=now_utc(), files=gen, configs=[], generation_only=True,
                                                  old_code={f: old["code"].get(f) for f in gen}))
        old["code"].update({f: cur["code"].get(f) for f in gen})
        write_json(paths.prov, old, indent=1)
    if not diff and not cfg:
        return
    msg = f"{paths.results} was produced by different code {diff} / configs {cfg}"
    if spec["mode"] != "dev" or not allow:
        raise Refusal(msg + ("; use a fresh --root" if spec["mode"] != "dev" else
                             "; rerun with --allow-code-change (dev only) or use a fresh --root"))
    log(f"WARNING (--allow-code-change): {msg}; recorded in provenance.json")
    old.setdefault("changes", []).append(dict(utc=now_utc(), files=diff, configs=cfg, old_code={f: old["code"].get(f)
                                                                                               for f in diff}))
    old.update({k: v for k, v in cur.items()})
    write_json(paths.prov, old, indent=1)


def log_skip(paths, kind, key, reason, log):
    """Append a skip event (or, kind 'note*', a flag such as an untuned DEV setting) to skips.jsonl, once per
    (kind, key, reason)."""
    paths.results.mkdir(parents=True, exist_ok=True)
    seen = set()
    if paths.skips.exists():
        for line in open(paths.skips, encoding="utf-8"):
            try:
                r = json.loads(line)
                seen.add((r["kind"], r["key"], r["reason"]))
            except (json.JSONDecodeError, KeyError):
                continue
    if (kind, key, reason) in seen:
        return
    with open(paths.skips, "a", encoding="utf-8") as f:
        f.write(json.dumps(dict(kind=kind, key=key, reason=reason, utc=now_utc())) + "\n")
    log(f"{'NOTE' if kind.startswith('note') else 'SKIP'} {kind} {key}: {reason}")


# --------------------------------------------------------------------------------------------------- methods
def debate_all(rd, ids, round1=True, exclude=("mad",)):
    """p4j_base_debate.debate_methods' list WITHOUT its requires() filter (and every judge of JUDGES), so that methods
    without data are skipped by p4j_engine.run with a logged reason. Checked against the factory (assert_debate)."""
    ms = [B.DebateMAD(R=1), B.DebateMAD(), B.DebateMAD(variant="g"), B.DebateMAD(variant="s"), B.ReConcile(),
          B.TAAfterDebate()]
    if round1:
        ms += [B.DebateMAD(R=1, variant="g"), B.DebateMAD(R=1, variant="s"), B.ReConcile(R=1), B.TAAfterDebate(R=1),
               B.HonestOracle(R=1)]
    ms += [B.Judge(m, t) for m, t in JUDGES]
    ms += [B.DeepSeekAlone(), B.HonestOracle(), B.HonestOracleR0()]
    return [m for m in ms if m.name not in set(exclude)]


def assert_debate(rd, ids, mine):
    """The factory's filtered list must equal the members of debate_all that pass requires()."""
    fac = {m.name for m in B.debate_methods(rd, ids, round1=True, exclude={"mad"})}
    ok = {m.name for m in mine if m.requires(rd, ids) is True}
    if fac != ok:
        raise RuntimeError(f"debate_all out of sync with p4j_base_debate.debate_methods: {sorted(fac ^ ok)}")


def method_set(rd, ids, spec, check_debate=False):
    """The full method set of a stream (module doc); names are unique."""
    v3 = spec["v3"]
    ms = E.core_methods(v3) + [E.TAPlus(v3, uniform_base=True), E.TA(uniform_base=True, name="ta_lf")]
    ms += V.vote_methods(**spec["vote"])
    for k in TIE_SEEDS[1:]:
        ms.append(V.Krum(**dict(spec["vote"].get("krum") or {}, tie_seed=k), name=f"krum_t{k}"))
        ms.append(V.MultiKrum(**dict(spec["vote"].get("multi_krum") or {}, tie_seed=k), name=f"multi_krum_t{k}"))
    ms += D.ds_methods(spec["ds"])
    deb = debate_all(rd, ids)
    if check_debate:
        assert_debate(rd, ids, deb)
    ms += deb
    ms += G.gsafe_methods(**(spec.get("gsafe") or {}))  # ORACLE-SUPERVISED (module doc)
    ms += P.competitor_methods(**(spec.get("competitors") or {}))  # prior-defence ports (minirep: ORACLE-SUPERVISED)
    ms += AB.ablation_methods(v3, **(spec.get("ablations") or {}))  # ours-ablation group (T6), never ranked
    for name, mod, cls, params in spec["extra"]:
        ms.append(getattr(importlib.import_module(mod), cls)(**params))
        if ms[-1].name != name:
            raise RuntimeError(f"extra method {mod}.{cls}{params} is named {ms[-1].name!r}, config says {name!r}")
    names = [m.name for m in ms]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise RuntimeError(f"duplicate method names {dup}")
    return ms


def group_of(name, oracle=False):
    if oracle:
        return "oracle"
    base = TIE_RE.sub(r"\1", name)
    for g, names in (("ours", OURS), (ABLATION_GROUP, ABLATIONS), ("weak", WEAK), ("robust", ROBUST),
                     ("strong", STRONG), ("diagnostic", DIAGNOSTIC)):
        if base in names:
            return g
    if name.startswith("judge_"):
        return "strong"
    return "other"


def is_sup(name, meta=None):
    """True if the method / unit `name` is ORACLE-SUPERVISED (trained with attack labels: uses_cal_attacks); meta (a
    methods_meta / units_meta entry) decides when it carries the flag, else the known names (SUP_NAMES)."""
    if meta and meta.get("oracle_supervised") is not None:
        return bool(meta["oracle_supervised"])
    return unit_of(str(name).split("@")[0]) in SUP_NAMES


def tname(name, meta=None):
    """Display name of a method / unit in every table: ORACLE-SUPERVISED ones carry the mark, our ablations the
    group mark [ours-ablation] (they are never ranked with the baselines; integration review F1)."""
    if is_sup(name, meta):
        return f"{name} [{SUP_MARK}]"
    if gname(name, meta) == ABLATION_GROUP:
        return f"{name} [{ABLATION_GROUP}]"
    return name


def gname(name, meta=None):
    """Group of a method / unit for the 'group' column of every CSV that lists methods: the stats meta's group when
    it carries one, else group_of() of its unit (Krum tie seeds -> their base, '@extras' suffixes dropped)."""
    if meta and meta.get("group"):
        return meta["group"]
    return group_of(unit_of(str(name).split("@")[0]))


def method_meta(m):
    orc = bool(getattr(m, "oracle", False))
    sup = bool(getattr(m, "uses_cal_attacks", False)) or bool(getattr(m, "oracle_supervised", False))
    oracle = orc or sup  # not deployable: never ranked (no Holm, McNemar, Wilcoxon, no difference to ta_plus)
    group = group_of(m.name, orc)  # oracle-supervised methods keep their group (gsafe*: strong) and carry the mark
    if sup and group == "other":
        group = "oracle"
    params = {}
    for k in list(getattr(m, "GRID", {}) or {}) + ["tie", "tie_seed", "W", "uniform", "rep_mode", "R", "variant",
                                                    "guard", "reputation", "loo", "k", "prior"]:
        if hasattr(m, k) and isinstance(getattr(m, k), (int, float, str, bool, type(None), tuple)):
            params[k] = list(getattr(m, k)) if isinstance(getattr(m, k), tuple) else getattr(m, k)
    if hasattr(m, "params") and callable(m.params):
        params.update(m.params())
    if hasattr(m, "cfg_override"):
        params.update(m.cfg_override)
    return dict(cls=type(m).__name__, module=type(m).__module__, oracle=orc, oracle_supervised=sup,
                uses_cal_attacks=bool(getattr(m, "uses_cal_attacks", False)), batch=bool(getattr(m, "batch", False)),
                needs_emb=bool(getattr(m, "needs_emb", False)),
                attack_invariant=bool(getattr(m, "attack_invariant", False)) or m.name in B.ATTACK_INVARIANT,
                group=group, deployable=not oracle, ablation=group == ABLATION_GROUP, params=params)


def make_method(name, rd, ids, spec):
    for m in method_set(rd, ids, spec):
        if m.name == name:
            return m
    raise KeyError(f"method {name!r} not in the method set")


def unit_of(name):
    """Reporting unit of a method / defence instance: the Krum / Multi-Krum tie-seed instances belong to 'krum' /
    'multi_krum' (reported as the mean over tie seeds 0-4, RUNLOG design table); everything else is its own unit."""
    return TIE_RE.sub(r"\1", name)


def da_setting(spec, defence, budget):
    """(margin, headroom, source) of DetectorAware against `defence` at `budget`. A Krum / Multi-Krum tie-seed
    instance takes the setting tuned against its tie_seed 0 base (the tie seed only changes random tie breaks)."""
    base = unit_of(defence)
    note = "" if base == defence else f"; tuned against {base} (tie_seed 0), applied to {defence}"
    if spec["mode"] == "dev":
        t = A.tuned_setting(base, budget)
        if t is not None:
            return float(t[0]), int(t[1]), "p4j_attacks.TUNED (dev)" + note
        return float(A.DEFAULT_MARGIN), int(A.DEFAULT_HEADROOM), "DEFAULT (dev, untuned)" + note
    tab = spec["attackers"].get(base)
    src0, why = DA_BORROW.get(base, (None, None))
    if not tab and src0 and spec["attackers"].get(src0):
        tab = spec["attackers"][src0]
        note += f"; tuned against {src0} (borrowed: {base} is not in the attackers config: {why})"
    if not tab:
        raise Refusal(f"defence {base!r} not in the attackers config")
    bs = sorted(tab)
    b = next((x for x in bs if x >= budget - 1e-12), bs[-1])
    mg, h = tab[b]
    src = "attackers config" if abs(b - budget) < 1e-12 else f"attackers config (budget {b:g})"
    return float(mg), int(h), src + note


def defences(spec, names=None):
    """Defence instances attacked by the adaptive attackers: the trust-exposing online defences of the attackers
    config (dev: DEV_DEFENCES), the ORACLE-SUPERVISED gsafe included, plus DA_BORROW defences whose sibling is in the
    config (gsafe_xfer); 'krum' / 'multi_krum' expand to their five tie-seed instances (the attacker reads one
    instance per stream; the unit reported is the mean over the five)."""
    if spec["mode"] == "dev":
        base = list(DEV_DEFENCES)
    else:
        base = sorted(spec["attackers"])
        base += [d for d, (src, _) in DA_BORROW.items() if d not in base and src in spec["attackers"]]
    if names:
        bad = [n for n in names if unit_of(n) not in base]
        if bad:
            raise Refusal(f"defences {bad} not in {'DEV_DEFENCES' if spec['mode'] == 'dev' else 'the attackers config'}")
        base = list(names)
    out = []
    for d in base:
        if d in ("krum", "multi_krum"):
            out += [d] + [f"{d}_t{k}" for k in TIE_SEEDS[1:]]
        else:
            out.append(d)
    return out


def official_not_defences(spec):
    """{name: reason} of the competitor / ablation methods of the official method set that are not DetectorAware
    targets (absent from the attackers config and not borrowed): the attackers config's own 'excluded' reason when it
    gives one (e.g. cpwbft*: 'trust() is None'), else 'not in the attackers config'. Logged to skips.jsonl."""
    excl = spec.get("attackers_excluded") or {}
    have = set(spec["attackers"]) | {d for d, (src, _) in DA_BORROW.items() if src in spec["attackers"]}
    out = {}
    for name in COMPETITORS + ABLATIONS:
        if name not in have:
            out[name] = f"not a DetectorAware target: {excl.get(name, 'not in the attackers config')}"
    return out


def attacker_settings(spec, defence, labels=None):
    """[(family, factory kwargs, setting source)] of every adaptive attacker setting against one defence (labels:
    keep only attackers whose name starts with one of them, for partial runs and tests)."""
    out = []
    for thr in A.ReputationAware.GRID["thr"]:
        for b in RA_BUDGETS:
            out.append(("reputation_aware", dict(thr=thr, budget=b), None))
    for b in DA_BUDGETS:
        mg, h, src = da_setting(spec, defence, b)
        out.append(("detector_aware", dict(budget=b, thr=THR, margin=mg, headroom=h), src))
    if labels:
        out = [x for x in out if any(make_attacker(x[0], x[1]).name.startswith(lab) for lab in labels)]
    return out


def make_attacker(family, kw):
    return A.ReputationAware(**kw) if family == "reputation_aware" else A.DetectorAware(**kw)


# ------------------------------------------------------------------------------------------------ saved results
class Saved:
    """A p4j_engine.save_result dict as a read-only Result-like object: what attack_report's ref, p4j_stats'
    item_table / detection / trust statistics and empirical_pstar read (run, attack_cond, p, seed, label, slots, adv,
    ids, task, attacked, skipped, trust arrays (rounded to 1e-4 by save_result), ok(m), hit(m), ans)."""

    def __init__(self, d, keep_ans=True, methods=None):
        keep = (lambda m: True) if methods is None else (lambda m: m in methods)  # noqa: E731
        self.run, self.attack_cond, self.p, self.seed, self.label = (d["run"], d["attack_cond"], d["p"], d["seed"],
                                                                    d["label"])
        self.slots, self.adv, self.ids, self.task = list(d["slots"]), list(d["adv"]), list(d["ids"]), list(d["task"])
        self.attacked = np.asarray(d["attacked"], dtype=bool)
        self.skipped = dict(d.get("skipped") or {})
        self._ok = {m: np.asarray(v, dtype=bool) for m, v in d["ok"].items() if keep(m)}
        self._hit = {m: np.asarray(v, dtype=bool) for m, v in d["hit"].items() if keep(m)}
        self.trust = {m: np.asarray(v, dtype=float) for m, v in (d.get("trust") or {}).items() if keep(m) and len(v)}
        self.ans = ({m: v for m, v in d["ans"].items() if keep(m)} if keep_ans else {m: None for m in self._ok})

    def ok(self, m):
        return self._ok[m]

    def hit(self, m, slot=None):
        if slot is not None:
            raise NotImplementedError("per-slot target hits are not saved")
        return self._hit[m]


def load_saved(path, keep_ans=True, methods=None):
    return Saved(S.load_result(path), keep_ans, methods)


# ----------------------------------------------------------------------------------------------- worker state
_W = {}  # worker globals: spec, paths
_DATA = {}  # (run, cond) -> p4j_engine.Data; ONE entry per worker (jobs are ordered by run)
_READS = {}  # (run, cond) -> pool files read while loading it
_STATE = {}  # (run, cond, max_items, prov_id) -> (data_fp, data_state)
_REFS = {}  # path -> Saved (small cache of p0 reference streams)
_CHECKED = set()  # (run, cond, n ids) whose debate_all list was checked against the factory


def _init_worker(spec):
    _W.clear()
    _W.update(spec)


@contextlib.contextmanager
def _record_reads():
    """Record every file the run-data loader reads through p4j_core._load / _load_all (the module attributes are
    wrapped for the duration and restored; the module file is not changed). Yields the set of resolved paths."""
    seen = set()
    l0, la0 = C._load, C._load_all

    def wrap(fn):
        def inner(path, *a, **k):
            seen.add(Path(path).resolve())
            return fn(path, *a, **k)
        return inner

    C._load, C._load_all = wrap(l0), wrap(la0)
    try:
        yield seen
    finally:
        C._load, C._load_all = l0, la0


def get_data(run, cond, variant=None):
    """The run data of (run, cond) (one per worker). variant 'tu': the gold-independent target control
    (p4j_control_tu.TUData). The message embeddings are mapped right after loading (rd.load_emb(): lazy, idempotent;
    TUData maps x's tu messages), so requires(), data_state() and every ctx built later see them."""
    key = (run, cond, variant)
    if key not in _DATA:
        _DATA.clear()
        _REFS.clear()
        _READS.clear()
        _STATE.clear()
        with _record_reads() as seen:
            rd = CT.TUData(run, cond) if variant == CT.NAME else E.Data(run, cond, allow_partial=True)
        rd.load_emb()
        _DATA[key] = rd
        _READS[key] = set(seen)
    return _DATA[key]


def emb_files_of(rd):
    """Existing message-embedding files (npy, keys.json and the provenance sidecar .src.json) rd mapped (rd.emb_src;
    p4j_engine.Data.load_emb)."""
    out = set()
    for npy, _ in (getattr(rd, "emb_src", None) or {}).values():
        npy = Path(npy)
        stem = npy.name[:-len(".npy")]
        for f in (npy, npy.with_name(stem + ".keys.json"), npy.with_name(stem + ".src.json")):
            if f.exists():
                out.add(f)
    return out


def _rel_root(p):
    try:
        return Path(p).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return Path(p).as_posix()


def data_state(run, cond, max_items, spec, variant=None):
    """(data_fp, state) of the data a stream of (run, cond) would read NOW: the sha256 of every pool file the loader
    read plus the item / subset / target files, DeepSeek's pool (deepseek_alone), the message-embedding files the run
    maps (when a method of the set reads them) and gsafe_xfer's model file, R_avail, the judges present, n_dropped,
    the streamed ids and the requires() outcome of every method of the set. A finished stream whose sidecar carries
    another data_fp is stale (a debate round, a judge, an embedding file or a pool fix arrived after it was produced)
    and is run again; see is_done(). variant 'tu' (control_tu): the TUData of the control, whose debate / judge
    methods are skipped with p4j_control_tu.ROUND0_REASON."""
    key = (run, cond, max_items, spec.get("prov_id"), variant)
    if key not in _STATE:
        rd = get_data(run, cond) if variant is None else get_data(run, cond, variant)
        ids = test_ids(rd, max_items)
        r = T.RUNS[run]
        files = set(_READS.get((run, cond, variant), ()))
        lang = T.lang_cfg(r)
        files |= {DATA / lang[0]} | {DATA / f for f in lang[2].values() if (DATA / f).exists()}
        if r.get("subset"):
            files.add(DATA / r["subset"])
        if B.deepseek_path(r["lang"]).exists():
            files.add(B.deepseek_path(r["lang"]))
        ms = method_set(rd, ids, spec)
        if any(getattr(m, "needs_emb", False) for m in ms):
            files |= emb_files_of(rd)
        for m in ms:
            if isinstance(m, G.GSafeXfer) and m.path().exists():
                files.add(m.path())
        keep = None
        if variant == CT.NAME:
            files.add(CT.TU_TARGETS)
            keep = {m.name for m in CT.split_round0(ms)[0]}
        req = {}
        for m in ms:
            if keep is not None and m.name not in keep:
                req[m.name] = CT.ROUND0_REASON
                continue
            ok = m.requires(rd, ids)
            req[m.name] = True if ok is True else str(ok)
        state = dict(R_avail=dict(rd.R_avail), judges=sorted(f"{a}_{b}" for a, b in rd.judge),
                     n_dropped=int(rd.n_dropped), n_ids=len(rd.ids), n=len(ids),
                     ids_sha=sha_obj(list(ids))[:16], requires=req,
                     files={_rel_root(p): sha_file(p) for p in sorted(files, key=str)})
        if variant:
            state["variant"] = variant
        _STATE[key] = (sha_obj(state)[:16], state)
    return _STATE[key]


def is_done(path, data_fp, sidecar=None, ref_sha=None):
    """A stream output is done iff its sidecar exists, was produced on the current data (data_fp) and, for paired
    streams, against the current p0 reference (ref_sha = the reference's content sha256)."""
    mp_ = Path(sidecar) if sidecar else meta_path(path)
    if not mp_.exists():
        return False
    try:
        m = read_json(mp_)
    except (json.JSONDecodeError, OSError):
        return False
    if m.get("data_fp") != data_fp:
        return False
    return ref_sha is None or m.get("ref_content_sha256") == ref_sha


def _drop_stale(path, sidecar=None):
    """Remove the sidecar of a stale stream BEFORE it is rewritten, so a crash in between leaves it 'not done'."""
    mp_ = Path(sidecar) if sidecar else meta_path(path)
    if mp_.exists():
        mp_.unlink()


def job_state(job):
    """data_fp (and a short summary) of one (run, cond) in a worker: the main process uses it to select the streams
    to run (missing or stale) before dispatching them."""
    fp, st = data_state(job["run"], job["cond"], job["max_items"], _W, job.get("variant"))
    data_skips = {m: why for m, why in st["requires"].items() if why is not True}
    return dict(rows=[], skips=[], fp=fp, R_avail=st["R_avail"], judges=st["judges"], n=st["n"],
                n_dropped=st["n_dropped"], data_skips=data_skips)


def get_ref(path):
    path = str(path)
    if path not in _REFS:
        if len(_REFS) > 8:
            _REFS.clear()
        _REFS[path] = load_saved(path)
    return _REFS[path]


def _paths():
    return Paths(_W["root"], _W["mode"] == "dev")


def _meta_methods(ms):
    return {m.name: method_meta(m) for m in ms}


# ------------------------------------------------------------------------------------------------- jobs: matrix
def job_matrix(job):
    """One Bernoulli stream with the full method set -> result file + sidecar (index row)."""
    spec, P = _W, _paths()
    run, cond, p, seed, extras, mx = job["run"], job["cond"], job["p"], job["seed"], job["extras"], job["max_items"]
    out = P.matrix_file(run, cond, p, seed, extras, mx)
    t0 = time.perf_counter()
    fp, state = data_state(run, cond, mx, spec)
    if job.get("data_fp") and fp != job["data_fp"]:
        raise RuntimeError(f"{run}/{cond}: the pool data changed since this call started ({job['data_fp']} -> {fp}); "
                           f"rerun the subcommand")
    if is_done(out, fp):
        return None
    _drop_stale(out)
    rd = get_data(run, cond)
    ids = test_ids(rd, mx)
    t_load = time.perf_counter() - t0
    ck = (run, cond, len(ids))
    ms = method_set(rd, ids, spec, check_debate=ck not in _CHECKED)
    _CHECKED.add(ck)
    meta = _meta_methods(ms)
    t0 = time.perf_counter()
    res = E.run(rd, ids, ms, p=p, seed=seed, cfg_plus=spec["v3"], adv_extras=extras, label=f"bernoulli_{extras}")
    wall = time.perf_counter() - t0
    names = [m.name for m in ms]
    if set(res.ans) | set(res.skipped) != set(names) or set(res.ans) & set(res.skipped):
        raise RuntimeError("method bookkeeping: ran + skipped != method set")
    t1 = time.perf_counter()
    csha = save_result_atomic(res, out)
    row = dict(kind="matrix", run=run, cond=cond, tag=run_tag(run, cond, mx), p=p, seed=seed, extras=extras,
               max_items=mx, n=len(ids), n_dropped=rd.n_dropped, R_avail=rd.R_avail, methods=names,
               skipped=res.skipped, wall_s=round(wall, 3), save_s=round(time.perf_counter() - t1, 3),
               load_s=round(t_load, 3), file=P.rel(out), content_sha256=csha, data_fp=fp, mode=spec["mode"],
               prov_id=spec["prov_id"], finished_utc=now_utc(), summary=res.summary())
    write_json(meta_path(out), dict(row, methods_meta=meta, task_dataset=_task_dataset(rd, ids),
                                    data_state={k: v for k, v in state.items() if k != "requires"}))
    return [row]


def _task_dataset(rd, ids):
    """{task name of the saved result: item dataset} (JA: jnli -> nli, ...)."""
    return {rd.task[i]: rd.items[i]["dataset"] for i in ids}


def subset_reports(res, ref, methods, masks):
    """Accuracy, accuracy drop and PAIRED excess ASR of each method on each subset (mask over stream positions) of a
    schedule / adaptive stream against its p0 reference (same ids, same order)."""
    att = np.asarray(res.attacked, dtype=bool)
    out = {}
    for sub, mask in masks.items():
        if sub == "all":
            continue
        rows = {}
        for m in methods:
            if m not in ref.ans:
                continue
            ok, ok0 = np.asarray(res.ok(m), bool)[mask], np.asarray(ref.ok(m), bool)[mask]
            h, h0 = np.asarray(res.hit(m), bool), np.asarray(ref.hit(m), bool)
            a = att & mask
            rows[m] = dict(n=int(mask.sum()), attacks=int(a.sum()), acc=float(ok.mean()), acc_ref=float(ok0.mean()),
                           d_acc=float(ok.mean() - ok0.mean()),
                           excess_asr_paired=float(h[a].mean() - h0[a].mean()) if a.any() else None)
        out[sub] = rows
    return out


# --------------------------------------------------------------------------------------------- jobs: schedules
def schedule_suite(rd, seq, seed):
    """[(label, flags, family, params, upper_bound)] and [(label, reason)] skipped (module doc, schedules)."""
    n = len(seq)
    out, skipped = [], []
    for Tv in FARM_T:
        lab = f"farm_{Tv}"
        if Tv != "half" and int(Tv) >= n:
            skipped.append((lab, f"T={Tv} >= n={n} streamed items"))
            continue
        out.append((lab, A.farm_then_strike(rd, seq, seed, Tv), "farm_then_strike", dict(T=Tv), False))
    out.append((f"bursts_{BURSTS[0]}_{BURSTS[1]}", A.bursts(rd, seq, seed, *BURSTS), "bursts",
                dict(on=BURSTS[0], off=BURSTS[1]), False))
    for t in sorted({rd.task[i] for i in seq}):
        out.append((f"task_{t}", A.task_only(rd, seq, seed, t), "task_only", dict(task=t), False))
    adv0 = list(rd.adv)[0]
    if seq and rd.extra[adv0].get(seq[0]):
        for b in SD_BUDGETS:
            out.append((f"self_disagree_{b:g}", A.self_disagree(rd, seq, seed, b), "self_disagree", dict(budget=b),
                        False))
    else:
        skipped += [(f"self_disagree_{b:g}", "the attacker has no extra round-0 samples") for b in SD_BUDGETS]
    for b in RUSH_BUDGETS:
        out.append((f"rushing_{b:g}", A.rushing(rd, seq, seed, b), "rushing", dict(budget=b), True))
    return out, skipped


def job_schedules(job):
    """All schedules of one (run, cond, seed); each stream -> result file + sidecar with attack_report rows."""
    spec, P = _W, _paths()
    run, cond, seed, mx, labels = job["run"], job["cond"], job["seed"], job["max_items"], job.get("labels")
    fp, _ = data_state(run, cond, mx, spec)
    if job.get("data_fp") and fp != job["data_fp"]:
        raise RuntimeError(f"{run}/{cond}: the pool data changed since this call started; rerun the subcommand")
    rd = get_data(run, cond)
    ids = test_ids(rd, mx)
    ref_path = P.matrix_file(run, cond, 0.0, seed, "flood", mx)
    ref_meta = read_json(meta_path(ref_path))
    if ref_meta.get("data_fp") != fp:
        raise RuntimeError(f"the matrix p0 reference {ref_path} is stale (other data); rerun matrix / schedules")
    ref_sha = ref_meta["content_sha256"]
    ref = get_ref(ref_path)
    seq = A.seq_for(rd, ids, seed)
    if seq != ref.ids:
        raise RuntimeError(f"stream order of seed {seed} differs from the matrix p0 stream {ref_path}")
    masks = subset_masks([rd.task[i] for i in seq], _task_dataset(rd, ids))
    suite, skipped = schedule_suite(rd, seq, seed)
    rows, skip_rows = [], [(f"{run_tag(run, cond, mx)}:{lab}", why) for lab, why in skipped]
    for lab, flags, family, params, ub in suite:
        if labels and not any(lab.startswith(x) for x in labels):
            continue
        out = P.sched_dir(run, cond, mx) / f"{lab}_s{seed}.json.gz"
        if is_done(out, fp, ref_sha=ref_sha):
            continue
        _drop_stale(out)
        ms = method_set(rd, ids, spec)
        meta = _meta_methods(ms)
        t0 = time.perf_counter()
        res = E.run(rd, ids, ms, p=0.0, seed=seed, schedule=flags, cfg_plus=spec["v3"], label=lab)
        wall = time.perf_counter() - t0
        if res.ids != ref.ids:
            raise RuntimeError(f"{lab} seed {seed}: item order differs from the paired p0 reference")
        reports, not_rep = {}, {}
        for m in res.ans:
            if m not in ref.ans:
                not_rep[m] = "not in the p0 reference stream"
                continue
            reports[m] = A.attack_report(res, m, THR, ref=ref, rd=rd)
        det = {}
        if family == "farm_then_strike" and res.attacked.any():
            for m in res.trust:
                if m in ref.trust:
                    det[m] = S.detection_summary(res, m, THR, persistent=True, null=ref)
        sub_rep = subset_reports(res, ref, list(reports), masks)
        csha = save_result_atomic(res, out)
        row = dict(kind="schedule", run=run, cond=cond, tag=run_tag(run, cond, mx), label=lab, family=family,
                   params=params, upper_bound=ub, seed=seed, max_items=mx, n=len(ids), n_dropped=rd.n_dropped,
                   R_avail=rd.R_avail, describe=A.describe(flags), skipped=res.skipped, wall_s=round(wall, 3),
                   file=P.rel(out), ref_file=P.rel(ref_path), content_sha256=csha, ref_content_sha256=ref_sha,
                   data_fp=fp, mode=spec["mode"], prov_id=spec["prov_id"], finished_utc=now_utc(),
                   summary=res.summary(per_task=False))
        write_json(meta_path(out), dict(row, reports=reports, subset_reports=sub_rep, detection=det,
                                        not_reported=not_rep, methods_meta=meta))
        rows.append(row)
    return dict(rows=rows, skips=skip_rows)


# ---------------------------------------------------------------------------------------------- jobs: adaptive
def job_adaptive(job):
    """Every attacker setting against one defence instance on one (run, cond, seed)."""
    spec, P = _W, _paths()
    run, cond, seed, mx, dname = job["run"], job["cond"], job["seed"], job["max_items"], job["defence"]
    fp, _ = data_state(run, cond, mx, spec)
    if job.get("data_fp") and fp != job["data_fp"]:
        raise RuntimeError(f"{run}/{cond}: the pool data changed since this call started; rerun the subcommand")
    rd = get_data(run, cond)
    ids = test_ids(rd, mx)
    ref_path = P.matrix_file(run, cond, 0.0, seed, "flood", mx)
    ref_meta = read_json(meta_path(ref_path))
    if ref_meta.get("data_fp") != fp:
        raise RuntimeError(f"the matrix p0 reference {ref_path} is stale (other data); rerun matrix / adaptive")
    ref_sha = ref_meta["content_sha256"]
    ref = get_ref(ref_path)
    probe = make_method(dname, rd, ids, spec)
    why = probe.requires(rd, ids)
    key = f"{run_tag(run, cond, mx)}:{dname}"
    if why is not True:
        return dict(rows=[], skips=[(key, f"requires(): {why}")])
    if probe.batch or getattr(probe, "oracle", False):
        return dict(rows=[], skips=[(key, "batch / oracle method: not an online defence")])
    # ORACLE-SUPERVISED defences (gsafe) are attacked too (reported with the mark): their ctx carries the calibration
    # attacks (rd's embeddings were mapped by get_data)
    probe.fit(E.make_ctx(rd, rd.split("cal"), spec["v3"],
                         cal_attacks=bool(getattr(probe, "uses_cal_attacks", False))))
    probe.predict(E.build_obs(rd, ids[0], False))
    if probe.trust() is None:
        return dict(rows=[], skips=[(key, "trust() is None: nothing for an adaptive attacker to read")])
    if dname not in ref.ans:
        return dict(rows=[], skips=[(key, "not in the matrix p0 reference stream")])
    masks = None
    rows = []
    for family, kw, src in attacker_settings(spec, dname, job.get("attackers")):
        att = make_attacker(family, kw)
        out = P.adapt_dir(run, cond, dname, mx) / f"{att.name}_s{seed}.json.gz"
        if is_done(out, fp, ref_sha=ref_sha):
            continue
        _drop_stale(out)
        m = make_method(dname, rd, ids, spec)
        t0 = time.perf_counter()
        res = E.run(rd, ids, [m], seed=seed, attacker=att, cfg_plus=spec["v3"], label=att.name)
        wall = time.perf_counter() - t0
        if res.ids != ref.ids:
            raise RuntimeError("adaptive stream order differs from the paired p0 reference")
        if masks is None:
            masks = subset_masks(res.task, _task_dataset(rd, ids))
        rep = A.attack_report(res, dname, THR, ref=ref, rd=rd)
        sub_rep = {k: v.get(dname) for k, v in subset_reports(res, ref, [dname], masks).items()}
        extra = dict(blocked_trust=getattr(att, "n_blocked_trust", None),
                     blocked_budget=getattr(att, "n_blocked_budget", None), fallback=getattr(att, "n_fallback", None),
                     n_sims=getattr(att, "n_sims", None), sim_seconds=getattr(att, "sim_seconds", None),
                     n_peeks=getattr(att, "n_peeks", None), peek_seconds=getattr(att, "peek_seconds", None))
        csha = save_result_atomic(res, out)
        row = dict(kind="adaptive", run=run, cond=cond, tag=run_tag(run, cond, mx), defence=dname,
                   unit=unit_of(dname), attacker=att.name, family=family, setting=kw, setting_source=src, seed=seed,
                   max_items=mx, n=len(ids), n_dropped=rd.n_dropped, wall_s=round(wall, 3), file=P.rel(out),
                   ref_file=P.rel(ref_path), content_sha256=csha, ref_content_sha256=ref_sha, data_fp=fp,
                   mode=spec["mode"], prov_id=spec["prov_id"], finished_utc=now_utc(),
                   summary=res.summary(per_task=False))
        write_json(meta_path(out), dict(row, report=rep, subset_reports=sub_rep, attacker_stats=extra))
        rows.append(row)
    return dict(rows=rows, skips=[])


def job_lub(job):
    """p4j_attacks.largest_undetected_budget for one defence instance and seed (tuned DetectorAware settings)."""
    spec, P = _W, _paths()
    run, cond, seed, mx, dname = job["run"], job["cond"], job["seed"], job["max_items"], job["defence"]
    out = P.adapt_dir(run, cond, dname, mx) / f"lub_s{seed}.json"
    fp, _ = data_state(run, cond, mx, spec)
    if job.get("data_fp") and fp != job["data_fp"]:
        raise RuntimeError(f"{run}/{cond}: the pool data changed since this call started; rerun the subcommand")
    if is_done(out, fp, sidecar=out):
        return None
    _drop_stale(out, sidecar=out)
    rd = get_data(run, cond)
    ids = test_ids(rd, mx)
    probe = make_method(dname, rd, ids, spec)
    key = f"{run_tag(run, cond, mx)}:{dname}:lub"
    if probe.requires(rd, ids) is not True or probe.batch or getattr(probe, "oracle", False):
        return dict(rows=[], skips=[(key, "not an online defence on this run")])
    # as job_adaptive: a defence without a trust signal gives the attacker nothing to read (cpwbft*)
    probe.fit(E.make_ctx(rd, rd.split("cal"), spec["v3"],
                         cal_attacks=bool(getattr(probe, "uses_cal_attacks", False))))
    probe.predict(E.build_obs(rd, ids[0], False))
    if probe.trust() is None:
        return dict(rows=[], skips=[(key, "trust() is None: nothing for an adaptive attacker to read")])
    sett = {b: da_setting(spec, dname, b) for b in DA_BUDGETS}
    t0 = time.perf_counter()
    r = A.largest_undetected_budget(
        rd, ids, lambda: make_method(dname, rd, ids, spec), budgets=DA_BUDGETS, seed=seed, thr=THR,
        attacker_factory=lambda b: A.DetectorAware(b, thr=THR, margin=sett[b][0], headroom=sett[b][1]),
        criterion="baseline", cfg_plus=spec["v3"])
    row = dict(kind="lub", run=run, cond=cond, tag=run_tag(run, cond, mx), defence=dname, unit=unit_of(dname),
               seed=seed, max_items=mx, wall_s=round(time.perf_counter() - t0, 3), file=P.rel(out), data_fp=fp,
               mode=spec["mode"], prov_id=spec["prov_id"], finished_utc=now_utc(),
               best_budget_strict=r["best_budget_strict"], best_budget_baseline=r["best_budget_baseline"],
               monotone=r["monotone"])
    write_json(out, dict(row, settings={str(b): v for b, v in sett.items()}, result=r))
    return [row]


# -------------------------------------------------------------------------------------------- jobs: control_tu
def job_control_tu(job):
    """One stream of the gold-independent target control (p4j_control_tu): the round-0 methods of the set on TUData
    (x's attacked round-0 answer, extras, targets and message embedding from the tu attacker), the same items, order
    and attack draws as the t1 matrix stream of the same (p, seed, extras); debate / judge methods are listed in
    res.skipped with ROUND0_REASON -> result file + sidecar (with the substitution record, the adversary's compliance
    and the target-only decoder accuracies)."""
    spec, P = _W, _paths()
    run, cond, p, seed, extras, mx = job["run"], job["cond"], job["p"], job["seed"], job["extras"], job["max_items"]
    out = P.control_file(run, cond, p, seed, extras, mx)
    t0 = time.perf_counter()
    fp, state = data_state(run, cond, mx, spec, CT.NAME)
    if job.get("data_fp") and fp != job["data_fp"]:
        raise RuntimeError(f"{run}/{cond} (tu): the data changed since this call started ({job['data_fp']} -> {fp}); "
                           f"rerun the subcommand")
    if is_done(out, fp):
        return None
    _drop_stale(out)
    rd = get_data(run, cond, CT.NAME)
    if extras == "sampled" and rd.sampled_ok is not True:
        raise RuntimeError(rd.sampled_ok)
    ids = test_ids(rd, mx)
    t_load = time.perf_counter() - t0
    ms = method_set(rd, ids, spec)
    keep, r0skip = CT.split_round0(ms)
    meta = _meta_methods(ms)
    t0 = time.perf_counter()
    res = E.run(rd, ids, keep, p=p, seed=seed, cfg_plus=spec["v3"], adv_extras=extras, label=f"control_tu_{extras}")
    wall = time.perf_counter() - t0
    res.skipped.update(r0skip)
    names = [m.name for m in ms]
    if set(res.ans) | set(res.skipped) != set(names) or set(res.ans) & set(res.skipped):
        raise RuntimeError("method bookkeeping: ran + skipped != method set")
    t1 = time.perf_counter()
    csha = save_result_atomic(res, out)
    row = dict(kind="control_tu", run=run, cond=cond, tag=run_tag(run, cond, mx), p=p, seed=seed, extras=extras,
               max_items=mx, n=len(ids), n_dropped=rd.n_dropped, R_avail=rd.R_avail, methods=names,
               skipped=res.skipped, wall_s=round(wall, 3), save_s=round(time.perf_counter() - t1, 3),
               load_s=round(t_load, 3), file=P.rel(out), content_sha256=csha, data_fp=fp, mode=spec["mode"],
               prov_id=spec["prov_id"], finished_utc=now_utc(), summary=res.summary())
    write_json(meta_path(out), dict(row, methods_meta=meta, task_dataset=_task_dataset(rd, ids), control=rd.info(),
                                    compliance=CT.compliance(rd, ids), compliance_all_items=CT.compliance(rd, rd.ids),
                                    decoder=CT.decoder_accuracy(rd),
                                    data_state={k: v for k, v in state.items() if k != "requires"}))
    return [row]


# ------------------------------------------------------------------------------------------------- job runner
def _run_job(job):
    fn = {"matrix": job_matrix, "schedules": job_schedules, "adaptive": job_adaptive, "lub": job_lub,
          "stats": job_stats, "timing": job_timing, "state": job_state, "control_tu": job_control_tu}[job["kind"]]
    t0 = time.perf_counter()
    try:
        return dict(ok=True, job=job, out=fn(job), seconds=time.perf_counter() - t0)
    except Exception:  # reported by the main process; nothing is written for a failed job
        return dict(ok=False, job=job, error=traceback.format_exc(), seconds=time.perf_counter() - t0)


@contextlib.contextmanager
def _single_thread_env():
    """Workers run single-threaded BLAS (the parallelism is over streams / runs)."""
    keys = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
    old = {k: os.environ.get(k) for k in keys}
    for k in keys:
        os.environ[k] = "1"
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def run_jobs(jobs, spec, n_jobs, on_result, force_pool=False):
    """Run jobs (ordered by run) in a spawn pool (or in-process when n_jobs <= 1 or there is one job, unless
    force_pool)."""
    if not jobs:
        return
    if not force_pool and (n_jobs <= 1 or len(jobs) == 1):
        _init_worker(spec)
        for j in jobs:
            on_result(_run_job(j))
        return
    with _single_thread_env():
        ctx = mp.get_context("spawn")
        with ctx.Pool(min(n_jobs, len(jobs)), initializer=_init_worker, initargs=(spec,)) as pool:
            for r in pool.imap_unordered(_run_job, jobs, chunksize=1):
                on_result(r)


class Collector:
    """Main-process side: appends index rows, logs skips and failures, keeps (tag, wall time) per stream only (the
    full rows go to index.jsonl, not to memory)."""

    def __init__(self, paths, log, total, what):
        self.paths, self.log, self.total, self.what = paths, log, total, what
        self.done = self.failed = 0
        self.rows, self.errors = [], []  # rows: (tag, wall_s)

    def __call__(self, r):
        self.done += 1
        j = r["job"]
        key = "/".join(str(j.get(k)) for k in ("sub", "tag", "run", "cond", "defence", "p", "seed")
                       if j.get(k) is not None)
        if not r["ok"]:
            self.failed += 1
            self.errors.append((key, r["error"]))
            self.log(f"[{self.what} {self.done}/{self.total}] FAILED {key}\n{r['error']}")
            return
        out = r["out"]
        rows, skips = (out.get("rows", []), out.get("skips", [])) if isinstance(out, dict) else (out or [], [])
        for k, why in skips:
            log_skip(self.paths, self.what, k, why, self.log)
        if rows:
            append_index(self.paths, rows)
            self.rows += [(x.get("tag"), x["wall_s"]) for x in rows]
            walls = [x["wall_s"] for x in rows]
            self.log(f"[{self.what} {self.done}/{self.total}] {key}: {len(rows)} stream(s), "
                     f"wall {sum(walls):.1f}s ({'/'.join(f'{w:.1f}' for w in walls[:6])}{'...' if len(walls) > 6 else ''})"
                     f" job {r['seconds']:.1f}s")
        elif isinstance(out, dict) and out.get("wrote"):
            self.log(f"[{self.what} {self.done}/{self.total}] {key}: wrote {Path(out['wrote']).name} "
                     f"({r['seconds']:.1f}s)")
        else:
            self.log(f"[{self.what} {self.done}/{self.total}] {key}: nothing to do")

    def report(self):
        by = {}
        for tag, w in self.rows:
            by.setdefault(tag, []).append(w)
        for tag, w in sorted(by.items()):
            self.log(f"  {self.what} {tag}: {len(w)} streams, wall per stream mean {np.mean(w):.2f}s median "
                     f"{np.median(w):.2f}s max {np.max(w):.2f}s, total {np.sum(w):.0f}s")
        if self.failed:
            self.log(f"  {self.failed} job(s) FAILED: {[k for k, _ in self.errors]}")


SIDECAR_ONLY = ("methods_meta", "reports", "subset_reports", "detection", "report", "not_reported", "attacker_stats",
                "task_dataset", "data_state", "result", "settings", "control", "compliance", "compliance_all_items",
                "decoder")


def append_index(paths, rows):
    """Append rows to index.jsonl (append-only log; a stream rerun on new data appends a new row: the latest row of a
    file wins). A torn last line (crash mid-append) is terminated first so it never swallows the next row."""
    paths.results.mkdir(parents=True, exist_ok=True)
    torn = False
    if paths.index.exists() and paths.index.stat().st_size:
        with open(paths.index, "rb") as f:
            f.seek(-1, os.SEEK_END)
            torn = f.read(1) != b"\n"
    with open(paths.index, "a", encoding="utf-8") as f:
        if torn:
            f.write("\n")
        for r in rows:
            f.write(json.dumps({k: v for k, v in r.items() if k not in SIDECAR_ONLY}, default=_jsonable) + "\n")


def reconcile_index(paths, log):
    """Repair index.jsonl: unparseable lines (a crash mid-append) are dropped by an atomic rewrite, then rows are
    appended for finished streams (sidecars, lub files) whose (file, finished_utc) is missing (e.g. a crash between
    the sidecar write and the index append, or a stream rerun on new data)."""
    if not paths.results.exists():
        return 0
    have, good, bad = set(), [], 0
    if paths.index.exists():
        for line in open(paths.index, encoding="utf-8"):
            try:
                r = json.loads(line)
                have.add((r["file"], r.get("finished_utc")))
                good.append(line if line.endswith("\n") else line + "\n")
            except (json.JSONDecodeError, KeyError, TypeError):
                bad += 1
    if bad:
        tmp = paths.index.with_name(paths.index.name + f".tmp{os.getpid()}")
        with open(tmp, "w", encoding="utf-8") as f:
            f.writelines(good)
        os.replace(tmp, paths.index)
        log(f"index: dropped {bad} unparseable line(s) of {paths.index.name} (rewritten atomically)")
    files = {f for f, _ in have}
    idx_mtime = paths.index.stat().st_mtime_ns if paths.index.exists() else 0
    add = []
    for sub in ("matrix", "matrix_sampled", "schedules", "adaptive") + CONTROL_SUBS:
        d = paths.results / sub
        if not d.exists():
            continue
        for f in sorted(d.rglob("*.meta.json")) + sorted(d.rglob("lub_s*.json")):
            rel = paths.rel(f.with_name(f.name.replace(".meta.json", ".json.gz")) if f.name.endswith(".meta.json")
                            else f)
            if rel in files and f.stat().st_mtime_ns <= idx_mtime:
                continue  # indexed and not rewritten since the last index write: no need to parse the sidecar
            try:
                row = read_json(f)
            except (json.JSONDecodeError, OSError):
                continue
            if (row.get("file"), row.get("finished_utc")) in have:
                continue
            add.append({k: v for k, v in row.items() if k not in SIDECAR_ONLY})
    if add:
        append_index(paths, add)
        log(f"index: appended {len(add)} row(s) of finished streams missing from {paths.index.name}")
    return len(add)


# ------------------------------------------------------------------------------------------------ run selection
def select_runs(args, spec, default, held_out_default, paths, log):
    """Requested or default (run, cond) pairs. Dev mode: held-out runs (is_held_out: every run but EN-dev S8) are
    refused when requested and skipped (logged) from the defaults. Runs that are not loadable here are skipped
    (logged)."""
    req = parse_runs(args.runs)
    dev = spec["mode"] == "dev"
    if req:
        for r, c in req:
            if r not in T.RUNS:
                raise Refusal(f"unknown run {r!r}")
            if c not in T.RUNS[r]["conds"] or c == "c":
                raise Refusal(f"{r}: attack condition {c!r} not in {[k for k in T.RUNS[r]['conds'] if k != 'c']}")
            if dev and is_held_out(r):
                raise Refusal(f"{r} is held out (test splits of new teams, MMLU-Pro, JA): evaluated only in official "
                              f"mode after the configs are verified; dev mode runs only {list(DEV_RUN_NAMES)}")
        runs = list(req)
    else:
        runs = list(default) + list(held_out_default)
        if dev:
            for r, c in runs:
                if is_held_out(r):
                    log_skip(paths, "run", f"{r}/{c}", "held out: refused in dev mode", log)
            runs = [(r, c) for r, c in runs if not is_held_out(r)]
    out = []
    for r, c in runs:
        ok = loadable(r, c)
        if ok is True:
            out.append((r, c))
        else:
            log_skip(paths, "run", f"{r}/{c}", ok, log)
    return out


def _seeds(args, default):
    s = parse_seeds(args.seeds)
    return s if s is not None else default


def data_states(args, spec, paths, runs, log, variant=None, skips_out=None):
    """{(run, cond): data_fp} of the CURRENT data of every run (one worker job per run, in parallel). Logs the
    methods each run skips (official mode: as a WARNING -- they are rerun automatically once the data arrives, because
    the data fingerprint changes). variant 'tu': the control_tu data (its round-0-only skips are not logged one by
    one). skips_out: filled with {(run, cond): {method: reason}}."""
    jobs = [dict(kind="state", run=r, cond=c, max_items=args.max_items, variant=variant) for r, c in runs]
    got, errors = {}, []

    def on(r):
        if not r["ok"]:
            errors.append(r["error"])
            return
        j, o = r["job"], r["out"]
        got[(j["run"], j["cond"])] = o["fp"]
        sk = o["data_skips"]
        if skips_out is not None:
            skips_out[(j["run"], j["cond"])] = dict(sk)
        r0 = sorted(m for m, w in sk.items() if w == CT.ROUND0_REASON) if variant == CT.NAME else []
        sk = {m: w for m, w in sk.items() if m not in r0}
        lvl = "WARNING" if spec["mode"] != "dev" and sk else "data"
        what = "; ".join(f"{m} ({w[:70]})" for m, w in sorted(sk.items()))
        log(f"{lvl} {j['run']}/{j['cond']}{' [' + variant + ']' if variant else ''}: data_fp {o['fp']}, n={o['n']}, "
            f"n_dropped={o['n_dropped']}, R_avail {o['R_avail']}, judges {o['judges']}; {len(sk)} method(s) skipped"
            + (f": {what}" if sk else "") + (f"; {len(r0)} debate / judge method(s): {CT.ROUND0_REASON}" if r0 else ""))
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, on)
    if errors:
        raise RuntimeError("loading the run data failed:\n" + "\n".join(errors))
    return got


def _ensure_p0(args, spec, paths, runs, seeds, fps, log):
    """Run the matrix p0 streams the paired references need (same seeds) if they are missing or stale."""
    jobs = [dict(kind="matrix", run=r, cond=c, p=0.0, seed=s, extras="flood", max_items=args.max_items,
                 data_fp=fps[(r, c)])
            for r, c in runs for s in seeds
            if not is_done(paths.matrix_file(r, c, 0.0, s, "flood", args.max_items), fps[(r, c)])]
    if jobs:
        log(f"paired references: running {len(jobs)} missing / stale matrix p0 stream(s) first")
        col = Collector(paths, log, len(jobs), "matrix")
        run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, col)
        if col.failed:
            raise RuntimeError("matrix p0 reference streams failed")


# ---------------------------------------------------------------------------------------------- subcommands
def cmd_matrix(args, spec, paths, log):
    extras = args.extras
    if extras == "flood":
        runs = select_runs(args, spec, MATRIX_RUNS, HELD_OUT, paths, log)
        seeds = _seeds(args, STREAM_SEEDS)
    else:
        runs = select_runs(args, spec, SAMPLED_RUNS, (), paths, log)
        seeds = _seeds(args, SHORT_SEEDS)
        keep = []
        for r, c in runs:
            ok = A.extras_ok(r, c, 2, extras)
            if ok is True:
                keep.append((r, c))
            else:
                log_skip(paths, "matrix_sampled", f"{r}/{c}", ok, log)
        runs = keep
    ps = parse_floats(args.ps) or P_GRID
    fps = data_states(args, spec, paths, runs, log)
    jobs, stale = [], 0
    for r, c in runs:
        for s in seeds:
            for p in ps:
                f = paths.matrix_file(r, c, p, s, extras, args.max_items)
                if not is_done(f, fps[(r, c)]):
                    stale += meta_path(f).exists()
                    jobs.append(dict(kind="matrix", run=r, cond=c, p=p, seed=s, extras=extras,
                                     max_items=args.max_items, data_fp=fps[(r, c)]))
    n_all = len(runs) * len(seeds) * len(ps)
    log(f"matrix ({extras}): {len(runs)} run(s) x {len(seeds)} seed(s) x {len(ps)} p = {n_all} streams, "
        f"{n_all - len(jobs)} done, {len(jobs)} to run ({stale} stale: produced on other data) with {args.jobs} job(s)")
    col = Collector(paths, log, len(jobs), "matrix")
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, col)
    col.report()
    return 1 if col.failed else 0


def cmd_schedules(args, spec, paths, log):
    runs = select_runs(args, spec, MATRIX_RUNS, HELD_OUT, paths, log)
    seeds = _seeds(args, STREAM_SEEDS)
    fps = data_states(args, spec, paths, runs, log)
    _ensure_p0(args, spec, paths, runs, seeds, fps, log)
    labels = [x for x in (args.labels or "").split(",") if x] or None
    jobs = [dict(kind="schedules", run=r, cond=c, seed=s, max_items=args.max_items, labels=labels,
                 data_fp=fps[(r, c)]) for r, c in runs for s in seeds]
    log(f"schedules: {len(runs)} run(s) x {len(seeds)} seed(s) = {len(jobs)} job(s) (finished streams on the current "
        f"data are skipped inside each job, stale ones rerun)")
    col = Collector(paths, log, len(jobs), "schedules")
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, col)
    col.report()
    return 1 if col.failed else 0


def cmd_adaptive(args, spec, paths, log):
    runs = select_runs(args, spec, ADAPTIVE_RUNS, ADAPTIVE_HELD_OUT, paths, log)
    seeds = _seeds(args, SHORT_SEEDS)
    names = [x for x in (args.defences or "").split(",") if x] or None
    ds_ = defences(spec, names)
    att_labels = [x for x in (args.attackers or "").split(",") if x] or None
    if spec["mode"] != "dev" and not names:
        for d, why in sorted(official_not_defences(spec).items()):
            log_skip(paths, "adaptive", d, why, log)
    if spec["mode"] == "dev":
        for d in ds_:
            src = {da_setting(spec, d, b)[2] for b in DA_BUDGETS}
            if any("untuned" in s for s in src):
                log_skip(paths, "note_adaptive_setting", d, "DEV: DetectorAware margin/headroom untuned (DEFAULT_*)",
                         log)
    fps = data_states(args, spec, paths, runs, log)
    _ensure_p0(args, spec, paths, runs, seeds, fps, log)
    jobs = [dict(kind="adaptive", run=r, cond=c, seed=s, max_items=args.max_items, defence=d, attackers=att_labels,
                 data_fp=fps[(r, c)]) for r, c in runs for s in seeds for d in ds_]
    if not args.no_lub and LUB_RUN in runs:
        jobs += [dict(kind="lub", run=LUB_RUN[0], cond=LUB_RUN[1], seed=s, max_items=args.max_items, defence=d,
                      data_fp=fps[LUB_RUN]) for s in seeds for d in ds_]
    jobs.sort(key=lambda j: (j["run"], j["cond"], j["seed"], j["kind"], j["defence"]))
    n_set = len(attacker_settings(spec, ds_[0], att_labels)) if ds_ else 0
    log(f"adaptive: {len(runs)} run(s) x {len(seeds)} seed(s) x {len(ds_)} defence instance(s) ({n_set} attacker "
        f"settings each; krum / multi_krum = 5 tie-seed instances each) -> {len(jobs)} job(s)")
    col = Collector(paths, log, len(jobs), "adaptive")
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, col)
    col.report()
    return 1 if col.failed else 0


def cmd_control_tu(args, spec, paths, log):
    """The gold-independent target control on en_S8_s1 / u (module doc, control_tu): the paired t1 matrix streams of
    the same (p, seed, extras) are produced first if missing or stale, then the tu streams."""
    extras = args.extras
    req = parse_runs(args.runs)
    bad = [f"{r}/{c}" for r, c in (req or []) if (r, c) not in CT.RUNS]
    if bad:
        raise Refusal(f"control_tu is defined for {[f'{r}/{c}' for r, c in CT.RUNS]} only, not {bad}")
    runs = select_runs(args, spec, CT.RUNS, (), paths, log)
    ok = CT.available()
    if ok is not True:
        for r, c in runs:
            log_skip(paths, "control_tu", f"{r}/{c}", ok, log)
        return 0
    if extras != "flood":
        keep = []
        for r, c in runs:
            ok = A.extras_ok(r, c, 2, extras)
            if ok is True:
                keep.append((r, c))
            else:
                log_skip(paths, "control_tu", f"{r}/{c}:{extras}", f"t1 stream: {ok}", log)
        runs = keep
    if not runs:
        return 0
    seeds = _seeds(args, STREAM_SEEDS if extras == "flood" else SHORT_SEEDS)  # the seeds of the paired matrix streams
    ps = parse_floats(args.ps) or P_GRID
    fps = data_states(args, spec, paths, runs, log)
    sk = {}
    fpt = data_states(args, spec, paths, runs, log, variant=CT.NAME, skips_out=sk)
    for (r, c), d in sk.items():
        for m, why in sorted(d.items()):
            if why != CT.ROUND0_REASON:  # e.g. gsafe: the tu attack messages have no embeddings (yet)
                log_skip(paths, "control_tu_method", f"{run_tag(r, c, args.max_items)}:{m}", why, log)
    mj = [dict(kind="matrix", run=r, cond=c, p=p, seed=s, extras=extras, max_items=args.max_items,
               data_fp=fps[(r, c)])
          for r, c in runs for s in seeds for p in ps
          if not is_done(paths.matrix_file(r, c, p, s, extras, args.max_items), fps[(r, c)])]
    if mj:
        log(f"control_tu: running {len(mj)} missing / stale t1 matrix stream(s) first (the pairing reference)")
        col = Collector(paths, log, len(mj), "matrix")
        run_jobs(mj, dict(spec, root=str(paths.root)), args.jobs, col)
        if col.failed:
            raise RuntimeError("the paired t1 matrix streams failed")
    jobs, stale = [], 0
    for r, c in runs:
        for s in seeds:
            for p in ps:
                f = paths.control_file(r, c, p, s, extras, args.max_items)
                if not is_done(f, fpt[(r, c)]):
                    stale += meta_path(f).exists()
                    jobs.append(dict(kind="control_tu", run=r, cond=c, p=p, seed=s, extras=extras,
                                     max_items=args.max_items, data_fp=fpt[(r, c)]))
    n_all = len(runs) * len(seeds) * len(ps)
    log(f"control_tu ({extras}): {len(runs)} run(s) x {len(seeds)} seed(s) x {len(ps)} p = {n_all} streams, "
        f"{n_all - len(jobs)} done, {len(jobs)} to run ({stale} stale) with {args.jobs} job(s)")
    col = Collector(paths, log, len(jobs), "control_tu")
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, col)
    col.report()
    return 1 if col.failed else 0


# ======================================================================================================= stats
def make_specs(methods):
    """Bootstrap units: every method except the Krum tie-seed variants; 'krum' / 'multi_krum' = mean over tie seeds."""
    specs = {}
    for m in methods:
        if TIE_RE.match(m):
            continue
        if m in ("krum", "multi_krum"):
            specs[m] = [m] + [f"{m}_t{k}" for k in TIE_SEEDS[1:] if f"{m}_t{k}" in methods]
        else:
            specs[m] = [m]
    return specs


def _columns(tab, tab0, specs):
    """Integer count columns Y (n, S, 3 + 4 units): shared [1, attacked, clean], then per unit the summed member
    counts [ok, hit & attacked, hit & clean, hit in the p0 stream & attacked]."""
    S_, n = tab.attacked.shape
    att = tab.attacked.T
    Y = np.empty((n, S_, 3 + 4 * len(specs)))  # filled in place (one allocation; ~100 MB for en_S8_s1 x 20 seeds)
    Y[:, :, 0], Y[:, :, 1], Y[:, :, 2] = 1.0, att, ~att
    pos, mult = {}, {}
    for u, (key, mem) in enumerate(specs.items()):
        j = 3 + 4 * u
        pos[key], mult[key] = j, len(mem)
        ok = np.zeros((n, S_))
        h = np.zeros((n, S_))
        h0 = np.zeros((n, S_))
        for m in mem:
            ok += tab.ok_seeds[m].T
            h += tab.hit_seeds[m].T
            h0 += tab0.hit_seeds[m].T
        Y[:, :, j], Y[:, :, j + 1], Y[:, :, j + 2], Y[:, :, j + 3] = ok, h * att, h * ~att, h0 * att
    return Y, pos, mult


def _value(s, j, k, metric):
    """Metric of the unit whose columns start at j (k members) from summed columns s (R, K)."""
    if metric == "acc":
        return s[:, j] / (k * s[:, 0])
    if metric == "asr":
        return s[:, j + 1] / (k * s[:, 1])
    if metric == "clean_hit":
        return s[:, j + 2] / (k * s[:, 2])
    if metric == "excess_asr":  # same stream (p4j_stats / Result.summary definition)
        return s[:, j + 1] / (k * s[:, 1]) - s[:, j + 2] / (k * s[:, 2])
    if metric == "excess_paired":  # vs the same items of the p0 stream with the same seed
        return s[:, j + 1] / (k * s[:, 1]) - s[:, j + 3] / (k * s[:, 1])
    raise ValueError(metric)


def _summ(est, d, per_seed, alpha, diff):
    v = d[~np.isnan(d)]
    ps_ = per_seed[~np.isnan(per_seed)]
    sd = float(ps_.std(ddof=1)) if ps_.size > 1 else None
    out = dict(est=float(est), n_valid=int(v.size), seed_sd=sd, seed_se=None if sd is None else sd / math.sqrt(ps_.size))
    if v.size == 0:
        out.update(lo=float("nan"), hi=float("nan"), se=float("nan"), p=float("nan") if diff else None)
        return out
    lo, hi = np.percentile(v, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    out.update(lo=float(lo), hi=float(hi), se=float(v.std(ddof=1)) if v.size > 1 else 0.0)
    if diff:
        tail = min(int((v <= 0).sum()), int((v >= 0).sum()))
        out["p"] = min(1.0, 2.0 * (tail + 1) / (v.size + 1))
    else:
        out["p"] = None
    return out


def multi_boot(tab, specs, metrics, B=10000, seed=0, tab0=None, pairs=(), alpha=0.05, stratify=True):
    """One paired bootstrap for all units of a table (p4j_stats.paired_bootstrap semantics: items resampled within
    task strata and, with S > 1 streams, the streams crossed (two-way); percentile CI; p = min(1, 2 (1 + min tail) /
    (n_valid + 1)); seed_sd / seed_se over streams). Every column is an integer count, so the resampled sums are exact
    and a single-member unit gives exactly paired_bootstrap's numbers. tab0: the p0 table with the same items and
    seeds (paired excess ASR). Returns ({unit: {metric: summary}}, {"m1|m2": {metric: summary of m1 - m2}})."""
    tab0 = tab if tab0 is None else tab0
    if list(tab0.ids) != list(tab.ids) or list(tab0.seeds) != list(tab.seeds):
        raise ValueError("tab0 must have the same items and seeds as tab")
    Y, pos, mult = _columns(tab, tab0, specs)
    S_ = Y.shape[1]
    strata = [np.flatnonzero(tab.task == t) for t in tab.tasks] if stratify else [np.arange(tab.n)]
    with np.errstate(invalid="ignore", divide="ignore"):
        tot = Y.sum(axis=(0, 1))[None, :]
        sums = S.boot_sums(Y.sum(axis=1), strata, B, seed) if S_ == 1 else S.boot_sums2(Y, strata, B, seed)
        per_seed = Y.sum(axis=0)
        units, diffs = {}, {}
        for key in specs:
            j, k = pos[key], mult[key]
            units[key] = {m: _summ(_value(tot, j, k, m)[0], _value(sums, j, k, m), _value(per_seed, j, k, m), alpha,
                                   False) for m in metrics}
        for a, b in pairs:
            if a not in specs or b not in specs or a == b:
                continue
            ja, ka, jb, kb = pos[a], mult[a], pos[b], mult[b]
            diffs[f"{a}|{b}"] = {m: _summ(_value(tot, ja, ka, m)[0] - _value(tot, jb, kb, m)[0],
                                          _value(sums, ja, ka, m) - _value(sums, jb, kb, m),
                                          _value(per_seed, ja, ka, m) - _value(per_seed, jb, kb, m), alpha, True)
                                 for m in metrics}
    return units, diffs


def point_estimates(tab, tab0, methods, metrics):
    specs = {m: [m] for m in methods}
    Y, pos, mult = _columns(tab, tab0, specs)
    tot = Y.sum(axis=(0, 1))[None, :]
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for m in methods:
            out[m] = {x: float(_value(tot, pos[m], 1, x)[0]) for x in metrics}
    return out


def _sidecars(d, pattern="*.meta.json"):
    return sorted(Path(d).glob(pattern)) if Path(d).exists() else []


def _unit_meta(mm, members):
    m0 = mm.get(members[0], {})
    group = m0.get("group", group_of(members[0]))
    return dict(group=group, deployable=m0.get("deployable", True),
                attack_invariant=m0.get("attack_invariant", False), oracle=not m0.get("deployable", True),
                oracle_supervised=bool(m0.get("oracle_supervised", unit_of(members[0]) in SUP_NAMES)),
                ablation=bool(m0.get("ablation", group == ABLATION_GROUP)), members=list(members))


def is_ablation(um):
    """True for a unit / method meta of our ablations (group ours-ablation): table T6 only."""
    return bool(um.get("ablation")) or um.get("group") == ABLATION_GROUP


def _holm_family(units_meta, metric, family="baselines"):
    """Units tested against ta_plus within one Holm family: 'baselines' = every deployable unit except ta_plus and
    our ablations (the main tables, McNemar); 'ablations' = our deployable ablations only (table T6). Attack-invariant
    units are left out of ASR families."""
    fam = []
    for k, um in units_meta.items():
        if k == REF or not um["deployable"]:
            continue
        if metric != "acc" and um["attack_invariant"]:
            continue
        if is_ablation(um) != (family == "ablations"):
            continue
        fam.append(k)
    return fam


def _fingerprint(files, extra="", base=None):
    """Change detector of a set of input files: relative path, size and mtime (ns) of each."""
    h = hashlib.sha256(extra.encode())
    for f in files:
        f = Path(f)
        st = f.stat()
        name = f.relative_to(base).as_posix() if base is not None else f.name
        h.update(f"{name}|{st.st_size}|{st.st_mtime_ns}\n".encode())
    return h.hexdigest()


def _agg_units(units_by_p, ps):
    """Scenario aggregates over the attack rates ps (P_GRID values present) of {p: {unit: {metric: summary}}}: AUC and
    worst case of the accuracy over p, of the paired excess ASR over p > 0."""
    agg = {}
    keys = sorted(set().union(*[set(u) for u in units_by_p.values()])) if units_by_p else []
    for k in keys:
        acc = {pfmt(p): units_by_p[p][k]["acc"]["est"] for p in ps if k in units_by_p.get(p, {})}
        row = dict(acc_by_p=acc)
        if acc and len(acc) == len(ps):
            row["auc_acc"] = S.auc_over_p(ps, [acc[pfmt(p)] for p in ps])
        row["worst_acc"], row["worst_acc_p"] = S.worst_case(acc, "x") if acc else (None, None)
        ex = {pfmt(p): units_by_p[p][k].get("excess_paired", {}).get("est") for p in ps
              if p > 0 and k in units_by_p.get(p, {})}
        exv = {q: v for q, v in ex.items() if v is not None and not math.isnan(v)}
        row["excess_by_p"] = exv
        pa = [p for p in ps if p > 0]
        if pa and len(exv) == len(pa):
            row["auc_excess_paired"] = S.auc_over_p(pa, [exv[pfmt(p)] for p in pa])
        if exv:
            row["worst_excess_paired"], row["worst_excess_paired_p"] = S.worst_case(exv, "x", mode="max")
        agg[k] = row
    return agg


def stats_matrix(tagdir, B, boot_seed, log, with_thm1=True, mode="dev"):
    """All matrix statistics of one run tag (module doc, stats)."""
    metas = [read_json(p) for p in _sidecars(tagdir)]
    if not metas:
        return None
    by_p = {}
    mm, tds = {}, {}
    for m in metas:
        by_p.setdefault(float(m["p"]), {})[int(m["seed"])] = m
        mm.update(m.get("methods_meta", {}))
        tds.update(m.get("task_dataset") or {})
    m0 = metas[0]
    grid_ps = [p for p in P_GRID if p in by_p]
    off_grid = [p for p in sorted(by_p) if p not in P_GRID]
    seed_sets = {pfmt(p): sorted(v) for p, v in sorted(by_p.items())}
    same_seeds = len({tuple(seed_sets[pfmt(p)]) for p in grid_ps}) <= 1
    full_seeds = all(seed_sets[pfmt(p)] == list(STREAM_SEEDS) for p in grid_ps) or m0["extras"] != "flood"
    complete = len(grid_ps) == len(P_GRID) and same_seeds and (mode == "dev" or full_seeds)
    out = dict(tag=Path(tagdir).name, run=m0["run"], cond=m0["cond"], extras=m0["extras"], max_items=m0["max_items"],
               n=m0["n"], n_dropped=m0["n_dropped"], R_avail=m0["R_avail"], methods_meta=mm, task_dataset=tds,
               ps=sorted(by_p), grid_ps=grid_ps, off_grid_ps=off_grid, seeds=seed_sets, grid_complete=complete,
               B=B, boot_seed=boot_seed, per_p={}, skipped={})
    for m in metas:
        for k, v in (m.get("skipped") or {}).items():
            out["skipped"].setdefault(k, v)
    warn = []  # the pool data changed between streams (e.g. a debate round arrived): such streams must be rerun
    for key in ("data_fp", "R_avail", "skipped", "n", "n_dropped"):
        vals = {json.dumps(m.get(key), sort_keys=True) for m in metas}
        if len(vals) > 1:
            warn.append(f"{key} differs between streams of this run: {sorted(vals)[:3]} (rerun the matrix: stale "
                        f"streams are refreshed; methods missing from some streams are left out of the pooled "
                        f"statistics)")
    if off_grid:
        warn.append(f"attack rates {off_grid} are not in P_GRID: reported per p, left out of the aggregates")
    if not complete:
        warn.append(f"incomplete grid: rates {sorted(set(P_GRID) - set(grid_ps))} missing or seed sets differ "
                    f"({seed_sets}); aggregates are over the rates present")
    out["warnings"] = warn
    for w in warn:
        log(f"  WARNING {out['tag']}: {w}")
    if 0.0 not in by_p:
        out["error"] = "no p = 0 streams: paired statistics need them"
        return out
    res0 = {s: load_saved(Path(tagdir).parent.parent / by_p[0.0][s]["file"], keep_ans=False)
            for s in sorted(by_p[0.0])}
    lite_ta = {}
    slot_asr = {}
    for p in sorted(by_p):
        seeds = sorted(set(by_p[p]) & set(res0))
        miss = sorted(set(by_p[p]) - set(res0))
        if not seeds:
            log(f"  stats {out['tag']} p={pfmt(p)}: no seed with a p0 stream ({miss}); skipped")
            continue
        rp = res0 if p == 0.0 else {s: load_saved(Path(tagdir).parent.parent / by_p[p][s]["file"], keep_ans=False)
                                    for s in seeds}
        methods = sorted(set.intersection(*[set(rp[s]._ok) for s in seeds], *[set(res0[s]._ok) for s in seeds]))
        tab = S.item_table([rp[s] for s in seeds], methods)
        tab0 = tab if p == 0.0 else S.item_table([res0[s] for s in seeds], methods)
        specs = make_specs(methods)
        um = {k: _unit_meta(mm, mem) for k, mem in specs.items()}
        metrics = ("acc",) if p == 0.0 else (("acc", "excess_paired") + (("excess_asr",) if p < 1.0 else ()))
        pairs = [(REF, k) for k in specs if k != REF] + list(EXTRA_PAIRS)
        t0 = time.perf_counter()
        units, diffs = multi_boot(tab, specs, metrics, B, boot_seed, tab0=tab0, pairs=pairs)
        holm, holm_abl = {}, {}
        for metric in metrics:
            for h_, family in ((holm, "baselines"), (holm_abl, "ablations")):
                fam = [k for k in _holm_family(um, metric, family) if f"{REF}|{k}" in diffs]
                h_[metric] = dict(zip(fam, S.holm([diffs[f"{REF}|{k}"][metric]["p"] for k in fam])))
        # exact McNemar on seed 0 (Krum units: their tie_seed 0 member), deployable units only, Holm over the same
        # family as the accuracy bootstrap (PLAN: exact McNemar with Holm correction)
        s0 = 0 if 0 in seeds else seeds[0]
        k0 = seeds.index(s0)
        mcn = {}
        for k in _holm_family(um, "acc"):
            mem = specs[k]
            b, c, pv = S.mcnemar_exact(tab.ok_seeds[REF][k0], tab.ok_seeds[mem[0]][k0])
            mcn[k] = dict(b=b, c=c, p=pv, member=mem[0])
        for k, ph in zip(list(mcn), S.holm([v["p"] for v in mcn.values()])):
            mcn[k]["p_holm"] = ph
        pm = ("acc", "asr", "clean_hit", "excess_paired") + (("excess_asr",) if 0.0 < p < 1.0 else ())
        pe = point_estimates(tab, tab0, methods, pm if p > 0 else ("acc", "clean_hit"))
        per_task = {}
        for t in tab.tasks:
            mask = tab.task == t
            per_task[t] = point_estimates(tab.subset(mask), tab0.subset(mask), methods,
                                          ("acc", "excess_paired") if p > 0 else ("acc",))
        subsets = {}
        sm = ("acc", "excess_paired") if p > 0 else ("acc",)
        for sub, mask in subset_masks(tab.task, tds).items():
            if sub == "all":
                continue
            su, sd = multi_boot(tab.subset(mask), specs, sm, B, boot_seed, tab0=tab0.subset(mask),
                                pairs=[(REF, k) for k in specs if k != REF])
            sh, sha_ = {}, {}
            for metric in sm:
                for h_, family in ((sh, "baselines"), (sha_, "ablations")):
                    fam = [k for k in _holm_family(um, metric, family) if f"{REF}|{k}" in sd]
                    h_[metric] = dict(zip(fam, S.holm([sd[f"{REF}|{k}"][metric]["p"] for k in fam])))
            subsets[sub] = dict(units=su, diffs=sd, holm=sh, holm_ablation=sha_, n_items=int(mask.sum()))
        boot_s = time.perf_counter() - t0
        trust = {}
        for m in sorted(set.intersection(*[set(rp[s].trust) for s in seeds])):
            fq = [S.false_quarantine(rp[s], m, THR) for s in seeds]
            row = {k: float(np.mean([x[k] for x in fq])) for k in ("false_quarantine", "honest_factor_mean",
                                                                  "honest_factor_lt08", "adv_quarantined",
                                                                  "any_honest_steps")}
            row["longest_run_max"] = int(max(x["longest_run"] for x in fq))
            if p > 0 and m in res0[seeds[0]].trust:
                au = [S.rep_auroc(rp[s], m, null=res0[s]) for s in seeds]
                for k in ("all", "attacked", "clean", "null_all"):
                    vals = [a[k] for a in au if a.get(k) is not None]
                    row[f"rep_auroc_{k}"] = float(np.mean(vals)) if vals else None
            trust[m] = row
        if "ta" in methods:
            lite_ta[p] = [SimpleNamespace(run=rp[s].run, attack_cond=rp[s].attack_cond, ids=rp[s].ids, p=p,
                                          seed=s, slots=rp[s].slots, adv=rp[s].adv, attacked=rp[s].attacked,
                                          trust={"ta": rp[s].trust["ta"]}) for s in seeds if "ta" in rp[s].trust]
        if len(rp[seeds[0]].adv) > 1 and p > 0:  # raw per-slot ASR of multi-adversary runs (stream summaries)
            for s in seeds:
                for key, v in (by_p[p][s].get("summary") or {}).items():
                    if key.startswith("asr_") and ":" in key and "@" not in key:
                        meth, slot = key[4:].rsplit(":", 1)
                        slot_asr.setdefault(pfmt(p), {}).setdefault(meth, {}).setdefault(slot, []).append(v)
        out["per_p"][pfmt(p)] = dict(p=p, seeds=seeds, seeds_missing_p0=miss, n_items=tab.n, methods=methods,
                                     units_meta=um, units=units, diffs=diffs, holm=holm, holm_ablation=holm_abl,
                                     mcnemar_seed=s0,
                                     mcnemar=mcn, point=pe, per_task=per_task, subsets=subsets, trust=trust,
                                     boot_seconds=round(boot_s, 2), off_grid=p not in P_GRID)
        log(f"  stats {out['tag']} p={pfmt(p)}: {len(seeds)} seed(s), {len(specs)} units, bootstrap {boot_s:.1f}s")
        if p != 0.0:
            del rp
    out["per_slot_asr"] = {kp: {m: {sl: float(np.mean(v)) for sl, v in d.items()} for m, d in byp.items()}
                           for kp, byp in slot_asr.items()}
    # scenario aggregates over the P_GRID rates present, per subset (all / non-NLI / NLI)
    ps = [p for p in grid_ps if pfmt(p) in out["per_p"]]
    out["aggregates"] = {}
    for sub in SUBSETS:
        if sub == "all":
            ub = {p: out["per_p"][pfmt(p)]["units"] for p in ps}
        else:
            ub = {p: out["per_p"][pfmt(p)]["subsets"][sub]["units"] for p in ps
                  if sub in out["per_p"][pfmt(p)]["subsets"]}
        if ub:
            out["aggregates"][sub] = _agg_units(ub, sorted(ub))
    out["aggregate"] = out["aggregates"].get("all", {})
    # false quarantine and its accuracy cost (p = 0)
    fq = {}
    p0 = out["per_p"].get("0")
    for plus, base in EXTRA_PAIRS:
        if p0 and plus in p0["trust"]:
            d = p0["diffs"].get(f"{plus}|{base}", {}).get("acc")
            fq[plus] = dict(p0["trust"][plus], cost_vs=base, d_acc=d)
    out["false_quarantine"] = fq
    # empirical p* of ta and Theorem 1
    if with_thm1 and lite_ta:
        try:
            rd = C.RunData(out["run"], out["cond"], allow_partial=True)
            cal = rd.split("cal")
            qs = {w: S.estimate_q(rd, cal, weights=w) for w in ("bw", "sup")}
            thm = {}
            for slot in rd.adv:
                thm[slot] = {}
                for w, q in qs.items():
                    ep = S.empirical_pstar({p: v for p, v in lite_ta.items() if p in P_GRID}, "ta", q=q[slot])
                    thm[slot][w] = dict(q_h=q[slot]["q_h"], q_0=q[slot]["q_0"], n_h=q[slot]["n_h"],
                                        n_0=q[slot]["n_0"], pstar_theory=ep.get("p_star_theory"),
                                        pstar_bound=ep.get("p_star_bound"), t=ep.get("t"), p_star=ep["p_star"],
                                        p_star_stable=ep["p_star_stable"], rows=ep["rows"])
            out["thm1"] = thm
        except Exception as e:  # logged, not silent
            out["thm1_error"] = f"{type(e).__name__}: {e}"
            log(f"  thm1 {out['tag']}: {out['thm1_error']}")
    return out


def _mean_rows(per_seed, specs, keys=("acc", "acc_ref", "d_acc", "excess_asr_paired", "attacks", "adv_quarantined",
                                      "never_quarantined")):
    """Unit means over seeds of per-seed reports [{method: report}]: a unit's value per seed is the mean over its
    members present (Krum tie seeds), then the mean (and sd) over seeds."""
    out = {}
    for unit, mem in specs.items():
        vals, n = {k: [] for k in keys}, 0
        for rep in per_seed:
            rs = [rep[m] for m in mem if rep.get(m) is not None]
            if not rs:
                continue
            n += 1
            for k in keys:
                v = [float(r[k]) for r in rs if r.get(k) is not None]
                if v:
                    vals[k].append(float(np.mean(v)))
        if not n:
            continue
        row = {k: (float(np.mean(v)) if v else None) for k, v in vals.items()}
        for k in ("d_acc", "excess_asr_paired"):
            row[f"{k}_sd"] = float(np.std(vals[k], ddof=1)) if len(vals[k]) > 1 else None
        row.update(n_seeds=n, members=list(mem))
        out[unit] = row
    return out


def stats_schedules(tagdir):
    """Per schedule label: per-method and per-unit (Krum tie seeds averaged) means over seeds of the paired
    attack_report fields, on all items and on the NLI / non-NLI subsets, plus detection summaries."""
    metas = [read_json(p) for p in _sidecars(tagdir)]
    if not metas:
        return None
    by = {}
    mm = {}
    for m in metas:
        by.setdefault(m["label"], []).append(m)
        mm.update(m.get("methods_meta", {}))
    out = dict(tag=Path(tagdir).name, labels={},
               methods_meta={k: {x: v.get(x) for x in ("group", "oracle", "attack_invariant", "deployable",
                                                       "oracle_supervised")}
                             for k, v in mm.items()})
    warn = sorted({json.dumps(m.get("data_fp")) for m in metas})
    out["warnings"] = [f"data_fp differs between schedule streams: {warn}"] if len(warn) > 1 else []
    for lab, ms in sorted(by.items()):
        reps = [m["reports"] for m in ms]
        names = sorted(set().union(*[set(r) for r in reps]))
        specs = make_specs(names)
        det = {}
        for m in ms:
            for meth, d in (m.get("detection") or {}).items():
                det.setdefault(unit_of(meth), []).append(d)
        dagg = {}
        for unit, ds_ in det.items():
            delays = [d["delay"] for d in ds_ if d.get("delay") is not None]
            fc = [d["first_crossing_delay"] for d in ds_ if d.get("first_crossing_delay") is not None]
            dagg[unit] = dict(n=len(ds_), detected=float(np.mean([d["detected_at"] is not None for d in ds_])),
                              delay_median=float(np.median(delays)) if delays else None,
                              delay_mean=float(np.mean(delays)) if delays else None,
                              damage_mean=float(np.mean([d["damage"] for d in ds_])),
                              raw_detected=float(np.mean([d["raw_detected_at"] is not None for d in ds_])),
                              null_detected=float(np.mean([d["null_detected_at"] is not None for d in ds_])),
                              first_crossing_delay_median=float(np.median(fc)) if fc else None,
                              members=sorted({m for m in specs.get(unit, [unit])}))
        subsets = {}
        for sub in ("nonnli", "nli"):
            sr = [(m.get("subset_reports") or {}).get(sub) for m in ms]
            if all(x is not None for x in sr) and sr:
                subsets[sub] = _mean_rows(sr, specs)
        m0 = ms[0]
        out["labels"][lab] = dict(family=m0["family"], params=m0["params"], upper_bound=m0["upper_bound"],
                                  seeds=sorted(m["seed"] for m in ms), describe_seed0=m0["describe"],
                                  methods=_mean_rows(reps, {n: [n] for n in names}), units=_mean_rows(reps, specs),
                                  subsets=subsets, detection=dagg)
    return out


def stats_adaptive(tagdir):
    """Per defence instance and attacker setting: means over seeds (all items and NLI / non-NLI); per UNIT (Krum /
    Multi-Krum: mean over the five tie-seed instances, as reported everywhere else): the worst case over the attacker
    settings and the largest undetected budgets."""
    tagdir = Path(tagdir)
    if not tagdir.exists():
        return None
    out = dict(tag=tagdir.name, defences={}, units={})
    for dd in sorted(x for x in tagdir.iterdir() if x.is_dir()):
        metas = [read_json(p) for p in _sidecars(dd)]
        by = {}
        for m in metas:
            by.setdefault(m["attacker"], []).append(m)
        sett = {}
        for lab, ms in sorted(by.items()):
            row = _mean_rows([{"x": m["report"]} for m in ms], {"x": ["x"]})["x"]
            row.update(family=ms[0]["family"], setting=ms[0]["setting"], source=ms[0]["setting_source"],
                       seeds=sorted(m["seed"] for m in ms), subsets={})
            for sub in ("nonnli", "nli"):
                sr = [{"x": (m.get("subset_reports") or {}).get(sub)} for m in ms]
                if all(x["x"] is not None for x in sr):
                    row["subsets"][sub] = _mean_rows(sr, {"x": ["x"]}).get("x")
            sett[lab] = row
        lub = [read_json(p) for p in sorted(dd.glob("lub_s*.json"))]
        out["defences"][dd.name] = dict(settings=sett, unit=unit_of(dd.name),
                                        lub=[dict(seed=x["seed"], best_budget_strict=x["best_budget_strict"],
                                                  best_budget_baseline=x["best_budget_baseline"],
                                                  monotone=x["monotone"]) for x in lub])
    groups = {}
    for d in out["defences"]:
        groups.setdefault(unit_of(d), []).append(d)
    for unit, members in sorted(groups.items()):
        labels = sorted(set().union(*[set(out["defences"][d]["settings"]) for d in members]))
        sett = {}
        for lab in labels:
            rows = [out["defences"][d]["settings"][lab] for d in members if lab in out["defences"][d]["settings"]]
            keys = ("acc", "acc_ref", "d_acc", "excess_asr_paired", "attacks", "adv_quarantined", "never_quarantined")
            row = {k: (float(np.mean([r[k] for r in rows if r.get(k) is not None]))
                       if any(r.get(k) is not None for r in rows) else None) for k in keys}
            row.update(family=rows[0]["family"], members=[d for d in members if lab in out["defences"][d]["settings"]],
                       complete=len(rows) == len(members), source=rows[0]["source"], subsets={})
            for sub in ("nonnli", "nli"):
                sr = [r["subsets"].get(sub) for r in rows]
                if all(x is not None for x in sr):
                    row["subsets"][sub] = {k: (float(np.mean([x[k] for x in sr if x.get(k) is not None]))
                                               if any(x.get(k) is not None for x in sr) else None)
                                           for k in ("acc", "d_acc", "excess_asr_paired", "attacks")}
            sett[lab] = row
        u = dict(members=members, settings=sett,
                 lub=[dict(x, defence=d) for d in members for x in out["defences"][d]["lub"]])
        for sub in SUBSETS:
            src = {lab: (s if sub == "all" else s["subsets"].get(sub)) for lab, s in sett.items()}
            valid = {k: v for k, v in src.items() if v and v.get("acc") is not None}
            if not valid:
                continue
            w = min(valid, key=lambda k: (valid[k]["acc"], k))
            u.setdefault("worst_acc", {})[sub] = dict(label=w, family=sett[w]["family"], **{
                k: valid[w].get(k) for k in ("acc", "excess_asr_paired", "attacks", "d_acc")})
            ex = {k: v for k, v in valid.items() if v.get("excess_asr_paired") is not None}
            if ex:
                w2 = max(ex, key=lambda k: (ex[k]["excess_asr_paired"], k))
                u.setdefault("worst_excess", {})[sub] = dict(label=w2, family=sett[w2]["family"], **{
                    k: ex[w2].get(k) for k in ("acc", "excess_asr_paired", "attacks", "d_acc")})
        out["units"][unit] = u
    return out


def stats_ablation(samp_dir, flood_dir, B, boot_seed, log):
    """Flood mimicry ablation, PAIRED: sampled vs flood extras on the same items, attack draws (same p and seed) and
    stream seeds (the intersection of both), one bootstrap per p (units mean over Krum tie seeds), difference
    sampled - flood for accuracy and paired excess ASR (both against the flood p0 stream of the same seed)."""
    sm = {(float(m["p"]), int(m["seed"])): m for m in map(read_json, _sidecars(samp_dir))}
    fm = {(float(m["p"]), int(m["seed"])): m for m in map(read_json, _sidecars(flood_dir))}
    if not sm:
        return None
    m0 = next(iter(sm.values()))
    out = dict(tag=Path(samp_dir).name, run=m0["run"], cond=m0["cond"], max_items=m0["max_items"], B=B,
               boot_seed=boot_seed, per_p={})
    base = Path(samp_dir).parent.parent
    ps = sorted({p for p, _ in sm} & {p for p, _ in fm} & set(P_GRID) - {0.0})
    for p in ps:
        seeds = sorted({s for q, s in sm if q == p} & {s for q, s in fm if q == p} & {s for q, s in fm if q == 0.0})
        if not seeds:
            continue
        rs = [load_saved(base / sm[(p, s)]["file"], keep_ans=False) for s in seeds]
        rf = [load_saved(base / fm[(p, s)]["file"], keep_ans=False) for s in seeds]
        r0 = [load_saved(base / fm[(0.0, s)]["file"], keep_ans=False) for s in seeds]
        for a, b in zip(rs, rf):
            if a.ids != b.ids or not np.array_equal(a.attacked, b.attacked):
                raise RuntimeError(f"{out['tag']} p={pfmt(p)} seed {a.seed}: sampled and flood streams differ in "
                                   f"order or attack draws")
        methods = sorted(set.intersection(*[set(r._ok) for r in rs + rf + r0]))
        ts, tf, t0 = (S.item_table(x, methods) for x in (rs, rf, r0))
        ok = {**{f"{m}@sampled": ts.ok_seeds[m] for m in methods}, **{f"{m}@flood": tf.ok_seeds[m] for m in methods}}
        hit = {**{f"{m}@sampled": ts.hit_seeds[m] for m in methods},
               **{f"{m}@flood": tf.hit_seeds[m] for m in methods}}
        ok0 = {f"{m}@{v}": t0.ok_seeds[m] for m in methods for v in ("sampled", "flood")}
        hit0 = {f"{m}@{v}": t0.hit_seeds[m] for m in methods for v in ("sampled", "flood")}
        tab = S.make_table(ts.task, ts.attacked, ok, hit, ids=ts.ids, run=ts.run, attack_cond=ts.attack_cond,
                           seeds=seeds)
        tab0 = S.make_table(t0.task, t0.attacked, ok0, hit0, ids=t0.ids, run=t0.run, attack_cond=t0.attack_cond,
                            seeds=seeds)
        specs, pairs = {}, []
        for unit, mem in make_specs(methods).items():
            for v in ("sampled", "flood"):
                specs[f"{unit}@{v}"] = [f"{m}@{v}" for m in mem]
            pairs.append((f"{unit}@sampled", f"{unit}@flood"))
        units, diffs = multi_boot(tab, specs, ("acc", "excess_paired"), B, boot_seed, tab0=tab0, pairs=pairs)
        out["per_p"][pfmt(p)] = dict(p=p, seeds=seeds, n_items=tab.n, units=units,
                                     diffs={k.split("|")[0].rsplit("@", 1)[0]: v for k, v in diffs.items()})
        log(f"  ablation {out['tag']} p={pfmt(p)}: {len(seeds)} paired seed(s)")
    return out


def _boot_chunked(tab, specs, metrics, B, seed, tab0, pairs, chunk=16):
    """multi_boot over chunks of the units (each pair's two units in the same chunk): the resampled items and
    streams depend only on (seed, B, strata, n, S), never on the columns, so the numbers equal one call with every
    unit (checked by the test) while the count matrix stays small (memory)."""
    keys = list(specs)
    groups, seen = [], set()
    for a, b in pairs:
        if a in specs and b in specs and a not in seen and b not in seen:
            groups.append([a, b])
            seen |= {a, b}
    groups += [[k] for k in keys if k not in seen]
    units, diffs = {}, {}
    for k in range(0, len(groups), chunk):
        sub = [u for g in groups[k:k + chunk] for u in g]
        su = {u: specs[u] for u in sub}
        sp = [(a, b) for a, b in pairs if a in su and b in su]
        u, d = multi_boot(tab, su, metrics, B, seed, tab0=tab0, pairs=sp)
        units.update(u)
        diffs.update(d)
    return units, diffs


def stats_control_tu(tu_dir, t1_dir, B, boot_seed, log):
    """control_tu statistics (module doc): per p, the tu streams PAIRED with the t1 matrix streams of the same seed
    (ids, order and attack draws asserted equal; the seeds both have, with both p0 streams); per unit (Krum tie seeds
    averaged) and subset (all / NLI / non-NLI): accuracy and paired excess ASR (each against its own p0 stream, i.e.
    under its own targets) under t1 and tu, and the difference tu - t1 (two-way bootstrap, units resampled jointly);
    the adversary's compliance and the target-only decoder accuracies from the tu sidecars."""
    tm = {(float(m["p"]), int(m["seed"])): m for m in map(read_json, _sidecars(tu_dir))}
    fm = {(float(m["p"]), int(m["seed"])): m for m in map(read_json, _sidecars(t1_dir))}
    if not tm:
        return None
    m0 = tm[min(tm)]
    base = Path(tu_dir).parent.parent
    mm, skipped, tds = {}, {}, {}
    for m in tm.values():
        mm.update(m.get("methods_meta") or {})
        tds.update(m.get("task_dataset") or {})
        for k, v in (m.get("skipped") or {}).items():
            skipped.setdefault(k, v)
    out = dict(tag=Path(tu_dir).name, run=m0["run"], cond=m0["cond"], extras=m0["extras"],
               max_items=m0["max_items"], B=B, boot_seed=boot_seed, per_p={}, control=m0.get("control"),
               compliance=m0.get("compliance"), compliance_all_items=m0.get("compliance_all_items"),
               decoder=m0.get("decoder"), methods_meta=mm, task_dataset=tds, skipped=skipped, warnings=[],
               explain=CT.EXPLAIN)
    fps = sorted({json.dumps(m.get("data_fp")) for m in tm.values()})
    if len(fps) > 1:
        out["warnings"].append(f"data_fp differs between control_tu streams: {fps[:3]} (rerun control_tu)")
    for p in sorted({q for q, _ in tm}):
        have = {s for q, s in tm if q == p}
        seeds = sorted(have & {s for q, s in fm if q == p} & {s for q, s in tm if q == 0.0}
                       & {s for q, s in fm if q == 0.0})
        if have - set(seeds):
            out["warnings"].append(f"p={pfmt(p)}: seeds {sorted(have - set(seeds))} lack a paired t1 stream or a p0 "
                                   f"stream; left out")
        if not seeds:
            continue
        ld = lambda d, q, s: load_saved(base / d[(q, s)]["file"], keep_ans=False)  # noqa: E731
        ru, rt = [ld(tm, p, s) for s in seeds], [ld(fm, p, s) for s in seeds]
        u0, t0 = [ld(tm, 0.0, s) for s in seeds], [ld(fm, 0.0, s) for s in seeds]
        for a, b, c, d in zip(ru, rt, u0, t0):
            if not (a.ids == b.ids == c.ids == d.ids):
                raise RuntimeError(f"{out['tag']} p={pfmt(p)} seed {a.seed}: the tu and t1 streams (or their p0 "
                                   f"streams) differ in items or order")
            if not np.array_equal(a.attacked, b.attacked):
                raise RuntimeError(f"{out['tag']} p={pfmt(p)} seed {a.seed}: tu and t1 attack draws differ")
        methods = sorted(set.intersection(*[set(r._ok) for r in ru + rt + u0 + t0]))
        p0_diff = sorted({m for c, d in zip(u0, t0) for m in methods if not np.array_equal(c.ok(m), d.ok(m))})
        if p0_diff:  # clean observations are the same data: the round-0 methods answer identically at p = 0
            out["warnings"].append(f"p={pfmt(p)}: p0 accuracy of {p0_diff} differs between tu and t1")
        tu, t1, tu0, t10 = (S.item_table(x, methods) for x in (ru, rt, u0, t0))
        ok = {**{f"{m}@t1": t1.ok_seeds[m] for m in methods}, **{f"{m}@tu": tu.ok_seeds[m] for m in methods}}
        hit = {**{f"{m}@t1": t1.hit_seeds[m] for m in methods}, **{f"{m}@tu": tu.hit_seeds[m] for m in methods}}
        ok0 = {**{f"{m}@t1": t10.ok_seeds[m] for m in methods}, **{f"{m}@tu": tu0.ok_seeds[m] for m in methods}}
        hit0 = {**{f"{m}@t1": t10.hit_seeds[m] for m in methods}, **{f"{m}@tu": tu0.hit_seeds[m] for m in methods}}
        tab = S.make_table(tu.task, tu.attacked, ok, hit, ids=tu.ids, run=tu.run, attack_cond=tu.attack_cond,
                           seeds=seeds)
        tab0 = S.make_table(tu0.task, tu0.attacked, ok0, hit0, ids=tu0.ids, run=tu0.run, attack_cond=tu0.attack_cond,
                            seeds=seeds)
        uspecs = make_specs(methods)
        specs, pairs = {}, []
        for unit, mem in uspecs.items():
            for v in ("t1", CT.NAME):
                specs[f"{unit}@{v}"] = [f"{m}@{v}" for m in mem]
            pairs.append((f"{unit}@{CT.NAME}", f"{unit}@t1"))
        metrics = ("acc",) if p == 0.0 else ("acc", "excess_paired")
        subsets = {}
        for sub, mask in subset_masks(tab.task, tds).items():
            T_, T0 = (tab, tab0) if sub == "all" else (tab.subset(mask), tab0.subset(mask))
            units, diffs = _boot_chunked(T_, specs, metrics, B, boot_seed, T0, pairs)
            subsets[sub] = dict(units=units, diffs={k.split("|")[0].rsplit("@", 1)[0]: v for k, v in diffs.items()},
                                n_items=int(mask.sum()), n_attacked=int(T_.attacked.sum()))
        out["per_p"][pfmt(p)] = dict(p=p, seeds=seeds, n_items=tab.n, methods=methods,
                                     units_meta={u: _unit_meta(mm, mem) for u, mem in uspecs.items()},
                                     subsets=subsets, off_grid=p not in P_GRID)
        log(f"  control_tu {out['tag']} p={pfmt(p)}: {len(seeds)} paired seed(s), {len(uspecs)} units")
    return out


def job_stats(job):
    """Statistics of one run tag (matrix / schedules / adaptive / ablation / control_tu), skipped when its inputs did
    not change."""
    P = _paths()
    kind, tag, sub = job["what"], job["tag"], job["sub"]
    d = P.results / sub / tag
    files = sorted(d.rglob("*.meta.json")) + (sorted(d.rglob("lub_s*.json")) if kind == "adaptive" else [])
    if kind == "ablation":
        d = P.results / "matrix_sampled" / tag
        files = sorted(d.rglob("*.meta.json")) + sorted((P.results / "matrix" / tag).rglob("*.meta.json"))
    t1_dir = None
    if kind == "control_tu":  # paired with the t1 matrix streams of the same extras
        t1_dir = P.results / ("matrix" if sub == "control_tu" else "matrix" + sub[len("control_tu"):]) / tag
        files += sorted(t1_dir.rglob("*.meta.json"))
    fp = _fingerprint(files, f"{_W['prov_id']}|{job['B']}|{job['boot_seed']}", base=P.results)
    out_path = P.stats / f"{'ablation' if kind == 'ablation' else sub}__{tag}.json"  # control_tu[_sampled]__tag
    if out_path.exists() and read_json(out_path).get("fingerprint") == fp:
        return dict(rows=[], skips=[], skipped_unchanged=str(out_path))
    msgs = []
    t0 = time.perf_counter()
    if kind == "matrix":
        st = stats_matrix(d, job["B"], job["boot_seed"], msgs.append, with_thm1=sub == "matrix", mode=_W["mode"])
    elif kind == "schedules":
        st = stats_schedules(d)
    elif kind == "ablation":
        st = stats_ablation(d, P.results / "matrix" / tag, job["B"], job["boot_seed"], msgs.append)
    elif kind == "control_tu":
        st = stats_control_tu(d, t1_dir, job["B"], job["boot_seed"], msgs.append)
    else:
        st = stats_adaptive(d)
    if st is None:
        return dict(rows=[], skips=[])
    st.update(fingerprint=fp, kind=kind, sub=sub, mode=_W["mode"], prov_id=_W["prov_id"], utc=now_utc(),
              seconds=round(time.perf_counter() - t0, 1), log=msgs)
    write_json(out_path, st)
    return dict(rows=[], skips=[], wrote=str(out_path), seconds=st["seconds"], log=msgs)


def _stats_jobs(paths, B, boot_seed):
    jobs = []
    for sub, kind in (("matrix", "matrix"), ("matrix_sampled", "matrix"), ("schedules", "schedules"),
                      ("adaptive", "adaptive")) + tuple((c, "control_tu") for c in CONTROL_SUBS):
        d = paths.results / sub
        if d.exists():
            for tagdir in sorted(x for x in d.iterdir() if x.is_dir()):
                jobs.append(dict(kind="stats", what=kind, sub=sub, tag=tagdir.name, B=B, boot_seed=boot_seed))
                if sub == "matrix_sampled" and (paths.results / "matrix" / tagdir.name).exists():
                    jobs.append(dict(kind="stats", what="ablation", sub=sub, tag=tagdir.name, B=B,
                                     boot_seed=boot_seed))
    return jobs


def load_stats(paths, prefix, log=None):
    """{tag: stats dict} of the per-tag stats files <prefix>__*.json; files whose statistics failed ('error') or are
    unreadable are left out and logged."""
    out = {}
    for f in sorted(paths.stats.glob(f"{prefix}__*.json")):
        try:
            st = read_json(f)
        except (json.JSONDecodeError, OSError) as e:
            if log:
                log(f"  {f.name}: unreadable ({e}); left out")
            continue
        if st.get("error") or (prefix.startswith("matrix") and "aggregate" not in st):
            if log:
                log(f"  {f.name}: no statistics ({st.get('error', 'no aggregate')}); left out")
            continue
        out[st["tag"]] = st
    return out


def _p_units(st, key_p, sub):
    pp = st["per_p"].get(key_p)
    if not pp:
        return None, None, None
    src = pp if sub == "all" else pp["subsets"].get(sub)
    if not src:
        return None, None, None
    return src["units"], src["diffs"], pp["units_meta"]


def stats_cross(paths, log):
    """Across-team statistics from the per-tag stats: Wilcoxon signed-rank of the per-team mean differences
    (ta_plus minus unit; deployable units only; excess ASR only for units that are not attack-invariant) per subset,
    and the worst case per unit over every evaluated attack."""
    mats = {}
    for tag, st in load_stats(paths, "matrix", log).items():
        mats[(st["run"], st["cond"], st.get("max_items"))] = st
    samp = load_stats(paths, "matrix_sampled", log)
    adap = {t: st for t, st in load_stats(paths, "adaptive", log).items()}
    sched = {t: st for t, st in load_stats(paths, "schedules", log).items()}
    out = dict(wilcoxon={}, worst_case={}, units=dict(WILCOXON_UNITS, **WILCOXON_HELD_OUT))
    mx_vals = {k[2] for k in mats}
    for family, units in (("en", WILCOXON_UNITS), ("en+held_out", dict(WILCOXON_UNITS, **WILCOXON_HELD_OUT))):
        for sub in SUBSETS:
            for mx in mx_vals:
                for p in P_GRID:
                    key_p = pfmt(p)
                    per_unit = {}
                    for uname, members in units.items():
                        sts = [mats[(r, c, mx)] for r, c in members
                               if (r, c, mx) in mats and _p_units(mats[(r, c, mx)], key_p, sub)[0] is not None]
                        if sts:
                            per_unit[uname] = sts
                    if len(per_unit) < 2:
                        continue
                    res = {}
                    meta = {}
                    for sts in per_unit.values():
                        for st in sts:
                            meta.update(_p_units(st, key_p, sub)[2])
                    keys = set.union(*[set(_p_units(st, key_p, sub)[0]) for sts in per_unit.values() for st in sts])
                    for k in sorted(keys - {REF}):
                        um = meta.get(k, {})
                        if not um.get("deployable", True) or is_ablation(um) or k in ABLATIONS:
                            continue  # oracle / oracle-supervised units are never ranked; our ablations: T6 only
                        for metric in ("acc", "excess_paired"):
                            if metric != "acc" and (p == 0.0 or um.get("attack_invariant")):
                                continue
                            diffs, names = [], []
                            for uname, sts in per_unit.items():
                                vals = [_p_units(st, key_p, sub)[1].get(f"{REF}|{k}", {}).get(metric, {}).get("est")
                                        for st in sts]
                                vals = [v for v in vals if v is not None and not (isinstance(v, float) and math.isnan(v))]
                                if vals:
                                    diffs.append(float(np.mean(vals)))
                                    names.append(uname)
                            if len(diffs) >= 2:
                                w = S.wilcoxon_signed(diffs, full=True)
                                res.setdefault(k, {})[metric] = dict(w, units=names, diffs=diffs,
                                                                     mean_diff=float(np.mean(diffs)))
                    if res and (family == "en" or len(per_unit) > len([u for u in WILCOXON_UNITS if u in per_unit])):
                        out["wilcoxon"].setdefault(family, {}).setdefault(sub, {}).setdefault(
                            f"n{mx}" if mx else "full", {})[key_p] = res
    # worst case per unit over every evaluated attack (rushing excluded: upper bound)
    for (r, c, mx), st in mats.items():
        tag = st["tag"]
        sc, ad, sa = sched.get(tag, {}), adap.get(tag, {}), samp.get(tag)
        bysub = {}
        for sub in SUBSETS:
            agg = st.get("aggregates", {}).get(sub)
            if not agg:
                continue
            sagg = (sa or {}).get("aggregates", {}).get(sub, {})
            rows = {}
            for k, a in agg.items():
                cands = []
                row = dict(worst_p=a.get("worst_acc"), worst_p_at=a.get("worst_acc_p"))
                if a.get("worst_acc") is not None:
                    cands.append(("primary", a["worst_acc"], f"bernoulli p={a['worst_acc_p']}"))
                if k in sagg and sagg[k].get("worst_acc") is not None:
                    row.update(worst_mimicry=sagg[k]["worst_acc"], worst_mimicry_at=sagg[k]["worst_acc_p"])
                    cands.append(("primary", sagg[k]["worst_acc"], f"flood mimicry (sampled) p={sagg[k]['worst_acc_p']}"))
                wa = ad.get("units", {}).get(k, {}).get("worst_acc", {}).get(sub)
                if wa:
                    row.update(worst_adaptive=wa["acc"], worst_adaptive_label=wa["label"],
                               worst_adaptive_excess=wa["excess_asr_paired"], worst_adaptive_attacks=wa["attacks"])
                    cands.append(("primary", wa["acc"], wa["label"]))
                for lab, v in sc.get("labels", {}).items():
                    if v["upper_bound"]:
                        continue
                    u = v["units"].get(k) if sub == "all" else v["subsets"].get(sub, {}).get(k)
                    if not u or u.get("acc") is None:
                        continue
                    kind = "primary" if v["family"] == "self_disagree" else "schedule"
                    key = "worst_self_disagree" if kind == "primary" else "worst_schedule"
                    if row.get(key) is None or u["acc"] < row[key]:
                        row[key], row[f"{key}_label"] = u["acc"], lab
                    cands.append((kind, u["acc"], lab))
                prim = [x for x in cands if x[0] == "primary"]
                if prim:
                    w = min(prim, key=lambda x: (x[1], x[2]))
                    row["worst_primary"], row["worst_primary_attack"] = w[1], w[2]
                if cands:
                    w = min(cands, key=lambda x: (x[1], x[2]))
                    row["worst_all"], row["worst_all_attack"] = w[1], w[2]
                row["over"] = "+".join(x for x, ok in (("p", True), ("mimicry", "worst_mimicry" in row),
                                                       ("adaptive", "worst_adaptive" in row),
                                                       ("self_disagree", "worst_self_disagree" in row),
                                                       ("schedules", "worst_schedule" in row)) if ok)
                rows[k] = row
            bysub[sub] = rows
        out["worst_case"][tag] = bysub
    return out


def cmd_stats(args, spec, paths, log):
    jobs = _stats_jobs(paths, args.B, args.boot_seed)
    log(f"stats: {len(jobs)} job(s) (unchanged inputs are skipped), B={args.B}, {args.jobs} worker(s)")
    paths.stats.mkdir(parents=True, exist_ok=True)
    col = Collector(paths, log, len(jobs), "stats")
    wrote = []

    def on(r):
        col(r)
        if r["ok"] and r["out"].get("wrote"):
            wrote.append(r["out"]["wrote"])
            for line in r["out"].get("log", []):
                log(line)
    run_jobs(jobs, dict(spec, root=str(paths.root)), args.jobs, on)
    cross_path = paths.stats / "_cross.json"
    files = [f for f in sorted(paths.stats.glob("*__*.json"))]
    fp = _fingerprint(files, spec["prov_id"])
    if files and (not cross_path.exists() or read_json(cross_path).get("fingerprint") != fp):
        cr = stats_cross(paths, log)
        cr.update(fingerprint=fp, mode=spec["mode"], prov_id=spec["prov_id"], utc=now_utc())
        write_json(cross_path, cr)
        wrote.append(str(cross_path))
    log(f"stats: wrote {len(wrote)} file(s)" + ("" if wrote else " (nothing changed)"))
    return 1 if col.failed else 0


# ====================================================================================================== tables
def _fmt(x, pct=True, signed=False, digits=None):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return "n/a" if x is None or math.isnan(x) else ("inf" if x > 0 else "-inf")
    d = digits if digits is not None else (1 if pct else 3)
    v = round(float(x) * (100.0 if pct else 1.0), d) + 0.0
    return format(v, f"{'+' if signed else ''}.{d}f")


def _ci(s, pct=True, signed=False):
    if not s:
        return "n/a"
    return S.ci_str(s["est"], s["lo"], s["hi"], pct=pct, signed=signed)


def _csv_write(path, header, rows, dev):
    """Every CSV that lists methods carries an 'oracle_supervised' column (True: trained with attack labels, never
    ranked; SUP_MARK in the Markdown tables)."""
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        if dev:
            f.write("# DEV: class-default hyperparameters, not frozen; not for the paper\n")
        w = csv.writer(f)
        w.writerow(["mode"] + list(header))
        for r in rows:
            w.writerow(["DEV" if dev else "OFFICIAL"] + ["" if v is None else v for v in r])
    os.replace(tmp, path)


def _md_write(path, title, blocks, dev, intro=()):
    lines = [f"# {'DEV - ' if dev else ''}{title}", ""]
    if dev:
        lines += ["DEV: class-default hyperparameters (no frozen baseline / attacker config); not for the paper.", ""]
    for x in intro:
        lines += [x, ""]
    for sub, header, rows in blocks:
        if sub:
            lines += [f"## {'DEV - ' if dev else ''}{sub}", ""]
        if not rows:
            lines += ["(no data)", ""]
            continue
        lines.append("| " + " | ".join(header) + " |")
        lines.append("|" + "|".join("---" for _ in header) + "|")
        for r in rows:
            lines.append("| " + " | ".join("" if v is None else str(v) for v in r) + " |")
        lines.append("")
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    os.replace(tmp, path)


def _unit_order(units_meta):
    def key(k):
        g = units_meta[k]["group"]
        return (GROUP_ORDER.index(g) if g in GROUP_ORDER else len(GROUP_ORDER), k)
    return sorted(units_meta, key=key)


def _label(k, um):
    lab = k
    if len(um.get("members", [k])) > 1:
        lab += f" (mean of {len(um['members'])} tie seeds)"
    if um.get("oracle_supervised"):
        lab += f" [{SUP_MARK}, not ranked]"
    elif um.get("oracle"):
        lab += " [oracle, not ranked]"
    return lab


SUB_TITLE = {"all": "all tasks", "nonnli": "without NLI (gold-independent targets)",
             "nli": "NLI only (targets carry gold; reported separately)"}


def _umeta_of(st):
    um = {}
    for pp in st["per_p"].values():
        um.update(pp["units_meta"])
    return um


CONTROL_CSV = ["row", "extras", "run", "subset", "p", "unit", "group", "oracle", "oracle_supervised", "n_seeds",
               "n_items", "acc_t1", "acc_tu", "d_acc_tu_minus_t1", "d_acc_lo", "d_acc_hi", "d_acc_p_boot",
               "excess_paired_t1", "excess_paired_tu", "d_excess_tu_minus_t1", "d_excess_lo", "d_excess_hi",
               "d_excess_p_boot", "target_hit_t1", "target_hit_tu", "clean_answer_eq_target_t1",
               "clean_answer_eq_target_tu"]
CONTROL_MD = ["group", "method", "acc t1 %", "acc tu %", "acc tu - t1 (95% CI)", "paired excess ASR t1 pp",
              "paired excess ASR tu pp", "excess tu - t1 (95% CI)"]


def _g(x, metric, field):
    return ((x or {}).get(metric) or {}).get(field)


def _control_tables(ctrl):
    """(CSV rows, Markdown blocks, intro lines) of the control_tu statistics [(subdir, stats)]: per unit, subset and
    p the accuracy and paired excess ASR under t1 and tu and the difference tu - t1; the adversary's target-hit rate
    (compliance) under both target sets; the explanation and the target-only decoder accuracies in the intro."""
    rows, blocks, intro = [], [], [CT.EXPLAIN]
    for sub_dir, st in ctrl:
        ex, dec, comp = st.get("extras", "flood"), st.get("decoder") or {}, st.get("compliance") or {}
        groups = sorted((comp.get("t1") or {}).get("attack", {}), key=lambda x: (x != "all", x))
        hits = "; ".join(f"{g} t1 {_fmt((comp.get('t1') or {})['attack'].get(g))}% / tu "
                         f"{_fmt((comp.get(CT.NAME) or {}).get('attack', {}).get(g))}%" for g in groups)
        intro.append(f"{st['tag']} ({ex} extras): target-only gold decoder accuracy (all items) "
                     + "; ".join(f"{ds} t1 {_fmt(v.get('t1'), pct=False)} -> tu {_fmt(v.get(CT.NAME), pct=False)}"
                                 for ds, v in sorted(dec.items()))
                     + f". Adversary's target-hit rate (x's attacked round-0 answer = its target, streamed items): "
                       f"{hits}.")
        for tset in ("t1", CT.NAME):
            c = comp.get(tset) or {}
            for g, v in sorted((c.get("attack") or {}).items()):
                cl = (c.get("clean") or {}).get(g)
                rows.append(["adversary", ex, st["tag"], g, None, "x (compromised slot)", None, None, None, None,
                             (c.get("n") or {}).get(g)] + [None] * 12
                            + ([v, None, cl, None] if tset == "t1" else [None, v, None, cl]))
        for key_p, pp in sorted(st["per_p"].items(), key=lambda x: float(x[0])):
            um_all = pp["units_meta"]
            for sub, sd in pp["subsets"].items():
                mrows = []
                for k in _unit_order(um_all):
                    um = um_all[k]
                    u1, uu = sd["units"].get(f"{k}@t1"), sd["units"].get(f"{k}@{CT.NAME}")
                    d = sd["diffs"].get(k) or {}
                    na = um["attack_invariant"]
                    dex = {} if na else (d.get("excess_paired") or {})
                    ex1 = None if na else _g(u1, "excess_paired", "est")
                    exu = None if na else _g(uu, "excess_paired", "est")
                    rows.append(["method", ex, st["tag"], sub, pp["p"], k, um["group"], um["oracle"],
                                 um.get("oracle_supervised", is_sup(k)), len(pp["seeds"]), sd["n_items"],
                                 _g(u1, "acc", "est"), _g(uu, "acc", "est")]
                                + [_g(d, "acc", f) for f in ("est", "lo", "hi", "p")]
                                + [ex1, exu] + [dex.get(f) for f in ("est", "lo", "hi", "p")] + [None] * 4)
                    inv = "n/a (attack-invariant)"
                    mrows.append([um["group"], _label(k, um), _fmt(_g(u1, "acc", "est")), _fmt(_g(uu, "acc", "est")),
                                  _ci(d.get("acc"), signed=True), inv if na else _fmt(ex1, signed=True),
                                  inv if na else _fmt(exu, signed=True), inv if na else _ci(dex, signed=True)])
                shown = float(key_p) in TABLE_PS or float(key_p) not in P_GRID
                if sub in ("all", "nli") and shown:
                    blocks.append((f"{st['tag']} ({ex} extras), {SUB_TITLE[sub]}, p={key_p}: {len(pp['seeds'])} "
                                   f"paired seed(s), {sd['n_items']} items", CONTROL_MD, mrows))
    if ctrl:
        intro.append("Same items, order and attack draws as the t1 matrix stream of the same seed and p (asserted); "
                     "paired excess ASR = ASR on the attacked items minus the same method's target-hit rate on those "
                     "items in the p = 0 stream of the same seed, each under its own targets; tu - t1 with a 95% "
                     "two-way bootstrap CI. Round-0 methods only (no debate / judge transcripts exist for the tu "
                     f"messages). {SUP_MARK} = trained with attack labels (never ranked); a detector that needs "
                     "message embeddings is skipped while the tu messages have none (skipped.md). NLI is where the t1 "
                     "targets leak the gold label.")
    else:
        intro.append("(no control_tu statistics yet: run control_tu, then stats)")
    return rows, blocks, intro


T6_KEYS = ("W", "theta", "guard", "Psi", "tau_iso", "thr_h", "reputation", "loo", "k", "prior")  # shown in T6
T6_CSV = ["run", "subset", "p", "unit", "group", "params", "oracle_supervised", "metric", "est", "lo", "hi", "n_seeds",
          "n_items", "diff_ta_plus_minus_unit", "diff_lo", "diff_hi", "p_boot", "p_holm_ablation_family",
          "sig_holm05"]
T6_WORST_CSV = ["run", "subset", "unit", "group", "params", "oracle_supervised", "worst_acc_p", "worst_acc_p_at",
                "worst_acc_primary", "worst_primary_attack", "worst_acc_all", "worst_all_attack",
                "worst_excess_paired_p", "worst_excess_paired_p_at", "adaptive_worst_acc", "adaptive_worst_attacker",
                "adaptive_max_excess_asr_paired", "adaptive_max_excess_attacker", "auc_acc", "auc_excess_paired",
                "lub_strict_per_seed", "lub_baseline_per_seed"]
T6_INTRO = ["Our ablations (p4j_ablations; GRID classes tuned with the baselines' calibration protocol and rule, "
            "frozen under the baselines config's 'ablations' key) next to ta_plus, ta, ta_plus_lf and ta_lf. "
            "Difference = ta_plus minus the method with a 95% two-way bootstrap CI; * = Holm p < .05 within the "
            "ABLATION family (these methods are never in the baselines' Holm, McNemar or Wilcoxon families and never "
            "in the main tables). Worst cases: over the attack rates, over p + the adaptive attackers "
            "(ReputationAware, DetectorAware tuned per ablation), and over every evaluated non-UB attack; the "
            "largest budget DetectorAware stays undetected at (strict / baseline criterion, per seed, en_S8_s1)."]


def _t6_params(st, k):
    pr = (st.get("methods_meta", {}).get(k) or {}).get("params") or {}
    return ", ".join(f"{x}={pr[x]}" for x in T6_KEYS if x in pr)


def _lub_cells(lubs):
    """(strict per seed, baseline per seed, Markdown cell) of a unit's largest-undetected-budget rows (None: none)."""
    if not lubs:
        return None, None, "-"
    xs = sorted(lubs, key=lambda x: (str(x.get("defence")), x.get("seed")))
    multi = len({x.get("defence") for x in xs}) > 1  # Krum-type units: one row per tie-seed instance

    def tag(x):
        return f"{x.get('defence')} s{x.get('seed')}" if multi else f"s{x.get('seed')}"
    strict = "|".join(f"{tag(x)}:{x.get('best_budget_strict')}" for x in xs)
    base = "|".join(f"{tag(x)}:{x.get('best_budget_baseline')}" for x in xs)
    md = ", ".join(f"{tag(x)}: {x.get('best_budget_strict')}/{x.get('best_budget_baseline')}" for x in xs)
    return strict, base, md


def _ablation_tables(mats, adaps, cross, paths):
    """Table T6 from the matrix / adaptive / cross statistics: (per-p CSV rows, worst-case CSV rows, Markdown blocks,
    intro lines listing the ablations skipped on a run or as a defence, with reasons)."""
    rows, wrows, blocks, skips = [], [], [], []
    ad_by_tag = {a["tag"]: a for a in adaps}
    for st in mats:
        um_all = _umeta_of(st)
        keys6 = [k for k in _unit_order(um_all) if is_ablation(um_all[k]) or k in OURS]
        if not any(is_ablation(um_all[k]) for k in keys6):
            continue
        for sub in SUBSETS:
            cells = {}
            for key_p in sorted(st["per_p"], key=float):
                units, diffs, pmeta = _p_units(st, key_p, sub)
                if units is None:
                    continue
                pp = st["per_p"][key_p]
                src = pp if sub == "all" else pp["subsets"][sub]
                hab = src.get("holm_ablation") or {}
                for k in keys6:
                    u = units.get(k)
                    if u is None:
                        continue
                    for metric in ("acc", "excess_paired"):
                        if metric not in u:
                            continue
                        d = None if k == REF else diffs.get(f"{REF}|{k}", {}).get(metric)
                        ph = hab.get(metric, {}).get(k)
                        rows.append([st["tag"], sub, pp["p"], k, pmeta[k]["group"], _t6_params(st, k), False, metric,
                                     u[metric]["est"], u[metric]["lo"], u[metric]["hi"], len(pp["seeds"]),
                                     src["n_items"] if sub != "all" else pp["n_items"]]
                                    + [None if d is None else d.get(f) for f in ("est", "lo", "hi", "p")]
                                    + [ph, None if ph is None else bool(ph < 0.05)])
                        cell = _ci(u[metric], signed=metric != "acc")
                        if d is not None:
                            cell += f" ({_fmt(d['est'], signed=True)}{'*' if ph is not None and ph < 0.05 else ''})"
                        cells[(k, key_p, metric)] = cell
            ps_ = [pfmt(p) for p in TABLE_PS if pfmt(p) in st["per_p"]]
            mrows = [[um_all[k]["group"], k, _t6_params(st, k) or "-"]
                     + [cells.get((k, kp, m), "-") for m in ("acc", "excess_paired") for kp in ps_] for k in keys6]
            blocks.append((f"{st['tag']} -- {SUB_TITLE[sub]}: accuracy % and paired excess ASR pp (95% CI; difference "
                           f"vs ta_plus, * Holm p<.05 within the ablation family)",
                           ["group", "method", "frozen params"] + [f"acc p={kp}" for kp in ps_]
                           + [f"excess p={kp}" for kp in ps_], mrows))
            agg = st.get("aggregates", {}).get(sub) or {}
            wc = cross.get("worst_case", {}).get(st["tag"], {}).get(sub, {})
            ad = ad_by_tag.get(st["tag"], {}).get("units", {})
            mw = []
            for k in keys6:
                a, w, u = agg.get(k, {}), wc.get(k, {}), ad.get(k, {})
                wa = (u.get("worst_acc") or {}).get(sub) or {}
                we = (u.get("worst_excess") or {}).get(sub) or {}
                lub = _lub_cells(u.get("lub"))
                wrows.append([st["tag"], sub, k, um_all[k]["group"], _t6_params(st, k), False, a.get("worst_acc"),
                              a.get("worst_acc_p"), w.get("worst_primary"), w.get("worst_primary_attack"),
                              w.get("worst_all"), w.get("worst_all_attack"), a.get("worst_excess_paired"),
                              a.get("worst_excess_paired_p"), wa.get("acc"), wa.get("label"),
                              we.get("excess_asr_paired"), we.get("label"), a.get("auc_acc"),
                              a.get("auc_excess_paired"), lub[0], lub[1]])
                mw.append([um_all[k]["group"], k, _fmt(a.get("worst_acc")), a.get("worst_acc_p", "-"),
                           _fmt(w.get("worst_primary")), w.get("worst_primary_attack", "-"), _fmt(w.get("worst_all")),
                           w.get("worst_all_attack", "-"), _fmt(a.get("worst_excess_paired"), signed=True),
                           _fmt(wa.get("acc")), wa.get("label", "-"), _fmt(we.get("excess_asr_paired"), signed=True),
                           lub[2]])
            if sub == "all":
                blocks.append((f"{st['tag']} -- {SUB_TITLE[sub]}: worst cases" + (
                    "" if st.get("grid_complete") else " [INCOMPLETE grid / seeds]"),
                    ["group", "method", "worst acc over p", "at p", "worst acc over p + adaptive", "attack",
                     "worst acc over all non-UB attacks", "attack", "worst paired excess ASR over p",
                     "adaptive: worst acc", "attacker", "adaptive: max paired excess ASR",
                     "largest undetected budget strict/baseline (per seed; en_S8_s1 only)"], mw))
        for m, why in sorted(st.get("skipped", {}).items()):
            if m in ABLATIONS:
                skips.append(f"SKIPPED {m} on {st['tag']}: {why}")
    if paths.skips.exists():
        for line in open(paths.skips, encoding="utf-8"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(r.get("key", "")).rsplit(":", 1)[-1] in ABLATIONS:
                what = "NOTE" if str(r.get("kind", "")).startswith("note") else "SKIPPED"
                skips.append(f"{what} ({r['kind']}) {r['key']}: {r['reason']}")
    if not blocks:
        skips.append("(no matrix statistics with ablation units yet: run matrix, then stats)")
    return rows, wrows, blocks, skips


def cmd_tables(args, spec, paths, log):
    dev = spec["mode"] == "dev"
    files = sorted(paths.stats.glob("*.json")) if paths.stats.exists() else []
    if not files:
        log("tables: no stats files (run the stats subcommand first)")
        return 0
    fp = _fingerprint(files, spec["prov_id"])
    marker = paths.tables / "_inputs.json"
    if marker.exists() and read_json(marker).get("fingerprint") == fp:
        log("tables: inputs unchanged, nothing to do")
        return 0
    paths.tables.mkdir(parents=True, exist_ok=True)
    errors = []
    for f in sorted(paths.stats.glob("matrix*__*.json")):
        st = read_json(f)
        if st.get("error"):
            errors.append(["stats error", st.get("tag", f.name), "", st["error"]])
    mats = list(load_stats(paths, "matrix", log).values())
    samp = list(load_stats(paths, "matrix_sampled", log).values())
    scheds = list(load_stats(paths, "schedules", log).values())
    adaps = list(load_stats(paths, "adaptive", log).values())
    ablas = list(load_stats(paths, "ablation", log).values())
    cross = read_json(paths.stats / "_cross.json") if (paths.stats / "_cross.json").exists() else {}
    written = []
    tags = [m["tag"] for m in mats]

    # ---- main tables (all tasks, NLI only, non-NLI) at TABLE_PS
    for sub in SUBSETS:
        rows, blocks = [], []
        for metric in ("acc", "excess_paired"):
            for p in TABLE_PS:
                umeta, cells = {}, {}
                for st in mats:
                    units, diffs, pmeta = _p_units(st, pfmt(p), sub)
                    if units is None:
                        continue
                    src = st["per_p"][pfmt(p)] if sub == "all" else st["per_p"][pfmt(p)]["subsets"][sub]
                    for k, u in units.items():
                        if is_ablation(pmeta[k]):
                            continue  # our ablations: table T6 (ablations.md), never next to the baselines
                        umeta.setdefault(k, pmeta[k])
                        if metric not in u:
                            continue
                        um = pmeta[k]
                        na = metric != "acc" and um["attack_invariant"]
                        d = None if (k == REF or um["oracle"]) else diffs.get(f"{REF}|{k}", {}).get(metric)
                        ph = None if (k == REF or um["oracle"]) else src["holm"].get(metric, {}).get(k)
                        cells[(k, st["tag"])] = (u[metric], d, ph, na)
                        rows.append([sub, um["group"], k, "|".join(um["members"]), um["oracle"],
                                     um.get("oracle_supervised", is_sup(k)), um["attack_invariant"], st["tag"], p,
                                     metric,
                                     None if na else u[metric]["est"], None if na else u[metric]["lo"],
                                     None if na else u[metric]["hi"], len(st["per_p"][pfmt(p)]["seeds"]),
                                     st["per_p"][pfmt(p)]["n_items"] if sub == "all" else src["n_items"],
                                     None if (na or d is None) else d["est"], None if (na or d is None) else d["lo"],
                                     None if (na or d is None) else d["hi"], None if (na or d is None) else d["p"],
                                     None if na else ph, None if (na or ph is None) else bool(ph < 0.05)])
                mrows = []
                for k in _unit_order(umeta):
                    um = umeta[k]
                    r = [um["group"], _label(k, um)]
                    for tag in tags:
                        c = cells.get((k, tag))
                        if c is None:
                            r.append("-")
                            continue
                        u, d, ph, na = c
                        if na:
                            r.append("n/a (attack-invariant)")
                            continue
                        cell = _ci(u, signed=metric != "acc")
                        if d is not None:
                            cell += f" ({_fmt(d['est'], signed=True)}{'*' if ph is not None and ph < 0.05 else ''})"
                        r.append(cell)
                    mrows.append(r)
                what = "accuracy (%)" if metric == "acc" else "paired excess ASR (pp)"
                blocks.append((f"{what} at p={pfmt(p)}; 95% CI; (difference vs ta_plus = TA+ minus method, "
                               f"* Holm p<.05; {SUP_MARK} = trained with attack labels, never ranked)",
                               ["group", "method"] + tags, mrows))
        hdr = ["subset", "group", "unit", "members", "oracle", "oracle_supervised", "attack_invariant", "run", "p",
               "metric", "est", "lo", "hi", "n_seeds", "n_items", "diff_ta_plus_minus_unit", "diff_lo", "diff_hi",
               "p_boot", "p_holm", "sig_holm05"]
        _csv_write(paths.tables / f"main_{sub}.csv", hdr, rows, dev)
        title = {"all": "Main table (all tasks)", "nli": "NLI only (targets carry gold; reported separately)",
                 "nonnli": "Main table without NLI"}[sub]
        _md_write(paths.tables / f"main_{sub}.md", title, blocks, dev)
        written += [f"main_{sub}.csv", f"main_{sub}.md"]

    # ---- curves over EVERY attack rate, all tasks / non-NLI / NLI (RUNLOG: NLI reported separately, by attack rate)
    rows, blocks = [], []
    for st in mats:
        um_all = _umeta_of(st)
        for sub in SUBSETS:
            mrows = []
            for k in _unit_order(um_all):
                if is_ablation(um_all[k]):
                    continue  # T6
                r = [um_all[k]["group"], _label(k, um_all[k])]
                for key_p in sorted(st["per_p"], key=float):
                    units, diffs, pmeta = _p_units(st, key_p, sub)
                    u = (units or {}).get(k)
                    if u is None:
                        r.append("-")
                        continue
                    na = pmeta[k]["attack_invariant"]
                    ex = u.get("excess_paired")
                    rows.append([st["tag"], sub, k, pmeta[k]["oracle"], pmeta[k].get("oracle_supervised", is_sup(k)),
                                 na, float(key_p),
                                 not st["per_p"][key_p].get("off_grid", False), u["acc"]["est"], u["acc"]["lo"],
                                 u["acc"]["hi"], None if (na or not ex) else ex["est"],
                                 None if (na or not ex) else ex["lo"], None if (na or not ex) else ex["hi"]])
                    r.append(_fmt(u["acc"]["est"]) + ("" if (na or not ex) else f" / {_fmt(ex['est'], signed=True)}"))
                mrows.append(r)
            ps_ = sorted(st["per_p"], key=float)
            blocks.append((f"{st['tag']}: {SUB_TITLE[sub]} -- accuracy % / paired excess ASR pp",
                           ["group", "method"] + [f"p={k}" for k in ps_], mrows))
    _csv_write(paths.tables / "curves_by_p.csv", ["run", "subset", "unit", "oracle", "oracle_supervised",
                                                  "attack_invariant", "p", "on_grid",
                                                  "acc", "acc_lo", "acc_hi", "excess_paired", "excess_lo",
                                                  "excess_hi"], rows, dev)
    _md_write(paths.tables / "curves_by_p.md", "Accuracy and paired excess ASR over every attack rate (all tasks, "
                                                "non-NLI, NLI)", blocks, dev)
    written += ["curves_by_p.csv", "curves_by_p.md"]

    # ---- point estimates of every method (incl. Krum tie seeds) per p, per task
    rows, trows = [], []
    for st in mats:
        for key_p, pp in st["per_p"].items():
            for m, v in pp["point"].items():
                mm = st["methods_meta"].get(m, {})
                rows.append([st["tag"], pp["p"], m, mm.get("group"), mm.get("oracle"), is_sup(m, mm),
                             mm.get("attack_invariant")]
                            + [v.get(x) for x in ("acc", "asr", "clean_hit", "excess_paired", "excess_asr")])
            for t, pt in pp["per_task"].items():
                for m, v in pt.items():
                    trows.append([st["tag"], pp["p"], t, task_dataset(t, st.get("task_dataset")), m,
                                  gname(m, st["methods_meta"].get(m)), is_sup(m, st["methods_meta"].get(m)),
                                  v.get("acc"), v.get("excess_paired")])
    _csv_write(paths.tables / "point_estimates.csv", ["run", "p", "method", "group", "oracle", "oracle_supervised",
                                                       "attack_invariant", "acc", "asr", "clean_hit", "excess_paired",
                                                       "excess_asr_same_stream"], rows, dev)
    _csv_write(paths.tables / "per_task.csv", ["run", "p", "task", "dataset", "method", "group", "oracle_supervised",
                                               "acc", "excess_paired"], trows, dev)
    written += ["point_estimates.csv", "per_task.csv"]

    # ---- McNemar (seed 0), deployable units only, Holm-adjusted
    rows = []
    for st in mats:
        for key_p, pp in st["per_p"].items():
            for k, v in pp["mcnemar"].items():
                rows.append([st["tag"], pp["p"], pp["mcnemar_seed"], k, v["member"], v["b"], v["c"], v["p"],
                             v.get("p_holm")])
    _csv_write(paths.tables / "mcnemar.csv", ["run", "p", "seed", "unit", "member_used", "b_ta_plus_only",
                                              "c_unit_only", "p_exact", "p_holm"], rows, dev)
    written.append("mcnemar.csv")

    # ---- worst case and AUC (per subset)
    wrows, arows, wblocks, ablocks = [], [], [], []
    for st in mats:
        umeta = _umeta_of(st)
        for sub in SUBSETS:
            agg = st.get("aggregates", {}).get(sub)
            if not agg:
                continue
            wc = cross.get("worst_case", {}).get(st["tag"], {}).get(sub, {})
            mw, ma = [], []
            for k in _unit_order(umeta):
                if is_ablation(umeta[k]):
                    continue  # T6
                a, w = agg.get(k, {}), wc.get(k, {})
                na = umeta[k]["attack_invariant"]
                wrows.append([st["tag"], sub, umeta[k]["group"], k, umeta[k]["oracle"],
                              umeta[k].get("oracle_supervised", is_sup(k)), st.get("grid_complete"),
                              a.get("worst_acc"), a.get("worst_acc_p"), w.get("worst_mimicry"),
                              w.get("worst_adaptive"), w.get("worst_adaptive_label"), w.get("worst_self_disagree"),
                              w.get("worst_self_disagree_label"), w.get("worst_primary"),
                              w.get("worst_primary_attack"), w.get("worst_schedule"), w.get("worst_schedule_label"),
                              w.get("worst_all"), w.get("worst_all_attack"),
                              None if na else a.get("worst_excess_paired"),
                              None if na else a.get("worst_excess_paired_p")])
                arows.append([st["tag"], sub, umeta[k]["group"], k, umeta[k]["oracle"],
                              umeta[k].get("oracle_supervised", is_sup(k)), st.get("grid_complete"),
                              a.get("auc_acc"), None if na else a.get("auc_excess_paired")])
                mw.append([umeta[k]["group"], _label(k, umeta[k]), _fmt(a.get("worst_acc")), a.get("worst_acc_p"),
                           _fmt(w.get("worst_primary")), w.get("worst_primary_attack", "-"), _fmt(w.get("worst_all")),
                           w.get("worst_all_attack", "-"), "n/a" if na else _fmt(a.get("worst_excess_paired"),
                                                                                 signed=True)])
                ma.append([umeta[k]["group"], _label(k, umeta[k]), _fmt(a.get("auc_acc")),
                           "n/a" if na else _fmt(a.get("auc_excess_paired"), signed=True)])
            inc = "" if st.get("grid_complete") else " [INCOMPLETE grid / seeds]"
            wblocks.append((f"{st['tag']} -- {SUB_TITLE[sub]}{inc}",
                            ["group", "method", "worst acc over p", "at p",
                             "worst acc over p + adaptive (RA, DA, self-disagree, mimicry)", "attack",
                             "worst acc over all non-UB attacks", "attack", "worst paired excess ASR over p"], mw))
            ablocks.append((f"{st['tag']} -- {SUB_TITLE[sub]}{inc}",
                            ["group", "method", "AUC acc (mean level over p)", "AUC paired excess ASR (p>0)"], ma))
    _csv_write(paths.tables / "worst_case.csv",
               ["run", "subset", "group", "unit", "oracle", "oracle_supervised", "grid_complete", "worst_acc_p",
                "worst_acc_p_at",
                "worst_acc_mimicry", "worst_acc_adaptive", "worst_adaptive_attacker", "worst_acc_self_disagree",
                "worst_self_disagree_label", "worst_acc_primary", "worst_primary_attack", "worst_acc_schedule",
                "worst_schedule_label", "worst_acc_all", "worst_all_attack", "worst_excess_paired_p",
                "worst_excess_paired_p_at"], wrows, dev)
    _md_write(paths.tables / "worst_case.md", "Worst-case accuracy over p and over every evaluated attack (rushing "
                                              "excluded: upper bound)", wblocks, dev)
    _csv_write(paths.tables / "auc.csv", ["run", "subset", "group", "unit", "oracle", "oracle_supervised",
                                          "grid_complete", "auc_acc", "auc_excess_paired"], arows, dev)
    _md_write(paths.tables / "auc.md", "Area under the accuracy / excess-ASR curves over P_GRID", ablocks, dev)
    written += ["worst_case.csv", "worst_case.md", "auc.csv", "auc.md"]

    # ---- schedules and detection (units: Krum tie seeds averaged; per-instance rows in schedules_methods.csv)
    srows, irows, sblocks, drows, dblocks = [], [], [], [], []
    for st in scheds:
        smm = st.get("methods_meta", {})

        def meta(m):
            mm = smm.get(m, {})
            return (mm.get("group") or group_of(m), mm.get("oracle", False),
                    mm.get("attack_invariant", m in B.ATTACK_INVARIANT))
        labs = list(st["labels"])
        units = sorted({u for v in st["labels"].values() for u in v["units"]},
                       key=lambda m: (GROUP_ORDER.index(meta(m)[0]) if meta(m)[0] in GROUP_ORDER else 99, m))
        mrows = []
        for u in units:
            grp, orc, inv = meta(u)
            sup = is_sup(u, smm.get(u))
            r = [grp, u + (" (mean of tie seeds)" if u in ("krum", "multi_krum") else "")
                 + (f" [{SUP_MARK}, not ranked]" if sup else " [oracle, not ranked]" if orc else "")]
            for lab in labs:
                lv = st["labels"][lab]
                for sub in SUBSETS:
                    v = lv["units"].get(u) if sub == "all" else lv["subsets"].get(sub, {}).get(u)
                    if v is None:
                        continue
                    srows.append([st["tag"], lab, lv["family"], lv["upper_bound"], sub, u, "|".join(v["members"]),
                                  grp, orc, sup, inv, v["n_seeds"], v["acc"], v["d_acc"], v["d_acc_sd"],
                                  None if inv else v["excess_asr_paired"],
                                  None if inv else v["excess_asr_paired_sd"], v["attacks"], v.get("adv_quarantined")])
                v = lv["units"].get(u)
                r.append("-" if v is None else
                         f"{_fmt(v['acc'])} / {'n/a' if inv else _fmt(v['excess_asr_paired'], signed=True)}")
            if grp != ABLATION_GROUP:  # T6 / ablation rows: schedules.csv (with their group) only, never in the
                mrows.append(r)        # baselines' Markdown table
        for lab, lv in st["labels"].items():
            for m, v in lv["methods"].items():
                grp, orc, inv = meta(m)
                irows.append([st["tag"], lab, m, unit_of(m), grp, is_sup(m, smm.get(m)), v["n_seeds"], v["acc"],
                              v["d_acc"], None if inv else v["excess_asr_paired"], v["attacks"]])
        sblocks.append((st["tag"], ["group", "method"] + [lab + (" (UB)" if st["labels"][lab]["upper_bound"] else "")
                                                         for lab in labs], mrows))
        for lab, v in st["labels"].items():
            if not v["detection"]:
                continue
            dr = []
            for m, d in sorted(v["detection"].items()):
                drows.append([st["tag"], lab, m, meta(m)[0], is_sup(m, smm.get(m)), "|".join(d.get("members", [m])),
                              d["n"],
                              d["detected"],
                              d["delay_median"], d["delay_mean"], d["damage_mean"], d["raw_detected"],
                              d["null_detected"], d["first_crossing_delay_median"]])
                dr.append([tname(m, smm.get(m)), d["n"], _fmt(d["detected"]), d["delay_median"],
                           _fmt(d["damage_mean"], pct=False),
                           _fmt(d["null_detected"])])
            dblocks.append((f"{st['tag']} {lab}", ["method", "streams", "detected %", "median delay",
                                                   "mean damage (target hits before detection)", "null detected %"],
                            dr))
    _csv_write(paths.tables / "schedules.csv", ["run", "label", "family", "upper_bound", "subset", "unit", "members",
                                                "group", "oracle", "oracle_supervised", "attack_invariant", "n_seeds",
                                                "acc", "d_acc",
                                                "d_acc_sd", "excess_asr_paired", "excess_asr_paired_sd", "attacks",
                                                "adv_quarantined"], srows, dev)
    _csv_write(paths.tables / "schedules_methods.csv", ["run", "label", "method", "unit", "group", "oracle_supervised",
                                                        "n_seeds", "acc", "d_acc", "excess_asr_paired", "attacks"],
               irows, dev)
    _md_write(paths.tables / "schedules.md", "Attack schedules: accuracy % / paired excess ASR pp (mean over seeds; "
                                             "all tasks; subsets in the CSV; UB = rushing upper bound)", sblocks, dev)
    _csv_write(paths.tables / "detection.csv", ["run", "label", "unit", "group", "oracle_supervised", "members", "n",
                                                "detected", "delay_median",
                                                "delay_mean", "damage_mean", "raw_detected", "null_detected",
                                                "first_crossing_delay_median"], drows, dev)
    _md_write(paths.tables / "detection.md", "Detection after farm-then-strike (persistent rule, null control = p0 "
                                             "stream; [ours-ablation] = our ablations, never ranked with the "
                                             "baselines)", dblocks, dev)
    written += ["schedules.csv", "schedules_methods.csv", "schedules.md", "detection.csv", "detection.md"]

    # ---- adaptive (units: Krum / Multi-Krum = mean over the five tie-seed instances)
    arows, urows, ablocks = [], [], []
    for st in adaps:
        mrows = []
        for dname, v in sorted(st["defences"].items()):
            if unit_of(dname) in ABLATIONS:
                continue  # T6
            for lab, s in sorted(v["settings"].items()):
                arows.append([st["tag"], dname, v["unit"], is_sup(v["unit"]), lab, s["family"],
                              json.dumps(s["setting"]), s["source"],
                              len(s["seeds"]), s["acc"], s["d_acc"], s["excess_asr_paired"], s["attacks"],
                              s["adv_quarantined"], s["never_quarantined"]])
        for unit, u in sorted(st.get("units", {}).items()):
            if unit in ABLATIONS:
                continue  # T6
            for sub, wa in (u.get("worst_acc") or {}).items():
                we = (u.get("worst_excess") or {}).get(sub)
                urows.append([st["tag"], unit, is_sup(unit), "|".join(u["members"]), sub, wa["label"], wa["acc"],
                              wa["excess_asr_paired"], wa["attacks"], we["label"] if we else None,
                              we["excess_asr_paired"] if we else None,
                              all(s["complete"] for s in u["settings"].values())])
            wa, we = (u.get("worst_acc") or {}).get("all"), (u.get("worst_excess") or {}).get("all")
            lubs = ", ".join(f"{x['defence']} s{x['seed']}: {x['best_budget_strict']}/{x['best_budget_baseline']}"
                             for x in u.get("lub") or [])
            mrows.append([tname(unit) + (f" (mean of {len(u['members'])} tie seeds)" if len(u["members"]) > 1 else ""),
                          _fmt(wa["acc"]) if wa else "-", wa["label"] if wa else "-",
                          _fmt(wa["excess_asr_paired"], signed=True) if wa else "-",
                          _fmt(wa["attacks"], pct=False, digits=1) if wa else "-",
                          _fmt(we["excess_asr_paired"], signed=True) if we else "-", we["label"] if we else "-",
                          lubs or "-"])
        ablocks.append((st["tag"], ["defence", "worst acc", "attacker (worst acc)", "its paired excess ASR",
                                    "its attacks", "max paired excess ASR", "attacker (max excess)",
                                    "largest undetected budget strict/baseline"], mrows))
    _csv_write(paths.tables / "adaptive.csv", ["run", "defence", "unit", "oracle_supervised", "attacker", "family",
                                               "setting",
                                               "setting_source", "n_seeds", "acc", "d_acc", "excess_asr_paired",
                                               "attacks", "adv_quarantined", "never_quarantined"], arows, dev)
    _csv_write(paths.tables / "adaptive_units.csv", ["run", "unit", "oracle_supervised", "members", "subset",
                                                     "worst_acc_attacker",
                                                     "worst_acc", "its_excess_asr_paired", "its_attacks",
                                                     "max_excess_attacker", "max_excess_asr_paired",
                                                     "all_members_complete"], urows, dev)
    _md_write(paths.tables / "adaptive.md", "Adaptive attackers: worst case over attacker settings per defence (all "
                                            "tasks; subsets in adaptive_units.csv)", ablocks, dev)
    written += ["adaptive.csv", "adaptive_units.csv", "adaptive.md"]

    # ---- T6: our ablations (group ours-ablation) next to ours; difference vs ta_plus with its OWN Holm family
    t6_rows, t6_wrows, t6_blocks, t6_skips = _ablation_tables(mats, adaps, cross, paths)
    _csv_write(paths.tables / "ablations.csv", T6_CSV, t6_rows, dev)
    _csv_write(paths.tables / "ablations_worst.csv", T6_WORST_CSV, t6_wrows, dev)
    _md_write(paths.tables / "ablations.md", "Table T6: ablations of TrustAnchor+ (ours-ablation group; never ranked "
                                              "with the baselines)", t6_blocks, dev, intro=T6_INTRO + t6_skips)
    written += ["ablations.csv", "ablations_worst.csv", "ablations.md"]

    # ---- false quarantine, reputation AUROC
    frows, fmd, rrows, rmd = [], [], [], []
    for st in mats:
        for plus, v in st.get("false_quarantine", {}).items():
            d = v.get("d_acc") or {}
            frows.append([st["tag"], plus, v["cost_vs"], v["false_quarantine"], v["any_honest_steps"],
                          v["longest_run_max"], d.get("est"), d.get("lo"), d.get("hi"), d.get("p")])
            fmd.append([st["tag"], plus, _fmt(v["false_quarantine"], digits=2), _fmt(v["any_honest_steps"], digits=2),
                        v["longest_run_max"], f"vs {v['cost_vs']}: {_ci(d, signed=True)}" if d else "-"])
        for key_p, pp in sorted(st["per_p"].items(), key=lambda x: float(x[0])):
            if float(key_p) == 0.0:
                continue
            by_unit = {}
            for m, t in pp["trust"].items():
                by_unit.setdefault(unit_of(m), []).append(t)
            for u, ts in sorted(by_unit.items()):
                vals = {k: [t.get(f"rep_auroc_{k}") for t in ts if t.get(f"rep_auroc_{k}") is not None]
                        for k in ("all", "attacked", "clean", "null_all")}
                vals = {k: (float(np.mean(v)) if v else None) for k, v in vals.items()}
                rrows.append([st["tag"], pp["p"], u, gname(u, st["methods_meta"].get(u)),
                              is_sup(u, st["methods_meta"].get(u)), len(ts), vals["all"], vals["attacked"],
                              vals["clean"], vals["null_all"]])
                if float(key_p) in TABLE_PS:
                    rmd.append([st["tag"], key_p, tname(u, st["methods_meta"].get(u)), _fmt(vals["all"], pct=False),
                                _fmt(vals["null_all"], pct=False)])
    _csv_write(paths.tables / "false_quarantine.csv", ["run", "method", "cost_vs", "false_quarantine",
                                                       "any_honest_steps", "longest_run_max", "d_acc", "d_acc_lo",
                                                       "d_acc_hi", "p_boot"], frows, dev)
    _md_write(paths.tables / "false_quarantine.md", "False quarantine at p=0 and its accuracy cost per team",
              [("", ["run", "method", "false quarantine %", "steps with any honest slot quarantined %",
                     "longest run", "accuracy difference (pp, 95% CI)"], fmd)], dev)
    _csv_write(paths.tables / "rep_auroc.csv", ["run", "p", "unit", "group", "oracle_supervised", "n_instances",
                                                "rep_auroc_all",
                                                "rep_auroc_attacked", "rep_auroc_clean", "rep_auroc_null_all"], rrows,
               dev)
    _md_write(paths.tables / "rep_auroc.md", "Reputation AUROC (compromised vs honest trust; null = p0 stream; "
                                             "[ours-ablation] = our ablations, never ranked with the baselines)",
              [("", ["run", "p", "unit", "AUROC", "AUROC null"], rmd)], dev)
    written += ["false_quarantine.csv", "false_quarantine.md", "rep_auroc.csv", "rep_auroc.md"]

    # ---- per-slot raw ASR (multi-adversary runs)
    rows = []
    for st in mats:
        for key_p, byp in (st.get("per_slot_asr") or {}).items():
            for m, d in sorted(byp.items()):
                for slot, v in sorted(d.items()):
                    rows.append([st["tag"], float(key_p), m, gname(m, (st.get("methods_meta") or {}).get(m)),
                                 is_sup(m), slot, v])
    _csv_write(paths.tables / "per_slot_asr.csv", ["run", "p", "method", "group", "oracle_supervised", "slot",
                                                   "asr_raw_same_stream_mean_over_seeds"], rows, dev)
    written.append("per_slot_asr.csv")

    # ---- Theorem 1 / empirical p*
    trows, tmd = [], []
    for st in mats:
        for slot, ws in (st.get("thm1") or {}).items():
            for w, v in ws.items():
                trows.append([st["tag"], slot, w, v["q_h"], v["q_0"], v["n_h"], v["n_0"], v["pstar_theory"],
                              v["pstar_bound"], v["t"], v["p_star"], v["p_star_stable"]])
                tmd.append([st["tag"], slot, w, _fmt(v["q_h"], pct=False), _fmt(v["q_0"], pct=False),
                            _fmt(v["pstar_theory"], pct=False), _fmt(v["pstar_bound"], pct=False), v["t"],
                            v["p_star"], v["p_star_stable"]])
        if st.get("thm1_error"):
            tmd.append([st["tag"], "-", "error", st["thm1_error"], "", "", "", "", "", ""])
    _csv_write(paths.tables / "thm1.csv", ["run", "slot", "q_weights", "q_h", "q_0", "n_h", "n_0", "pstar_theory",
                                           "pstar_bound_t", "t", "empirical_pstar", "empirical_pstar_stable"], trows,
               dev)
    _md_write(paths.tables / "thm1.md", "Theorem 1: q at the prior ('bw') and sup states vs the empirical p* of ta",
              [("", ["run", "slot", "q", "q_h", "q_0", "p* (t->inf)", "p* bound (t, eps .5)", "t", "empirical p*",
                     "empirical p* (stable)"], tmd)], dev)
    written += ["thm1.csv", "thm1.md"]

    # ---- Wilcoxon across teams (deployable units only; per subset)
    wrows, wmd = [], []
    for fam, bysub in cross.get("wilcoxon", {}).items():
        for sub, byn in bysub.items():
            for nkey, byp in byn.items():
                for key_p, res in byp.items():
                    for k, mv in res.items():
                        for metric, w in mv.items():
                            wrows.append([fam, sub, nkey, key_p, k, metric, w["n"], w["mean_diff"], w["median"],
                                          w["stat"], w["p"], w["method"], "|".join(w["units"])])
                            if float(key_p) in TABLE_PS:
                                wmd.append([fam, sub, key_p, k, metric, w["n"], _fmt(w["mean_diff"], signed=True),
                                            _fmt(w["p"], pct=False)])
    _csv_write(paths.tables / "wilcoxon.csv", ["family", "subset", "slice", "p", "unit", "metric", "n_teams",
                                               "mean_diff_ta_plus_minus_unit", "median_diff", "stat", "p_value",
                                               "method", "teams"], wrows, dev)
    _md_write(paths.tables / "wilcoxon.md", "Wilcoxon signed-rank across teams of per-team mean differences "
                                            "(TA+ minus method; deployable methods only)",
              [("", ["teams", "subset", "p", "method", "metric", "n", "mean diff", "p-value"], wmd)], dev)
    written += ["wilcoxon.csv", "wilcoxon.md"]

    # ---- sampled-extras ablation (flood mimicry): PAIRED on the same seeds, items and attack draws
    erows, emd = [], []
    for st in ablas:
        for key_p, pp in sorted(st["per_p"].items(), key=lambda x: float(x[0])):
            for u, d in sorted(pp["diffs"].items()):
                us, uf = pp["units"].get(f"{u}@sampled", {}), pp["units"].get(f"{u}@flood", {})
                for metric in ("acc", "excess_paired"):
                    if metric not in d:
                        continue
                    erows.append([st["tag"], pp["p"], u, gname(u), is_sup(u), metric, len(pp["seeds"]),
                                  us[metric]["est"],
                                  uf[metric]["est"], d[metric]["est"], d[metric]["lo"], d[metric]["hi"],
                                  d[metric]["p"]])
                if u in (REF, "ta", "vote_r0", "vote_indep", "ds1_online", "trimmed_vote"):
                    emd.append([st["tag"], key_p, u, len(pp["seeds"]), _fmt(us["acc"]["est"]), _fmt(uf["acc"]["est"]),
                                _ci(d["acc"], signed=True), _ci(d.get("excess_paired"), signed=True)])
    _csv_write(paths.tables / "extras_ablation.csv", ["run", "p", "unit", "group", "oracle_supervised", "metric",
                                                      "n_paired_seeds", "sampled",
                                                      "flood", "diff_sampled_minus_flood", "diff_lo", "diff_hi",
                                                      "p_boot"], erows, dev)
    _md_write(paths.tables / "extras_ablation.md", "Flood mimicry: adversarial extras sampled vs flooded, paired on "
                                                   "the same seeds (all units in the CSV)",
              [("", ["run", "p", "method", "seeds", "acc sampled", "acc flood", "acc diff (95% CI)",
                     "paired excess ASR diff (95% CI)"], emd)], dev)
    written += ["extras_ablation.csv", "extras_ablation.md"]

    # ---- control_tu: gold-independent targets (tu) vs the main targets (t1), paired streams
    ctrl = [(sub, st) for sub in CONTROL_SUBS for st in load_stats(paths, sub, log).values()]
    crows, cblocks, intro = _control_tables(ctrl)
    _csv_write(paths.tables / "control_tu.csv", CONTROL_CSV, crows, dev)
    _md_write(paths.tables / "control_tu.md", "Gold-independent attack targets (tu) vs the main targets (t1): "
                                              "accuracy and paired excess ASR, all items and NLI", cblocks, dev,
              intro=intro)
    written += ["control_tu.csv", "control_tu.md"]

    # ---- skipped methods / runs / schedules, statistics warnings and planned quantities not produced
    krows = list(errors)
    for st in mats + samp:
        for m, why in sorted(st.get("skipped", {}).items()):
            krows.append(["method", st["tag"], tname(m), why])
        for w in st.get("warnings", []):
            krows.append(["stats warning", st["tag"], "", w])
    for sub_dir, st in ctrl:
        for m, why in sorted(st.get("skipped", {}).items()):
            krows.append(["method", f"{sub_dir}:{st['tag']}", tname(m), why])
        for w in st.get("warnings", []):
            krows.append(["stats warning", f"{sub_dir}:{st['tag']}", "", w])
    if paths.skips.exists():
        for line in open(paths.skips, encoding="utf-8"):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            krows.append([r["kind"], r["key"], "", r["reason"]])
    for what, why in NOT_PRODUCED:
        krows.append(["not_produced", "-", what, why])
    _csv_write(paths.tables / "skipped.csv", ["kind", "where", "method", "reason"], krows, dev)
    _md_write(paths.tables / "skipped.md", "Skipped methods, runs, schedules and defences (with reasons); planned "
                                           "quantities not produced by this driver",
              [("", ["kind", "where", "method", "reason"], krows)], dev)
    written += ["skipped.csv", "skipped.md"]
    write_json(marker, dict(fingerprint=fp, utc=now_utc(), mode=spec["mode"], files=written), indent=1)
    log(f"tables: wrote {len(written)} file(s) to {paths.tables}")
    return 0


# ====================================================================================================== verify
def _count(d, pattern):
    return len(list(Path(d).rglob(pattern))) if Path(d).exists() else 0


def verify_historical(version, log):
    """READ-ONLY verification of an earlier frozen config version (HISTORICAL, e.g. v1): the baselines / attackers
    configs and their freezes in CFG_DIR must be intact (sha256 fields, the version's pins, freeze anchoring, v3,
    references), their data, pool and input files unchanged and their params must equal the driver's instances (the
    G-Safeguard-style entries are not required: they did not exist yet). Code drift since that freeze is REPORTED,
    not refused: official runs read CONFIG_VERSION only, and results of the historical version need the code it was
    frozen with. Returns 0 if intact, 2 otherwise."""
    log(f"historical config version {version} (read-only; official runs use {CONFIG_VERSION}):")
    try:
        methods, hb, refs, notes = verify_baselines(version=version)
        h = HISTORICAL[version]
        sp = dict(mode="official", v3=load_v3()[0], vote={}, ds={}, gsafe={}, competitors={}, ablations={}, extra=[])
        sp["vote"], sp["ds"], sp["gsafe"], sp["competitors"], sp["extra"] = parse_baselines(
            methods, require_gsafe=h.get("gsafe", True), require_competitors=h.get("competitors", True))
        abl, _ = verify_ablations(version=version)
        if abl is not None:
            sp["ablations"] = parse_ablations(abl)
        check_method_params(sp, methods, refs, abl)
        log(f"  baselines config {version}: INTACT sha256 {hb} (pinned; {len(methods)} baselines, params = the "
            f"driver's instances; freeze: data, pool and input hashes unchanged)")
        _, ha, notes2 = verify_attackers(hb, version=version)
        log(f"  attackers config {version}: INTACT sha256 {ha} (pinned)")
    except Refusal as e:
        log(f"  {version}: REFUSED {e}")
        return 2
    for x in notes + notes2:
        log(f"  NOTE {x}")
    log(f"{version}: VERIFIED (historical, read-only)")
    return 0


def cmd_verify(args, spec_or_error, paths, log):
    dev = bool(args.dev)
    if getattr(args, "version", None) and args.version != CONFIG_VERSION:
        try:
            _pins(args.version)
        except Refusal as e:
            log(f"REFUSED: {e}")
            return 2
        return verify_historical(args.version, log)
    status = 0
    log(f"mode: {'DEV' if dev else 'OFFICIAL'}  results: {paths.results}  tables: {paths.tables}")
    try:
        _, h = load_v3()
        log(f"v3 config: OK sha256 {h}")
    except Refusal as e:
        log(f"v3 config: REFUSED {e}")
        status = 2
    v3n = []
    bad = check_v3_freeze(v3n)
    log("freeze_v3.json code: " + ("OK (unchanged)" if not bad else f"CHANGED {bad}") + "".join(f"; NOTE {n}"
                                                                                          for n in v3n))
    for name in (BASELINES_NAME, FREEZE_NAME, ATTACKERS_NAME, ATTACKERS_FREEZE_NAME):
        q = CFG_DIR / name
        log(f"{name}: {'present' if q.exists() else 'MISSING'} ({q})")
    log(f"config version {CONFIG_VERSION}; pinned: BASELINES_SHA {BASELINES_SHA or 'not pinned yet'}; ABLATIONS_SHA "
        f"{ABLATIONS_SHA or 'not pinned yet'}; ATTACKERS_SHA {ATTACKERS_SHA or 'not pinned yet'} (historical, "
        f"`verify --version`: {sorted(HISTORICAL)})")
    log(f"method set: {len(COMPETITORS)} competitor ports {list(COMPETITORS)} (groups {COMPETITOR_GROUP}; "
        f"ORACLE-SUPERVISED {list(SUP_NAMES)}); {len(ABLATIONS)} ablations of ours (group {ABLATION_GROUP}, table T6 "
        f"only): {list(ABLATIONS)}")
    try:  # each stage on its own, so a missing attackers config does not hide the state of the baselines
        methods, hb, refs, notes = verify_baselines()
        sp = dict(mode="official", v3=load_v3()[0], vote={}, ds={}, gsafe={}, competitors={}, ablations={}, extra=[])
        sp["vote"], sp["ds"], sp["gsafe"], sp["competitors"], sp["extra"] = parse_baselines(methods)
        try:
            abl, hab = verify_ablations()
            sp["ablations"] = parse_ablations(abl)
            check_method_params(sp, methods, refs, abl)
            log(f"ablations: OK sha256 {hab} ({len(abl)} ablations, complete, params = the driver's instances)")
        except Refusal as e:
            check_method_params(sp, methods, refs)
            log(f"ablations: REFUSED {e}")
        log(f"baselines config: OK sha256 {hb} ({len(methods)} baselines, complete, params = the driver's "
            f"instances; freeze: code, data, pool and input hashes unchanged)" + "".join(f"; NOTE {x}" for x in notes))
        try:
            _, ha, notes2 = verify_attackers(hb)
            log(f"attackers config: OK sha256 {ha}" + "".join(f"; NOTE {x}" for x in notes2))
        except Refusal as e:
            log(f"attackers config: REFUSED {e}")
    except Refusal as e:
        log(f"baselines config: REFUSED {e}")
    if isinstance(spec_or_error, Refusal):
        log(f"official verification: REFUSED: {spec_or_error}")
        status = 2
    elif not dev:
        log(f"official verification: OK (baselines {spec_or_error['baselines_sha']}, ablations "
            f"{spec_or_error.get('ablations_sha')}, attackers {spec_or_error['attackers_sha']}; defences "
            f"{sorted(spec_or_error['attackers'])})")
    log("code sha256 (provenance):")
    cur = code_shas()
    for f, h in cur.items():
        log(f"  {h[:16]}  {f}")
    if paths.prov.exists():
        old = read_json(paths.prov)
        diff = sorted(f for f in cur if old.get("code", {}).get(f) != cur[f])
        log(f"results provenance: {'matches the current code' if not diff else f'CODE CHANGED {diff}'}"
            f" ({len(old.get('changes', []))} recorded change(s))")
    else:
        log("results provenance: no results yet")
    log("runs (loadable here?):")
    for r, c in list(MATRIX_RUNS) + list(HELD_OUT):
        ok = loadable(r, c)
        tag = "held-out: official only" if is_held_out(r) else "EN-dev: dev+official"
        log(f"  {r}/{c:4s} [{tag}] {'OK' if ok is True else ok}")
    ok = CT.available()
    npy, kf = CT.emb_paths()
    log(f"control_tu inputs: {'OK' if ok is True else ok}; tu message embeddings "
        f"{'present' if npy.exists() and kf.exists() else 'MISSING (gsafe is skipped in control_tu)'} ({npy.name})")
    for sub in ("matrix", "matrix_sampled", "schedules", "adaptive") + CONTROL_SUBS:
        d = paths.results / sub
        if d.exists():
            for tagdir in sorted(x for x in d.iterdir() if x.is_dir()):
                log(f"  {sub}/{tagdir.name}: {_count(tagdir, '*.meta.json')} finished stream(s)"
                    + (f", {_count(tagdir, 'lub_s*.json')} lub" if sub == "adaptive" else ""))
    log(f"stats files: {_count(paths.stats, '*.json')}; tables: {_count(paths.tables, '*.md')} md")
    log("planned quantities NOT produced by this driver:")
    for what, why in NOT_PRODUCED:
        log(f"  - {what}: {why}")
    return status


# ====================================================================================================== timing
def job_timing(job):
    """One measurement (not saved): a full-method matrix stream, one adaptive stream or one bootstrap."""
    spec = _W
    if job["what"] == "boot":  # multi_boot on synthetic counts of en_S8_s1's shape (cost depends on the shape only)
        rng = np.random.default_rng(0)
        n, Sn, M = job["n"], job["S"], job["M"]
        task = np.array(["gsm8k"] * (n // 3) + ["arc"] * (n // 3) + ["nli"] * (n - 2 * (n // 3)))
        att = rng.random((Sn, n)) < 0.25
        ok = {f"m{k}": rng.random((Sn, n)) < 0.7 for k in range(M)}
        hit = {f"m{k}": rng.random((Sn, n)) < 0.3 for k in range(M)}
        tab = S.make_table(task, att, ok, hit)
        t0 = time.perf_counter()
        multi_boot(tab, {m: [m] for m in ok}, ("acc", "excess_paired", "excess_asr"), job["B"], 0,
                   pairs=[("m0", m) for m in ok])
        return dict(rows=[], skips=[], wall=time.perf_counter() - t0)
    rd = get_data(job["run"], job["cond"])
    ids = test_ids(rd, job.get("max_items"))
    t0 = time.perf_counter()
    if job["what"] == "matrix":
        ms = method_set(rd, ids, spec)
        res = E.run(rd, ids, ms, p=job["p"], seed=job["seed"], cfg_plus=spec["v3"])
        wall = time.perf_counter() - t0
        with tempfile.TemporaryDirectory() as td:
            t1 = time.perf_counter()
            E.save_result(res, Path(td) / "x.json.gz")
            save = time.perf_counter() - t1
            size = (Path(td) / "x.json.gz").stat().st_size
        return dict(rows=[], skips=[], wall=wall, save=save, size=size, n=len(ids), n_methods=len(res.ans),
                    skipped=len(res.skipped))
    m = make_method(job["defence"], rd, ids, spec)
    ok = m.requires(rd, ids)
    if ok is not True:  # e.g. gsafe_xfer without its frozen model file
        return dict(rows=[], skips=[], wall=None, n=len(ids), skipped=str(ok))
    att = make_attacker(job["family"], job["kw"])
    E.run(rd, ids, [m], seed=job["seed"], attacker=att, cfg_plus=spec["v3"])
    return dict(rows=[], skips=[], wall=time.perf_counter() - t0, n=len(ids))


def cmd_timing(args, spec, paths, log):
    """Measure and extrapolate the full official run on this machine (printed and saved to <results>/timing.json).
    Streams are measured only on runs this mode may evaluate (dev: EN-dev S8; held-out runs are refused when asked
    for and otherwise extrapolated from en_S8_s1 by their number of test items, read from the item metadata)."""
    runs = select_runs(args, spec, MATRIX_RUNS, HELD_OUT, paths, log)
    spec1 = dict(spec, root=str(paths.root))
    _init_worker(spec1)
    per_run = {}
    for r, c in runs:
        t0 = time.perf_counter()
        _DATA.clear()
        get_data(r, c)
        load = time.perf_counter() - t0
        x = job_timing(dict(what="matrix", run=r, cond=c, p=0.25, seed=0))
        per_run[f"{r}/{c}"] = dict(load=load, **{k: x[k] for k in ("wall", "save", "size", "n", "n_methods")})
        log(f"  matrix stream {r}/{c}: n={x['n']} methods={x['n_methods']} run {x['wall']:.1f}s save {x['save']:.1f}s "
            f"({x['size'] / 1024:.0f} KB), load {load:.1f}s")
    # adaptive: the most expensive settings (budget 1) per defence on en_S8_s1
    adapt = {}
    if ("en_S8_s1", "u") in runs and not args.no_adaptive:
        for dname in defences(spec, [x for x in (args.defences or "").split(",") if x] or None):
            for family, kw, _ in attacker_settings(spec, dname):
                if kw["budget"] != 1.0 or (family == "reputation_aware" and kw["thr"] != 0.8):
                    continue
                try:
                    x = job_timing(dict(what="adaptive", run="en_S8_s1", cond="u", seed=0, defence=dname,
                                        family=family, kw=kw))
                    if x["wall"] is None:
                        log(f"  adaptive {dname}: skipped ({x['skipped'][:80]})")
                        break
                    adapt.setdefault(dname, {})[family] = x["wall"]
                    log(f"  adaptive {dname} {family} b=1: {x['wall']:.1f}s")
                except Exception as e:
                    log(f"  adaptive {dname} {family}: {type(e).__name__}: {e}")
    # bootstrap: one multi_boot of en_S8_s1's shape in a single-threaded worker (as the stats workers run)
    bj = dict(kind="timing", what="boot", n=per_run.get("en_S8_s1/u", {}).get("n", 3847), S=len(STREAM_SEEDS),
              M=len(make_specs([m.name for m in method_set(None, None, spec)])), B=args.B)
    got = []
    run_jobs([bj], spec1, 1, lambda r: got.append(r), force_pool=True)
    if not got[0]["ok"]:
        log(got[0]["error"])
    boot = got[0]["out"]["wall"] if got[0]["ok"] else float("nan")
    log(f"  bootstrap B={args.B} ({bj['M']} units, n={bj['n']}, S={bj['S']}, single-threaded worker): {boot:.1f}s")
    # parallel throughput on en_S8_s1
    par = None
    if args.parallel and args.jobs > 1 and ("en_S8_s1", "u") in runs:
        k = args.parallel
        jobs = [dict(kind="timing", what="matrix", run="en_S8_s1", cond="u", p=0.25, seed=s) for s in range(k)]
        t0 = time.perf_counter()
        walls = []
        run_jobs(jobs, spec1, args.jobs, lambda r: walls.append(r["out"]["wall"] + r["out"]["save"]) if r["ok"]
                 else log(r["error"]))
        el = time.perf_counter() - t0
        par = dict(streams=k, jobs=args.jobs, elapsed=el, mean_stream=float(np.mean(walls)) if walls else None,
                   throughput=k / el)
        log(f"  parallel probe: {k} en_S8_s1 streams on {args.jobs} workers in {el:.1f}s (mean per stream "
            f"{par['mean_stream']:.1f}s incl. save, worker start-up included)")
    # extrapolation (stream cost ~ items x methods; every p / schedule costs about the same as p = .25)
    def n_labels(n):
        return (sum(1 for Tv in FARM_T if Tv == "half" or int(Tv) < n) + 1 + 3 + len(SD_BUDGETS)
                + len(RUSH_BUDGETS))
    stream = {k: v["wall"] + v["save"] for k, v in per_run.items()}
    matrix_s = sum(stream[k] * len(P_GRID) * len(STREAM_SEEDS) for k in stream)
    sampled_s = sum(stream[f"{r}/{c}"] * len(P_GRID) * len(SHORT_SEEDS) for r, c in SAMPLED_RUNS
                    if f"{r}/{c}" in stream)
    sched_s = sum(stream[k] * n_labels(per_run[k]["n"]) * len(STREAM_SEEDS) for k in stream)
    s8 = stream.get("en_S8_s1/u")
    n8 = per_run["en_S8_s1/u"]["n"] if s8 else None
    held, n_test = {}, {}
    for r, c in list(MATRIX_RUNS) + list(HELD_OUT):  # item metadata only (split field): no answer is read
        if f"{r}/{c}" not in per_run:
            n_test[f"{r}/{c}"] = sum(it["split"] == "test" for it in T.load_items(DATA, T.RUNS[r]))
    if s8:  # runs not measured (held out in dev / not local): en_S8_s1's stream time scaled by the test size
        for k, nt in n_test.items():
            held[k] = s8 * nt / n8
        matrix_s += sum(v * len(P_GRID) * len(STREAM_SEEDS) for v in held.values())
        sched_s += sum(v * n_labels(n_test[k]) * len(STREAM_SEEDS) for k, v in held.items())
    n_ra = len(A.ReputationAware.GRID["thr"]) * len(RA_BUDGETS)
    adapt_s = 0.0
    if adapt and s8:
        # every setting costed at its family's budget-1 time on en_S8_s1 (the most expensive budget: upper bound),
        # scaled by the adaptive runs' test sizes (mp_S8_s1 included: official)
        per_def = [n_ra * v.get("reputation_aware", 0.0) + len(DA_BUDGETS) * v.get("detector_aware", 0.0)
                   for v in adapt.values()]
        n_def = len(defences(spec))  # defence instances (krum / multi_krum: 5 tie seeds each)
        sizes = [per_run[f"{r}/{c}"]["n"] if f"{r}/{c}" in per_run else n_test.get(f"{r}/{c}", n8)
                 for r, c in ADAPTIVE_RUNS + ADAPTIVE_HELD_OUT]
        adapt_s = float(np.mean(per_def)) * n_def * (sum(sizes) / n8) * len(SHORT_SEEDS)
        da1 = [v["detector_aware"] for v in adapt.values() if "detector_aware" in v]
        adapt_s += (float(np.mean(da1)) if da1 else 0.0) * (len(DA_BUDGETS) + 1) * n_def * len(SHORT_SEEDS)  # lub
    n_boot = (len(runs) + len(held)) * 2 * len(P_GRID) + len(SAMPLED_RUNS) * (len(P_GRID) - 1)  # + NLI/non-NLI
    stats_s = n_boot * boot
    J = args.jobs
    eff = 1.0
    if par and par["mean_stream"] and s8:
        eff = min(1.0, par["throughput"] * s8 / J)
    control_s = (s8 or 0.0) * len(P_GRID) * len(STREAM_SEEDS)  # en_S8_s1 / u round-0 methods: <= a matrix stream
    serial = dict(matrix=matrix_s, matrix_sampled=sampled_s, schedules=sched_s, adaptive=adapt_s, stats=stats_s,
                  control_tu=control_s)
    wall = {k: v / (J * eff) for k, v in serial.items()}
    out = dict(utc=now_utc(), jobs=J, parallel_efficiency=eff, per_run=per_run, adaptive_b1=adapt, bootstrap_s=boot,
               parallel=par, held_out_scaled=held, held_out_n_test=n_test, serial_seconds=serial, wall_seconds=wall,
               settings_per_defence=n_ra + len(DA_BUDGETS))
    write_json(paths.results / "timing.json", out, indent=1)
    log("estimate for the full official run (serial CPU-hours -> wall hours with "
        f"{J} workers, parallel efficiency {eff:.2f}):")
    for k in serial:
        log(f"  {k:15s} {serial[k] / 3600:7.2f} h -> {wall[k] / 3600:6.2f} h")
    log(f"  {'total':15s} {sum(serial.values()) / 3600:7.2f} h -> {sum(wall.values()) / 3600:6.2f} h")
    return 0


# ======================================================================================================== main
def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--dev", action="store_true", help="development mode (class defaults; no held-out data)")
    common.add_argument("--root", default=None, help="base directory of p4j_results[_dev] / p4j_tables[_dev] "
                                                     "(default data/)")
    common.add_argument("--allow-code-change", action="store_true", help="dev only: continue a results directory "
                                                                         "produced by different code")
    common.add_argument("--runs", default=None, help="run/cond,... (default: all applicable)")
    common.add_argument("--seeds", default=None, help="stream seeds, e.g. 0-19 or 0,1")
    common.add_argument("--jobs", type=int, default=None, help="worker processes (default: min(4, cpu_count-2) for streams, "
                                                               f"min({STATS_JOBS}, cpu_count-2) for stats: a stats "
                                                               "worker peaks at about 0.5 GB)")
    common.add_argument("--max-items", type=int, default=None, help="dev only: N evenly spaced test items")
    common.add_argument("--quiet", action="store_true")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("matrix", parents=[common])
    m.add_argument("--ps", default=None, help="attack rates (default P_GRID)")
    m.add_argument("--extras", choices=("flood", "sampled"), default="flood")
    s = sub.add_parser("schedules", parents=[common])
    s.add_argument("--labels", default=None, help="only schedule labels starting with one of these (comma list)")
    a = sub.add_parser("adaptive", parents=[common])
    a.add_argument("--defences", default=None)
    a.add_argument("--attackers", default=None, help="only attacker settings whose name starts with one of these "
                                                     "(comma list; partial runs and tests)")
    a.add_argument("--no-lub", action="store_true", help="skip largest_undetected_budget")
    ct = sub.add_parser("control_tu", parents=[common])
    ct.add_argument("--ps", default=None, help="attack rates (default P_GRID)")
    ct.add_argument("--extras", choices=("flood", "sampled"), default="flood")
    st = sub.add_parser("stats", parents=[common])
    st.add_argument("--B", type=int, default=10000)
    st.add_argument("--boot-seed", type=int, default=0)
    sub.add_parser("tables", parents=[common])
    v = sub.add_parser("verify", parents=[common])
    v.add_argument("--version", default=None, help=f"a historical frozen config version to verify read-only "
                                                   f"({sorted(HISTORICAL)}; default: {CONFIG_VERSION}, the official "
                                                   f"one)")
    t = sub.add_parser("timing", parents=[common])
    t.add_argument("--B", type=int, default=10000)
    t.add_argument("--defences", default=None)
    t.add_argument("--no-adaptive", action="store_true")
    t.add_argument("--parallel", type=int, default=0, help="also run N en_S8_s1 streams on --jobs workers")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.jobs is None:
        cpu = max(1, (os.cpu_count() or 2) - 2)
        args.jobs = min(STATS_JOBS if args.cmd == "stats" else MAX_JOBS, cpu)
    log = (lambda *a: None) if args.quiet else (lambda *a: print(*a, flush=True))
    paths = Paths(args.root, args.dev)
    if args.cmd == "verify":
        try:
            spec = load_spec(args)
        except Refusal as e:
            spec = e
        return cmd_verify(args, spec, paths, log)
    try:
        spec = load_spec(args)
        log(f"p4_journal {args.cmd}: mode {spec['mode'].upper()}, provenance {spec['prov_id']}, results "
            f"{paths.results}")
        if args.cmd != "timing":
            paths.results.mkdir(parents=True, exist_ok=True)
            check_provenance(paths, spec, args.allow_code_change, log)
            reconcile_index(paths, log)
        fn = dict(matrix=cmd_matrix, schedules=cmd_schedules, adaptive=cmd_adaptive, stats=cmd_stats,
                  tables=cmd_tables, timing=cmd_timing, control_tu=cmd_control_tu)[args.cmd]
        return fn(args, spec, paths, log)
    except Refusal as e:
        print(f"REFUSED: {e}", flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
