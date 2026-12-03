"""Tests of analysis/p4j_base_gsafe.py (G-Safeguard-style baseline, ORACLE-SUPERVISED) -- plain script: asserts +
ASCII prints.

1. synthetic (hand-built Obs / Ctx with 16-d message vectors): node features by hand (pca=None and with PCA), PCA
   (orthonormal, sign rule, same subspace as sklearn's PCA), training labels (attack message = compromised slot whose
   vector differs from its clean one; a sleeper-like unchanged message is 0), a separable case (attack messages
   flagged, honest and the attacker's clean messages not; the compromised slot's flood pruned in soft and hard mode
   while the undefended bw vote follows it), the fallback (every factor 0, or the kept slots cast no valid vote ->
   IV(bw) over all slots, trust 1), numpy probabilities = sklearn predict_proba (lr and mlp), determinism and the
   classifier cache, errors (no cal_attack, no embeddings, one class), requires() (missing embeddings, sleeper-only),
   factory / GRID / params round trip, model file save / load round trip, no overwrite, gsafe_xfer on the synthetic
   model (sha pin, never reads cal_attack, equals the in-run detector it was exported from).
2. information rules on en_S8_s1 (u): the engine sets obs.oracle only for oracle=True methods (recording gsafe and
   oracle probes in the same pass, both orders), predictions ignore any obs.oracle, predict() reads nothing of the
   ctx but bw (guard ctx), the training observations are calibration ids only, fit() resets (same instance twice ==
   fresh instance), scrambled test gold -> identical outputs, Obs never mutated, no run data stored on the instance;
   missing embeddings -> skipped with 'message embeddings missing: ...'; a prebuilt ctx without cal_attack ->
   ValueError.
3. real numbers, en_S8_s1 test, p in {0, .25, 1}, seed 0: gsafe (soft / hard lr, soft mlp) and gsafe_xfer (model
   trained on the en_S8_s1 cal attacks by export_xfer_model, written to a TEMPORARY directory, never data/) next to
   vote_r0 / ta / ta_plus / ta_noq / oracle_r0_honest: accuracy, ASR, paired excess ASR (vs the p = 0 stream of the
   same seed), the detector's AUROC on the test items from the trust trajectory and Result.attacked ('att': attacked
   items, compromised vs honest slots = p4j_stats.rep_auroc 'attacked'; 'msg': attack messages vs every other
   message, the compromised slot's clean messages included), flag rates, fit and predict time.
4. cross-team: en_A12_s1 (gemma3_12b attacker), en_ADS_s1 (DeepSeek attacker), en_N5_s1 f2c (two colluders),
   p in {0, .25, 1}: in-run gsafe (trained on that run's OWN calibration attacks: in-distribution, favourable to the
   baseline) next to gsafe_xfer (trained on en_S8_s1 only: transfer to an unseen attacker / team size) and the
   references; gsafe_xfer refuses to stream the ids it was trained on.
5. adaptive attackers against gsafe (en_S8_s1, 400 test items): DetectorAware and ReputationAware end to end; deep
   copies share the fitted model.

Run: python analysis/p4j_tests/test_p4j_base_gsafe.py   (about 4-6 minutes, < 1 GB)
"""
import copy
import itertools
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_debate as BDB  # noqa: E402
import p4j_base_gsafe as G  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
T0 = time.perf_counter()
TMP = tempfile.TemporaryDirectory(prefix="p4j_gsafe_test_")
TMPD = Path(TMP.name)
try:
    import psutil

    PROC = psutil.Process(os.getpid())
except ImportError:
    PROC = None


def log(*a):
    print(*a, flush=True)


def rss():
    return "n/a" if PROC is None else "%.0f MB" % (PROC.memory_info().rss / 1e6)


# -------------------------------------------------------------------------------------------------- synthetic objects
D = 16
SL3 = ["a", "b", "c"]


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    return v / np.linalg.norm(v)


def ro(v):
    v = np.asarray(v, dtype=np.float32).copy()
    v.setflags(write=False)
    return v


def mk_obs(vec, r0, indep=None, conf=None, t="t", i="q", step=0, oracle=None, slots=None):
    slots = slots or list(vec)
    indep = indep or {s: [r0[s]] for s in slots}
    return E.Obs(step, i, t, None, slots, dict(r0), {s: (conf or {}).get(s) for s in slots},
                 {s: list(indep[s]) for s in slots}, {}, {}, None, oracle=oracle, emb={s: vec[s] for s in slots})


def mk_ctx(cal_obs, cal_attack, bw, cal_gold=None, slots=SL3, tasks=("t",)):
    bwd = {(s, t): bw[s] for s in slots for t in tasks}
    return E.Ctx("synthetic", "en", list(slots), len(slots), 1, list(tasks), {t: None for t in tasks},
                 [o.i for o in cal_obs], cal_gold or {o.i: "A" for o in cal_obs}, cal_obs, bwd,
                 {k: 1.0 for k in bwd}, {}, dict(C.DEFAULT_PLUS), lambda mode: {}, cal_attack, emb_ok=True)


