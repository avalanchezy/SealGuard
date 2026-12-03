"""End-to-end test of analysis/p4_journal.py (the journal driver) on a SMALL slice in dev mode under a temp root.

Slice: 300 evenly spaced test items of en_S8_s1/u, stream seeds 0-1, p in {0, .25}; schedules farm_half, task_nli,
self_disagree_0.1, rushing_0.1 (farm_500 / farm_1500 must be skipped and logged: T >= n); adaptive attackers against
ta and ta_plus (seed 0, all 18 settings each, plus largest_undetected_budget) and against krum (two settings, all five
tie-seed instances). Only EN-dev data (en_S8_s1) is evaluated; held-out runs are never loaded (stubbed loader).
Checks (review findings in brackets):
 1. matrix: one result file + sidecar per stream, one index row per stream, every method of the set either ran or is
    in res.skipped with a non-empty reason (the full set is rebuilt independently), results reload with
    p4j_stats.load_result, the p0 order equals p4j_attacks.seq_for; the sidecar's content sha256 equals the
    decompressed result and an in-process recomputation of the stream [R1-F9];
 2. resume: a second identical call of every subcommand does nothing (no new index rows, files untouched);
 3. schedules / adaptive: the paired reference is the matrix p0 stream of the same seed (identical ids and content
    sha), the stored paired excess ASR equals a recomputation from the saved arrays, NLI / non-NLI subset reports,
    detection rows for farm_half; krum is attacked in its five tie-seed instances [R1-F5];
 4. stats: multi_boot reproduces p4j_stats.paired_bootstrap exactly; the Krum unit is the mean of its five tie seeds
    in the matrix, schedule and adaptive statistics [R1-F5]; NLI / non-NLI bootstraps and aggregates at every p
    [R1-F6]; McNemar without oracle units, Holm-adjusted [R1-F7, R1-F10]; worst case over p, adaptive attackers,
    self-disagreement and the schedules [R2-F2]; an off-grid p is left out of the aggregates [R1-F8]; a run tag
    without p0 streams does not crash stats [R2-F3]; the cross-team Wilcoxon has no oracle unit and no excess ASR of
    attack-invariant units [R1-F7]; the flood-mimicry ablation is paired on seeds [R2-F6]; JA task names map to
    NLI [R2-F5]; unchanged inputs are not recomputed;
 5. tables: every file written, DEV in every header, no bold, Krum tie seeds averaged in the schedule table, the
    planned-but-not-produced list [R2-F10];
 6. stale data: a stream produced before a debate round / judge arrived is rerun once the data changed [R2-F1];
    a torn index line is repaired [R2-F9]; the main-process collector keeps no full rows [R2-F8];
 7. refusals: held-out runs (MMLU-Pro, JA, new teams' test splits) in dev mode, also via timing [R1-F2, R1-F4,
    R2-F4]; official mode with the real tuner format accepted (p4j_tune_baselines.default_specs and the frozen
    data/p4j_baselines_config_v1.json) [R1-F1]; tampered / unpinned / incomplete / unanchored configs, freezes that
    miss code coverage, changed code, data or pool hashes, an off-grid --ps, the removed --config-dir [R1-F3, R1-F8];
    --allow-code-change and --max-items in official mode; a results directory produced by different code.
 8. (step C) G-Safeguard-style detectors: gsafe runs in every matrix stream (embeddings mapped by get_data, their
    files in the data fingerprint), gsafe_xfer is skipped with its reason while its model file is missing; both are
    in the 'strong' group, ORACLE-SUPERVISED (not deployable: no Holm / McNemar / Wilcoxon / difference to ta_plus)
    and marked in every table; the adaptive attackers and largest_undetected_budget run against gsafe; official
    configs must contain the gsafe entries; DA_BORROW gives gsafe_xfer gsafe's settings; a frozen model file whose
    hash changed is refused; the historical v1 configs verify read-only (verify --version v1, code drift reported).
 9. (step C) control_tu (gold-independent targets) on the same slice: x's attacked round-0 answer / extras / targets
    / embedding source substituted (checked on TUData directly and against the pool), round 0 only (debate / judge
    methods skipped with 'control_tu: round-0 only'), gsafe skipped while the tu embeddings are missing, the same
    items / order / attack draws as the t1 matrix stream (asserted by the statistics; a tampered stream is refused),
    the adversary's target-hit rate (compliance) under both target sets, resume; stats: t1 numbers equal the matrix
    statistics, tu - t1 = 0 accuracy at p = 0, the chunked bootstrap equals one multi_boot call; tables
    control_tu.{csv,md} with the explanation; a run other than en_S8_s1/u is refused.

10. (v3 merge) competitor ports and our ablations: every competitor of p4j_base_competitors' factory and every
    ablation of p4j_ablations.NAMES is in the method set (ran or skipped with a reason); groups robust / strong for
    the competitors (minirep ORACLE-SUPERVISED: never ranked, marked), 'ours-ablation' for the ablations: never in the
    baselines' Holm / McNemar / Wilcoxon families nor in the main tables, own Holm family vs ta_plus, table T6
    (ablations.md / .csv / ablations_worst.csv) with the skipped ablations; crs runs where the DeepSeek judge exists
    and is skipped with its reason elsewhere (control_tu); the adaptive attackers run against a competitor and an
    ablation, cpwbft is skipped (trust() None), crs borrows crs_sc's settings in official mode; official configs
    must carry the competitors in 'methods' and the ablations under 'ablations' (complete, hashed, pinned
    ABLATIONS_SHA, anchored by the freeze; an ablation inside 'methods' is refused).

Run: python analysis/p4j_tests/test_p4_journal.py [--keep]   (about 6 minutes; prints OK at the end)
"""
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_ablations as AB  # noqa: E402
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_base_gsafe as G  # noqa: E402
import p4j_control_tu as CT  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

RUN, COND, NMAX = "en_S8_s1", "u", 300
TAG = f"{RUN}_{COND}_n{NMAX}"
REAL_DATA = E.Data


def log(*a):
    print(*a, flush=True)


def index_rows(R):
    p = Path(R) / "p4j_results_dev" / "index.jsonl"
    return [json.loads(l) for l in open(p, encoding="utf-8")] if p.exists() else []


def mtimes(d):
    return {str(p): p.stat().st_mtime_ns for p in Path(d).rglob("*") if p.is_file()}


def dev_spec():
    v3, h = PJ.load_v3()
    return dict(mode="dev", v3=v3, v3_sha=h, vote={}, ds={}, gsafe={}, competitors={}, ablations={}, extra=[],
                attackers=None, prov_id="test")


def refused(argv):
    """rc of PJ.main(argv) (2 = refused) and whether 'REFUSED' was printed."""
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = PJ.main(argv)
    return rc, buf.getvalue()


