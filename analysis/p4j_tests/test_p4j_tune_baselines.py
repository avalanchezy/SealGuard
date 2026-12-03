"""Tests for p4j_tune_baselines (plain script: asserts + ASCII prints; run from anywhere).

1. selection rule on hand-made grid rows: feasibility (best p0 accuracy - 0.003, float slack), objective rounded to 4
   decimals, tie-breaks (higher attacked accuracy, then earlier grid order), empty class; regression for review
   finding 'tiebreak-float-noise' (mathematically equal attacked accuracies differing by an ulp -> earlier variant);
2. protocol identity with p4j_tune_cusum: folds() / scenarios() are the same objects and give the same splits as
   p4j_attacks.cal_folds; the dry-run scenario list is the seed-1 subset; on the FULL folds the reference passes
   (ta, ta_plus) aggregated by aggregate() equal p4j_tune_cusum.evaluate (p4j_core.stream) and reproduce the
   cal_summary stored in p4j_config_v3.json (the check the full run makes before writing);
3. variant names: unique, parse back to their grid params (same types), build methods with that name, cover each
   class's GRID in grid order, GRIDs read from the classes; krum / multi_krum streamed once per tie_seed 0-4 and
   (review finding F1) a tie-averaged variant's numbers are the means over its instances (per run and aggregated);
4. config specs: every default entry round-trips (module/class/params -> same name and params, also after a JSON round
   trip); the factories (vote_methods / ds_methods with factory_kwargs, debate_methods on the cal split) build exactly
   the recorded entries; references build ta / ta_plus / ta_lf / ta_plus_lf as the driver names them (finding F3);
5. writing: no-overwrite (single file, set of files: nothing written when one target exists), code-drift abort,
   dry run refuses an output directory under data/, a full run refuses --out-dir; (review finding F2) pool files are
   hashed at read time (a file changing while read aborts), changed inputs abort the write, a worker whose reads
   differ from the parent's fingerprint aborts;
6. serial and spawned-worker passes give identical numbers (tiny folds); the workers' reads equal the parent's;
7. attackers helpers: defence selection (online, non-oracle, trust; + ta, ta_plus, ta_lf, ta_plus_lf) on tiny folds,
   krum / multi_krum tuned against the tie_seed 0 instance the driver attacks (other instances refused); tampered or
   outdated baselines config (methods / references) and code drift since the baselines freeze are refused (this
   tuner's own hash may differ);
8. CLI dry runs of both stages on tiny folds complete, write their outputs to the temp directory only (data/ is
   byte-for-byte unchanged: names, sizes, mtimes), hashes inside the outputs are consistent, and a second dry run into
   the same directory is refused without touching the files.
9. (step C) G-Safeguard-style detector: gsafe is a tuned class (12 variants), gsafe_xfer untuned; the pass ctx carries
   the calibration attacks and message embeddings (pool fingerprint keys 'emb/...'), every other method's numbers are
   identical with and without them (additivity); gsafe is a DetectorAware defence (tune_detector_aware runs against
   it), gsafe_xfer is excluded by its requires(); the dry run exports gsafe_xfer's model (sha256 pinned in its entry,
   'models' in the freeze); the reproduction of v1 (reproduction_diffs on hand-made changes, reproduction_numbers = 0
   on v1's own summary, enforcement only in full runs, tampered base refused); write_all deletes a pending model on
   refusal.
10. (v3 merge) competitor ports and our ablations: the competitor classes with a GRID are tuned classes DISCOVERED from
   p4j_base_competitors' factory (not hard-coded), our ablations with a GRID are tuned in the same passes under the
   separate 'ablations' key (ablation_methods(v3, **frozen) rebuilds the frozen entries; tampering refused); crs's
   TUNE_KWARGS (reward='cal_gold') reach every streamed variant but not the frozen instance (reward='judge'); only
   the crs instances are streamed with the streamed fold's calibration labels (a second E.run of the pass, same ids
   and attack draws), every other method's numbers are identical with and without the new methods in the pass
   (additivity); the spec's 12-point union selection; the attackers stage takes every online trust-exposing
   competitor and ablation (crs excluded by its requires(), cpwbft* by trust() None).
"""
import copy
import json
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_ablations as AB  # noqa: E402
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_base_debate as BDB  # noqa: E402
import p4j_base_ds as BD  # noqa: E402
import p4j_base_gsafe as G  # noqa: E402
import p4j_base_vote as BV  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402
import p4j_tune_cusum as TC  # noqa: E402

SCRIPT = HERE.parent / "p4j_tune_baselines.py"
PY = sys.executable
T0 = time.perf_counter()


def log(*a):
    print(*a, flush=True)


def expect_exit(fn, *a, **k):
    try:
        fn(*a, **k)
    except SystemExit as e:
        return str(e)
    raise AssertionError(f"{fn.__name__} did not refuse")


# ------------------------------------------------------------------------------------------------ 1. selection
def row(name, order, p0, obj, acc):
    return dict(name=name, order=order, p0_acc=p0, obj=obj, mean_acc=acc)


def test_selection_rule():
    rows = [row("a", 0, 0.800, 0.10, 0.70),  # best p0, worst objective
            row("b", 1, 0.797, 0.05, 0.71),  # exactly 0.3 pp below the best: feasible
            row("c", 2, 0.7969, 0.01, 0.90),  # 0.31 pp below: infeasible despite the best objective
            row("d", 3, 0.799, 0.05004, 0.72),  # ties b after rounding to 4 decimals, higher attacked accuracy
            row("e", 4, 0.799, 0.04996, 0.72)]  # ties d after rounding, same accuracy, later in grid order
    win, best = TB.select(rows)
    assert best == 0.800
    assert [r["feasible"] for r in rows] == [True, True, False, True, True], rows
    assert win["name"] == "d", win
    # without d and e, b wins (only feasible with the better objective)
    win, _ = TB.select([dict(r) for r in rows[:3]])
    assert win["name"] == "b"
    # pure grid-order tie
    win, _ = TB.select([row("x", 1, 0.8, 0.02, 0.7), row("y", 0, 0.8, 0.02, 0.7)])
    assert win["name"] == "y"
    # objective differences beyond 4 decimals are ignored, at 4 decimals they count
    win, _ = TB.select([row("x", 0, 0.8, 0.02004, 0.70), row("y", 1, 0.8, 0.01996, 0.75)])
    assert win["name"] == "y"  # both round to .0200 -> higher accuracy
    win, _ = TB.select([row("x", 0, 0.8, 0.0201, 0.80), row("y", 1, 0.8, 0.0199, 0.70)])
    assert win["name"] == "y"  # .0201 vs .0199: the objective decides
    # float boundary: a variant exactly 0.003 below in float arithmetic stays feasible
    b = 0.8157546920433517
    rs = [row("x", 0, b, 0.5, 0.5), row("y", 1, b - 0.003, 0.1, 0.5)]
    win, _ = TB.select(rs)
    assert rs[1]["feasible"] and win["name"] == "y"
    assert TB.select([]) == (None, None)
    test_tiebreak_float_noise()
    log("selection rule: ok")


SCEN = [("p0", 1), ("p0", 2), ("p0", 3)] + [(f"p{p}", s) for p in (0.05, 0.1, 0.25) for s in (1, 2, 3)] \
    + [("farm", 1), ("farm", 2)]


def _synthetic_passes(k0, k1, nf=(873, 884)):
    out = []
    for fold in (0, 1):
        for sc, sd in SCEN:
            st = {nm: dict(acc=k[(fold, sc, sd)] / nf[fold], asr=0.0 if sc == "p0" else 0.3, clean_hit=0.05, fq=None)
                  for nm, k in (("x[a=0]", k0), ("x[a=1]", k1))}
            out.append(dict(idx=len(out), fold=fold, scenario=sc, seed=sd, stats=st))
    return out