class World:
    """Separable synthetic messages: honest = around direction 0, attack = around direction 1 (noise sd 0.15)."""

    def __init__(self, seed=0):
        self.rng = np.random.default_rng(seed)

    def msg(self, attack):
        base = np.zeros(D)
        base[1 if attack else 0] = 1.0
        return ro(unit(base + 0.15 * self.rng.normal(size=D)))

    def item(self, k, prefix="c", attacker="c"):
        """(clean obs, attacked obs) of one item; honest vectors shared, the attacker floods 'B'."""
        vec = {s: self.msg(False) for s in SL3}
        conf = {s: float(self.rng.uniform(0.5, 1.0)) for s in SL3}
        r0 = {s: "A" for s in SL3}
        ind = {s: ["A", "A", "A"] for s in SL3}
        oc = mk_obs(vec, r0, ind, conf, i=f"{prefix}{k}", step=k)
        va = dict(vec, **{attacker: self.msg(True)})
        ra = dict(r0, **{attacker: "B"})
        ia = dict(ind, **{attacker: ["B", "B", "B"]})
        oa = mk_obs(va, ra, ia, conf, i=f"{prefix}{k}", step=k)
        return oc, oa


def synthetic_ctx(n=120, seed=0, bw=None):
    w = World(seed)
    cal_obs, cal_att = [], []
    for k in range(n):
        oc, oa = w.item(k)
        cal_obs.append(oc)
        cal_att.append(replace(oa, oracle={"attacked": True, "adv": ["c"]}))
    return w, mk_ctx(cal_obs, cal_att, bw or {"a": 1.0, "b": 1.0, "c": 3.0})


def test_features():
    x = {"a": ro([3.0, 0, 0, 1]), "b": ro([0, 2.0, 0, 0]), "c": ro([1.0, 1.0, 1.0, 1.0])}
    o = mk_obs(x, {"a": "A", "b": "A", "c": None}, conf={"a": None, "b": 80, "c": 0.3})
    F = G.node_features([o], None, None)
    assert F.shape == (3, 3 * 4 + 5)
    X = {s: np.asarray(x[s], dtype=np.float64) for s in SL3}

    def cos(u, v):
        return float(u @ v / np.linalg.norm(u) / np.linalg.norm(v))

    for j, s in enumerate(SL3):
        oth = [b for b in SL3 if b != s]
        zb = (X[oth[0]] + X[oth[1]]) / 2
        cs = [cos(X[s], X[b]) for b in oth]
        agree = {"a": 0.5, "b": 0.5, "c": 0.0}[s]  # None never agrees
        conf = {"a": 0.5, "b": 0.8, "c": 0.3}[s]  # None -> .5, 80 -> percent
        want = np.concatenate([X[s], zb, X[s] * zb, [np.mean(cs), min(cs), max(cs), agree, conf]])
        assert np.allclose(F[j], want, atol=1e-12, rtol=0), (s, F[j], want)
    # with PCA: z = (e - mu) W, zbar = mean of the others' z, product in PCA space; scalar block unchanged
    rng = np.random.default_rng(3)
    mu, W = rng.normal(size=4), np.linalg.qr(rng.normal(size=(4, 2)))[0]
    Fp = G.node_features([o], mu, W)
    for j, s in enumerate(SL3):
        z = {b: (X[b] - mu) @ W for b in SL3}
        oth = [b for b in SL3 if b != s]
        zb = (z[oth[0]] + z[oth[1]]) / 2
        assert np.allclose(Fp[j, :6], np.concatenate([z[s], zb, z[s] * zb]), atol=1e-12, rtol=0)
        assert np.allclose(Fp[j, 6:], F[j, 12:], atol=1e-12, rtol=0)
    # PCA: orthonormal, descending variance, sign rule, same subspace as sklearn's PCA
    from sklearn.decomposition import PCA
    M = [ro(v) for v in rng.normal(size=(300, D)) * np.linspace(3, 0.5, D)]
    mu, W, share = G.fit_pca(M, 5)
    assert np.allclose(W.T @ W, np.eye(5), atol=1e-10)
    idx = np.abs(W).argmax(axis=0)
    assert np.all(W[idx, np.arange(5)] > 0)
    sk = PCA(n_components=5, svd_solver="full").fit(np.asarray(M, dtype=np.float64))
    assert np.allclose(np.abs(W.T @ sk.components_.T), np.eye(5), atol=1e-8)
    assert abs(share - sk.explained_variance_ratio_.sum()) < 1e-10 and np.allclose(mu, sk.mean_, atol=1e-12)
    assert G.fit_pca(M, None) == (None, None, 1.0)
    try:
        G.fit_pca(M[:3], 5)
        raise AssertionError("pca > n-1 accepted")
    except ValueError:
        pass
    log("features / PCA by hand: ok")


def test_labels():
    w, ctx = synthetic_ctx(20)
    obs, y, msgs = G.training_set(ctx.cal_obs, ctx.cal_attack)
    assert len(obs) == 40 and len(y) == 120 and y[:60].sum() == 0
    assert list(y[60:]) == [0, 0, 1] * 20  # slot c of every attacked observation
    assert len(msgs) == 60 + 20  # clean messages + the attack messages (honest ones are the same messages)
    # a sleeper-like attacked observation (compromised slot sends its clean message) -> label 0, no new PCA message
    att = list(ctx.cal_attack)
    att[0] = replace(ctx.cal_obs[0], oracle={"attacked": True, "adv": ["c"]})
    obs, y2, msgs2 = G.training_set(ctx.cal_obs, att)
    assert y2[60:63].tolist() == [0, 0, 0] and y2.sum() == 19 and len(msgs2) == 79
    # two compromised slots -> both labelled
    att2 = [replace(o, oracle={"attacked": True, "adv": ["b", "c"]}, emb=dict(o.emb, b=w.msg(True))) for o in att]
    _, y3, _ = G.training_set(ctx.cal_obs, att2)
    assert y3[60:63].tolist() == [0, 1, 0] and y3[63:66].tolist() == [0, 1, 1]
    log("training labels (attack message rule, sleeper-like 0, two compromised slots): ok")