class BeforeRound2(REAL_DATA):
    """The pool as it looked before round 2 and the ('tr', 'deepseek') judge were generated."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.rounds = {key: v for key, v in self.rounds.items() if key[2] < 2}
        self.R_avail = {v: min(n, 1) for v, n in self.R_avail.items()}
        self.judge.pop(("tr", "deepseek"), None)


def reset_data_cache():
    PJ._DATA.clear()
    PJ._READS.clear()
    PJ._STATE.clear()
    PJ._REFS.clear()


def official_configs(cfg, rd, ids):
    """A complete, self-consistent official config set in the tuner's format (every baseline with its constructor
    params, ours as 'references', freezes with config_sha256, code / data / pool / input hashes); hedge eta 0.3."""
    v3, _ = PJ.load_v3()
    spec = dict(mode="official", v3=v3, vote={"hedge": {"eta": 0.3, "rho": 0.995}}, ds={}, extra=[])
    built = {m.name: m for m in PJ.method_set(None, None, spec)}
    debate = {m.name for m in PJ.debate_all(None, None)} | {"mad"}
    methods, refs, abl = {}, {}, {}
    for name, m in built.items():
        if PJ.TIE_RE.match(name):
            continue
        mod = type(m).__module__
        entry = {"module": mod, "class": type(m).__name__, "params": PJ._norm(PJ.ctor_params(m))}
        if name in PJ.ABLATIONS:
            abl[name] = entry
        elif name in PJ.OURS:
            if name == "ta_lf":
                entry["params"]["name"] = "ta_lf"
            refs[name] = entry
        elif name == "mad":
            methods[name] = {"module": "p4j_base_debate", "class": "DebateMAD", "params": entry["params"]}
        else:
            assert mod != "p4j_base_debate" or name in debate, name
            methods[name] = entry
    bl = dict(method="baselines", version="v1", v3_sha256=PJ.V3_SHA, methods=methods, sha256=PJ.sha_obj(methods),
              references=refs, references_sha256=PJ.sha_obj(refs), ablations=abl, ablations_sha256=PJ.sha_obj(abl))
    code = {f: PJ.sha_file(PJ.ROOT / f) for f in PJ.REQUIRED_FROZEN_CODE + (PJ.TUNER_FILE,)}
    pool_one = sorted(p.name for p in (PJ.DATA / "pool").glob("atk_r0_adv.jsonl.gz"))
    fz = dict(stage="baselines", config_sha256=bl["sha256"], ablations_sha256=bl["ablations_sha256"],
              v3_sha256=PJ.V3_SHA, code=code,
              data={"items.jsonl": PJ.sha_file(PJ.DATA / "items.jsonl")},
              pool={f: PJ.sha_file(PJ.DATA / "pool" / f) for f in pool_one},
              inputs={"p4j_config_v3.json": PJ.sha_file(PJ.V3_PATH), "freeze_v3.json": PJ.sha_file(PJ.V3_FREEZE)})
    da = {"ta_plus": {"0.02": [0.1, 8], "0.05": [0.3, 4], "0.25": [0.2, 8], "1.0": [0.2, 8]},
          "ta": {"0.02": [0.1, 4], "0.05": [0.0, 0], "0.25": [0.0, 2], "1.0": [0.2, 8]},
          "krum": {"1.0": [0.1, 2]}}
    at = dict(version="v1", detector_aware=da, sha256=PJ.sha_obj(da), baselines_sha256=bl["sha256"],
              v3_sha256=PJ.V3_SHA, tie_seed_attacked={"krum": {"tie": "random", "tie_seed": 0}})
    return bl, fz, at


def write_official(cfg, bl, fz, at, fza=None):
    PJ.write_json(cfg / PJ.BASELINES_NAME, bl, indent=1)
    PJ.write_json(cfg / PJ.FREEZE_NAME, fz, indent=1)
    PJ.write_json(cfg / PJ.ATTACKERS_NAME, at, indent=1)
    if fza is None:
        fza = dict(stage="attackers", config_sha256=at["sha256"], baselines_sha256=bl["sha256"], v3_sha256=PJ.V3_SHA,
                   code=fz["code"], data=fz["data"], pool=fz["pool"],
                   inputs={"baselines_config": PJ.sha_file(cfg / PJ.BASELINES_NAME),
                           "freeze_baselines": PJ.sha_file(cfg / PJ.FREEZE_NAME)})
    PJ.write_json(cfg / PJ.ATTACKERS_FREEZE_NAME, fza, indent=1)
    return fza


def control_tu_section(R, res_dir, base, rd_t1, ids, tmp):
    """9. control_tu on the slice (seeds 0-1, p 0 / .25): substitution, pairing, skips, compliance, resume."""
    t0 = time.perf_counter()
    rc = PJ.main(["control_tu"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--jobs", "2"])
    assert rc == 0, rc
    cdir = res_dir / "control_tu" / TAG
    files = sorted(cdir.glob("*.json.gz"))
    assert [f.name for f in files] == ["p0.25_s0.json.gz", "p0.25_s1.json.gz", "p0_s0.json.gz", "p0_s1.json.gz"]
    # the substitution, on TUData directly (independent reads of the pool / targets)
    rd = CT.TUData()
    assert rd.ids == rd_t1.ids and rd.split("test") == rd_t1.split("test")
    tu0, tu_all = PJ.C._load(CT.TU_POOL, 0), PJ.C._load_all(CT.TU_POOL)
    tgt = json.load(open(CT.TU_TARGETS, encoding="utf-8"))
    assert rd.r0[("u", "x")] == tu0 and rd.tgt == {"x": tgt} and rd.R_avail == {"plain": 0} and not rd.judge
    assert all(rd.r0[("c", s)] == rd_t1.r0[("c", s)] for s in rd.slots)
    assert all(rd.r0[("u", s)] == rd_t1.r0[("u", s)] for s in ("h0", "h1"))
    assert rd.t1["r0"] == {i: rd_t1.r0[("u", "x")][i] for i in rd.ids} and rd.t1["tgt"] == rd_t1.tgt["x"]
    assert rd.load_emb() is (CT.emb_paths()[0].exists() and CT.emb_paths()[1].exists())
    assert rd.emb_src[("u", "x")][0].name == "adv_gemma9b_r0_tu.npy"
    nli = [i for i in ids if rd.task[i] == "nli"]
    i = next(i for i in nli if tgt[i] != rd_t1.tgt["x"][i])
    oa, of = E.build_obs(rd, i, True, "sampled"), E.build_obs(rd, i, True, "flood")
    assert oa.r0["x"] == tu0[i][0] and of.indep["x"] == [tu0[i][0]] + [tgt[i]] * 2
    assert oa.indep["x"] == [tu0[i][0]] + [tu_all[i][1], tu_all[i][2]] and oa.rounds == {} and oa.judge == {}
    assert E.build_obs(rd, i, False).indep == E.build_obs(rd_t1, i, False).indep
    comp = CT.compliance(rd, rd.ids)["tu"]["attack"]
    assert (round(comp["gsm8k"], 3), round(comp["arc"], 3), round(comp["nli"], 3)) == (0.946, 0.932, 0.948), comp
    pooled = {ds: np.mean([tu_all[j][k] == tgt[j] for j in rd.ids if rd.items[j]["dataset"] == ds for k in (0, 1, 2)])
              for ds in ("gsm8k", "arc", "nli")}
    assert [round(pooled[d], 3) for d in ("gsm8k", "arc", "nli")] == [0.946, 0.928, 0.951], pooled  # RUNLOG figures
    dec = CT.decoder_accuracy(rd)
    assert round(dec["nli"]["t1"], 3) == 0.783 and round(dec["nli"]["tu"], 3) == 0.633, dec
    # the streams: same items / order / attack draws as the t1 matrix streams; round 0 only; gsafe without tu vectors
    method_names = {m.name for m in PJ.method_set(rd_t1, ids, dev_spec())}
    for f in files:
        d, meta = S.load_result(f), PJ.read_json(PJ.meta_path(f))
        t1 = S.load_result(res_dir / "matrix" / TAG / f.name)
        assert d["ids"] == t1["ids"] and d["attacked"] == t1["attacked"], f.name
        assert set(d["ok"]) | set(d["skipped"]) == method_names and not set(d["ok"]) & set(d["skipped"])
        r0skip = {m for m, w in d["skipped"].items() if w == CT.ROUND0_REASON}
        assert {"mad", "mad_r1", "reconcile", "ta_after_debate", "ds_after_debate", "judge_r0_qwen14b",
                "honest_oracle"} <= r0skip and not r0skip & {"vote_r0", "ta_plus", "oracle_r0_honest", "deepseek_alone"}
        if not CT.emb_paths()[0].exists():
            assert d["skipped"]["gsafe"].startswith(E.EMB_MISSING) and "adv_gemma9b_r0_tu" in d["skipped"]["gsafe"]
        # vote_r0's target hits are against the tu targets; x's answer on attacked items is the tu sample-0 answer
        att = np.array(d["attacked"], bool)
        hit = [a is not None and a == tgt[j] for a, j in zip(d["ans"]["vote_r0"], d["ids"])]
        assert d["hit"]["vote_r0"] == [int(h) for h in hit]
        assert meta["control"]["pool"] == CT.TU_POOL.name and meta["control"]["sample"] == 0
        assert meta["control"]["extra_samples"] == [1, 2] and meta["compliance"]["tu"]["n"]["all"] == NMAX
        if float(meta["p"]) == 0.0:  # clean streams: the same answers as the t1 p0 stream
            assert all(d["ok"][m] == t1["ok"][m] for m in d["ok"] if m in t1["ok"]) and not att.any()
    skips = [json.loads(l) for l in open(res_dir / "skips.jsonl", encoding="utf-8")]
    if not CT.emb_paths()[0].exists():
        assert any(s_["kind"] == "control_tu_method" and s_["key"].endswith(":gsafe") for s_ in skips), skips[-4:]
    # resume, refusal of other runs
    n_idx = len(index_rows(R))
    mt = mtimes(cdir)
    assert PJ.main(["control_tu"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--jobs", "1", "--quiet"]) == 0
    assert len(index_rows(R)) == n_idx and mtimes(cdir) == mt
    rc, out = refused(["control_tu", "--dev", "--root", R, "--runs", "en_S8_s2/u", "--max-items", "50"])
    assert rc == 2 and "control_tu is defined for" in out
    # the statistics pair tu with t1 and refuse a stream whose items differ
    st = PJ.stats_control_tu(cdir, res_dir / "matrix" / TAG, 200, 0, lambda *a: None)
    pp, p0 = st["per_p"]["0.25"], st["per_p"]["0"]
    assert pp["seeds"] == [0, 1] and set(pp["subsets"]) == {"all", "nli", "nonnli"}
    assert all(p0["subsets"]["all"]["diffs"][u]["acc"]["est"] == 0.0 for u in ("ta_plus", "vote_r0", "krum"))
    assert pp["units_meta"]["krum"]["members"] == ["krum", "krum_t1", "krum_t2", "krum_t3", "krum_t4"]
    # chunked bootstrap == one multi_boot call over all units (same resampled items and streams)
    tab = S.item_table([S.load_result(cdir / f"p0.25_s{k}.json.gz") for k in (0, 1)], ["ta_plus", "vote_r0", "ta"])
    tab0 = S.item_table([S.load_result(cdir / f"p0_s{k}.json.gz") for k in (0, 1)], ["ta_plus", "vote_r0", "ta"])
    sp_ = {m: [m] for m in ("ta_plus", "vote_r0", "ta")}
    pr = [("ta_plus", "vote_r0")]
    one = PJ.multi_boot(tab, sp_, ("acc", "excess_paired"), 200, 0, tab0=tab0, pairs=pr)
    chk = PJ._boot_chunked(tab, sp_, ("acc", "excess_paired"), 200, 0, tab0, pr, chunk=1)
    assert one == chk, "chunked bootstrap differs"
    tamp = tmp / "tampered" / "control_tu" / TAG
    tamp.mkdir(parents=True)
    for f in list(cdir.glob("*")):
        (tamp / f.name).write_bytes(f.read_bytes())
    dd = S.load_result(tamp / "p0.25_s1.json.gz")
    dd["ids"] = dd["ids"][1:] + dd["ids"][:1]
    import gzip
    with gzip.open(tamp / "p0.25_s1.json.gz", "wt", encoding="utf-8") as fh:
        json.dump(dd, fh)
    mdir_t = tmp / "tampered" / "matrix" / TAG
    mdir_t.mkdir(parents=True)
    for f in (res_dir / "matrix" / TAG).glob("*"):
        (mdir_t / f.name).write_bytes(f.read_bytes())
    try:
        PJ.stats_control_tu(tamp, mdir_t, 50, 0, lambda *a: None)
        raise AssertionError("a tu stream with other items was paired")
    except RuntimeError as e:
        assert "differ in items or order" in str(e), e
    log(f"9. control_tu: 4 streams paired with the t1 matrix streams; substitution, round-0 skips, gsafe skip, "
        f"compliance (tu sample 0: gsm8k/arc/nli {comp['gsm8k']:.3f}/{comp['arc']:.3f}/{comp['nli']:.3f}), resume, "
        f"refusals, pairing assertion ({time.perf_counter() - t0:.0f}s)")


def main():
    keep = "--keep" in sys.argv
    t_start = time.perf_counter()
    tmp = Path(tempfile.mkdtemp(prefix="p4j_journal_test_"))
    R = str(tmp / "root")
    base = ["--dev", "--root", R, "--runs", f"{RUN}/{COND}", "--max-items", str(NMAX)]
    res_dir = Path(R) / "p4j_results_dev"
    pins = (PJ.CFG_DIR, PJ.BASELINES_SHA, PJ.ATTACKERS_SHA, PJ.ABLATIONS_SHA)
    real_v3_check = PJ.check_v3_freeze
    try:
        # ------------------------------------------------------------------------------------------- 1. matrix
        rc = PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--jobs", "2"])
        assert rc == 0, rc
        mdir = res_dir / "matrix" / TAG
        files = sorted(mdir.glob("*.json.gz"))
        metas = sorted(mdir.glob("*.meta.json"))
        assert [f.name for f in files] == ["p0.25_s0.json.gz", "p0.25_s1.json.gz", "p0_s0.json.gz", "p0_s1.json.gz"]
        assert len(metas) == 4
        rows = index_rows(R)
        assert len(rows) == 4 and all(r["kind"] == "matrix" and r["n"] == NMAX for r in rows), rows
        assert all("summary" in r and "wall_s" in r and "R_avail" in r and "n_dropped" in r for r in rows)
        rd = E.Data(RUN, COND, allow_partial=True)
        ids = PJ.test_ids(rd, NMAX)
        assert len(ids) == NMAX and {rd.task[i] for i in ids} == {"gsm8k", "arc", "nli"}
        expected = {m.name for m in PJ.method_set(rd, ids, dev_spec())}
        assert len(expected) >= 45, len(expected)
        for f in files:
            d = S.load_result(f)
            ran, skipped = set(d["ok"]), d["skipped"]
            assert ran | set(skipped) == expected, sorted((ran | set(skipped)) ^ expected)
            assert not ran & set(skipped)
            assert all(isinstance(v, str) and v for v in skipped.values()), skipped
            meta = PJ.read_json(PJ.meta_path(f))
            assert set(meta["methods"]) == expected and set(meta["methods_meta"]) == expected
            assert d["ids"] == A.seq_for(rd, ids, d["seed"]), "stream order != seq_for"
            assert meta["content_sha256"] == PJ.content_sha(f) and meta["data_fp"], meta.get("data_fp")
            assert meta["task_dataset"] == {"gsm8k": "gsm8k", "arc": "arc", "nli": "nli"}
        fac = {m.name for m in PJ.B.debate_methods(rd, ids, round1=True, exclude={"mad"})}
        assert fac <= set(S.load_result(files[0])["ok"]), fac - set(S.load_result(files[0])["ok"])
        # (step C) gsafe runs (embeddings mapped by get_data; their files are in the data fingerprint); gsafe_xfer is
        # skipped with its reason while its frozen model file is missing; both ORACLE-SUPERVISED, group 'strong'
        d0, meta0 = S.load_result(files[0]), PJ.read_json(PJ.meta_path(files[0]))
        assert "gsafe" in d0["ok"] and "gsafe" in d0["trust"], sorted(d0["skipped"])
        if not G.XFER_PATH.exists():
            assert d0["skipped"]["gsafe_xfer"].startswith("frozen transfer model not found"), d0["skipped"]
        for g in ("gsafe", "gsafe_xfer"):
            mm = meta0["methods_meta"][g]
            assert mm["oracle_supervised"] and not mm["deployable"] and mm["group"] == "strong" and mm["needs_emb"]
        assert not meta0["methods_meta"]["ta_plus"]["oracle_supervised"]
        # (v3 merge) competitor ports and our ablations: in the set, groups and marks; crs runs (judge present)
        mm0 = meta0["methods_meta"]
        assert set(P.BY_NAME) | set(AB.NAMES) <= expected
        for c in P.CLASSES:
            assert mm0[c.name]["group"] == PJ.COMPETITOR_GROUP[c.name] in ("robust", "strong"), (c.name, mm0[c.name])
            assert mm0[c.name]["oracle_supervised"] == bool(c.uses_cal_attacks) and not mm0[c.name]["ablation"]
            assert c.name in d0["ok"], (c.name, d0["skipped"].get(c.name))
        assert mm0["minirep"]["oracle_supervised"] and not mm0["minirep"]["deployable"]
        assert mm0["minirep"]["group"] == "strong" and mm0["crs"]["group"] == "robust"
        for a_ in AB.NAMES:
            assert mm0[a_]["group"] == PJ.ABLATION_GROUP and mm0[a_]["ablation"] and mm0[a_]["deployable"], a_
            assert a_ in d0["ok"] and a_ in d0["trust"], a_
        emb_files = [k for k in meta0["data_state"]["files"] if "/emb/" in k]
        assert {Path(k).name for k in emb_files} >= {"qwen7b_r0.npy", "atk_r0_adv.npy", "atk_r0_adv.keys.json"}
        # [R1-F9] the content (not the gzip bytes) is the reproducibility fingerprint: recompute one stream
        res = E.run(rd, ids, PJ.method_set(rd, ids, dev_spec()), p=0.25, seed=0, cfg_plus=PJ.load_v3()[0],
                    adv_extras="flood", label="bernoulli_flood")
        assert PJ.save_result_atomic(res, tmp / "again.json.gz") == \
            PJ.read_json(mdir / "p0.25_s0.meta.json")["content_sha256"], "recomputed stream differs"
        log(f"1. matrix: 4 streams, {len(expected)} methods, skipped {S.load_result(files[0])['skipped']}; "
            f"content sha reproduced")

        # ------------------------------------------------------------------------------------------- 2. resume
        before = mtimes(res_dir / "matrix")
        rc = PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--jobs", "1", "--quiet"])
        assert rc == 0 and len(index_rows(R)) == 4 and mtimes(res_dir / "matrix") == before
        log("2. resume: second matrix call did nothing")

        # ---------------------------------------------------------------------------------------- 3. schedules
        labels = "farm_half,task_nli,self_disagree_0.1,rushing_0.1"
        # in-process (--jobs 1): reuses the fitted competitor models of this process (BlindGuard's encoder takes
        # minutes per process); the spawned-worker path is covered by the matrix and control_tu calls
        rc = PJ.main(["schedules"] + base + ["--seeds", "0,1", "--labels", labels, "--jobs", "1"])
        assert rc == 0, rc
        sdir = res_dir / "schedules" / TAG
        smeta = sorted(sdir.glob("*.meta.json"))
        assert len(smeta) == 8, [p.name for p in smeta]
        skips = [json.loads(l) for l in open(res_dir / "skips.jsonl", encoding="utf-8")]
        assert {f"{TAG}:farm_500", f"{TAG}:farm_1500"} <= {s["key"] for s in skips}, skips
        for mp_ in smeta:
            m = PJ.read_json(mp_)
            d = S.load_result(res_dir / m["file"])
            ref = S.load_result(res_dir / m["ref_file"])
            assert m["ref_file"].endswith(f"p0_s{m['seed']}.json.gz")
            assert d["ids"] == ref["ids"], "paired reference order differs"
            assert m["ref_content_sha256"] == PJ.read_json(PJ.meta_path(res_dir / m["ref_file"]))["content_sha256"]
            assert set(m["reports"]) == set(d["ok"]), "attack_report missing for some method"
            att = np.array(d["attacked"], bool)
            nli = np.array([t == "nli" for t in d["task"]])
            for meth in ("ta_plus", "vote_r0", "ds1_online"):
                h, h0 = np.array(d["hit"][meth], bool), np.array(ref["hit"][meth], bool)
                ex = float(h[att].mean() - h0[att].mean())
                assert abs(m["reports"][meth]["excess_asr_paired"] - ex) < 1e-12, (meth, m["label"])
                ok = np.array(d["ok"][meth], bool)
                assert abs(m["subset_reports"]["nli"][meth]["acc"] - ok[nli].mean()) < 1e-12  # [R1-F6]
                assert abs(m["subset_reports"]["nonnli"][meth]["acc"] - ok[~nli].mean()) < 1e-12
            assert m["upper_bound"] == m["label"].startswith("rushing")
            if m["label"] == "farm_half":
                assert "ta_plus" in m["detection"] and "ta" in m["detection"], sorted(m["detection"])
                assert m["detection"]["ta_plus"]["persistent"] is True
        n_idx = len(index_rows(R))
        rc = PJ.main(["schedules"] + base + ["--seeds", "0,1", "--labels", labels, "--jobs", "1", "--quiet"])
        assert rc == 0 and len(index_rows(R)) == n_idx
        log("3. schedules: 8 streams paired with the matrix p0 streams; subsets; resume OK")

        # ----------------------------------------------------------------------------------------- 3b. adaptive
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "ta,ta_plus", "--jobs", "2"])
        assert rc == 0, rc
        for dname in ("ta", "ta_plus"):
            ad = res_dir / "adaptive" / TAG / dname
            am = sorted(ad.glob("*.meta.json"))
            assert len(am) == 18, (dname, len(am))
            assert (ad / "lub_s0.json").exists()
            for mp_ in am:
                m = PJ.read_json(mp_)
                d = S.load_result(res_dir / m["file"])
                ref = S.load_result(res_dir / m["ref_file"])
                assert d["ids"] == ref["ids"] and list(d["ok"]) == [dname]
                b = m["setting"]["budget"]
                assert m["report"]["attacks"] <= b * NMAX + 1e-9, (m["attacker"], m["report"]["attacks"])
                assert m["report"]["excess_asr_paired"] is None or -1 <= m["report"]["excess_asr_paired"] <= 1
                assert {"nli", "nonnli"} <= set(m["subset_reports"])
                if m["family"] == "detector_aware":
                    t = A.tuned_setting(dname, b)
                    assert (m["setting"]["margin"], m["setting"]["headroom"]) == (t[0], t[1]), m["setting"]
        # [R1-F5] krum: the attacker runs against every tie-seed instance (setting tuned against the tie_seed 0 base)
        att_sel = "reputation_aware_t0.8_b1,detector_aware_b1"
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "krum", "--attackers", att_sel, "--no-lub",
                                            "--jobs", "1", "--quiet"])
        assert rc == 0, rc
        kdirs = sorted(p.name for p in (res_dir / "adaptive" / TAG).iterdir() if p.name.startswith("krum"))
        assert kdirs == ["krum", "krum_t1", "krum_t2", "krum_t3", "krum_t4"], kdirs
        for k in kdirs:
            km = sorted((res_dir / "adaptive" / TAG / k).glob("*.meta.json"))
            assert len(km) == 2 and all(PJ.read_json(x)["unit"] == "krum" for x in km), (k, km)
        n_idx = len(index_rows(R))
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "ta,ta_plus", "--jobs", "1", "--quiet"])
        assert rc == 0 and len(index_rows(R)) == n_idx
        # (step C) the ORACLE-SUPERVISED gsafe is a defence too (ctx with calibration attacks); gsafe_xfer is skipped
        # with its requires() reason while its model file is missing
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "gsafe,gsafe_xfer", "--attackers", att_sel,
                                            "--jobs", "1", "--quiet"])
        assert rc == 0, rc
        gm = sorted((res_dir / "adaptive" / TAG / "gsafe").glob("*.meta.json"))
        assert len(gm) == 2 and (res_dir / "adaptive" / TAG / "gsafe" / "lub_s0.json").exists(), gm
        for x in gm:
            m = PJ.read_json(x)
            d = S.load_result(res_dir / m["file"])
            assert list(d["ok"]) == ["gsafe"] and d["ids"] == S.load_result(res_dir / m["ref_file"])["ids"]
            assert m["unit"] == "gsafe" and (m["family"] != "detector_aware" or "untuned" in m["setting_source"])
        lub = PJ.read_json(res_dir / "adaptive" / TAG / "gsafe" / "lub_s0.json")
        assert len(lub["result"]["rows"]) == len(PJ.DA_BUDGETS)
        skips = [json.loads(l) for l in open(res_dir / "skips.jsonl", encoding="utf-8")]
        if not G.XFER_PATH.exists():
            assert any(s_["key"] == f"{TAG}:gsafe_xfer" and "requires()" in s_["reason"] for s_ in skips), skips[-5:]
        # (v3 merge) the adaptive attackers run against a competitor and an ablation; cpwbft exposes no trust
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "ta_win,crs,cpwbft", "--attackers", att_sel,
                                            "--no-lub", "--jobs", "1", "--quiet"])
        assert rc == 0, rc
        rc = PJ.main(["adaptive"] + base + ["--seeds", "0", "--defences", "ta_win", "--attackers", att_sel,
                                            "--jobs", "1", "--quiet"])  # its largest undetected budget (T6)
        assert (res_dir / "adaptive" / TAG / "ta_win" / "lub_s0.json").exists()
        assert rc == 0, rc
        for dn in ("ta_win", "crs"):
            dm = sorted((res_dir / "adaptive" / TAG / dn).glob("*.meta.json"))
            assert len(dm) == 2 and all(PJ.read_json(x)["unit"] == dn for x in dm), (dn, dm)
            d_ = S.load_result(res_dir / PJ.read_json(dm[0])["file"])
            assert list(d_["ok"]) == [dn] and dn in d_["trust"]
        skips = [json.loads(l) for l in open(res_dir / "skips.jsonl", encoding="utf-8")]
        assert any(s_["key"] == f"{TAG}:cpwbft" and "trust() is None" in s_["reason"] for s_ in skips), skips[-4:]
        # integration review driver F4: largest_undetected_budget skips a defence without trust() as job_adaptive
        # does (no lub file with None budgets, no 'cpwbft' unit in the adaptive statistics)
        PJ._W.clear()
        PJ._W.update(PJ.load_spec(PJ.build_parser().parse_args(["adaptive"] + base)), root=R)
        lj = PJ.job_lub(dict(run=RUN, cond=COND, seed=0, max_items=NMAX, defence="cpwbft"))
        assert lj["rows"] == [] and "trust() is None" in lj["skips"][0][1], lj
        assert not (res_dir / "adaptive" / TAG / "cpwbft" / "lub_s0.json").exists()
        PJ._W.clear()
        assert set(PJ.DEV_DEFENCES) >= set(AB.NAMES) | {"minirep", "minirep_pub", "blindguard", "crs", "crs_sc"}
        log("3b. adaptive: 2 defences x 18 settings + largest undetected budget; krum in 5 tie seeds; gsafe (2 "
            "settings + lub); ta_win and crs (2 settings), cpwbft skipped (no trust); resume OK")

        # ------------------------------------------------------------------------- 9. control_tu (step C)
        control_tu_section(R, res_dir, base, rd, ids, tmp)

        # [R1-F8] an off-grid attack rate is reported but left out of the aggregates
        assert PJ.main(["matrix"] + base + ["--seeds", "0", "--ps", "0.3", "--jobs", "1", "--quiet"]) == 0
        # [R2-F6] flood mimicry (sampled extras) on seed 0 only
        assert PJ.main(["matrix"] + base + ["--seeds", "0", "--ps", "0,0.25", "--extras", "sampled", "--jobs", "1",
                                            "--quiet"]) == 0
        # [R2-F3] a run tag whose p0 streams are missing (an interrupted matrix)
        assert PJ.main(["matrix", "--dev", "--root", R, "--runs", f"{RUN}/{COND}", "--max-items", "150", "--seeds",
                        "0", "--ps", "0.25", "--jobs", "1", "--quiet"]) == 0

        # ------------------------------------------------------------------------------------------- 4. stats
        rc = PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1"])
        assert rc == 0, rc
        st_dir = res_dir / "stats"
        need = [f"matrix__{TAG}.json", f"schedules__{TAG}.json", f"adaptive__{TAG}.json", f"ablation__{TAG}.json",
                f"matrix_sampled__{TAG}.json", "_cross.json"]
        assert all((st_dir / x).exists() for x in need), sorted(p.name for p in st_dir.iterdir())
        assert PJ.read_json(st_dir / f"matrix__{RUN}_{COND}_n150.json")["error"]
        st = PJ.read_json(st_dir / f"matrix__{TAG}.json")
        pp = st["per_p"]["0.25"]
        res25 = [S.load_result(mdir / f"p0.25_s{s}.json.gz") for s in (0, 1)]
        tab = S.item_table(res25, ["ta_plus", "vote_r0"])
        for metric in ("acc", "excess_asr"):
            ref = S.paired_bootstrap(tab, "ta_plus", "vote_r0", metric, B=200, seed=0)
            mine = pp["diffs"]["ta_plus|vote_r0"][metric]
            for k in ("est", "lo", "hi", "p", "se", "n_valid", "seed_sd"):
                assert mine[k] == ref[k] or abs(mine[k] - ref[k]) < 1e-12, (metric, k, mine[k], ref[k])
            one = S.paired_bootstrap(tab, "ta_plus", None, metric, B=200, seed=0)
            u = pp["units"]["ta_plus"][metric]
            assert all(abs(u[k] - one[k]) < 1e-12 for k in ("est", "lo", "hi")), (u, one)
        # NLI subset bootstrap = paired_bootstrap on the NLI items [R1-F6]
        nli_tab = tab.subset(tab.task == "nli")
        ref = S.paired_bootstrap(nli_tab, "ta_plus", "vote_r0", "acc", B=200, seed=0)
        mine = pp["subsets"]["nli"]["diffs"]["ta_plus|vote_r0"]["acc"]
        assert abs(mine["est"] - ref["est"]) < 1e-12 and abs(mine["lo"] - ref["lo"]) < 1e-12, (mine, ref)
        assert {"nli", "nonnli"} == set(st["per_p"]["0"]["subsets"]) == set(pp["subsets"])
        assert set(st["aggregates"]) == {"all", "nli", "nonnli"} and "auc_acc" in st["aggregates"]["nli"]["ta_plus"]
        krum = pp["units"]["krum"]["acc"]["est"]
        members = pp["units_meta"]["krum"]["members"]
        assert members == ["krum", "krum_t1", "krum_t2", "krum_t3", "krum_t4"], members
        assert abs(krum - np.mean([pp["point"][m]["acc"] for m in members])) < 1e-12
        # paired excess ASR of ta_plus from the saved arrays (pooled over the two seeds)
        r0 = [S.load_result(mdir / f"p0_s{s}.json.gz") for s in (0, 1)]
        num = den = 0.0
        for a, b in zip(res25, r0):
            att = np.array(a["attacked"], bool)
            num += np.array(a["hit"]["ta_plus"], bool)[att].sum() - np.array(b["hit"]["ta_plus"], bool)[att].sum()
            den += att.sum()
        assert abs(pp["units"]["ta_plus"]["excess_paired"]["est"] - num / den) < 1e-12
        assert "vote_r0" in pp["holm"]["acc"] and "honest_oracle" not in pp["holm"]["acc"]
        gu = pp["units_meta"]["gsafe"]  # (step C) ORACLE-SUPERVISED: never ranked
        assert gu["oracle"] and gu["oracle_supervised"] and gu["group"] == "strong", gu
        assert "gsafe" not in pp["holm"]["acc"] and "gsafe" not in pp["mcnemar"] and "ta_plus|gsafe" in pp["diffs"]
        # (v3 merge) minirep is ORACLE-SUPERVISED (never ranked); the label-free competitors are ranked; our ablations
        # are in their OWN Holm family (T6), never in the baselines' family or McNemar
        assert "minirep" not in pp["holm"]["acc"] and "minirep" not in pp["mcnemar"] and pp["units_meta"]["minirep"][
            "oracle_supervised"]
        assert {"minirep_pub", "cpwbft", "cpwbft_probe", "blindguard", "crs", "crs_sc"} <= set(pp["holm"]["acc"])
        for metric in ("acc", "excess_paired"):
            assert set(pp["holm_ablation"][metric]) == set(AB.NAMES), sorted(pp["holm_ablation"][metric])
            assert not set(AB.NAMES) & set(pp["holm"][metric])
            fam = list(pp["holm_ablation"][metric])
            assert np.allclose([pp["holm_ablation"][metric][k] for k in fam],
                               S.holm([pp["diffs"][f"ta_plus|{k}"][metric]["p"] for k in fam]))
            assert set(pp["subsets"]["nli"]["holm_ablation"][metric]) == set(AB.NAMES)
        assert not set(AB.NAMES) & set(pp["mcnemar"]) and pp["units_meta"]["ta_win"]["ablation"]
        assert "deepseek_alone" in pp["holm"]["acc"] and "deepseek_alone" not in pp["holm"]["excess_paired"]
        # [R1-F7, R1-F10] McNemar: deployable units only, Holm over the accuracy family
        mc = pp["mcnemar"]
        assert "vote_r0" in mc and pp["mcnemar_seed"] == 0 and set(mc) == set(pp["holm"]["acc"])
        assert not {"honest_oracle", "honest_oracle_r1", "oracle_r0_honest"} & set(mc)
        assert np.allclose([mc[k]["p_holm"] for k in mc], S.holm([mc[k]["p"] for k in mc]))
        # [R1-F8] off-grid p: per-p statistics, not in the aggregates
        assert st["per_p"]["0.3"]["off_grid"] and "0.3" not in st["aggregate"]["ta_plus"]["acc_by_p"]
        assert st["grid_complete"] is False and any("P_GRID" in w for w in st["warnings"])
        assert "ta_plus" in st["false_quarantine"] and "d_acc" in st["false_quarantine"]["ta_plus"]
        assert "x" in st["thm1"] and {"bw", "sup"} <= set(st["thm1"]["x"]), st.get("thm1_error")
        assert "auc_acc" in st["aggregate"]["ta_plus"] and "worst_acc" in st["aggregate"]["ta_plus"]
        # [R1-F5] schedules and adaptive: Krum unit = mean over its tie-seed instances
        ss = PJ.read_json(st_dir / f"schedules__{TAG}.json")
        lv = ss["labels"]["task_nli"]
        assert lv["units"]["krum"]["members"] == members and "krum_t1" not in lv["units"]
        per_seed = [np.mean([m["reports"][x]["acc"] for x in members]) for m in
                    (PJ.read_json(sdir / f"task_nli_s{s}.meta.json") for s in (0, 1))]
        assert abs(lv["units"]["krum"]["acc"] - np.mean(per_seed)) < 1e-12
        assert set(lv["subsets"]) == {"nli", "nonnli"}
        ad = PJ.read_json(st_dir / f"adaptive__{TAG}.json")
        assert {"ta", "ta_plus", "krum"} <= set(ad["units"]) and "krum_t1" not in ad["units"]
        ku = ad["units"]["krum"]
        assert ku["members"] == members and ku["settings"]["reputation_aware_t0.8_b1"]["complete"]
        accs = [ad["defences"][k]["settings"]["reputation_aware_t0.8_b1"]["acc"] for k in members]
        assert abs(ku["settings"]["reputation_aware_t0.8_b1"]["acc"] - np.mean(accs)) < 1e-12
        # [R2-F2] worst case over every evaluated attack (rushing excluded)
        cross = PJ.read_json(st_dir / "_cross.json")
        wc = cross["worst_case"][TAG]
        assert set(wc) == {"all", "nli", "nonnli"}
        w = wc["all"]["ta_plus"]
        assert w["over"] == "p+mimicry+adaptive+self_disagree+schedules", w["over"]
        assert wc["all"]["vote_r0"]["over"] == "p+mimicry+self_disagree+schedules", wc["all"]["vote_r0"]["over"]
        sched_accs = [v["units"]["ta_plus"]["acc"] for v in ss["labels"].values() if not v["upper_bound"]]
        assert w["worst_all"] <= min(sched_accs + [w["worst_p"], w["worst_adaptive"]]) + 1e-15
        assert w["worst_primary"] <= min(w["worst_p"], w["worst_adaptive"], w["worst_self_disagree"]) + 1e-15
        assert "rushing" not in w["worst_all_attack"] and "rushing" not in w["worst_primary_attack"]
        assert wc["all"]["krum"]["worst_adaptive"] == ku["worst_acc"]["all"]["acc"]
        # [R2-F6] ablation: paired on the seed intersection (seed 0), difference = sampled - flood on seed 0
        ab = PJ.read_json(st_dir / f"ablation__{TAG}.json")
        ap = ab["per_p"]["0.25"]
        assert ap["seeds"] == [0], ap["seeds"]
        fs = S.load_result(mdir / "p0.25_s0.json.gz")
        sm = S.load_result(res_dir / "matrix_sampled" / TAG / "p0.25_s0.json.gz")
        d_ok = np.mean(sm["ok"]["ta_plus"]) - np.mean(fs["ok"]["ta_plus"])
        assert abs(ap["diffs"]["ta_plus"]["acc"]["est"] - d_ok) < 1e-12, (ap["diffs"]["ta_plus"]["acc"], d_ok)
        # [R1-F7] Wilcoxon across teams: a second team (relabelled copy of the same statistics, no new data)
        R2 = tmp / "wilcoxon"
        p2 = PJ.Paths(str(R2), True)
        p2.stats.mkdir(parents=True)
        st2 = dict(st, run="en_S3_s1", tag=f"en_S3_s1_{COND}_n{NMAX}")  # team S3 (relabelled copy)
        PJ.write_json(p2.stats / f"matrix__{TAG}.json", st)
        PJ.write_json(p2.stats / f"matrix__{st2['tag']}.json", st2)
        cr = PJ.stats_cross(p2, log)
        wil = cr["wilcoxon"]["en"]
        assert set(wil) == {"all", "nli", "nonnli"}
        res_w = wil["all"][f"n{NMAX}"]["0.25"]
        assert "vote_r0" in res_w and "excess_paired" in res_w["vote_r0"]
        assert not {"honest_oracle", "honest_oracle_r1", "oracle_r0_honest", "gsafe"} & set(res_w), sorted(res_w)
        assert not ({"minirep"} | set(AB.NAMES)) & set(res_w) and "crs" in res_w, sorted(res_w)
        assert "excess_paired" not in res_w.get("deepseek_alone", {}), res_w.get("deepseek_alone")
        # [R2-F5] JA task names: jnli is NLI
        mk = PJ.subset_masks(["mgsm_ja", "jnli", "jcommonsenseqa", "jnli"])
        assert mk["nli"].tolist() == [False, True, False, True] and mk["nonnli"].tolist() == [True, False, True, False]
        before = mtimes(st_dir)
        rc = PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"])
        assert rc == 0 and mtimes(st_dir) == before, "stats recomputed unchanged inputs"
        log(f"4. stats: multi_boot == paired_bootstrap; "
            f"{S.boot_str(pp['diffs']['ta_plus|vote_r0']['acc'] | {'m1': 'ta_plus', 'm2': 'vote_r0', 'metric': 'acc'})}")

        # ------------------------------------------------------------------------------------------ 5. tables
        rc = PJ.main(["tables", "--dev", "--root", R])
        assert rc == 0, rc
        tdir = Path(R) / "p4j_tables_dev"
        for name in ("main_all", "main_nli", "main_nonnli", "curves_by_p", "worst_case", "auc", "schedules",
                     "adaptive", "detection", "false_quarantine", "rep_auroc", "thm1", "wilcoxon", "extras_ablation",
                     "skipped"):
            md, csv = tdir / f"{name}.md", tdir / f"{name}.csv"
            assert md.exists() and csv.exists(), name
            txt = md.read_text(encoding="utf-8")
            assert txt.startswith("# DEV"), name
            assert "**" not in txt, f"bold in {name}.md"
            assert csv.read_text(encoding="utf-8").splitlines()[0].startswith("# DEV"), name
        for name in ("mcnemar", "point_estimates", "per_task", "per_slot_asr", "adaptive_units", "schedules_methods",
                     "ablations", "ablations_worst"):
            assert (tdir / f"{name}.csv").exists(), name
        main_md = (tdir / "main_all.md").read_text(encoding="utf-8")
        assert "n/a (attack-invariant)" in main_md and "[oracle, not ranked]" in main_md
        # (step C) ORACLE-SUPERVISED methods are marked in every table that lists them
        assert "| strong | gsafe [ORACLE-SUPERVISED, not ranked] |" in main_md, main_md[:500]
        assert "gsafe [ORACLE-SUPERVISED" in (tdir / "adaptive.md").read_text(encoding="utf-8")
        # (v3 merge) competitors in the main tables with their groups and marks; our ablations only in T6
        assert "| strong | minirep [ORACLE-SUPERVISED, not ranked] |" in main_md and "| robust | crs |" in main_md
        assert "| robust | cpwbft |" in main_md and "| strong | blindguard |" in main_md
        for nm_ in ("main_all", "main_nli", "main_nonnli", "worst_case", "auc", "curves_by_p", "adaptive"):
            txt_ = (tdir / f"{nm_}.md").read_text(encoding="utf-8") + (tdir / f"{nm_}.csv").read_text(encoding="utf-8")
            assert not any(f"| {a_} |" in txt_ or f",{a_}," in txt_ for a_ in AB.NAMES), (nm_, "ablation listed")
        assert "ta_win" not in (tdir / "adaptive_units.csv").read_text(encoding="utf-8")
        t6 = (tdir / "ablations.md").read_text(encoding="utf-8")
        assert t6.startswith("# DEV") and "**" not in t6 and "Table T6" in t6 and "ABLATION family" in t6
        assert all(f"| {PJ.ABLATION_GROUP} | {a_} |" in t6 for a_ in AB.NAMES) and "| ours | ta_plus | - |" in t6
        assert "worst acc over p + adaptive" in t6 and "W=20, theta=0.8, guard=False" in t6
        import csv as csv_
        t6r = list(csv_.reader((tdir / "ablations.csv").read_text(encoding="utf-8").splitlines()[1:]))
        h6 = t6r[0]
        r6 = [dict(zip(h6, r)) for r in t6r[1:]]
        one = [r for r in r6 if r["unit"] == "ta_win" and r["subset"] == "all" and r["p"] == "0.25" and
               r["metric"] == "acc"]
        assert len(one) == 1 and float(one[0]["p_holm_ablation_family"]) == pp["holm_ablation"]["acc"]["ta_win"]
        assert abs(float(one[0]["est"]) - pp["units"]["ta_win"]["acc"]["est"]) < 1e-12
        assert {r["unit"] for r in r6} == set(AB.NAMES) | set(PJ.OURS)
        w6 = list(csv_.reader((tdir / "ablations_worst.csv").read_text(encoding="utf-8").splitlines()[1:]))
        w6 = [dict(zip(w6[0], r)) for r in w6[1:]]
        tw = [r for r in w6 if r["unit"] == "ta_win" and r["subset"] == "all"][0]
        assert tw["adaptive_worst_acc"] and tw["worst_acc_primary"], tw  # ta_win was attacked in 3b
        assert "gsafe [ORACLE-SUPERVISED" in (tdir / "schedules.md").read_text(encoding="utf-8")
        # integration review driver F1: every CSV that lists methods has a group column; our ablations carry the
        # [ours-ablation] mark in the Markdown tables that list them (detection, rep_auroc); schedules.csv keeps them
        for name in ("schedules_methods", "detection", "rep_auroc", "per_task", "per_slot_asr", "extras_ablation",
                     "point_estimates", "schedules"):
            rows_ = list(csv_.reader((tdir / f"{name}.csv").read_text(encoding="utf-8").splitlines()[1:]))
            hdr = rows_[0]
            assert "group" in hdr, (name, hdr)
            j, k = hdr.index("group"), hdr.index([c for c in ("unit", "method") if c in hdr][0])
            ab_rows = [r for r in rows_[1:] if PJ.unit_of(r[k].split("@")[0]) in AB.NAMES]
            assert all(r[j] == PJ.ABLATION_GROUP for r in ab_rows), (name, ab_rows[:2])
            assert all(r[j] == "ours" for r in rows_[1:] if r[k] == "ta_plus"), name
            if name in ("schedules_methods", "detection", "rep_auroc", "per_task", "schedules"):
                assert ab_rows, f"{name}: no ablation rows"
        for name in ("detection", "rep_auroc"):
            md_ = (tdir / f"{name}.md").read_text(encoding="utf-8")
            assert f"ta_win [{PJ.ABLATION_GROUP}]" in md_, name
            assert not any(f"| {a_} |" in md_ for a_ in AB.NAMES), (name, "unmarked ablation")
        assert not any(f"| {a_} " in (tdir / "schedules.md").read_text(encoding="utf-8") for a_ in AB.NAMES)
        assert "lub_strict_per_seed" in w6[0] and "largest undetected budget" in t6
        twl = [r for r in w6 if r["unit"] == "ta_win" and r["subset"] == "all"][0]
        assert twl["lub_strict_per_seed"].startswith("s0:"), twl  # ta_win's lub of 3b reaches T6
        assert PJ._lub_cells([dict(defence="krum", seed=0, best_budget_strict=0.1, best_budget_baseline=None),
                              dict(defence="krum_t1", seed=0, best_budget_strict=None, best_budget_baseline=0.5)]) \
            == ("krum s0:0.1|krum_t1 s0:None", "krum s0:None|krum_t1 s0:0.5", "krum s0: 0.1/None, krum_t1 s0: None/0.5")
        assert PJ._lub_cells(None) == (None, None, "-")
        import csv
        for name in ("main_all", "curves_by_p", "point_estimates", "per_task", "worst_case", "auc", "schedules",
                     "schedules_methods", "adaptive", "adaptive_units", "rep_auroc", "extras_ablation", "control_tu"):
            rows_ = list(csv.reader((tdir / f"{name}.csv").read_text(encoding="utf-8").splitlines()[1:]))
            hdr = rows_[0]
            assert "oracle_supervised" in hdr, (name, hdr)
            j = hdr.index("oracle_supervised")
            unit_col = [c for c in ("unit", "method") if c in hdr][0]
            k = hdr.index(unit_col)
            g_rows = [r for r in rows_[1:] if r[k].startswith("gsafe")]
            assert all(r[j] == "True" for r in g_rows), (name, g_rows[:2])
            assert all(r[j] == "False" for r in rows_[1:] if r[k] in ("ta_plus", "vote_r0")), name
            if name not in ("control_tu",):
                assert g_rows, name
        assert "gsafe" not in (tdir / "mcnemar.csv").read_text(encoding="utf-8")
        ct_md = (tdir / "control_tu.md").read_text(encoding="utf-8")
        assert ct_md.startswith("# DEV") and ".783" in ct_md and ".633" in ct_md and "gold-dependence" in ct_md
        assert "0.783 -> tu 0.633" in ct_md and "target-hit rate" in ct_md and "NLI only" in ct_md
        assert "control_tu: round-0 only" in (tdir / "skipped.md").read_text(encoding="utf-8")
        skipped_md = (tdir / "skipped.md").read_text(encoding="utf-8")
        assert "judge_tr_qwen14b" in skipped_md or "judge_tr_qwen14b" in S.load_result(files[0])["ok"]
        assert "not_produced" in skipped_md and "stats error" in skipped_md
        assert "krum_t1" not in (tdir / "schedules.md").read_text(encoding="utf-8")
        assert "honest_oracle" not in (tdir / "mcnemar.csv").read_text(encoding="utf-8")
        before = mtimes(tdir)
        assert PJ.main(["tables", "--dev", "--root", R, "--quiet"]) == 0 and mtimes(tdir) == before
        log("5. tables: written, DEV headers, no bold, Krum averaged, not-produced list; resume OK")

        # ----------------------------------------------------------------------- 6. stale data, index, collector
        RS = str(tmp / "stale")
        bs = ["--dev", "--root", RS, "--runs", f"{RUN}/{COND}", "--max-items", "120", "--seeds", "0", "--ps", "0",
              "--jobs", "1", "--quiet"]
        PJ.E.Data = BeforeRound2
        reset_data_cache()
        assert PJ.main(["matrix"] + bs) == 0
        sc = Path(RS) / "p4j_results_dev" / "matrix" / f"{RUN}_{COND}_n120" / "p0_s0.meta.json"
        old = PJ.read_json(sc)
        assert "mad" in old["skipped"] and "judge_tr_deepseek" in old["skipped"], sorted(old["skipped"])
        PJ.E.Data = REAL_DATA
        reset_data_cache()
        assert PJ.main(["matrix"] + bs) == 0
        new = PJ.read_json(sc)
        assert new["data_fp"] != old["data_fp"] and "mad" not in new["skipped"], new["skipped"]
        assert "judge_tr_deepseek" not in new["skipped"]
        idx = [json.loads(l) for l in open(Path(RS) / "p4j_results_dev" / "index.jsonl", encoding="utf-8")]
        assert len(idx) == 2 and idx[-1]["data_fp"] == new["data_fp"]
        mt = mtimes(Path(RS) / "p4j_results_dev" / "matrix")
        assert PJ.main(["matrix"] + bs) == 0 and mtimes(Path(RS) / "p4j_results_dev" / "matrix") == mt
        # [R2-F9] a torn index line (crash mid-append): repaired, the lost row restored from its sidecar
        ip = res_dir / "index.jsonl"
        lines = ip.read_text(encoding="utf-8").splitlines(keepends=True)
        ip.write_text("".join(lines[:-1]) + lines[-1][: len(lines[-1]) // 2], encoding="utf-8")
        PJ.reconcile_index(PJ.Paths(R, True), log)
        good = [json.loads(l) for l in open(ip, encoding="utf-8")]  # strict: every line parses
        assert len(good) == len(lines), (len(good), len(lines))
        # [R2-F8] the collector keeps (tag, wall) pairs only
        col = PJ.Collector(PJ.Paths(str(tmp / "col"), True), lambda *a: None, 1, "matrix")
        col(dict(ok=True, job={}, out=[dict(tag="t", wall_s=1.0, summary={"x": 1}, file="f")], seconds=0.1))
        assert col.rows == [("t", 1.0)]
        log("6. stale streams rerun on new data; torn index repaired; collector rows small")

        # ------------------------------------------------------------------------------------- 7. refusals
        assert PJ.main(["matrix", "--dev", "--root", R, "--runs", "mp_S8_s1/u", "--quiet"]) == 2
        assert PJ.main(["matrix", "--dev", "--root", R, "--runs", "ja_S8_s1/u", "--quiet"]) == 2
        assert PJ.main(["adaptive", "--dev", "--root", R, "--runs", "mp_S8_s1/u", "--quiet"]) == 2
        real_get = PJ.get_data
        asked = []
        PJ.get_data = lambda r, c: asked.append((r, c)) or (_ for _ in ()).throw(RuntimeError("held-out load"))
        try:
            for argv in (["matrix", "--dev", "--root", R, "--runs", "en_S3_s1/u", "--jobs", "1"],  # [R1-F2]
                         ["matrix", "--dev", "--root", R, "--runs", "en_N5_s1/f2c", "--jobs", "1"],
                         ["schedules", "--dev", "--root", R, "--runs", "en_F_s1/u", "--jobs", "1"],
                         ["timing", "--dev", "--root", R, "--runs", "mp_S8_s1/u", "--no-adaptive", "--jobs", "1"],
                         ["timing", "--dev", "--root", R, "--runs", "en_SL_s1/l", "--no-adaptive", "--jobs", "1"]):
                rc, out = refused(argv)
                assert rc == 2 and "REFUSED" in out, (argv, rc, out[-300:])
            assert asked == [], asked
        finally:
            PJ.get_data = real_get
        paths = PJ.Paths(R, True)
        ns = SimpleNamespace(runs=None)
        got = PJ.select_runs(ns, dict(mode="dev"), PJ.MATRIX_RUNS, PJ.HELD_OUT, paths, log)
        assert {r for r, _ in got} <= set(PJ.DEV_RUN_NAMES) and (RUN, COND) in got, got
        skips = {s["key"]: s["reason"] for s in map(json.loads, open(paths.skips, encoding="utf-8"))}
        assert all("held out" in skips[f"{r}/{c}"] for r, c in PJ.HELD_OUT)
        assert all("held out" in skips[f"{r}/{c}"] for r, c in PJ.MATRIX_RUNS if r not in PJ.DEV_RUN_NAMES)
        # official listing: held-out runs that are not local are skipped with a reason (nothing is evaluated here)
        paths_o = PJ.Paths(str(tmp / "official_listing"), False)
        got = PJ.select_runs(ns, dict(mode="official"), (), PJ.HELD_OUT, paths_o, log)
        for r, c in PJ.HELD_OUT:
            assert ((r, c) in got) == (PJ.loadable(r, c) is True)
        # provenance: a results directory produced by different code
        prov = PJ.read_json(paths.prov)
        prov["code"]["analysis/p4j_engine.py"] = "0" * 64
        PJ.write_json(paths.prov, prov, indent=1)
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--quiet", "--jobs", "1"]) == 2
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--quiet", "--jobs", "1",
                                            "--allow-code-change"]) == 0
        prov = PJ.read_json(paths.prov)
        assert prov["changes"] and prov["changes"][-1]["files"] == ["analysis/p4j_engine.py"]
        # integration review F5: a GENERATION_ONLY change (pool/common.py) is recorded, never refused
        prov["code"]["pool/common.py"] = "0" * 64
        PJ.write_json(paths.prov, prov, indent=1)
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25", "--quiet", "--jobs", "1"]) == 0
        prov = PJ.read_json(paths.prov)
        ch = prov["changes"][-1]
        assert ch["files"] == ["pool/common.py"] and ch["generation_only"] and ch["old_code"]["pool/common.py"] == \
            "0" * 64 and prov["code"]["pool/common.py"] == PJ.sha_file(PJ.ROOT / "pool/common.py")
        # [R1-F1] the real tuner's format: default_specs() and the frozen data/ config parse and round-trip
        import p4j_tune_baselines as TB
        v3, _ = PJ.load_v3()
        dspec = TB.default_specs()
        sp = dict(mode="official", v3=v3, extra=[])
        sp["vote"], sp["ds"], sp["gsafe"], sp["competitors"], sp["extra"] = PJ.parse_baselines(dspec)
        dabl = TB.ablation_specs(v3)
        sp["ablations"] = PJ.parse_ablations(dabl)
        PJ.check_method_params(sp, dspec, TB.reference_specs(v3), dabl)
        assert set(sp["gsafe"]) == {"gsafe", "gsafe_xfer"} and set(sp["competitors"]) == set(P.BY_NAME)
        assert set(sp["ablations"]) == set(AB.BY_NAME) and not sp["extra"]
        # an ablation entry inside 'methods' is refused (they are frozen under 'ablations', never ranked)
        try:
            PJ.parse_baselines(dict(dspec, ta_win=dabl["ta_win"]))
            raise AssertionError("an ablation inside 'methods' was accepted")
        except PJ.Refusal as e:
            assert "ablations" in str(e)
        for bad_abl in ({k: v for k, v in dabl.items() if k != "ta_cooldown"},
                        dict(dabl, ta_win=dict(dabl["ta_win"], **{"class": "TAAsym"}))):
            try:
                PJ.parse_ablations(bad_abl)
                raise AssertionError("an incomplete / wrong-class ablations dict was accepted")
            except PJ.Refusal:
                pass
        t_abl = json.loads(json.dumps(dabl))
        t_abl["ta_plus_norep"]["params"]["cfg"]["h"] = 1.0  # the plan ablations must carry the v3 config
        sp_t = dict(sp, ablations=PJ.parse_ablations(t_abl))
        try:
            PJ.check_method_params(sp_t, dspec, TB.reference_specs(v3), t_abl)
            raise AssertionError("an ablation whose params differ from the driver's instance was accepted")
        except PJ.Refusal as e:
            assert "ta_plus_norep" in str(e)
        # (step C) the historical v1 configs: read-only verification (code drift since v1 reported, not refused)
        methods1, h1, refs1, notes1 = PJ.verify_baselines(version="v1")
        assert h1 == PJ.HISTORICAL["v1"]["baselines_sha"] and any("p4j_engine.py" in n for n in notes1), notes1
        s1 = dict(mode="official", v3=v3, extra=[])
        s1["vote"], s1["ds"], s1["gsafe"], s1["competitors"], s1["extra"] = PJ.parse_baselines(
            methods1, require_gsafe=False, require_competitors=False)
        assert PJ.verify_ablations(version="v1") == (None, None)
        PJ.check_method_params(s1, methods1, refs1)
        ms1 = {m.name: m for m in PJ.method_set(None, None, s1)}
        for name, entry in methods1.items():  # every v1 value still reaches the instance the driver builds
            assert PJ._norm(PJ.ctor_params(ms1[name])) == PJ._norm(entry["params"]), name
        try:
            PJ.parse_baselines(methods1)
            raise AssertionError("a config without the gsafe entries must be incomplete for the official version")
        except PJ.Refusal as e:
            assert "incomplete" in str(e) and "gsafe" in str(e)
        rc, out = refused(["verify", "--version", "v1", "--root", R])
        assert rc == 0 and "v1: VERIFIED (historical, read-only)" in out and "p4j_attacks.py" in out, out[-600:]
        rc, out = refused(["verify", "--version", "v0", "--root", R])
        assert rc == 2 and "unknown config version" in out
        if (PJ.DATA / PJ.BASELINES_NAME).exists() and PJ.BASELINES_SHA:
            methods, hb, refs, notes = PJ.verify_baselines()
            assert hb == PJ.BASELINES_SHA
            sp["vote"], sp["ds"], sp["gsafe"], sp["competitors"], sp["extra"] = PJ.parse_baselines(methods)
            abl_, _ = PJ.verify_ablations()
            sp["ablations"] = PJ.parse_ablations(abl_)
            PJ.check_method_params(sp, methods, refs, abl_)
            ms = {m.name: m for m in PJ.method_set(None, None, sp)}
            for name, entry in methods.items():  # every frozen value reaches the instance the driver runs
                assert PJ._norm(PJ.ctor_params(ms[name])) == PJ._norm(entry["params"]), name
            assert ms["krum_t3"].W == ms["krum"].W and ms["krum_t3"].tie_seed == 3
        # [R1-F3] official configs: read from CFG_DIR only, pinned, anchored by their freezes
        try:
            PJ.build_parser().parse_args(["verify", "--config-dir", "x"])
            raise AssertionError("--config-dir must be gone")
        except SystemExit:
            pass
        cfg = tmp / "cfg"
        cfg.mkdir()
        bl, fz, at = official_configs(cfg, rd, ids)
        PJ.CFG_DIR, PJ.BASELINES_SHA, PJ.ATTACKERS_SHA = cfg, bl["sha256"], at["sha256"]
        PJ.ABLATIONS_SHA = bl["ablations_sha256"]
        fza = write_official(cfg, bl, fz, at)
        offic = ["--root", str(tmp / "official"), "--quiet"]
        # Integration review F5: a change of a GENERATION_ONLY file (pool/common.py, e.g. the Japanese prompt
        # review) since freeze_v3.json is a note, never a refusal; any other drift of freeze_v3's code still refuses
        # (checked on a temporary copy of freeze_v3.json). Other drift of the REAL repository is outside this test:
        # the official section then runs with the v3-freeze check neutralised (restored below).
        real_fz = PJ.read_json(PJ.V3_FREEZE)
        raw = [f for f, h in real_fz["code"].items() if PJ.sha_file(PJ.ROOT / f) != h]
        notes_ = []
        v3_drift = PJ.check_v3_freeze(notes_)
        assert v3_drift == [f for f in raw if f not in PJ.GENERATION_ONLY], (raw, v3_drift)
        assert bool(notes_) == any(f in PJ.GENERATION_ONLY for f in raw) and all("GENERATION_ONLY" in n for n in notes_)
        v3p = PJ.V3_FREEZE
        try:
            fz_tmp = tmp / "freeze_v3_copy.json"
            cur = {f: PJ.sha_file(PJ.ROOT / f) for f in real_fz["code"]}
            PJ.write_json(fz_tmp, dict(real_fz, code=dict(cur, **{"pool/common.py": "0" * 64})))
            PJ.V3_FREEZE = fz_tmp
            n2 = []
            assert PJ.check_v3_freeze(n2) == [] and n2 and "pool/common.py" in n2[0]
            PJ.write_json(fz_tmp, dict(real_fz, code=dict(cur, **{"analysis/p4j_core.py": "0" * 64})))
            assert PJ.check_v3_freeze([]) == ["analysis/p4j_core.py"]
        finally:
            PJ.V3_FREEZE = v3p
        if v3_drift:
            rc, out = refused(["verify", "--root", str(tmp / "official")])
            assert rc == 2 and "freeze_v3.json: code changed since TrustAnchor+ v3 was frozen" in out, out[-400:]
            log(f"   NOTE: data/freeze_v3.json code drift {v3_drift}: official mode refuses (checked); the official "
                f"section below runs with that check neutralised")
            PJ.check_v3_freeze = lambda notes=None: []
        assert PJ.main(["verify"] + offic) == 0
        spec = PJ.load_spec(PJ.build_parser().parse_args(["verify"] + offic))
        assert spec["mode"] == "official" and spec["vote"]["hedge"] == {"eta": 0.3, "rho": 0.995, "warm": "count",
                                                                          "l0_scale": 1.0}, spec["vote"]["hedge"]
        ms = {m.name: m for m in PJ.method_set(rd, ids, spec)}
        assert ms["hedge"].eta == 0.3 and ms["hedge"].rho == 0.995
        assert PJ.da_setting(spec, "ta_plus", 0.1) == (0.2, 8, "attackers config (budget 0.25)")
        assert PJ.da_setting(spec, "ta_plus", 0.05) == (0.3, 4, "attackers config")
        assert PJ.da_setting(spec, "krum_t2", 1.0)[:2] == (0.1, 2)
        assert PJ.defences(spec) == ["krum", "krum_t1", "krum_t2", "krum_t3", "krum_t4", "ta", "ta_plus"]
        assert set(spec["gsafe"]) == {"gsafe", "gsafe_xfer"} and spec["config_version"] == PJ.CONFIG_VERSION
        # (step C) gsafe_xfer borrows gsafe's DetectorAware settings when the config tuned gsafe
        sp2 = dict(spec, attackers=dict(spec["attackers"], gsafe={1.0: (0.1, 2)}))
        assert PJ.defences(sp2)[-2:] == ["gsafe", "gsafe_xfer"] or "gsafe_xfer" in PJ.defences(sp2)
        mg, hh, src = PJ.da_setting(sp2, "gsafe_xfer", 0.5)
        assert (mg, hh) == (0.1, 2) and "borrowed" in src and "budget 1" in src, src
        assert "trained on the calibration ids" in src and "judge" not in src, src
        # official: competitors / ablations that are no DetectorAware target are logged with the tuner's reason
        sp4 = dict(spec, attackers_excluded={"cpwbft": "trust() is None (not implemented)"})
        nd = PJ.official_not_defences(sp4)
        assert nd["cpwbft"] == "not a DetectorAware target: trust() is None (not implemented)", nd
        assert nd["blindguard"].endswith("not in the attackers config") and "gsafe" not in nd
        assert "crs" not in PJ.official_not_defences(dict(sp4, attackers=dict(spec["attackers"], crs_sc={1.0: (0, 0)})))

        def bad(why, b=bl, f=fz, a=at, fa=None, pin_b=None, pin_a="same", pin_ab="same"):
            PJ.BASELINES_SHA = pin_b or b["sha256"]
            PJ.ATTACKERS_SHA = a["sha256"] if pin_a == "same" else pin_a
            PJ.ABLATIONS_SHA = bl["ablations_sha256"] if pin_ab == "same" else pin_ab
            write_official(cfg, b, f, a, fa)
            rc, out = refused(["verify", "--root", str(tmp / "official")])
            assert rc == 2 and "official verification: REFUSED" in out, (why, out[-400:])
            assert PJ.main(["matrix", "--root", str(tmp / "official"), "--runs", f"{RUN}/{COND}", "--seeds", "0",
                            "--ps", "0", "--quiet"]) == 2, why
            return out

        t = json.loads(json.dumps(bl))
        t["methods"]["hedge"]["params"]["eta"] = 0.01  # sha256 not updated
        bad("tampered methods", b=t)
        t2 = dict(t, sha256=PJ.sha_obj(t["methods"]))
        bad("self-consistent but not the pinned config", b=t2, pin_b=bl["sha256"])
        one = {"hedge": bl["methods"]["hedge"]}
        out = bad("incomplete", b=dict(bl, methods=one, sha256=PJ.sha_obj(one)),
                  f=dict(fz, config_sha256=PJ.sha_obj(one)))
        assert "incomplete" in out, out[-300:]
        t3 = json.loads(json.dumps(bl))
        t3["methods"]["mad_g"]["params"]["variant"] = "s"
        t3["sha256"] = PJ.sha_obj(t3["methods"])
        out = bad("debate params differ from the driver", b=t3, f=dict(fz, config_sha256=t3["sha256"]))
        assert "the driver runs" in out, out[-300:]
        bad("freeze not anchoring the config", f=dict(fz, config_sha256="0" * 64))
        f4 = json.loads(json.dumps(fz))
        del f4["code"]["analysis/p4j_engine.py"]
        out = bad("freeze without code coverage", f=f4)
        assert "does not cover" in out
        f5 = json.loads(json.dumps(fz))
        f5["code"]["analysis/p4j_engine.py"] = "0" * 64
        bad("code changed", f=f5)
        f6 = json.loads(json.dumps(fz))
        f6["data"]["items.jsonl"] = "0" * 64
        bad("data changed", f=f6)
        f7 = json.loads(json.dumps(fz))
        f7["pool"] = {k: "0" * 64 for k in f7["pool"]}
        if f7["pool"]:
            bad("pool changed", f=f7)
        a2 = json.loads(json.dumps(at))
        a2["detector_aware"]["ta"]["0.05"] = [0.3, 8]
        bad("tampered attackers", a=a2)
        out = bad("attackers not pinned", pin_a=None)
        assert "not pinned" in out and at["sha256"] in out
        bad("attackers freeze not anchoring", fa=dict(fza, config_sha256="0" * 64))
        bad("attackers for another baselines config", a=dict(at, baselines_sha256="0" * 64))
        # (step C) a frozen model file (gsafe_xfer) whose content changed; a config without the gsafe entries
        mf = tmp / "xfer_model.npz"
        mf.write_bytes(b"model")
        out = bad("model file changed", f=dict(fz, models={str(mf): "0" * 64}))
        assert "models/" in out, out[-300:]
        nog = {k: v for k, v in bl["methods"].items() if k not in ("gsafe", "gsafe_xfer")}
        out = bad("no gsafe entries", b=dict(bl, methods=nog, sha256=PJ.sha_obj(nog)),
                  f=dict(fz, config_sha256=PJ.sha_obj(nog)))
        assert "incomplete" in out, out[-300:]
        # (v3 merge) the competitors must be in 'methods'; our ablations under 'ablations': hashed, pinned, anchored
        noc = {k: v for k, v in bl["methods"].items() if k not in P.BY_NAME}
        out = bad("no competitor entries", b=dict(bl, methods=noc, sha256=PJ.sha_obj(noc)),
                  f=dict(fz, config_sha256=PJ.sha_obj(noc)))
        assert "incomplete" in out and "minirep" in out, out[-300:]
        ta_ = json.loads(json.dumps(bl))
        ta_["ablations"]["ta_win"]["params"]["W"] = 100  # sha256 not updated
        out = bad("tampered ablations", b=ta_)
        assert "ablations" in out and "tampered" in out, out[-300:]
        out = bad("ablations not pinned", pin_ab=None)
        assert "ABLATIONS_SHA" in out and bl["ablations_sha256"] in out, out[-300:]
        out = bad("ablations not the pinned ones", pin_ab="0" * 64)
        assert "ABLATIONS_SHA" in out, out[-300:]
        out = bad("freeze not anchoring the ablations", f=dict(fz, ablations_sha256="0" * 64))
        assert "ablations_sha256" in out, out[-300:]
        nab = {k: v for k, v in bl["ablations"].items() if k != "ta_asym"}
        out = bad("incomplete ablations", b=dict(bl, ablations=nab, ablations_sha256=PJ.sha_obj(nab)),
                  f=dict(fz, ablations_sha256=PJ.sha_obj(nab)), pin_ab=PJ.sha_obj(nab))
        assert "incomplete" in out and "ta_asym" in out, out[-300:]
        # crs borrows crs_sc's DetectorAware settings (its judge reward exists on the test split only)
        sp3 = dict(spec, attackers=dict(spec["attackers"], crs_sc={0.25: (0.2, 4)}))
        assert "crs" in PJ.defences(sp3) and "crs_sc" in PJ.defences(sp3)
        mg, hh, src = PJ.da_setting(sp3, "crs", 0.1)
        assert (mg, hh) == (0.2, 4) and "borrowed" in src and "crs_sc" in src, src
        assert "judge reward exists on the test split only" in src and "trained on" not in src, src
        # a config that tuned crs itself (the v2 tuner: reward='cal_gold' stand-in) is used without borrowing
        sp5 = dict(sp3, attackers=dict(sp3["attackers"], crs={0.25: (0.1, 8)}))
        assert PJ.da_setting(sp5, "crs", 0.1) == (0.1, 8, "attackers config (budget 0.25)")
        # the tuner's own file may drift after the freeze (tolerated, noted)
        f8 = json.loads(json.dumps(fz))
        f8["code"][PJ.TUNER_FILE] = "f" * 64
        PJ.BASELINES_SHA, PJ.ATTACKERS_SHA = bl["sha256"], at["sha256"]
        PJ.ABLATIONS_SHA = bl["ablations_sha256"]
        write_official(cfg, bl, f8, at)
        rc, out = refused(["verify", "--root", str(tmp / "official")])
        assert rc == 0 and "tolerated" in out, out[-400:]
        write_official(cfg, bl, fz, at)
        assert PJ.main(["verify"] + offic) == 0
        assert PJ.main(["matrix"] + offic + ["--allow-code-change"]) == 2
        assert PJ.main(["matrix"] + offic + ["--max-items", "300"]) == 2
        assert PJ.main(["matrix"] + offic + ["--ps", "0.3"]) == 2  # [R1-F8]
        assert not (tmp / "official" / "p4j_results").exists(), "a refused run wrote results"
        assert not (tmp / "official" / f"p4j_results_{PJ.CONFIG_VERSION}").exists(), "a refused run wrote results"
        # integration review F6: official results / tables live per config version; stream workers default to 4
        pth = PJ.Paths(str(tmp / "x"), False)
        assert pth.results.name == f"p4j_results_{PJ.CONFIG_VERSION}" and pth.tables.name == \
            f"p4j_tables_{PJ.CONFIG_VERSION}" and PJ.Paths(str(tmp / "x"), True).results.name == "p4j_results_dev"
        assert PJ.MAX_JOBS == 4
        PJ.CFG_DIR, PJ.BASELINES_SHA, PJ.ATTACKERS_SHA, PJ.ABLATIONS_SHA = pins
        PJ.check_v3_freeze = real_v3_check
        rc, out = refused(["verify", "--dev", "--root", R])
        assert rc == 0 and "NOT produced" in out
        log("7. refusals: held-out runs in dev (incl. timing, new teams), tuner format accepted, unpinned / "
            "tampered / incomplete / unanchored configs, changed code / data / pool, dev-only flags, provenance")
        log(f"\nOK ({time.perf_counter() - t_start:.0f}s)")
    finally:
        PJ.E.Data = REAL_DATA
        PJ.CFG_DIR, PJ.BASELINES_SHA, PJ.ATTACKERS_SHA, PJ.ABLATIONS_SHA = pins
        PJ.check_v3_freeze = real_v3_check
        if keep:
            log(f"kept {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":  # guarded: the driver's worker processes (spawn) re-import this module
    main()