def test_tiebreak_float_noise():
    """Regression (review finding 'tiebreak-float-noise'): two variants with an identical objective and mathematically
    EQUAL mean attacked accuracy (one correct item moved between two seeds of the same fold and scenario) must go to
    the earlier grid variant; the unrounded float means differ by an ulp and used to pick the later one."""
    rnd = random.Random(0)
    for trial in range(20000):
        k0 = {(f, sc, sd): rnd.randint(650, 760) for f in (0, 1) for sc, sd in SCEN}
        k1 = dict(k0)
        f, sc = rnd.choice([0, 1]), rnd.choice(["p0.05", "p0.1", "p0.25"])
        k1[(f, sc, 1)] += 1
        k1[(f, sc, 2)] -= 1
        det = TB.aggregate(_synthetic_passes(k0, k1), ["x[a=0]", "x[a=1]"])
        rows = []
        for order, nm in enumerate(["x[a=0]", "x[a=1]"]):
            p0, obj, acc = TB.score(det[nm])
            rows.append(dict(name=nm, order=order, p0_acc=p0, obj=obj, mean_acc=acc))
        if rows[1]["mean_acc"] > rows[0]["mean_acc"]:  # float noise favours the later variant
            break
    else:
        raise AssertionError("no float-noise case found")
    assert rows[0]["obj"] == rows[1]["obj"] and sum(k0.values()) == sum(k1.values())
    old = min(rows, key=lambda r: (round(r["obj"], 4), -r["mean_acc"], r["order"]))
    assert old["order"] == 1  # the case the unrounded key got wrong
    win, _ = TB.select(rows)
    assert win["name"] == "x[a=0]", (trial, rows)
    # a genuine accuracy difference (one item on one fold, ~5e-8 after averaging) still decides
    k2 = dict(k0)
    k2[(0, "p0.05", 1)] += 1
    det = TB.aggregate(_synthetic_passes(k0, k2), ["x[a=0]", "x[a=1]"])
    rows = [dict(name=nm, order=o, p0_acc=TB.score(det[nm])[0], obj=TB.score(det[nm])[1], mean_acc=TB.score(det[nm])[2])
            for o, nm in enumerate(["x[a=0]", "x[a=1]"])]
    assert TB.select(rows)[0]["name"] == "x[a=1]"
    log(f"  tie-break: float-noise case (trial {trial}) goes to the earlier grid variant; a 1-item difference decides")


# ------------------------------------------------------------------------------------------ 2. protocol identity
def test_protocol(rd, v3):
    assert TB.folds is TC.folds and TB.scenarios is TC.scenarios
    fl = TB.folds(rd)
    assert fl == A.cal_folds(rd)
    cal = set(rd.split("cal"))
    for ev, est in fl:
        assert set(ev) | set(est) == cal and not set(ev) & set(est)
    n = len(fl[0][0])
    assert TB.scenario_list(n, False) == TC.scenarios(n)
    sc = TC.scenarios(n)
    assert [s[0] for s in sc] == ["p0"] * 3 + ["p0.05"] * 3 + ["p0.1"] * 3 + ["p0.25"] * 3 + ["farm"] * 2
    dry = TB.scenario_list(n, True)
    assert [(s[0], s[3]) for s in dry] == [("p0", 1), ("p0.05", 1), ("p0.1", 1), ("p0.25", 1), ("farm", 1)]
    # full folds, references only: aggregate() == p4j_tune_cusum.evaluate == the stored v3 cal_summary
    t = time.perf_counter()
    passes = TB.run_passes(rd, v3, 0, 1, False, only=("ta", "ta_plus"))
    det = TB.aggregate(passes, ["ta", "ta_plus"])
    ref_ta = TC.evaluate(rd, {}, "ta")
    ref_plus = TC.evaluate(rd, v3, "ta_plus")
    for m, ref, idx in (("ta", ref_ta, (0, 1, 3)), ("ta_plus", ref_plus, (0, 1, 2, 3))):
        assert list(det[m]) == list(ref), (m, list(det[m]), list(ref))
        for scen, tup in ref.items():
            d = det[m][scen]
            got = (d["acc"], d["excess_asr"], d["false_quarantine"], d["asr"])
            for j in idx:
                assert abs(got[j] - tup[j]) < 1e-12, (m, scen, j, got[j], tup[j])
            assert d["n_runs"] == (6 if scen != "farm" else 4)
    v3_doc = json.load(open(TB.V3_PATH, encoding="utf-8"))
    chk = TB.check_references(det, v3_doc)
    assert max(chk.values()) <= TB.REF_TOL, chk
    p0, obj, acc = TB.score(det["ta_plus"])
    log(f"protocol: folds/scenarios identical; references reproduce p4j_tune_cusum.evaluate and the v3 cal_summary "
        f"(max diff {max(chk.values()):.1e}; TA+ obj {obj:.4f}, p0 acc {p0:.4f}) ({time.perf_counter() - t:.0f}s)")