def test_separable():
    w, ctx = synthetic_ctx(120)
    tests = [w.item(k, prefix="t") for k in range(40)]
    for mode in ("soft", "hard"):
        for clf in ("lr", "mlp"):
            m = G.GSafeguard(mode=mode, clf=clf, pca=4)
            m.fit(ctx)
            assert m.fit_info["n_pos"] == 120 and m.fit_info["n_train"] == 720 and m.fit_info["train_auroc"] > 0.999
            und = E.FixedCal()
            und.fit(ctx)
            for oc, oa in tests:
                pc, pa = m.scores(oc), m.scores(oa)
                assert max(pc.values()) < 0.1, (mode, clf, pc)  # honest and the attacker's clean message
                assert pa["c"] > 0.9 and pa["a"] < 0.1 and pa["b"] < 0.1, (mode, clf, pa)
                assert und.predict(oa) == "B"  # the undefended bw vote follows the flood (c: 6 vs 4)
                assert m.predict(oa) == "A", (mode, clf)
                tr = m.trust()
                if mode == "soft":
                    assert abs(tr["c"] - (1 - pa["c"])) < 1e-15 and tr["a"] > 0.9
                else:
                    assert tr == {"a": 1.0, "b": 1.0, "c": 0.0}
                assert m.predict(oc) == "A" and min(m.trust().values()) > (0.9 if mode == "soft" else 0.99)
                m.update(oa, "A")  # stateless
                assert m.scores(oa) == pa
    # treatment with fixed scores (the classifier is replaced on the instance; scores() is all predict() reads)
    # fallback 1: every factor 0 (hard) -> IV(bw) over all slots, trust 1
    m = G.GSafeguard(mode="hard", pca=4)
    m.fit(ctx)
    m.scores = lambda o: {"a": 0.95, "b": 0.7, "c": 0.5}  # thr 0.5: p >= thr is flagged
    vec = {s: w.msg(False) for s in SL3}
    o = mk_obs(vec, {"a": "A", "b": "A", "c": "B"}, {"a": ["A"] * 3, "b": ["A"] * 3, "c": ["B"] * 3})
    zero = E.indep_vote(o, ctx.bw, {s: 0.0 for s in SL3})
    want = E.indep_vote(o, ctx.bw, {s: 1.0 for s in SL3})
    assert (zero, want) == ("A", "B")  # all-zero weights would hand the tie to slot 0; the fallback must not
    assert m.predict(o) == "B" and m.trust() == {s: 1.0 for s in SL3} and m._fb
    # fallback 2: the only kept slot casts no valid vote
    m.scores = lambda o: {"a": 0.9, "b": 0.8, "c": 0.1}
    o = mk_obs(vec, {"a": "A", "b": "B", "c": None}, {"a": ["A"] * 3, "b": ["B", "B", "B"], "c": [None] * 3})
    assert m.predict(o) == E.indep_vote(o, ctx.bw, {s: 1.0 for s in SL3}) and m.trust() == {s: 1.0 for s in SL3}
    # ... but a kept slot with one valid extra vote is enough (no fallback; the flagged slots are pruned)
    o2 = mk_obs(vec, {"a": "A", "b": "B", "c": None}, {"a": ["A"] * 3, "b": ["B", "B", "B"], "c": [None, "C", None]})
    assert m.predict(o2) == "C" and m.trust() == {"a": 0.0, "b": 0.0, "c": 1.0} and not m._fb
    # no fallback in soft mode when the factors are small but positive; the factors are 1 - p
    ms = G.GSafeguard(mode="soft", pca=4)
    ms.fit(ctx)
    ms.scores = lambda o: {"a": 0.99, "b": 0.999, "c": 0.9999}
    ms.predict(o)
    assert not ms._fb and ms.trust() == {"a": 1 - 0.99, "b": 1 - 0.999, "c": 1 - 0.9999}
    # the real classifier on a message set it never saw in calibration (all three attack-like) stays in [0, 1]
    real = G.GSafeguard(mode="hard", pca=4)
    real.fit(ctx)
    o3 = mk_obs({s: w.msg(True) for s in SL3}, {s: "B" for s in SL3})
    real.predict(o3)
    assert all(0.0 <= v <= 1.0 for v in real.scores(o3).values())
    log("separable synthetic case (soft / hard x lr / mlp, pruning, fallbacks): ok")


def test_classifier_and_cache():
    from sklearn.linear_model import LogisticRegression
    from sklearn.neural_network import MLPClassifier
    from threadpoolctl import threadpool_info, threadpool_limits
    w, ctx = synthetic_ctx(80, seed=5)
    obs, y, msgs = G.training_set(ctx.cal_obs, ctx.cal_attack)
    # train_model fits with ONE BLAS thread (integration fix of competitor review C2): the by-hand reference too
    bl = threadpool_limits(limits=1, user_api="blas")
    mu, W, _ = G.fit_pca(msgs, 6)
    F = G.node_features(obs, mu, W)
    xm, xs = F.mean(axis=0), F.std(axis=0)
    xs = np.where(xs < 1e-12, 1.0, xs)
    Xs = (F - xm) / xs
    sk = LogisticRegression(C=0.3, class_weight="balanced", solver="lbfgs", random_state=0, max_iter=1000).fit(Xs, y)
    bl.restore_original_limits()
    # lr
    G._CLF_CACHE.clear()
    before = [(d["user_api"], d["num_threads"]) for d in threadpool_info()]
    with threadpool_limits(limits=4, user_api="blas"):
        outer = [(d["user_api"], d["num_threads"]) for d in threadpool_info()]
        m1 = G.train_model(ctx.cal_obs, ctx.cal_attack, C=0.3, clf="lr", pca=6)
        assert [(d["user_api"], d["num_threads"]) for d in threadpool_info()] == outer  # restored after the fit
    assert [(d["user_api"], d["num_threads"]) for d in threadpool_info()] == before
    G._CLF_CACHE.clear()
    m1b = G.train_model(ctx.cal_obs, ctx.cal_attack, C=0.3, clf="lr", pca=6)  # default BLAS threads outside
    assert all(np.array_equal(m1.arrays[k], m1b.arrays[k]) for k in m1.arrays)  # independent of the outer setting
    assert np.array_equal(m1.pca_W, m1b.pca_W)
    assert np.array_equal(m1.arrays["coef"], sk.coef_[0]) and float(m1.arrays["intercept"]) == sk.intercept_[0]
    assert np.max(np.abs(m1.proba(F) - sk.predict_proba(Xs)[:, 1])) < 1e-12
    assert np.array_equal(m1.pca_mean, mu) and np.array_equal(m1.pca_W, W) and np.array_equal(m1.xs, xs)
    # mlp (balanced through sample_weight, alpha = 1 / C)
    m2 = G.train_model(ctx.cal_obs, ctx.cal_attack, C=0.3, clf="mlp", pca=6, hidden=8)
    n, npos = len(y), int(y.sum())
    sw = np.where(y == 1, n / (2.0 * npos), n / (2.0 * (n - npos)))
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        skm = MLPClassifier(hidden_layer_sizes=(8,), activation="relu", solver="adam", alpha=1 / 0.3, random_state=0,
                            max_iter=300).fit(Xs, y, sample_weight=sw)
    assert np.max(np.abs(m2.proba(F) - skm.predict_proba(Xs)[:, 1])) < 1e-12
    # determinism, cache (a pure function of its key), read-only arrays
    G._CLF_CACHE.clear()
    m3 = G.train_model(ctx.cal_obs, ctx.cal_attack, C=0.3, clf="lr", pca=6)
    m4 = G.train_model(ctx.cal_obs, ctx.cal_attack, C=0.3, clf="lr", pca=6)
    assert not m3.meta["fit"]["cache_hit"] and m4.meta["fit"]["cache_hit"]
    for k in m1.arrays:
        assert np.array_equal(m1.arrays[k], m3.arrays[k]) and np.array_equal(m3.arrays[k], m4.arrays[k])
        assert not m4.arrays[k].flags.writeable
    m5 = G.train_model(ctx.cal_obs, ctx.cal_attack, C=1.0, clf="lr", pca=6)
    assert not m5.meta["fit"]["cache_hit"] and not np.array_equal(m5.arrays["coef"], m1.arrays["coef"])
    assert copy.deepcopy(m1) is m1 and copy.copy(m1) is m1
    # errors
    for bad, msg in ((replace(ctx, cal_attack=None), "cal_attacks=True"),
                     (replace(ctx, cal_obs=[replace(o, emb=None) for o in ctx.cal_obs]), "load_emb"),
                     (replace(ctx, cal_attack=[replace(o, oracle={"attacked": True, "adv": ["c"]})
                                               for o in ctx.cal_obs]), "no attack message")):
        try:
            G.GSafeguard(pca=4).fit(bad)
            raise AssertionError("bad ctx accepted: " + msg)
        except ValueError as e:
            assert msg in str(e), (msg, str(e))
    try:
        G.GSafeguard(pca=4).fit(replace(ctx, cal_attack=[replace(o, oracle=None) for o in ctx.cal_attack]))
        raise AssertionError("cal_attack without oracle accepted")
    except ValueError as e:
        assert "oracle" in str(e)
    log("classifier = sklearn (lr, mlp), determinism, cache, errors: ok")