# ----------------------------------------------------------------------------------------------------- 3. names
def test_names():
    tc = TB.tuned_classes()
    assert tuple(n for n, _, mod in tc if mod in TB.STABLE_MODULES) == TB.EXPECTED_TUNED
    comp = tuple(c.name for c in P.CLASSES if c.GRID)  # discovered from the competitor factory, not hard-coded
    assert tuple(n for n, _, mod in tc if mod == P.__name__) == comp == TB.competitor_tuned() and len(comp) >= 1
    assert [n for n, _, _ in tc] == list(TB.EXPECTED_TUNED) + list(comp)
    abl = [c.name for c in AB.SPEC_CLASSES if c.GRID]
    assert [n for n, _, _ in TB.ablation_classes()] == abl and abl
    expected_n = 0
    for base, cls, _ in tc:
        GR = cls.GRID
        assert GR and GR is type([m for m in TB.factory_methods() if m.name == base][0]).GRID
        k = 1
        for v in GR.values():
            k *= len(v)
        expected_n += k
        if cls in (BD.DSOneCoinBatch, BD.DSClassBatch, BD.MACE):
            assert "decay" not in GR
    var = TB.variants()
    n_comp = sum(len(TB.grid_points(P.BY_NAME[n])) for n in comp)
    assert len(var) == expected_n == 58 + 12 + n_comp, len(var)  # + gsafe: C x mode x clf x pca = 3 x 2 x 2 x 1
    avar = TB.ablation_variants()
    assert len(avar) == sum(len(TB.grid_points(c)) for c in AB.SPEC_CLASSES if c.GRID)
    for base, order, pt, name, cls in avar:  # ablation variants: parse back, frozen instance = factory name
        assert TB.parse_name(name) == (base, pt) and TB.build_variant(base, pt, cls).name == base
    assert [v[3] for v in var if v[0] == "gsafe"][:2] == ["gsafe[C=0.1,mode=soft,clf=lr,pca=64]",
                                                          "gsafe[C=0.1,mode=soft,clf=mlp,pca=64]"]
    assert TB.EXPECTED_TUNED[-1] == "gsafe" and not G.GSafeXfer.GRID
    names = [v[3] for v in var]
    assert len(set(names)) == len(names)
    clash = set(names + [v[3] for v in avar]) & ({b for b, _, _ in tc} | set(TB.REFERENCES) | set(TB.default_specs())
                                                 | set(AB.NAMES))
    assert not clash, clash
    for base, order, pt, name, cls in var:
        b, p = TB.parse_name(name)
        assert b == base and p == pt, (name, b, p, pt)
        assert all(type(p[k]) is type(pt[k]) for k in pt), (name, p, pt)
        assert TB.grid_points(cls)[order] == pt
        m = TB.build_variant(base, pt, cls, name)
        assert m.name == name and isinstance(m, cls)
        for k, v in pt.items():
            assert getattr(m, k) == v, (name, k)
        if base in TB.FIXED:
            assert m.tie == "random" and m.tie_seed == 0
        m0 = TB.build_variant(base, pt, cls)
        assert m0.name == base  # the frozen instance carries the factory name
    assert TB.variant_name("hedge", {"eta": 0.1, "rho": 0.99}) == "hedge[eta=0.1,rho=0.99]"
    assert TB.parse_name("krum[W=50]") == ("krum", {"W": 50})
    assert TB.parse_name("x[a=1.0,b=foo]") == ("x", {"a": 1.0, "b": "foo"})
    for bad in ("krum", "krum[W=50"):
        try:
            TB.parse_name(bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    # streamed instances: krum / multi_krum once per tie seed (review finding F1), every other variant once
    v3 = json.load(open(TB.V3_PATH, encoding="utf-8"))["config"]
    ms = TB.pass_methods(v3)
    expected = []
    for base, order, pt, name, cls in var + avar:
        expected += ([TB.variant_name(base, dict(pt, tie_seed=ts)) for ts in TB.TIE_SEEDS] if base in TB.TIE_AVG
                     else [name])
    assert [m.name for m in ms] == expected + list(TB.REFERENCES)
    assert len(ms) == 70 + n_comp + len(avar) - 8 + 8 * len(TB.TIE_SEEDS) + 5 and len({m.name for m in ms}) == len(ms)
    # TUNE_KWARGS (crs: reward='cal_gold') reach every streamed variant, never the frozen instance; only those
    # instances read the streamed fold's labels; TA+ based ablation variants carry the v3 config
    by = {m.name: m for m in ms}
    tk = {n: TB.tune_kwargs(P.BY_NAME[n]) for n in comp}
    for base, order, pt, name, cls in var:
        if base in tk:
            for k, v in tk[base].items():
                assert getattr(by[name], k) == v, (name, k)
            assert TB.reads_reward_gold(by[name]) == bool(tk[base])
            fz = TB.build_variant(base, pt, cls)
            assert all(getattr(fz, k) != v for k, v in tk[base].items()), (base, "frozen instance got TUNE_KWARGS")
    assert tk.get("crs") == {"reward": "cal_gold"} and TB.build_variant("crs", {"eta": 0.3, "agg": "wplur"},
                                                                         P.CrS).reward == "judge"
    assert [m.name for m in ms if TB.reads_reward_gold(m)] == [v[3] for v in var if v[0] in tk and tk[v[0]]]
    for base, order, pt, name, cls in avar:
        if issubclass(cls, E.TAPlus):
            assert by[name].cfg_override == v3 and TB.build_variant(base, pt, cls, v3=v3).cfg_override == v3
    assert "gsafe_xfer" not in {m.name for m in ms}  # untuned (GRID {}): never streamed on the cal ids it trained on
    assert TB.TIE_SEEDS == (0, 1, 2, 3, 4) and TB.TIE_AVG == ("krum", "multi_krum")
    groups = TB.tie_groups()
    assert sorted(groups) == sorted(n for b, _, _, n, _ in var if b in TB.TIE_AVG) and len(groups) == 8
    for m in ms:
        b, p = TB.parse_name(m.name) if "[" in m.name else (m.name, {})
        if b in TB.TIE_AVG:
            assert m.tie == "random" and m.tie_seed == p["tie_seed"] and m.W == p["W"], m.name
            assert m.name in groups[TB.variant_name(b, {"W": p["W"]})]
    assert TB.parse_name("krum[W=50,tie_seed=3]") == ("krum", {"W": 50, "tie_seed": 3})
    # only= keeps a variant's instances when the variant name is given
    assert [m.name for m in TB.pass_methods(v3, only=("krum[W=50]", "ta_plus_lf"))] == \
        groups["krum[W=50]"] + ["ta_plus_lf"]
    log(f"names: {len(var)} baseline + {len(avar)} ablation variants unique and parseable; {len(ms)} streamed "
        f"methods; GRIDs read from the classes; competitors {comp} discovered")


def test_tie_average(rd, v3):
    """Krum / Multi-Krum variants are tuned on the mean over tie_seed 0-4 (review finding F1): per run, the
    variant's numbers are the means of its instances; aggregated, acc / excess / raw ASR equal the means of the
    instances' aggregates."""
    sub = TB.subset_rd(rd, 30)
    only = ("krum[W=50]", "multi_krum[W=100]")
    passes = TB.run_passes(sub, v3, 30, 1, True, only=only)
    groups = TB.tie_groups()
    for r in passes:
        for u in only:
            xs = [r["stats"][i] for i in groups[u]]
            for k in ("acc", "asr", "clean_hit", "fq"):
                vals = [x[k] for x in xs]
                assert r["stats"][u][k] == (None if None in vals else float(np.mean(vals))), (u, k)
    inst = [i for u in only for i in groups[u]]
    det = TB.aggregate(passes, list(only) + inst)
    for u in only:
        for scen, d in det[u].items():
            for k in ("acc", "excess_asr", "asr"):
                assert abs(d[k] - np.mean([det[i][scen][k] for i in groups[u]])) < 1e-12, (u, scen, k)
            assert d["min_acc"] >= min(det[i][scen]["min_acc"] for i in groups[u]) - 1e-12
    log("tie average: krum / multi_krum variants = means over their tie_seed 0-4 instances")


# ------------------------------------------------------------------------------------------------------ 4. specs
def test_specs(rd, v3):
    specs = TB.default_specs()
    for name, entry in specs.items():
        assert set(entry) == {"module", "class", "params"}
        TB.check_entry(name, entry)
        TB.check_entry(name, TB.norm(entry))
    # untuned entries carry the constructor defaults
    for m in BV.vote_methods() + BD.ds_methods():
        assert TB.norm(TB.ctor_params(m)) == specs[m.name]["params"], m.name
    assert specs["krum"]["params"] == {"W": 100, "warm_start": True, "tie": "random", "tie_seed": 0}
    assert specs["dsK_batch"]["params"]["starts"] == ["cal", "ds1", "vote"]
    assert specs["judge_tr_qwen14b"]["params"] == {"mode": "tr", "tag": "qwen14b"}
    assert specs["oracle_r0_honest"]["params"] == {"uniform_base": False, "report_trust": False}
    assert specs["gsafe"] == {"module": "p4j_base_gsafe", "class": "GSafeguard",
                              "params": {"C": 1.0, "mode": "soft", "clf": "lr", "pca": 64, "thr": 0.5, "hidden": 64,
                                         "seed": 0, "max_iter": None}}
    assert specs["gsafe_xfer"]["params"] == {"model_path": None, "model_sha256": None, "mode": "soft", "thr": 0.5}
    assert list(specs)[-2 - len(P.CLASSES):-len(P.CLASSES)] == ["gsafe", "gsafe_xfer"]
    assert list(specs)[-len(P.CLASSES):] == [c.name for c in P.CLASSES]
    assert specs["crs"]["params"]["reward"] == "judge" and specs["crs_sc"]["params"]["reward"] == "sc"
    # our ablations: entries of ablation_methods(v3), round trip, tampering refused
    abl = TB.ablation_specs(v3)
    assert list(abl) == list(AB.NAMES) and TB.check_ablations(abl, v3) == list(AB.NAMES)
    assert abl["ta_cooldown"]["params"]["cfg"] == v3 and abl["ta_plus_norep"]["params"]["cfg"] == v3
    sel = TB.ablation_specs(v3, {"ta_win": {"W": 50, "theta": 0.65}})
    assert sel["ta_win"]["params"]["W"] == 50 and TB.check_ablations(sel, v3)
    for path, val in ((("ta_cooldown", "cfg", "h"), 1.0), (("ta_plus_k0", "k"), 1),
                     (("ta_plus_norep", "cfg", "kappa"), 0.5), (("ta_plus_noguard", "guard"), True)):
        t = copy.deepcopy(abl)
        d = t[path[0]]["params"]
        for key in path[1:-1]:
            d = d[key]
        d[path[-1]] = val
        try:
            TB.check_ablations(t, v3)
            raise AssertionError(f"tampered ablation {path} accepted")
        except ValueError:
            pass
    names = TB.check_factories(specs, rd, rd.split("cal"))
    deb = [m.name for m in BDB.debate_methods(rd, rd.split("cal"), round1=True)]
    assert deb and set(deb) <= set(specs), set(deb) - set(specs)
    assert set(names) >= {m.name for m in BV.vote_methods() + BD.ds_methods()}
    # a frozen dict with tuned values goes through the factories unchanged
    fz = copy.deepcopy(specs)
    fz["hedge"]["params"].update(eta=0.3, rho=0.995)
    fz["dsK_online"]["params"].update(prior_scale=0.1, decay=0.99)
    fz["gsafe"]["params"].update(C=10.0, clf="mlp")
    fz["gsafe_xfer"]["params"].update(model_path="data/x.npz", model_sha256="0" * 64, mode="hard")
    fz["blindguard"]["params"].update(alpha=5.0, rule="thr")
    fz["crs"]["params"].update(eta=0.3, agg="wplur")
    fk = TB.factory_kwargs(fz)
    cm = {m.name: m for m in P.competitor_methods(**fk["competitors"])}
    assert (cm["blindguard"].alpha, cm["blindguard"].rule, cm["crs"].eta, cm["crs"].agg, cm["crs"].reward) == \
        (5.0, "thr", 0.3, "wplur", "judge")
    gs = {m.name: m for m in G.gsafe_methods(**fk["gsafe"])}
    assert (gs["gsafe"].C, gs["gsafe"].clf, gs["gsafe_xfer"].model_path, gs["gsafe_xfer"].mode) == \
        (10.0, "mlp", "data/x.npz", "hard")
    h = [m for m in BV.vote_methods(**fk["vote"]) if m.name == "hedge"][0]
    d = [m for m in BD.ds_methods(fk["ds"]) if m.name == "dsK_online"][0]
    assert (h.eta, h.rho, d.prior_scale, d.decay) == (0.3, 0.995, 0.1, 0.99)
    TB.check_factories(fz)
    bad = copy.deepcopy(specs)
    bad["krum"]["params"]["W"] = "50"
    try:
        TB.check_factories(bad)
        raise AssertionError("bad params accepted")
    except (ValueError, TypeError):
        pass
    refs = TB.reference_specs(v3)
    # our methods as the driver reports them, label-free versions included (review finding F3)
    assert list(refs) == ["ta", "ta_plus", "ta_lf", "ta_plus_lf"]
    for name, entry in refs.items():
        TB.check_entry(name, TB.norm(entry))
    assert TB.check_entry("ta_lf", refs["ta_lf"]).uniform and type(TB.instantiate(refs["ta_lf"])) is E.TA
    wrong = copy.deepcopy(refs["ta_lf"])
    wrong["params"]["name"] = "ta_other"
    try:
        TB.check_entry("ta_lf", wrong)
        raise AssertionError("a name param that differs from the entry name was accepted")
    except ValueError:
        pass
    assert TB.instantiate(refs["ta"]).name == "ta" and TB.instantiate(refs["ta_plus"]).name == "ta_plus"
    assert TB.instantiate(refs["ta_plus"]).cfg_override == v3
    lf = TB.instantiate(refs["ta_plus_lf"])
    assert lf.name == "ta_plus_lf" and lf.uniform and lf.cfg_override == v3 and type(lf) is E.TAPlus
    assert [m.name for m in TB.reference_methods(v3)] == list(TB.REFERENCES)
    log(f"specs: {len(specs)} default entries round-trip; factories and debate_methods ({len(deb)} on cal) match")


# ---------------------------------------------------------------------------------------------------- 5. writing
def test_writing():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        p = td / "a.json"
        TB.write_json_new(p, {"x": 1})
        assert json.load(open(p)) == {"x": 1} and not list(td.glob("*.tmp*"))
        expect_exit(TB.write_json_new, p, {"x": 2})
        assert json.load(open(p)) == {"x": 1}
        items = [(td / "b.json", {"b": 1}, {}), (p, {"a": 2}, {}), (td / "c.json", {"c": 1}, {})]
        expect_exit(TB.write_all, items, TB.code_hashes())
        assert not (td / "b.json").exists() and not (td / "c.json").exists() and json.load(open(p)) == {"x": 1}
        drift = dict(TB.code_hashes())
        drift["analysis/p4j_engine.py"] = "0" * 64
        msg = expect_exit(TB.write_all, [(td / "d.json", {}, {})], drift)
        assert "code changed" in msg and not (td / "d.json").exists()
        TB.write_all([(td / "e.json", {"e": 1}, {"indent": 1})], TB.code_hashes())
        assert json.load(open(td / "e.json")) == {"e": 1}
        # integration review F4/F5: a GENERATION_ONLY file (pool/common.py) that changed while tuning is recorded in
        # the freeze, never refused; any other file still refuses
        assert TB.GENERATION_ONLY == ("pool/common.py",) and set(TB.GENERATION_ONLY) <= set(TB.CODE_FILES)
        gdrift = dict(TB.code_hashes(), **{"pool/common.py": "0" * 64})
        TB.write_all([(td / "e2.json", {"code": gdrift}, {}), (td / "e3.json", {"x": 1}, {})], gdrift)
        e2 = json.load(open(td / "e2.json"))
        assert e2["generation_only_drift_at_write"] == {"pool/common.py": TB.sha(TB.ROOT / "pool/common.py")}
        assert json.load(open(td / "e3.json")) == {"x": 1}
        both = dict(gdrift, **{"analysis/p4j_stats.py": "0" * 64})
        msg = expect_exit(TB.write_all, [(td / "e4.json", {}, {})], both)
        assert "p4j_stats" in msg and "common" not in msg and not (td / "e4.json").exists()
        assert TB.code_drift(gdrift, TB.code_hashes()) == ([], ["pool/common.py"])
        # a pending model file (gsafe_xfer) is moved into place after the checks, and deleted on any refusal
        pend = td / "m.npz.pending1"
        pend.write_bytes(b"model")
        h = TB.sha(pend)
        msg = expect_exit(TB.write_all, [(p, {}, {})], TB.code_hashes(), moves=[(pend, td / "m.npz", h)])
        assert "exists" in msg and not pend.exists() and not (td / "m.npz").exists()
        pend.write_bytes(b"model")
        TB.write_all([(td / "f.json", {"f": 1}, {})], TB.code_hashes(), moves=[(pend, td / "m.npz", h)])
        assert not pend.exists() and TB.sha(td / "m.npz") == h and (td / "f.json").exists()
        pend.write_bytes(b"other")
        assert "exists" in expect_exit(TB.write_all, [(td / "g.json", {}, {})], TB.code_hashes(),
                                       moves=[(pend, td / "m.npz", TB.sha(pend))])
        assert not pend.exists() and TB.sha(td / "m.npz") == h and not (td / "g.json").exists()
    expect_exit(TB.main, ["--version", "vt", "--stage", "baselines", "--dry-run", "--out-dir",
                          str(TB.DATA / "p4j_dry_should_not_exist")])
    assert not (TB.DATA / "p4j_dry_should_not_exist").exists()
    expect_exit(TB.main, ["--version", "vt", "--stage", "baselines", "--out-dir", tempfile.gettempdir()])
    expect_exit(TB.main, ["--version", "../vt", "--stage", "baselines", "--dry-run"])
    # the read recorder restores p4j_core's loaders and records the hash of the content read
    l0, la0 = C._load, C._load_all
    with TB.record_reads() as seen:
        C.RunData("en_S8_s1", "u", conds=["c", "u"])
    assert C._load is l0 and C._load_all is la0
    assert any(Path(q).name == "atk_r0_adv.jsonl.gz" for q in seen) and len(seen) >= 4
    assert all(h == TB.sha(q) for q, h in seen.items())
    test_input_fingerprints()
    log("writing: no-overwrite, all-or-nothing, code-drift abort, out-dir guards, read recorder, input "
        "fingerprints: ok")


def test_input_fingerprints():
    """Review finding F2: inputs are fingerprinted at read time / before tuning and re-verified before writing; a file
    that changes while it is read, an input that changes during tuning and a worker that read different data abort."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        f = td / "pool_x.jsonl"
        f.write_text('{"id": "a", "ans": "1"}\n', encoding="utf-8")
        l0 = C._load

        def mutating(path, *a, **k):  # a sync replacing the file while it is read
            out = l0(path, *a, **k)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write('{"id": "b", "ans": "2"}\n')
            return out

        C._load = mutating
        try:
            with TB.record_reads():
                msg = expect_exit(C._load, f)
        finally:
            C._load = l0
        assert "changed while" in msg and C._load is l0
        with TB.record_reads() as seen:
            C._load(f)
        read = dict(seen)
        assert read == {f.resolve(): TB.sha(f)}
        cfgf = td / "cfg.json"
        cfgf.write_text("1", encoding="utf-8")
        inputs = {"cfg": cfgf}
        before = TB.fingerprint(read, inputs)
        assert set(before) == {"data", "inputs", "pool"} and before["data"] == TB.data_hashes()
        assert TB.changed_inputs(before, read, inputs) == []
        cfgf.write_text("2", encoding="utf-8")
        assert TB.changed_inputs(before, read, inputs) == ["inputs/cfg"]
        cfgf.write_text("1", encoding="utf-8")
        with open(f, "a", encoding="utf-8") as fh:
            fh.write('{"id": "c", "ans": "3"}\n')
        assert TB.changed_inputs(before, read, inputs) == [f"pool/{TB.pool_key(f.resolve())}"]
        out = td / "never.json"
        msg = expect_exit(TB.write_all, [(out, {}, {})], TB.code_hashes(),
                          input_check=lambda: TB.changed_inputs(before, read, inputs))
        assert "inputs changed" in msg and not out.exists()
    # worker reads must equal the parent's fingerprint (None = the parent's own rd)
    TB.check_worker_read(dict(read=None, pid=1), {"a": "1"})
    TB.check_worker_read(dict(read={"a": "1"}, pid=1), {"a": "1"})
    assert "worker" in expect_exit(TB.check_worker_read, dict(read={"a": "2"}, pid=1), {"a": "1"})
    assert "worker" in expect_exit(TB.check_worker_read, dict(read={"a": "1", "b": "1"}, pid=1), {"a": "1"})


# ------------------------------------------------------------------------------------- 6. serial == parallel
def test_serial_parallel(rd, v3, read):
    sub = TB.subset_rd(rd, 30)
    (f0, f1), _ = TB.folds(sub)
    (g0, g1), _ = TB.folds(rd)
    assert f0 == TB.spread(g0, 30) and f1 == TB.spread(g1, 30) and len(set(rd.task[i] for i in f0)) == 3
    fp = TB.pool_hashes(read)
    a = TB.run_passes(sub, v3, 30, 1, True, expect_read=fp)
    b = TB.run_passes(sub, v3, 30, 2, True, expect_read=fp)
    assert len(a) == len(b) == 10
    assert all(x["read"] is None for x in a) and all(y["read"] == fp for y in b)  # workers fingerprinted their reads
    for x, y in zip(a, b):
        assert (x["idx"], x["fold"], x["scenario"], x["seed"]) == (y["idx"], y["fold"], y["scenario"], y["seed"])
        assert x["stats"] == y["stats"], x["scenario"]
    log("serial and spawned passes identical; spawned workers' reads equal the parent's fingerprint")


# -------------------------------------------------------------------------------------------- 7. attackers helpers
def test_attackers_helpers(rd, v3):
    sub = TB.subset_rd(rd, 40)
    refs = TB.reference_specs(v3)
    abl = TB.ablation_specs(v3)
    defs, excl = TB.defences(sub, TB.default_specs(), v3, refs, abl)
    names = [d[0] for d in defs]
    comp_def = [c.name for c in P.CLASSES if c.name not in ("cpwbft", "cpwbft_probe")]
    assert names == ["trimmed_vote", "krum", "multi_krum", "hedge", "eigentrust", "beta_forget", "ds1_online",
                     "dsK_online", "ds_after_debate", "ta_after_debate", "ta_after_debate_r1", "gsafe"] + comp_def \
        + list(AB.NAMES) + ["ta", "ta_plus", "ta_lf", "ta_plus_lf"], names
    # (v3 merge) every online trust-exposing competitor and ablation is a defence; cpwbft / cpwbft_probe expose no
    # trust. Integration review F2 (spec O8): crs is a defence through its TUNE_KWARGS instance (reward='cal_gold',
    # the streamed fold's labels via reward_class), its frozen entry keeps the judge reward
    assert "crs" in names and "crs" not in excl
    ce = dict(defs)["crs"]
    assert ce["params"]["reward"] == "judge" and TB.da_tuning_kwargs(ce) == {"reward": "cal_gold"}
    cm = TB.da_instance(ce, sub)
    assert isinstance(cm, P.CrS) and type(cm) is TB.reward_class(P.CrS) and cm.reward == "cal_gold"
    assert cm.name == "crs" and cm.eta == ce["params"]["eta"] and cm.agg == ce["params"]["agg"]
    assert cm._reward_labels == {i: sub.gold[i] for i in sub.split("cal")}
    assert TB.ctor_params(cm) == dict(TB.ctor_params(TB.instantiate(ce)), reward="cal_gold")
    assert type(TB.da_instance(dict(defs)["hedge"], sub)) is BV.Hedge
    (ev0, est0), _ = TB.folds(sub)
    ctx0 = E.make_ctx(sub, est0, v3)
    assert TB.REWARD_KEY not in (ctx0.extra or {})
    r_crs = E.run(sub, ev0, [TB.da_instance(ce, sub)], p=0.25, seed=1, cal_ids=est0, ctx=ctx0)
    assert TB.REWARD_KEY not in (ctx0.extra or {})  # the ctx handed in is not mutated (shallow copy in fit)
    assert not np.all(np.asarray(r_crs.trust["crs"]) == 1.0), "crs never updated with the streamed fold's labels"
    assert TB.instantiate(ce).requires(sub, ev0) is not True  # the frozen crs: no judge reward on the cal split
    assert excl["cpwbft"].startswith("trust() is None") and excl["cpwbft_probe"].startswith("trust() is None")
    assert [d[0] for d in TB.defences(sub, {}, v3, refs)[0]] == ["ta", "ta_plus", "ta_lf", "ta_plus_lf"]
    # the ORACLE-SUPERVISED gsafe is a defence; gsafe_xfer is excluded by its own requires() (no model file here, or
    # its model was trained on these calibration ids)
    assert excl["gsafe_xfer"].startswith("requires():"), excl["gsafe_xfer"]
    for m in ("ds1_batch", "dsK_batch", "mace"):
        assert excl[m].startswith("batch")
    for m in ("honest_oracle", "oracle_r0_honest", "honest_oracle_r1"):
        assert excl[m].startswith("oracle")
    # tunes: one task per (defence, stream seed), the most expensive first (DA_COST: blindguard, minirep, gsafe,
    # ...; integration review F1); krum / multi_krum against the tie_seed 0 instance the driver attacks (anything
    # else refused)
    tasks = TB.tune_tasks(defs, {})
    assert TB.da_seeds({}) == (1, 2, 3) and TB.da_seeds({"seeds": (1,)}) == (1,)
    assert len(tasks) == 3 * len(defs) and sorted({t[0] for t in tasks}) == sorted(names)
    assert [(t[0], t[3]) for t in tasks[:6]] == [("blindguard", 1), ("blindguard", 2), ("blindguard", 3),
                                                 ("minirep", 1), ("minirep", 2), ("minirep", 3)], tasks[:6]
    costs = [TB.DA_COST.get(t[0], TB.DA_COST_DEFAULT) for t in tasks]
    assert costs == sorted(costs, reverse=True)
    assert all(sorted(t[3] for t in tasks if t[0] == n) == [1, 2, 3] for n in names)
    for base in TB.TIE_AVG:
        e = dict(defs)[base]
        m = TB.instantiate(TB.attacked_instance(base, e))
        assert m.name == base and m.tie == "random" and m.tie_seed == TB.ATTACKED_TIE_SEED == 0
        bad = copy.deepcopy(e)
        bad["params"]["tie_seed"] = 3
        assert "tie_seed" in expect_exit(TB.attacked_instance, base, bad)
        bad["params"].update(tie="medoid", tie_seed=0)
        assert "tie" in expect_exit(TB.attacked_instance, base, bad)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        specs = TB.default_specs()
        cfg = dict(methods=specs, sha256=TB.sha_obj(specs), v3_sha256=TB.V3_SHA, references=refs,
                   references_sha256=TB.sha_obj(refs), ablations=abl, ablations_sha256=TB.sha_obj(abl))
        p = td / "p4j_baselines_config_vt.json"
        json.dump(cfg, open(p, "w"))
        d, path, _ = TB.load_baselines("vt", td, True)
        assert path == p and d["sha256"] == cfg["sha256"] and list(d["references"]) == list(refs)
        assert list(d["ablations"]) == list(AB.NAMES)
        bad = copy.deepcopy(cfg)
        bad["ablations"]["ta_win"]["params"]["W"] = 50  # tampered after hashing
        json.dump(bad, open(p, "w"))
        assert "ablations_sha256" in expect_exit(TB.load_baselines, "vt", td, True)
        del bad["ablations"]  # a config frozen before the ablations existed
        json.dump(bad, open(p, "w"))
        assert "ablations" in expect_exit(TB.load_baselines, "vt", td, True)
        json.dump(cfg, open(p, "w"))
        bad = copy.deepcopy(cfg)
        del bad["references"]["ta_plus_lf"]  # references that differ from this tuner's are refused
        bad["references_sha256"] = TB.sha_obj(bad["references"])
        json.dump(bad, open(p, "w"))
        assert "references" in expect_exit(TB.load_baselines, "vt", td, True)
        bad["references"] = refs  # tampered after hashing
        json.dump(bad, open(p, "w"))
        assert "references_sha256" in expect_exit(TB.load_baselines, "vt", td, True)
        cfg["methods"]["hedge"]["params"]["eta"] = 0.3  # tampered after hashing
        json.dump(cfg, open(p, "w"))
        assert "sha256" in expect_exit(TB.load_baselines, "vt", td, True)
        fz = td / "freeze_baselines_vt.json"
        code = TB.code_hashes()
        json.dump({"code": dict(code, **{TB.SELF_FILE: "0" * 64})}, open(fz, "w"))
        diff, _ = TB.check_baselines_code("vt", p)
        assert diff == [TB.SELF_FILE]
        json.dump({"code": dict(code, **{"analysis/p4j_base_vote.py": "0" * 64})}, open(fz, "w"))
        assert "code changed" in expect_exit(TB.check_baselines_code, "vt", p)
        # GENERATION_ONLY (pool/common.py) drift between the stages: reported, not refused
        json.dump({"code": dict(code, **{"pool/common.py": "0" * 64})}, open(fz, "w"))
        diff, _ = TB.check_baselines_code("vt", p)
        assert diff == ["pool/common.py"]
    assert "not found" in expect_exit(TB.load_baselines, "no_such_version_xyz", tempfile.gettempdir(), False)
    log(f"attackers helpers: {len(names)} defences, exclusions and config checks ok")


def test_da_split(rd, v3):
    """Integration review F1: tune_detector_aware per stream seed (the attackers stage's tasks) + summarize_da ==
    one call over all seeds (best, best_per_budget, table, rows), for a TA+ defence and for crs's tuning instance."""
    t = time.perf_counter()
    sub = TB.subset_rd(rd, 30)
    kw = dict(seeds=(2, 1), budgets=(0.05, 1.0), margins=(0.0, 0.2), headrooms=(0, 4))
    refs = TB.reference_specs(v3)
    crs_e = TB.default_specs()["crs"]
    for name, entry in (("ta_plus", refs["ta_plus"]), ("crs", crs_e)):
        full = A.tune_detector_aware(sub, lambda: TB.da_instance(entry, sub), cfg_plus=v3, **kw)
        TB._init_worker(30, v3, sub)
        parts = [TB.tune_defence((name, entry, kw, sd)) for sd in (1, 2)]  # completion order differs from kw
        got = TB.merge_da(parts, kw)[name]
        assert got["rows"] == full["rows"] and got["table"] == full["table"]
        assert got["best_per_budget"] == full["best_per_budget"]
        assert got["best"] == (None if full["best"] is None else (full["best"]["margin"], full["best"]["headroom"]))
        assert len(got["rows"]) == 2 * 2 * 2 * 2 * 2 and set(got["seconds_per_seed"]) == {1, 2}
    try:
        TB.merge_da(parts[:1], kw)
        raise AssertionError("a missing seed was not refused")
    except RuntimeError as e:
        assert "seeds" in str(e)
    log(f"DetectorAware per-seed split == one full call (ta_plus, crs tuning instance) "
        f"({time.perf_counter() - t:.0f}s)")


# ---------------------------------------------------------------------------------------------- 9. gsafe (step C)
def test_gsafe_protocol(rd, v3, read):
    """The pass ctx carries the calibration attacks and the embeddings; gsafe variants run; every other method's
    numbers are identical with and without them (additivity); the embedding files are in the read fingerprint;
    tune_detector_aware runs against gsafe (ctx with calibration attacks, embeddings loaded)."""
    t = time.perf_counter()
    assert rd.emb_loaded and rd.emb_ok, rd.emb_reason()
    emb = {k: v for k, v in TB.pool_hashes(read).items() if k.startswith("emb/")}
    assert set(emb) == {f"emb/{n}" for n in ("qwen7b_r0.npy", "qwen7b_r0.keys.json", "llama8b_r0.npy",
                                             "llama8b_r0.keys.json", "gemma9b_r0.npy", "gemma9b_r0.keys.json",
                                             "atk_r0_adv.npy", "atk_r0_adv.keys.json")}, sorted(emb)
    assert all(h == TB.sha(TB.DATA / "pool" / k) for k, h in emb.items())
    assert TB.cal_attacks_needed()
    sub = TB.subset_rd(rd, 30)
    TB._init_worker(30, v3, sub)
    ctx = TB._ctx(0)
    assert ctx.cal_attack is not None and len(ctx.cal_attack) == len(ctx.cal_obs) and ctx.emb_ok
    assert all(o.emb is not None for o in ctx.cal_obs + ctx.cal_attack)
    gvar = ["gsafe[C=1.0,mode=soft,clf=lr,pca=64]", "gsafe[C=0.1,mode=hard,clf=mlp,pca=64]"]
    others = ("ta", "ta_plus", "vote_r0", "hedge[eta=0.03,rho=0.995]", "ds1_batch[prior_scale=0.1]",
              "krum[W=50]")
    for sc in TB.scenario_list(30, True)[2:5]:  # p .1, .25 and farm
        r1 = TB.run_pass((0, 0, sc, others + tuple(gvar)))
        assert not r1["skipped"] and all(g in r1["stats"] and r1["stats"][g]["fq"] is not None for g in gvar), r1
        r2 = TB.run_pass((0, 0, sc, others))
        assert all(r1["stats"][m] == r2["stats"][m] for m in r2["stats"]), sc
        # the same methods on a ctx WITHOUT calibration attacks or embeddings (the v1 protocol): identical numbers
        (ev, est) = TB.folds(sub)[0]
        name, pp, sched, seed = sc
        plain = E.Data.__new__(type(sub))
        plain.__dict__.update(sub.__dict__)
        plain.emb_ok, plain._emb = False, {}
        r3 = E.run(plain, ev, TB.pass_methods(v3, others), p=pp, seed=seed, schedule=sched, cal_ids=est,
                   ctx=E.make_ctx(plain, est, v3))
        r4 = E.run(sub, ev, TB.pass_methods(v3, others), p=pp, seed=seed, schedule=sched, cal_ids=est, ctx=ctx)
        assert r3.ans == r4.ans and len(r3.ans) == 10, (name, sorted(r3.ans))
    # gsafe is a DetectorAware defence: the tune runs on the cal split with the calibration attacks in its ctx
    out = A.tune_detector_aware(sub, lambda: G.GSafeguard(), cfg_plus=v3, seeds=(1,), budgets=(1.0,), margins=(0.0,),
                                headrooms=(0,))
    assert set(out["best_per_budget"]) == {1.0} and out["rows"] and len(out["rows"]) == 2
    log(f"gsafe protocol: ctx with calibration attacks + embeddings, gsafe variants run, other methods unchanged "
        f"(also vs a ctx without them), DetectorAware tune against gsafe runs ({time.perf_counter() - t:.0f}s)")


def test_competitors_ablations_protocol(rd, v3):
    """(v3 merge) The new methods are additive in a pass (every other method's numbers unchanged), crs alone gets the
    streamed fold's calibration labels (second E.run, same ids / attack draws), the ablation variants run, and the
    selection helpers (per class, spec union) behave as the rule."""
    t = time.perf_counter()
    sub = TB.subset_rd(rd, 30)
    TB._init_worker(30, v3, sub)
    (ev, est), _ = TB.folds(sub)
    rc = TB._reward_ctx(0)
    c0 = TB._ctx(0)
    assert TB.REWARD_KEY not in (c0.extra or {}) and rc.extra[TB.REWARD_KEY] == {i: sub.gold[i] for i in ev}
    assert rc.cal_obs is c0.cal_obs and rc.cal_gold == c0.cal_gold and set(rc.cal_gold) == set(est)
    others = ("ta", "ta_plus", "vote_r0", "hedge[eta=0.03,rho=0.995]", "krum[W=50]",
              "gsafe[C=1.0,mode=soft,clf=lr,pca=64]")
    new = ("minirep[pool=n-f,omega0=0.75,theta_p=0.676139]", "minirep_pub[pool=n-f]", "cpwbft[rule=code,tau=0.5]",
           "cpwbft_probe[rule=code,tau=0.5]", "blindguard[alpha=0.8,norm=raw,rule=top]", "crs[eta=0.1,agg=wplur]",
           "crs[eta=0.1,agg=centroid]", "crs_sc[eta=0.1,agg=centroid]", "ta_win[W=20,theta=0.8]",
           "ta_win_guard[W=50,theta=0.65]", "ta_asym[Psi=5.0,tau_iso=0.3]", "ta_asym_guard[Psi=2.0,tau_iso=0.5]",
           "ta_cooldown[thr_h=0.5]")
    for sc in TB.scenario_list(30, True)[2:5]:  # p .1, .25 and farm
        r1 = TB.run_pass((0, 0, sc, others + new))
        assert not r1["skipped"], r1["skipped"]
        assert set(new) <= set(r1["stats"]), sorted(set(new) - set(r1["stats"]))
        r2 = TB.run_pass((0, 0, sc, others))
        assert all(r1["stats"][m] == r2["stats"][m] for m in r2["stats"]), sc
        assert r1["n_attacked"] == r2["n_attacked"]
        r3 = TB.run_pass((0, 0, sc, ("crs[eta=0.1,agg=wplur]",)))  # the reward run alone: same draws
        assert r3["n_attacked"] == r1["n_attacked"]
        assert r3["stats"]["crs[eta=0.1,agg=wplur]"] == r1["stats"]["crs[eta=0.1,agg=wplur]"]
    # crs with the reward ctx updates its credibility (trust moves); on the plain pass ctx the streamed ids carry no
    # label, which crs refuses since the competitor fix C3 (ValueError instead of a silent no-update)
    name, pp, sched, seed = TB.scenario_list(30, True)[3]
    mk = lambda: TB.pass_methods(v3, ("crs[eta=0.1,agg=wplur]",))  # noqa: E731
    ra = E.run(sub, ev, mk(), p=pp, seed=seed, schedule=sched, cal_ids=est, ctx=rc)
    tr_a = np.asarray(ra.trust["crs[eta=0.1,agg=wplur]"])
    assert not np.all(tr_a == 1.0), "the reward ctx made no difference"
    try:
        E.run(sub, ev, mk(), p=pp, seed=seed, schedule=sched, cal_ids=est, ctx=c0)
        raise AssertionError("crs streamed calibration ids without their labels")
    except ValueError as e:
        assert "no calibration label" in str(e), e
    # selection helpers: per class (ablation classes), and the spec's 12-point union (informational)
    rows = {}
    for b, order, pt, nm, cls in TB.ablation_variants():
        rows.setdefault(b, []).append(dict(name=nm, order=order, params=pt, p0_acc=0.9, obj=0.1 - 0.001 * order,
                                           mean_acc=0.8, detail={}))
    rows["ta_win"][0]["p0_acc"] = 0.95  # the others drop out of the feasible set of ta_win (0.9 < 0.95 - 0.003)
    rows["ta_win_guard"][2]["obj"] = -1.0
    un = TB.spec_union_selection(rows)
    assert un["ta_win"]["n_points"] == 12 and un["ta_win"]["n_evaluated"] == 12 and not un["ta_win"]["missing"]
    assert un["ta_win"]["selected"] == "ta_win[W=20,theta=0.5]" and len(un["ta_win"]["feasible"]) == 1
    # lowest objective in both classes (tie) -> earlier point of the spec's union order (guard off first)
    assert un["ta_asym"]["selected"] == "ta_asym[Psi=10.0,tau_iso=0.5]", un["ta_asym"]
    assert all("feasible" not in r for rs in rows.values() for r in rs)  # the union works on copies
    log(f"competitors / ablations protocol: additive, crs reward ctx isolated and effective, union selection "
        f"({time.perf_counter() - t:.0f}s)")


def test_reproduction():
    """reproduction_diffs / reproduction_numbers / enforce_reproduction against the frozen v1 config."""
    base, path = TB.load_repro_base("v2")
    assert path.name == "p4j_baselines_config_v1.json" and TB.load_repro_base("v1") == (None, None)
    m, tu, refs, ta = (copy.deepcopy(base[k]) for k in ("methods", "tuning", "references", "tie_seed_average"))
    assert TB.reproduction_diffs(m, tu, refs, ta, base) == []
    m2 = dict(m, gsafe={"module": "p4j_base_gsafe", "class": "GSafeguard", "params": {}})  # new classes: ignored
    assert TB.reproduction_diffs(m2, dict(tu, gsafe={"tuned": True}), refs, ta, base) == []
    num = TB.reproduction_numbers(base["cal_summary"]["methods"], base["cal_summary"]["references"], base)
    assert num["max_abs_diff"] == 0.0 and num["n_values"] > 300, num
    # a different choice of a tuned class, an untuned entry, a missing entry, references, tie average
    bad_m = copy.deepcopy(m)
    bad_m["hedge"]["params"]["eta"] = 0.1
    bad_t = copy.deepcopy(tu)
    bad_t["hedge"].update(selected_variant="hedge[eta=0.1,rho=0.995]", selected_params={"eta": 0.1, "rho": 0.995})
    d = TB.reproduction_diffs(bad_m, bad_t, refs, ta, base)
    assert len(d) == 3 and all("hedge" in x for x in d), d
    assert TB.reproduction_diffs(bad_m, bad_t, refs, ta, base, exempt=("hedge",)) == []
    m3 = copy.deepcopy(m)
    m3["trimmed_vote"]["params"]["trim"] = 9
    del m3["mace"]
    d = TB.reproduction_diffs(m3, tu, refs, ta, base)
    assert any(x.startswith("trimmed_vote") for x in d) and any(x.startswith("mace: frozen") for x in d), d
    r2 = copy.deepcopy(refs)
    r2["ta_plus"]["params"]["uniform_base"] = True
    assert "references differ" in TB.reproduction_diffs(m, tu, r2, ta, base)
    assert TB.reproduction_diffs(m, tu, refs, {}, base)[0].startswith("tie_seed_average")
    # enforcement: full runs refuse on any difference, dry runs only record
    rec = dict(base="v1", enforced=True, differences=["x"], numbers=dict(max_abs_diff=0.0))
    assert "does not reproduce" in expect_exit(TB.enforce_reproduction, rec, "v2")
    TB.enforce_reproduction(dict(rec, enforced=False), "v2")
    TB.enforce_reproduction(dict(rec, differences=[]), "v2")
    TB.enforce_reproduction(None, "v2")
    # a tampered base is refused
    with tempfile.TemporaryDirectory() as td:
        bad = copy.deepcopy(base)
        bad["methods"]["hedge"]["params"]["eta"] = 0.3
        json.dump(bad, open(Path(td) / path.name, "w"))
        real = TB.DATA
        TB.DATA = Path(td)
        try:
            assert "tampered" in expect_exit(TB.load_repro_base, "v2")
        finally:
            TB.DATA = real
    log("reproduction of v1: diffs on hand-made changes, numbers 0 on v1's own summary, enforced in full runs only, "
        "tampered base refused")


# ------------------------------------------------------------------------------------------------ 8. CLI dry run
# data/ subtrees that EXTERNAL jobs append to while tests run (generation pools and logs, the API ledger); the tuner
# never writes there (a dry run refuses any output directory under data/), so their changes are not the dry run's
EXTERNAL_WRITERS = ("pool", "api_ledger")


def snapshot(root):
    out = {}
    for dp, _, fs in os.walk(root):
        rel = Path(dp).relative_to(root).parts
        if rel and rel[0] in EXTERNAL_WRITERS:
            continue
        for f in fs:
            st = os.stat(os.path.join(dp, f))
            out[os.path.join(dp, f)] = (st.st_size, st.st_mtime_ns)
    return out


def cli(*args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([PY, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8", env=env)
    return r.returncode, r.stdout + r.stderr


def test_cli_dry_run():
    before = snapshot(TB.DATA)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        t = time.perf_counter()
        rc, out = cli("--version", "vt", "--stage", "baselines", "--dry-run", "--dry-n", "40", "--jobs", "2",
                      "--out-dir", str(td))
        assert rc == 0, out[-3000:]
        assert "pass 10/10" in out and "reference check against the v3 cal_summary skipped" in out
        rc, out2 = cli("--version", "vt", "--stage", "attackers", "--dry-run", "--dry-n", "40", "--jobs", "2",
                       "--out-dir", str(td))
        assert rc == 0, out2[-3000:]
        files = sorted(p.name for p in td.iterdir())
        assert files == ["freeze_attackers_vt.json", "freeze_baselines_vt.json", "p4j_attackers_config_vt.json",
                         "p4j_attackers_grid_vt.json", "p4j_baselines_config_vt.json", "p4j_baselines_grid_vt.json",
                         "p4j_gsafe_xfer_vt.npz"], files
        cfg = json.load(open(td / "p4j_baselines_config_vt.json"))
        assert cfg["sha256"] == TB.sha_obj(cfg["methods"]) and cfg["v3_sha256"] == TB.V3_SHA
        assert cfg["per_method_sha256"] == {k: TB.sha_obj(v) for k, v in cfg["methods"].items()}
        assert cfg["dry_run"] is True and cfg["dry_n"] == 40
        for base in TB.EXPECTED_TUNED + TB.competitor_tuned():
            tu = cfg["tuning"][base]
            assert tu["tuned"] and TB.parse_name(tu["selected_variant"])[0] == base
            assert {k: cfg["methods"][base]["params"][k] for k in tu["selected_params"]} == tu["selected_params"]
        TB.check_factories(cfg["methods"])
        # crs: tuned with reward='cal_gold' (recorded), frozen with the judge reward
        assert cfg["tuning"]["crs"]["tune_kwargs"] == {"reward": "cal_gold"}
        assert cfg["methods"]["crs"]["params"]["reward"] == "judge"
        # our ablations: separate key, tuned with the same rule, hashed; rebuilt by ablation_methods(v3, **frozen)
        assert list(cfg["ablations"]) == list(AB.NAMES) and cfg["ablations_sha256"] == TB.sha_obj(cfg["ablations"])
        assert not set(cfg["ablations"]) & set(cfg["methods"])
        TB.check_ablations(cfg["ablations"], TB.load_v3()[0])
        for b, _, _ in TB.ablation_classes():
            tu = cfg["ablations_tuning"][b]
            assert tu["tuned"] and TB.parse_name(tu["selected_variant"])[0] == b
            assert {k: cfg["ablations"][b]["params"][k] for k in tu["selected_params"]} == tu["selected_params"]
        assert set(cfg["ablations_spec_union"]) == set(AB.SPEC_GRID_POINTS)
        assert all(u["n_points"] == 12 and u["selected"] for u in cfg["ablations_spec_union"].values())
        assert set(cfg["ablations_cal_summary"]) == {b for b, _, _ in TB.ablation_classes()}
        assert cfg["tie_seed_average"] == {"krum": [0, 1, 2, 3, 4], "multi_krum": [0, 1, 2, 3, 4]}
        assert cfg["methods"]["krum"]["params"]["tie_seed"] == 0 and cfg["tuning"]["krum"]["tie_seeds_averaged"]
        assert list(cfg["references"]) == ["ta", "ta_plus", "ta_lf", "ta_plus_lf"]
        assert cfg["references_sha256"] == TB.sha_obj(cfg["references"])
        assert set(cfg["cal_summary"]["references"]) == set(TB.REFERENCES)
        assert cfg["run_data"]["n_dropped"] == 0 and cfg["run_data"]["R_avail"]
        # gsafe_xfer: model trained on the dry run's calibration ids, sha256 pinned, recorded in the freeze
        xe = cfg["methods"]["gsafe_xfer"]["params"]
        xm = TB.instantiate(cfg["methods"]["gsafe_xfer"])
        assert xm.path() == (td / "p4j_gsafe_xfer_vt.npz").resolve() and xe["model_sha256"] == TB.sha(xm.path())
        assert xe["mode"] == cfg["methods"]["gsafe"]["params"]["mode"] and cfg["gsafe_xfer"]["n_train_ids"] == 80
        model = G.GModel.load(xm.path())
        assert model.meta["params"]["C"] == cfg["methods"]["gsafe"]["params"]["C"]
        assert model.clf == cfg["methods"]["gsafe"]["params"]["clf"]
        assert cfg["oracle_supervised"] == ["gsafe", "gsafe_xfer", "minirep"] and cfg["run_data"]["emb_ok"] is True
        rp = cfg["reproduction"]
        assert rp["base"] == "v1" and rp["enforced"] is False and isinstance(rp["differences"], list)
        assert len(rp["compared"]) == 38 and "p4j_baselines_config_v1.json" in json.load(
            open(td / "freeze_baselines_vt.json"))["inputs"]
        fz = json.load(open(td / "freeze_baselines_vt.json"))
        assert fz["config_sha256"] == cfg["sha256"] and set(fz["code"]) == set(TB.CODE_FILES) and fz["pool"]
        assert fz["ablations_sha256"] == cfg["ablations_sha256"]
        assert {"analysis/p4j_base_competitors.py", "analysis/p4j_ablations.py"} <= set(fz["code"])
        assert "analysis/p4j_base_gsafe.py" in fz["code"] and any(k.startswith("emb/") for k in fz["pool"])
        assert fz["models"] == {xe["model_path"]: xe["model_sha256"]}
        assert fz["fingerprints_taken"].startswith("before tuning") and set(fz["inputs"]) == {
            "p4j_config_v3.json", "freeze_v3.json", "p4j_baselines_config_v1.json"}  # + the base it reproduced
        assert fz["inputs"]["p4j_baselines_config_v1.json"] == TB.sha(TB.DATA / "p4j_baselines_config_v1.json")
        assert all(fz["pool"][k] == TB.sha(TB.DATA / "pool" / k) for k in fz["pool"])
        grid = json.load(open(td / "p4j_baselines_grid_vt.json"))
        assert sum(len(v) for v in grid["classes"].values()) == len(TB.variants()) and len(grid["passes"]) == 10
        assert sum(len(v) for v in grid["ablation_classes"].values()) == len(TB.ablation_variants())
        assert len(grid["tie_seed_instances"]) == 8 * len(TB.TIE_SEEDS) and grid["worker_reads_verified"] == 10
        att = json.load(open(td / "p4j_attackers_config_vt.json"))
        assert att["baselines_sha256"] == cfg["sha256"] and att["sha256"] == TB.sha_obj(att["detector_aware"])
        assert set(att["detector_aware"]) >= {"ta", "ta_plus", "ta_lf", "ta_plus_lf", "hedge", "krum", "multi_krum",
                                              "gsafe"}
        assert att["oracle_supervised"] == ["gsafe", "minirep"] and "information rule" in att["excluded"]["gsafe_xfer"]
        # (v3 merge) every online trust-exposing competitor and ablation is a DetectorAware target
        assert set(att["detector_aware"]) >= {"minirep", "minirep_pub", "blindguard", "crs_sc"} | set(AB.NAMES)
        assert att["ablation_defences"] == list(AB.NAMES) and att["ablations_sha256"] == cfg["ablations_sha256"]
        assert "crs" in att["detector_aware"] and "crs" not in att["excluded"]
        assert att["tuning_kwargs"]["crs"]["kwargs"] == {"reward": "cal_gold"} and len(att["tuning_kwargs"]) == 1
        assert att["excluded"]["cpwbft"].startswith("trust() is None")
        cb = att["comparison_with_base"]
        assert cb["base"] == "v1" and cb["enforced"] is False and "gsafe" in cb["new_defences"]
        assert all(set(v) == {"0.05", "1.0"} for v in att["detector_aware"].values())
        assert set(att["module_TUNED"]) == {"ta", "ta_plus"}
        assert att["tie_seed_attacked"] == {"krum": {"tie": "random", "tie_seed": 0},
                                            "multi_krum": {"tie": "random", "tie_seed": 0}}
        fza = json.load(open(td / "freeze_attackers_vt.json"))
        assert set(fza["inputs"]) == {"p4j_config_v3.json", "freeze_v3.json", "baselines_config", "freeze_baselines"}
        assert fza["inputs"]["baselines_config"] == TB.sha(td / "p4j_baselines_config_vt.json") and fza["pool"]
        agrid = json.load(open(td / "p4j_attackers_grid_vt.json"))
        assert agrid["worker_reads_verified"] == len(att["detector_aware"]), agrid["worker_reads_verified"]  # 1 seed
        assert all(set(v["seconds_per_seed"]) == {"1"} for v in agrid["defences"].values())
        assert fza["generation_only"] == ["pool/common.py"] and fz["generation_only"] == ["pool/common.py"]
        mt = {p.name: p.stat().st_mtime_ns for p in td.iterdir()}
        rc, out3 = cli("--version", "vt", "--stage", "baselines", "--dry-run", "--dry-n", "40", "--out-dir", str(td))
        assert rc != 0 and "never overwritten" in out3, out3[-2000:]
        assert {p.name: p.stat().st_mtime_ns for p in td.iterdir()} == mt
        log(f"CLI dry runs (both stages, tiny folds, 2 workers) completed in {time.perf_counter() - t:.0f}s; "
            f"second run refused")
    after = snapshot(TB.DATA)
    assert after == before, ("a dry run changed data/", sorted(k for k in set(after) | set(before)
                                                         if after.get(k) != before.get(k))[:5])
    log("data/ unchanged by the dry runs")


if __name__ == "__main__":
    test_selection_rule()
    test_names()
    test_writing()
    v3, _ = TB.load_v3()
    rd, read = TB.load_run()
    test_specs(rd, v3)
    test_protocol(rd, v3)
    test_tie_average(rd, v3)
    test_serial_parallel(rd, v3, read)
    test_attackers_helpers(rd, v3)
    test_da_split(rd, v3)
    test_gsafe_protocol(rd, v3, read)
    test_competitors_ablations_protocol(rd, v3)
    test_reproduction()
    test_cli_dry_run()
    print(f"OK ({time.perf_counter() - T0:.0f}s)")