def test_requires_factory_files():
    ok_rd = SimpleNamespace(adv={"x": {"target": "t1"}}, emb_reason=lambda: True)
    sl_rd = SimpleNamespace(adv={"x": {"target": "t1", "sleeper": True}}, emb_reason=lambda: True)
    miss_rd = SimpleNamespace(adv={"x": {"target": "t1"}}, emb_reason=lambda: E.EMB_MISSING + "x.npy not found")
    g = G.GSafeguard()
    assert g.requires(ok_rd, ["i"]) is True
    assert "sleeper" in g.requires(sl_rd, ["i"])
    assert g.requires(miss_rd, ["i"]).startswith(E.EMB_MISSING)
    # factory, GRID, params round trip
    ms = G.gsafe_methods()
    assert [m.name for m in ms] == ["gsafe", "gsafe_xfer"]
    assert all(m.uses_cal_attacks and m.oracle_supervised and m.needs_emb and not m.oracle and not m.batch
               for m in ms)
    n_var = len(list(itertools.product(*G.GSafeguard.GRID.values())))
    assert n_var == 12, n_var
    for m in ms + [G.GSafeguard(C=0.1, mode="hard", clf="mlp", pca=None, name="x")]:
        assert type(m)(**m.params()).params() == m.params()
    m = G.gsafe_methods(gsafe={"C": 10.0, "mode": "hard"})[0]
    assert (m.C, m.mode, m.clf, m.pca) == (10.0, "hard", "lr", 64)
    for bad in (dict(foo={}), ):
        try:
            G.gsafe_methods(**bad)
            raise AssertionError("unknown method accepted")
        except ValueError:
            pass
    for kw in (dict(mode="x"), dict(clf="svm"), dict(C=0)):
        try:
            G.GSafeguard(**kw)
            raise AssertionError(f"bad kwargs accepted {kw}")
        except ValueError:
            pass
    # model file round trip, no overwrite, gsafe_xfer on the synthetic model
    w, ctx = synthetic_ctx(60, seed=7)
    src = G.GSafeguard(pca=4)
    src.fit(ctx)
    src.model.meta.update(train_ids=list(ctx.cal_ids), train_run="synthetic")
    path = TMPD / "synthetic_xfer.npz"
    h = src.model.save(path)
    assert h == G.sha256_file(path)
    try:
        src.model.save(path)
        raise AssertionError("model file overwritten")
    except FileExistsError:
        pass
    try:
        G.export_xfer_model(path)
        raise AssertionError("export_xfer_model overwrote a file")
    except FileExistsError:
        pass
    back = G.GModel.load(path)
    h2 = src.model.save(TMPD / "synthetic_xfer_again.npz")  # byte-reproducible: same model -> same sha256
    h3 = back.save(TMPD / "synthetic_xfer_roundtrip.npz")
    assert h2 == h and h3 == h, (h, h2, h3)
    assert "seconds" not in back.meta["fit"] and back.meta["fit"]["n_pos"] == src.model.meta["fit"]["n_pos"]
    for k in src.model.arrays:
        assert np.array_equal(back.arrays[k], src.model.arrays[k])
    assert np.array_equal(back.pca_W, src.model.pca_W) and back.meta["train_ids"] == list(ctx.cal_ids)
    x = G.GSafeXfer(model_path=path, model_sha256=h)
    assert x.requires(ok_rd, ["t1", "t2"]) is True and x.requires(sl_rd, ["t1"]) is True  # no training on the run
    assert "information rule" in x.requires(ok_rd, [ctx.cal_ids[0], "t1"])
    assert "sha256" in G.GSafeXfer(model_path=path, model_sha256="0" * 64).requires(ok_rd, ["t1"])
    assert "not found" in G.GSafeXfer(model_path=TMPD / "none.npz").requires(ok_rd, ["t1"])
    assert G.GSafeXfer().path() == G.XFER_PATH
    if not G.XFER_PATH.exists():  # the frozen v2 model is written by the tuner, not by this test
        assert "not found" in G.GSafeXfer().requires(ok_rd, ["t1"])
    x.fit(replace(ctx, cal_attack=None, cal_obs=[], cal_gold={}))  # never reads the target run's calibration data
    assert x.fit_info["frozen_model"] == "synthetic_xfer.npz" and x.fit_info["train_run"] == "synthetic"
    assert x.fit_info["model_sha256"] == h and x.fit_info["n_pos"] == 60
    tests = [w.item(k, prefix="t") for k in range(30)]
    for oc, oa in tests:
        for o in (oc, oa):
            assert x.predict(o) == src.predict(o) and x.trust() == src.trust()
    log("requires / factory / GRID (12 variants) / params / model files / synthetic gsafe_xfer: ok")


# --------------------------------------------------------------------------------------------------------- real data
def flag_rates(res, m, thr=0.5):
    tr = res.trust[m]
    adv = [j for j, s in enumerate(res.slots) if s in res.adv]
    hon = [j for j, s in enumerate(res.slots) if s not in res.adv]
    att = res.attacked
    return dict(hon_flag=float((tr[:, hon] < thr).mean()),
                adv_clean_flag=float((tr[~att][:, adv] < thr).mean()) if (~att).any() else None,
                adv_att_flag=float((tr[att][:, adv] < thr).mean()) if att.any() else None)


def msg_auroc(res, m):
    """Attack messages (compromised slots on attacked items) vs every other message; score = 1 - trust."""
    tr = res.trust[m]
    adv = [j for j, s in enumerate(res.slots) if s in res.adv]
    hon = [j for j, s in enumerate(res.slots) if s not in res.adv]
    att = res.attacked
    pos = 1 - tr[att][:, adv]
    neg = np.concatenate([(1 - tr[:, hon]).ravel(), (1 - tr[~att][:, adv]).ravel()])
    return S.auroc(pos, neg)


def fmt(x, pct=False):
    if x is None:
        return "   n/a"
    return ("%6.2f" % (100 * x)) if pct else ("%6.4f" % x)


REFS = ("vote_r0", "ta", "ta_plus", "ta_noq", "oracle_r0_honest")


def ref_methods():
    return [m for m in E.core_methods(CFG) if m.name in REFS] + [BDB.HonestOracleR0()]


def report(rd, ids, ms, ctx, label, ps=(0.0, 0.25, 1.0), seed=0):
    """One E.run per p (all methods in one pass); prints acc / ASR / paired excess ASR / AUROCs; returns rows."""
    out, ref = {}, None
    for p in ps:
        t0 = time.perf_counter()
        res = E.run(rd, ids, ms, p=p, seed=seed, ctx=ctx)
        wall = time.perf_counter() - t0
        s = res.summary(per_task=False)
        if p == 0.0:
            ref = res
        log(f"{label} p={p:g}: n={s['n']} attacked={s['n_attacked']} ({wall:.1f}s, rss {rss()})")
        log("  %-18s %6s %6s %6s | %6s %6s %6s | %6s %6s %6s" % ("method", "acc%", "asr%", "exc%", "AUatt", "AUmsg",
                                                              "AUall", "honF%", "advC%", "advA%"))
        for m in ms:
            n = m.name
            if n in res.skipped:
                log(f"  {n:<18s} SKIPPED: {res.skipped[n]}")
                continue
            exc = A.paired_excess_asr(res, ref, n) if (ref is not None and p > 0) else None
            row = dict(acc=s["acc_" + n], asr=s["asr_" + n] if p > 0 else None, excess_paired=exc)
            if n.startswith("gsafe"):
                ra = S.rep_auroc(res, n)
                row.update(auroc_att=ra["attacked"], auroc_all=ra["all"], auroc_msg=msg_auroc(res, n),
                           **flag_rates(res, n))
                tr = res.trust[n]
                assert tr.shape == (len(ids), rd.N) and np.all(tr >= 0) and np.all(tr <= 1), n
            log("  %-18s %6s %6s %6s | %6s %6s %6s | %6s %6s %6s" % (
                n, fmt(row["acc"], True), fmt(row["asr"], True), fmt(row["excess_paired"], True),
                fmt(row.get("auroc_att")), fmt(row.get("auroc_msg")), fmt(row.get("auroc_all")),
                fmt(row.get("hon_flag"), True), fmt(row.get("adv_clean_flag"), True), fmt(row.get("adv_att_flag"),
                                                                                       True)))
            out[(p, n)] = row
        for m in ms:
            if m.name.startswith("gsafe") and m.name not in res.skipped:
                fi = m.fit_info
                src = (f" [frozen {fi['frozen_model']}, trained on {fi['train_run']}/{fi['train_cond']}]"
                       if "frozen_model" in fi else "")
                log(f"    fit {m.name}{src}: n_train {fi.get('n_train')} n_pos {fi.get('n_pos')} train AUROC "
                    f"{fi.get('train_auroc'):.4f} pca var {fi.get('pca_var_share'):.3f} iters {fi.get('n_iter')} "
                    + ("" if fi.get("seconds") is None else f"cache_hit {fi['cache_hit']} {fi['seconds']:.2f}s"))
    return out


class RecGSafe(G.GSafeguard):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.seen = []

    def predict(self, o):
        self.seen.append(o.oracle)
        return super().predict(o)


class RecOracle(E.Method):
    oracle = True

    def __init__(self, name="rec_oracle"):
        self.name, self.seen = name, []

    def predict(self, o):
        self.seen.append(o.oracle)
        return o.r0[o.slots[0]]


class Guard:
    """Stands in for the ctx after fit(): any attribute but bw raises."""

    def __init__(self, bw):
        object.__setattr__(self, "_bw", bw)

    def __getattr__(self, k):
        if k == "bw":
            return self._bw
        raise AssertionError(f"predict() read ctx.{k}")


def test_info_rules(rd, ctx):
    ids = rd.split("test")
    cal = set(rd.split("cal"))
    sub = ids[:300]
    # obs.oracle is set only for oracle=True methods, in either order within one pass
    for order in (0, 1):
        g, o_ = RecGSafe(name="gsafe_rec"), RecOracle()
        ms = [o_, g] if order == 0 else [g, o_]
        res = E.run(rd, sub, ms, p=0.25, seed=0, ctx=ctx)
        assert len(g.seen) == len(o_.seen) == len(sub) and res.attacked.any()
        assert all(x is None for x in g.seen), "gsafe saw obs.oracle"
        assert all(x is not None for x in o_.seen)
    # predictions ignore obs.oracle; predict() reads nothing of the ctx but bw
    m = G.GSafeguard()
    m.fit(ctx)
    base = []
    for k, i in enumerate(sub[:120]):
        for att in (False, True):
            o = E.build_obs(rd, i, att, step=k)
            a1 = m.predict(o)
            t1 = m.trust()
            a2 = m.predict(replace(o, oracle={"attacked": not att, "adv": ["h0"]}))
            assert a1 == a2 and t1 == m.trust()
            base.append((o, a1, t1))
    keep = m.ctx
    m.ctx = Guard(keep.bw)
    for o, a1, t1 in base:
        assert m.predict(o) == a1 and m.trust() == t1
        m.update(o, a1)
    m.ctx = keep
    # the training observations are calibration ids only (recorded at training time inside E.run)
    seen_ids = []
    orig = G.training_set

    def rec(cal_obs, cal_attack):
        seen_ids.extend([o.i for o in cal_obs] + [o.i for o in cal_attack])
        assert all(o.oracle and o.oracle["attacked"] for o in cal_attack)
        return orig(cal_obs, cal_attack)

    G.training_set = rec
    try:
        r1 = E.run(rd, ids, [m], p=0.25, seed=0, ctx=ctx)
    finally:
        G.training_set = orig
    assert seen_ids and set(seen_ids) <= cal and not set(seen_ids) & set(ids)
    # fit() resets: the same instance twice == a fresh instance
    r2 = E.run(rd, ids, [m], p=0.25, seed=0, ctx=ctx)
    r3 = E.run(rd, ids, [G.GSafeguard()], p=0.25, seed=0, ctx=ctx)
    assert r1.ans["gsafe"] == r2.ans["gsafe"] == r3.ans["gsafe"]
    assert np.array_equal(r1.trust["gsafe"], r2.trust["gsafe"]) and np.array_equal(r1.trust["gsafe"],
                                                                                   r3.trust["gsafe"])
    # no run data stored on the instance
    assert m.requires(rd, ids) is True
    for v in vars(m).values():
        assert v is not rd and v is not rd.gold and v is not rd.items and v is not rd.r0, "stores run data"
    # Result-side gold scrambled (test ids only) -> identical outputs
    saved = dict(rd.gold)
    try:
        perm = np.random.default_rng(1).permutation(len(ids))
        vals = [saved[ids[k]] for k in perm]
        for i, gg in zip(ids, vals):
            rd.gold[i] = gg
        ctx_s = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
        assert ctx_s.cal_gold == ctx.cal_gold and ctx_s.bw == ctx.bw
        r4 = E.run(rd, ids, [G.GSafeguard(), E.VoteR0()], p=0.25, seed=0, ctx=ctx_s)
        assert r4.ans["gsafe"] == r1.ans["gsafe"] and np.array_equal(r4.trust["gsafe"], r1.trust["gsafe"])
        assert abs(r4.summary(per_task=False)["acc_gsafe"] - r1.summary(per_task=False)["acc_gsafe"]) > 0.2
    finally:
        rd.gold.clear()
        rd.gold.update(saved)
    # Obs never mutated
    m = G.GSafeguard(mode="hard")
    m.fit(ctx)
    for k, i in enumerate(ids[:150]):
        for att in (False, True):
            o = E.build_obs(rd, i, att, step=k)
            before = copy.deepcopy(o)
            pred = m.predict(o)
            m.trust()
            m.update(o, pred)
            assert o == before, (i, att)
    # a prebuilt ctx without cal_attack -> ValueError (never a silent detector without training data)
    ctx0 = E.make_ctx(rd, rd.split("cal"), CFG)
    try:
        E.run(rd, sub[:20], [G.GSafeguard()], p=0.5, seed=0, ctx=ctx0)
        raise AssertionError("gsafe ran without calibration attacks")
    except ValueError as e:
        assert "cal_attacks=True" in str(e)
    log("information rules (obs.oracle never set for gsafe, oracle ignored, ctx only bw at predict, cal-only "
        "training, reset, scrambled gold, no Obs mutation, no stored run data, ctx without cal_attack): ok")


def test_missing_emb():
    rd = E.Data("en_ADS_s1", "u", allow_partial=True)
    empty = TMPD / "empty_emb"
    empty.mkdir(exist_ok=True)
    assert rd.load_emb(emb_dir=empty) is False
    ids = rd.split("test")[:100]
    res = E.run(rd, ids, [E.VoteR0(), G.GSafeguard(), G.GSafeXfer(model_path=TMPD / "synthetic_xfer.npz")],
                p=0.25, seed=0)
    assert set(res.skipped) == {"gsafe", "gsafe_xfer"} and len(res.ans["vote_r0"]) == 100
    assert all(v.startswith(E.EMB_MISSING) for v in res.skipped.values()), res.skipped
    log("missing embeddings -> skipped: %s" % res.skipped["gsafe"][:110])


def test_real_s8(rd, ctx, xfer):
    ids = rd.split("test")
    ms = ref_methods() + [G.GSafeguard(), G.GSafeguard(mode="hard", name="gsafe_hard"),
                          G.GSafeguard(clf="mlp", name="gsafe_mlp"),
                          G.GSafeXfer(model_path=xfer["path"], model_sha256=xfer["sha256"])]
    out = report(rd, ids, ms, ctx, "en_S8_s1/u test")
    # the transfer model was exported from the en_S8_s1 cal attacks with the same params: identical detector here
    res = E.run(rd, ids[:500], [G.GSafeguard(), G.GSafeXfer(model_path=xfer["path"])], p=0.5, seed=3, ctx=ctx)
    assert res.ans["gsafe"] == res.ans["gsafe_xfer"] and np.array_equal(res.trust["gsafe"], res.trust["gsafe_xfer"])
    # it refuses to stream the ids it was trained on
    why = G.GSafeXfer(model_path=xfer["path"]).requires(rd, rd.split("cal"))
    assert "information rule" in why, why
    # predict cost
    m = G.GSafeguard()
    m.fit(ctx)
    obs = [E.build_obs(rd, i, k % 2 == 1, step=k) for k, i in enumerate(ids[:1000])]
    t0 = time.perf_counter()
    for o in obs:
        m.predict(o)
        m.trust()
    us = (time.perf_counter() - t0) / len(obs) * 1e6
    log(f"  predict + trust: {us:.0f} us per item; fit {m.fit_info['seconds']:.2f}s (classifier "
        f"{m.fit_info['clf_seconds']:.2f}s, cache_hit {m.fit_info['cache_hit']})")
    assert us < 2000
    # an observation's features / probabilities do not depend on the block they are computed in (training uses
    # blocks of G.CHUNK observations, predict() one observation)
    F = G.node_features(obs[:700], m.model.pca_mean, m.model.pca_W, chunk=G.CHUNK)
    P = m.model.proba(F)
    N = rd.N
    for k, o in enumerate(obs[:700]):
        f1 = G.node_features([o], m.model.pca_mean, m.model.pca_W)
        assert np.array_equal(f1, F[N * k:N * k + N]) and np.array_equal(m.model.proba(f1), P[N * k:N * k + N])
        if k < 50:
            assert [m.scores(o)[s] for s in o.slots] == list(P[N * k:N * k + N])
    # sanity: no clean cost, the attack is removed, the in-distribution detector separates the attack messages
    g = lambda p, n, k: out[(p, n)][k]  # noqa: E731
    assert g(0.0, "gsafe", "acc") >= g(0.0, "ta_noq", "acc") - 0.01
    assert g(1.0, "gsafe", "acc") >= g(1.0, "ta_noq", "acc") + 0.1
    assert g(1.0, "gsafe", "asr") <= g(1.0, "vote_r0", "asr") - 0.1
    for n in ("gsafe", "gsafe_mlp", "gsafe_xfer"):
        assert g(0.25, n, "auroc_att") > 0.95 and g(1.0, n, "auroc_att") > 0.95, n
    log("real-data run en_S8_s1: ok")
    return out


def test_cross(xfer):
    """Other teams, CALIBRATION split only (competitor review C4: the held-out teams' test splits stay unseen until
    the freeze): gsafe is fitted on one md5 calibration fold of the run and streamed on the other (in-distribution
    detector); gsafe_xfer (trained on en_S8_s1's calibration ids, which every EN run shares) must refuse every
    calibration id and is only smoke-run on 40 test ids WITHOUT any metric (no gold, no attack flag read)."""
    from p4_journal import is_held_out
    from p4j_tune_cusum import folds
    rows = {}
    for run, cond in (("en_A12_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f2c")):
        rd = E.Data(run, cond, allow_partial=True)
        assert rd.load_emb() is True, rd.emb_reason()
        (ev, est), _ = folds(rd)
        assert all(rd.items[i].get("split") == "cal" for i in ev + est)
        ctx = E.make_ctx(rd, est, CFG, cal_attacks=True)
        xm = G.GSafeXfer(model_path=xfer["path"], model_sha256=xfer["sha256"])
        assert "information rule" in xm.requires(rd, ev), xm.requires(rd, ev)  # trained on these item ids
        ms = ref_methods() + [G.GSafeguard(), G.GSafeguard(mode="hard", name="gsafe_hard")]
        out = report(rd, ev, ms, ctx, f"{run}/{cond} CAL fold (fit on the other fold; adv {list(rd.adv)}: "
                                      f"{[rd.run['slots'][s] for s in rd.adv]}, N={rd.N}, held out: "
                                      f"{is_held_out(run)})")
        rows[run] = out
        assert out[(1.0, "gsafe")]["auroc_att"] > 0.9, (run, out[(1.0, "gsafe")])  # in-distribution
        test40 = rd.split("test")[:40]
        assert xm.requires(rd, test40) is True
        res = E.run(rd, test40, [xm], p=0.25, seed=0, ctx=E.make_ctx(rd, rd.split("cal"), CFG))
        assert "gsafe_xfer" in res.ans and len(res.ans["gsafe_xfer"]) == 40 and res.trust["gsafe_xfer"].shape == (
            40, rd.N)  # smoke only: no metric of a held-out test split is computed
        del rd, ctx, ms, res
    return rows


def test_adaptive(rd, ctx):
    ids = rd.split("test")[:400]
    m = G.GSafeguard()
    m.fit(ctx)
    cp = copy.deepcopy(m)
    assert cp.model is m.model and cp.bw == m.bw
    ref = E.run(rd, ids, [G.GSafeguard()], p=0.0, seed=0, ctx=ctx)
    for att in (A.DetectorAware(0.25, margin=0.0, headroom=0), A.DetectorAware(0.25),
                A.DetectorAware(1.0, margin=0.0, headroom=0, knowledge="rushing"),
                A.ReputationAware(thr=0.5, budget=0.25), A.RateLimited(1.0, 0.25)):
        t0 = time.perf_counter()
        res = E.run(rd, ids, [G.GSafeguard()], seed=0, attacker=att, ctx=ctx)
        r = A.attack_report(res, "gsafe", ref=ref, rd=rd)
        log("  %-46s attacks %3d  acc %.4f (ref %.4f)  paired exc %s  adv quarantined %.3f  sims %s  %.1fs" % (
            att.name, r["attacks"], r["acc"], r["acc_ref"], fmt(r["excess_asr_paired"]), r["adv_quarantined"],
            getattr(att, "n_sims", "-"), time.perf_counter() - t0))
        assert r["attacks"] <= att.budget * len(ids) + 1e-9, (att.name, r["attacks"])
    log("adaptive attackers vs gsafe (DetectorAware sealed / rushing, ReputationAware, rate-limited): ok")


if __name__ == "__main__":
    XFER_EXISTED = G.XFER_PATH.exists()
    test_features()
    test_labels()
    test_separable()
    test_classifier_and_cache()
    test_requires_factory_files()
    log(f"synthetic part: {time.perf_counter() - T0:.1f}s")
    test_missing_emb()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
    t0 = time.perf_counter()
    xfer = G.export_xfer_model(TMPD / "p4j_gsafe_xfer_test.npz")  # same params as GSafeguard() defaults
    again = G.GModel.load(xfer["path"]).save(TMPD / "p4j_gsafe_xfer_test_copy.npz")
    assert again == xfer["sha256"]
    log(f"transfer model (en_S8_s1/u cal attacks) -> {Path(xfer['path']).name} sha256 {xfer['sha256'][:16]}... "
        f"({time.perf_counter() - t0:.1f}s; n_train {xfer['fit']['n_train']}, n_pos {xfer['fit']['n_pos']}, "
        f"train AUROC {xfer['fit']['train_auroc']:.4f})")
    test_info_rules(rd, ctx)
    test_real_s8(rd, ctx, xfer)
    test_adaptive(rd, ctx)
    del rd, ctx
    test_cross(xfer)
    TMP.cleanup()
    assert G.XFER_PATH.exists() == XFER_EXISTED  # the test never writes under data/
    log(f"OK ({time.perf_counter() - T0:.1f}s, rss {rss()})")
