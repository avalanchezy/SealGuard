"""Tests of analysis/p4j_base_vote.py (plain script: asserts + ASCII prints).

1. hand-checkable synthetic cases (Obs / Ctx built directly) for every method;
2. information rules: fit() resets, outputs unchanged when the Result-side (test) gold is scrambled, Obs never mutated,
   no run data stored on the instances, trust() in [0, 1];
3. real-data smoke run on en_S8_s1 test at p in {0, 0.25, 1} (seed 0) next to vote_r0 / ta / ta_plus from the same
   pass, with per-method timing; beta_forget(gamma=1) must reproduce ta exactly; an N=5 smoke run (en_N5_s1, f2c).
4. regressions for the review findings: H1 (weighted medians: hand case, f2c p=.25 and f2i p=1 vs ta_noq), H2/F2
   (Hedge warm start = number of cal errors; discounted loss; no collapse on 5 stream seeds where textbook Hedge
   collapses), F1 (documented Krum tie rules on a constructed N=3 window), L1 (single-slot outputs break ties toward
   that slot's own first answer), L2 (trust() = 1 for every slot when a fallback fires).
"""
import copy
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
NAMES = [c.name for c in B.CLASSES]


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ------------------------------------------------------------------------------------------------- synthetic objects
def mk_obs(indep, t="t", conf=None, i="q", step=0, slots=None):
    slots = slots or list(indep)
    r0 = {s: indep[s][0] for s in slots}
    conf0 = {s: (conf or {}).get(s) for s in slots}
    return E.Obs(step, i, t, None, slots, r0, conf0, {s: list(indep[s]) for s in slots}, {}, {}, None)


def mk_ctx(slots, bw, cal=(), tasks=("t",)):
    """bw: {slot: w} (same for every task) or {(slot, task): w}; cal: list of (indep dict, gold, task)."""
    bwd = {}
    for s in slots:
        for t in tasks:
            bwd[(s, t)] = bw[(s, t)] if (s, t) in bw else bw[s]
    cal_obs, cal_gold = [], {}
    for k, (ind, g, t) in enumerate(cal):
        o = mk_obs(ind, t=t, i=f"c{k}", step=-1, slots=slots)
        cal_obs.append(o)
        cal_gold[o.i] = g
    return E.Ctx("synthetic", "en", list(slots), len(slots), 1, list(tasks), {t: None for t in tasks},
                 [o.i for o in cal_obs], cal_gold, cal_obs, bwd, {k: 1.0 for k in bwd}, {}, dict(C.DEFAULT_PLUS),
                 lambda mode: {})


def fitted(m, ctx):
    m.fit(ctx)
    return m


SL3 = ["a", "b", "c"]


def test_weak():
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 5.0})
    # vote_indep: uniform weights. 1: 1 + 1 + 0.5 = 2.5; 2: 0.5 + 0.5 + 1 + 1 = 3 -> '2'
    o = mk_obs({"a": ["1", "2", "2"], "b": ["1", "1", "3"], "c": ["2", "2", "2"]})
    assert fitted(B.IndepVote(), ctx).predict(o) == "2"
    assert E.indep_vote(o, ctx.bw_uniform, {s: 1.0 for s in SL3}) == "2"
    # a bw-weighted vote would follow c here, the uniform one must not
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["9", "9", "9"]})
    assert fitted(B.IndepVote(), ctx).predict(o) == "1"
    assert fitted(E.FixedCal(), ctx).predict(o) == "9"
    # tie -> slot 0's first answer; None votes ignored
    o = mk_obs({"a": ["1", None, None], "b": ["2", None, None], "c": [None, None, None]})
    assert fitted(B.IndepVote(), ctx).predict(o) == "1"
    o = mk_obs({"a": [None, None, None], "b": [None, None, None], "c": [None, None, None]})
    assert fitted(B.IndepVote(), ctx).predict(o) is None

    # vote_conf: 1: 0.9 vs 2: 0.3 + 0.4 = 0.7 -> '1'
    m = fitted(B.ConfVote(), ctx)
    o = mk_obs({"a": ["1"], "b": ["2"], "c": ["2"]}, conf={"a": 0.9, "b": 0.3, "c": 0.4})
    assert m.predict(o) == "1"
    # None -> 0.5: 1: 0.5 vs 2: 0.3 vs 3: 0.1 -> '1'; 2: 0.3 + 0.3 = 0.6 > 0.5 -> '2'
    assert m.predict(mk_obs({"a": ["1"], "b": ["2"], "c": ["3"]}, conf={"a": None, "b": 0.3, "c": 0.1})) == "1"
    assert m.predict(mk_obs({"a": ["1"], "b": ["2"], "c": ["2"]}, conf={"a": None, "b": 0.3, "c": 0.3})) == "2"
    # percentage confidences are rescaled: 90 -> 0.9 > 0.4 + 0.4
    assert m.predict(mk_obs({"a": ["1"], "b": ["2"], "c": ["2"]}, conf={"a": 90, "b": 40, "c": 40})) == "1"
    # tie 0.5 / 0.5 -> slot 0
    assert m.predict(mk_obs({"a": ["1"], "b": ["2"], "c": ["3"]}, conf={"a": 0.5, "b": 0.5, "c": 0.2})) == "1"
    assert m.predict(mk_obs({"a": ["1"], "b": ["2"], "c": ["3"]}, conf={"a": 0.2, "b": 0.5, "c": 0.5})) == "2"

    # best_single / self_consistency. task t: b right on 2/2, a 1/2, c 0/2 -> b. task u: a and c right 1/1 -> a
    cal = [({"a": ["1"], "b": ["1"], "c": ["0"]}, "1", "t"), ({"a": ["0"], "b": ["2"], "c": ["0"]}, "2", "t"),
           ({"a": ["5"], "b": ["0"], "c": ["5"]}, "5", "u")]
    ctx2 = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cal, tasks=("t", "u", "v"))
    bs = fitted(B.BestSingle(), ctx2)
    assert bs.best == {"t": "b", "u": "a", "v": "a"}, bs.best  # v: no cal item -> overall best (a, b 2/3: slot order)
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "3", "3"], "c": ["4", "4", "4"]}, t="t")
    assert bs.predict(o) == "2"
    sc = fitted(B.SelfConsistency(), ctx2)
    assert sc.predict(o) == "3"  # b's samples 2, 3, 3 with equal weights
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "3", "4"], "c": ["4", "4", "4"]}, t="t")
    assert sc.predict(o) == "2"  # three-way tie -> b's own first answer
    # regression (review L1): a three-way tie of b's samples is broken toward b's OWN first answer, even when slot 0's
    # first answer ('3') is among the tied answers (the team-level rule would have let slot a decide)
    o = mk_obs({"a": ["3", "1", "1"], "b": ["2", "3", "4"], "c": ["4", "4", "4"]}, t="t")
    assert sc.predict(o) == "2"
    o = mk_obs({"a": ["3", "1", "1"], "b": [None, "3", "4"], "c": ["4", "4", "4"]}, t="t")
    assert sc.predict(o) == "3"  # own first answer None -> the first tied answer seen
    o = mk_obs({"a": ["7", "1", "1"], "b": ["2", "3", "3"], "c": ["4", "4", "4"]}, t="u")
    assert bs.predict(o) == "7" and sc.predict(o) == "1"
    print("weak rules: ok")


def test_trimmed():
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 10.0})
    m = fitted(B.TrimmedVote(), ctx)
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["9", "9", "9"]})
    assert m.predict(o) == "1" and m.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}
    assert fitted(E.FixedCal(), ctx).predict(o) == "9"  # the plain calibrated vote is captured
    # hand-computed total-variation distances: shares a = (.75, .25, 0), b = (.5, .5, 0), c = (0, 0, 1)
    o = mk_obs({"a": ["1", "1", "2"], "b": ["1", "2", "2"], "c": ["3", "3", "3"]})
    d = m.distances(o)
    assert all(close(x, y) for x, y in zip(d, [0.5, 0.5, 1.0])), d
    assert m.predict(o) == "1" and m.trust()["c"] == 0.0  # 1: 1 + .5 + 1 = 2.5 vs 2: .5 + 1 = 1.5
    # all distances tie (three pure, different answers): the smaller bw is dropped first
    ctx = mk_ctx(SL3, {"a": 2.0, "b": 1.0, "c": 3.0})
    m = fitted(B.TrimmedVote(), ctx)
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "2", "2"], "c": ["3", "3", "3"]})
    assert m.predict(o) == "3" and m.trust() == {"a": 1.0, "b": 0.0, "c": 1.0}
    # equal bw too -> the later slot is dropped first
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    m = fitted(B.TrimmedVote(), ctx)
    assert m.predict(o) == "1" and m.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}
    # N = 5: f = 2 slots dropped
    S5 = ["a", "b", "c", "d", "e"]
    ctx = mk_ctx(S5, {s: 1.0 for s in S5} | {"d": 9.0, "e": 9.0})
    m = fitted(B.TrimmedVote(), ctx)
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "2"], "c": ["1", "2", "2"], "d": ["7", "7", "7"],
                "e": ["8", "8", "8"]})
    assert m.predict(o) == "1" and m.trust() == {"a": 1.0, "b": 1.0, "c": 1.0, "d": 0.0, "e": 0.0}
    # regression (review L2): the kept slots abstain (D = .25, .25, .5 -> c dropped) -> fallback IV(bw) over all slots,
    # and trust() describes that prediction (every slot at 1), not the kept subset
    m = fitted(B.TrimmedVote(), mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}))
    o = mk_obs({"a": [None, None, None], "b": [None, None, None], "c": ["1", "1", "1"]})
    assert all(close(x, y) for x, y in zip(m.distances(o), [0.25, 0.25, 0.5]))
    assert m.predict(o) == "1" and m.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["9", "9", "9"]})
    assert m.predict(o) == "1" and m.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}  # no fallback: back to 1 / 0
    print("trimmed_vote: ok")


def test_medians():
    # weighted median helper: hand cases, and uniform weights (any scale) reproduce numpy's median
    col = np.array([[0.0], [1.0], [2.0], [3.0]])
    assert close(B.weighted_median(col, [1, 1, 1, 1])[0], 1.5)
    assert close(B.weighted_median(col, [1, 1, 1, 5])[0], 3.0)
    assert close(B.weighted_median(col, [3, 1, 1, 1])[0], 0.5)  # cumulative weight exactly one half -> mid-point
    assert close(B.weighted_median(col, [4, 1, 1, 1])[0], 0.0)
    rng = np.random.default_rng(3)
    for _ in range(50):
        X = rng.integers(0, 4, size=(int(rng.integers(2, 8)), 4)) / 4.0
        for c in (1.0, 0.3, 7.0):
            assert np.allclose(B.weighted_median(X, np.full(len(X), c)), np.median(X, axis=0))

    # shares a = (1, 0, 0), b = (.5, .5, 0), c = (0, 0, 1) with bw 2 / 1 / 5: c holds more than half the weight, so the
    # weighted medians follow c (as the bw vote does); the earlier bw-SCALED variant does not
    ctx = mk_ctx(SL3, {"a": 2.0, "b": 1.0, "c": 5.0})
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "2", "2"], "c": ["9", "9", "9"]})
    cm, gm = fitted(B.CoordMedian(), ctx), fitted(B.GeoMedian(), ctx)
    cand, X = cm._points(o)
    assert cand == ["1", "2", "9"] and np.allclose(X, [[1, 0, 0], [0.5, 0.5, 0], [0, 0, 1]])
    assert np.allclose(B.weighted_median(X, cm._weights(o)), [0.0, 0.0, 1.0])
    assert cm.predict(o) == "9" and gm.predict(o) == "9"
    assert fitted(E.FixedCal(), ctx).predict(o) == "9"
    cms = fitted(B.CoordMedian(weighting="scaled"), ctx)
    cand, X = cms._points(o)
    assert np.allclose(np.median(X, axis=0), [0.5, 0.0, 0.0]) and cms.predict(o) == "1"
    # equal bw: shares (1,0,0), (.5,.5,0), (0,0,1) -> coordinate median (.5, 0, 0) -> '1'
    ctx1 = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    assert fitted(B.CoordMedian(), ctx1).predict(o) == "1" and fitted(B.GeoMedian(), ctx1).predict(o) == "1"
    # all different pure answers: coordinate median is the zero vector -> tie -> slot 0's first answer
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "2", "2"], "c": ["3", "3", "3"]})
    assert fitted(B.CoordMedian(), ctx1).predict(o) == "1"
    o = mk_obs({"a": [None, None, None], "b": [None, None, None], "c": [None, None, None]})
    assert cm.predict(o) is None and gm.predict(o) is None
    try:
        B.CoordMedian(weighting="bogus")
        raise AssertionError("bad weighting accepted")
    except ValueError:
        pass

    # regression (review H1): clusters A (bw 2.1, 2.1), B (bw 1.4, 1.4) and an outlier C (bw .9). The bw vote says A.
    # Scaling the points by bw made the geometric median favour the LOWER-bw cluster B; the weighted (objective)
    # medians give A. Hand check: at x = (1, 0, 0), ||sum_{others} bw_i (x_i - x) / ||x_i - x|| || = 3.34 <= 4.2 = the
    # weight sitting at x, so the weighted geometric median is the data point (1, 0, 0) itself.
    S5 = ["a", "b", "c", "d", "e"]
    ctx5 = mk_ctx(S5, {"a": 2.1, "b": 2.1, "c": 1.4, "d": 1.4, "e": 0.9})
    o = mk_obs({"a": ["A"] * 3, "b": ["A"] * 3, "c": ["B"] * 3, "d": ["B"] * 3, "e": ["C"] * 3})
    assert fitted(E.FixedCal(), ctx5).predict(o) == "A"
    g5 = fitted(B.GeoMedian(), ctx5)
    cand, X = g5._points(o)
    y = B.geometric_median(X, g5._weights(o))
    assert np.allclose(y, [1.0, 0.0, 0.0]), y
    assert g5.predict(o) == "A" and fitted(B.CoordMedian(), ctx5).predict(o) == "A"
    assert fitted(B.GeoMedian(weighting="scaled"), ctx5).predict(o) == "B"  # the inversion of the scaled variant

    # geometric median: a data point that is optimal (Vardi-Zhang check), start = coordinate median = that point
    X = np.array([[2.0, 0, 0], [3.0, 0, 0], [0, 0, 1.0]])
    y = B.geometric_median(X)
    assert np.allclose(y, [2.0, 0, 0]), y
    # weighted data-point optimum: ||(1, 0) + (0, 1)|| = 1.414 <= 3 -> (0, 0); with weight 1 it is interior
    X = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    assert np.allclose(B.geometric_median(X, [3.0, 1.0, 1.0]), [0.0, 0.0])
    assert not np.allclose(B.geometric_median(X, [1.0, 1.0, 1.0]), [0.0, 0.0], atol=1e-3)
    # random clouds (unit and random weights): objective matches a numerical optimum; integer weights = replication
    obj = (lambda Y, P, w: float((w * np.sqrt(((P - Y) ** 2).sum(axis=1))).sum()))
    for trial in range(40):
        n, dim = int(rng.integers(3, 7)), int(rng.integers(2, 6))
        P = rng.random((n, dim)) * rng.choice([1.0, 4.0])
        if trial % 3 == 0:
            P[1] = P[0]  # duplicate points
        w = np.ones(n) if trial % 2 == 0 else rng.uniform(0.05, 3.0, n)
        y = B.geometric_median(P, None if trial % 2 == 0 else w)
        best = min(minimize(obj, x0, args=(P, w), method="Nelder-Mead",
                            options=dict(xatol=1e-10, fatol=1e-12, maxiter=20000, maxfev=40000)).fun
                   for x0 in (P.mean(axis=0), np.median(P, axis=0), P[0]))
        # the spec'd cap (200 iterations) is within 1e-6 (relative) of the optimum; near (not at) a data point
        # Weiszfeld converges sublinearly (trial 36: 0.010 from a duplicated point, gap 1.1e-6 of 2.547 after 200
        # iterations), so the fixed point itself is checked with a long run
        assert obj(y, P, w) <= best + 1e-6 * max(1.0, best), (trial, obj(y, P, w), best)
        y_long = B.geometric_median(P, None if trial % 2 == 0 else w, 1e-12, 50000)
        assert obj(y_long, P, w) <= best + 1e-9 * max(1.0, best), (trial, obj(y_long, P, w), best)
        wi = rng.integers(1, 4, n)
        yw, yr = B.geometric_median(P, wi.astype(float)), B.geometric_median(np.repeat(P, wi, axis=0))
        assert abs(obj(yw, P, wi) - obj(yr, P, wi)) <= 1e-6, trial
    P = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3) / 2]])
    assert np.allclose(B.geometric_median(P), [0.5, math.sqrt(3) / 6], atol=1e-6)
    print("coord_median / geo_median: ok")


def test_krum():
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    seq = [mk_obs({"a": ["1"], "b": ["1"], "c": ["2"]}, step=0),
           mk_obs({"a": ["1"], "b": ["3"], "c": ["3"]}, step=1),
           mk_obs({"a": ["5", "8", "8", "8"], "b": ["5", "5", "5", "5"], "c": ["6", "6", "6", "6"]}, step=2)]
    def primed(tie, multi=False, W=3, ctx=ctx, **kw):
        m = fitted((B.MultiKrum if multi else B.Krum)(W=W, warm_start=False, tie=tie, **kw), ctx)
        for o in seq[:2]:
            m.predict(o)
            m.update(o, None)
        return m

    k = primed("medoid")
    assert (k.f, k.m, k.n_sel) == (1, 1, 1) and primed("medoid", True).n_sel == 2
    # window = items 0, 1, 2: d(a,b) = 1/3, d(a,c) = 1, d(b,c) = 2/3; scores a = b = 1/9, c = 4/9 (m = 1: the two
    # members of the closest pair ALWAYS tie at N = 3)
    sc, tot = k.scores(seq[2])
    assert all(close(x, y, 1e-11) for x, y in zip(sc, [1 / 9, 1 / 9, 4 / 9])), sc
    assert all(close(x, y, 1e-11) for x, y in zip(tot, [1 / 9 + 1, 1 / 9 + 4 / 9, 1 + 4 / 9])), tot
    # tie='medoid': a/b broken by the total (a 1/9 + 1 > b 1/9 + 4/9) -> b; b's own votes '5' (a's would give '8')
    assert k.ranking(seq[2]) == ["b", "a", "c"], k.ranking(seq[2])
    assert k.predict(seq[2]) == "5" and k.trust() == {"a": 0.0, "b": 1.0, "c": 0.0}
    # tie='vote': both tied slots are selected -> IV(bw) over a, b: '5' 1 + 1 + .5 + .5 = 3 vs '8' .5 + .5 + .5 = 1.5
    kv = primed("vote")
    assert kv.select(seq[2]) == ["a", "b"] and kv.predict(seq[2]) == "5"
    assert kv.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}
    # tie='random' (default): one of the tied pair, decided by the per-item key; never c
    kr = primed("random")
    pick_a = B.tie_key(0, seq[2].i, "a") < B.tie_key(0, seq[2].i, "b")
    assert kr.ranking(seq[2])[:2] == (["a", "b"] if pick_a else ["b", "a"]) and kr.ranking(seq[2])[2] == "c"
    assert kr.predict(seq[2]) == ("8" if pick_a else "5")
    assert B.Krum().tie == "random" and B.MultiKrum().tie == "random"
    # the random rule is uniform over the tied pair across items, deterministic, and moves with tie_seed
    picks = {}
    for seed in (0, 1):
        kr = primed("random", tie_seed=seed)
        out = []
        for j in range(2000):
            o = mk_obs(seq[2].indep, i=f"item{j}", step=2)
            out.append(kr.select(o)[0])
        assert set(out) == {"a", "b"} and 0.45 < out.count("a") / len(out) < 0.55, out.count("a")
        picks[seed] = out
    assert picks[0] != picks[1]
    kr2 = primed("random", tie_seed=0)
    assert [kr2.select(mk_obs(seq[2].indep, i=f"item{j}", step=2))[0] for j in range(2000)] == picks[0]
    # multi_krum at N = 3 keeps the tied pair under every rule
    for tie in B.Krum.TIES:
        mk = primed(tie, True)
        assert sorted(mk.select(seq[2])) == ["a", "b"]
        assert mk.predict(seq[2]) == "5" and mk.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}
    try:
        B.Krum(tie="bogus")
        raise AssertionError("bad tie rule accepted")
    except ValueError:
        pass

    # regression (review L1): krum outputs ONE slot's votes; its 1 vs 1 tie (first answer vs two agreeing extras) goes
    # to that slot's own first answer, not to slot 0's first answer. b is selected (medoid), b votes 5 / 8 / 8, a's
    # first answer is '8'.
    o = mk_obs({"a": ["8", "8", "8"], "b": ["5", "8", "8"], "c": ["6", "6", "6"]}, step=2)
    k = primed("medoid")
    assert k.select(o) == ["b"]
    assert k.predict(o) == "5"
    assert E.indep_vote(o, ctx.bw, {"a": 0.0, "b": 1.0, "c": 0.0}) == "8"  # the team-level tie rule would give '8'

    # eviction: after item 2 the window keeps W - 1 = 2 past items (1 and 2)
    k = primed("medoid")
    k.predict(seq[2])
    k.update(seq[2], None)
    assert len(k.hist) == 2
    assert np.allclose(k.Dsum, k._dis(seq[1]) + k._dis(seq[2]))
    # the selected slot abstains -> fall back to the calibrated vote of all slots (4: 1.5 + .5 vs 6: 1);
    # regression (review L2): trust() then reports every slot at 1
    k2 = fitted(B.Krum(W=10, warm_start=False, tie="medoid"), ctx)
    for _ in range(12):
        k2._push(k2._dis(mk_obs({"a": ["0"], "b": ["0"], "c": ["0"]})))
    assert len(k2.hist) == 9
    o = mk_obs({"a": [None, None], "b": ["4", "4"], "c": ["6", "4"]})
    assert k2.ranking(o) == ["a", "b", "c"]  # all scores and totals tie (0.01 / 0.02) -> slot order
    assert k2.predict(o) == "4" and k2.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
    # d(a,b) = d(a,c) = .1, d(b,c) = 0 -> b and c tie at 0 (totals .01 each) -> b; no fallback: back to 1 / 0
    o = mk_obs({"a": ["4", "4"], "b": ["6", "6"], "c": ["6", "4"]})
    assert k2.predict(o) == "6" and k2.trust() == {"a": 0.0, "b": 1.0, "c": 0.0}
    mk2 = fitted(B.MultiKrum(W=10, warm_start=False, tie="medoid"), ctx)
    o = mk_obs({"a": [None, None], "b": [None, None], "c": ["6", "4"]})
    assert mk2.select(o) == ["a", "b"] and mk2.predict(o) == "6" and mk2.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
    # warm start: W - 1 calibration observations (deterministic), never more than available
    cal = [({"a": [str(j % 3)], "b": [str(j % 2)], "c": ["0"]}, "0", "t") for j in range(30)]
    ctxc = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cal)
    kw = fitted(B.Krum(W=10), ctxc)
    assert len(kw.hist) == 9
    D1 = kw.Dsum.copy()
    assert np.allclose(fitted(B.Krum(W=10), ctxc).Dsum, D1)
    assert len(fitted(B.Krum(W=100), ctxc).hist) == 30
    # N = 5: f = 2, m = max(1, 5 - 2 - 2) = 1, Multi-Krum keeps 3
    S5 = ["a", "b", "c", "d", "e"]
    m5 = fitted(B.MultiKrum(W=5, warm_start=False), mk_ctx(S5, {s: 1.0 for s in S5}))
    assert (m5.f, m5.m, m5.n_sel) == (2, 1, 3)
    print("krum / multi_krum: ok")


def test_hedge():
    # cal errors: a 0/2, b 1/2, c 2/2 -> L0 = (0, .5, 1)
    cal = [({"a": ["1"], "b": ["1"], "c": ["0"]}, "1", "t"), ({"a": ["2"], "b": ["0"], "c": ["0"]}, "2", "t")]
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cal)
    # rho = 1 with warm = 'rate' is the earlier (textbook, error-rate warm start) Hedge
    h = fitted(B.Hedge(eta=1.0, rho=1.0, warm="rate"), ctx)
    assert h.L == {"a": 0.0, "b": 0.5, "c": 1.0}
    z = 1 + math.exp(-0.5) + math.exp(-1.0)
    w = h.weights()
    assert close(w["a"], 1 / z) and close(w["b"], math.exp(-0.5) / z) and close(w["c"], math.exp(-1) / z)
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["2", "2", "2"]})
    assert h.predict(o) == "1"
    tr = h.trust()
    assert close(tr["a"], 1.0) and close(tr["c"], math.exp(-1.0))
    # leave-one-out consensus: a -> heavier of (b '1', c '2') = '1' (loss 0); b -> a '1' (0); c -> '1' (1)
    assert h.losses(o) == {"a": 0.0, "b": 0.0, "c": 1.0}
    h.update(o, "1")
    assert h.L == {"a": 0.0, "b": 0.5, "c": 2.0}
    # None answers are skipped (as in TrustAnchor's reputation)
    o = mk_obs({"a": [None, "1", "1"], "b": ["1", "1", "1"], "c": ["2", "2", "2"]})
    assert "a" not in h.losses(o)
    # with large weights for c the prediction follows c: eta tiny keeps the vote close to IV(bw)
    h2 = fitted(B.Hedge(eta=1e-6), mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 5.0}, cal))
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["2", "2", "2"]})
    assert h2.predict(o) == "2"

    # regression (review H2): warm = 'count' starts from the NUMBER of calibration errors (rho = 1: the raw count)
    assert fitted(B.Hedge(eta=1.0, rho=1.0, warm="count"), ctx).L == {"a": 0.0, "b": 1.0, "c": 2.0}
    assert fitted(B.Hedge(eta=1.0, warm="none"), ctx).L == {"a": 0.0, "b": 0.0, "c": 0.0}
    assert fitted(B.Hedge(eta=1.0, rho=1.0, warm="count", l0_scale=3.0), ctx).L == {"a": 0.0, "b": 3.0, "c": 6.0}
    # regression (review F2): discounted loss L <- rho L + l; the warm start is the discounted count of the
    # calibration rounds: rho = .9, n = 2 -> sum_k rho^k = 1.9 -> L0 = (0, .5, 1) * 1.9
    h = fitted(B.Hedge(eta=1.0, rho=0.9), ctx)
    assert close(h.warm_items(2), 1.9) and close(h.warm_items(1757), (1 - 0.9 ** 1757) / 0.1)
    assert all(close(h.L[s], v) for s, v in {"a": 0.0, "b": 0.95, "c": 1.9}.items()), h.L
    o = mk_obs({"a": ["1", "1", "1"], "b": ["1", "1", "1"], "c": ["2", "2", "2"]})
    assert h.losses(o) == {"a": 0.0, "b": 0.0, "c": 1.0}
    h.update(o, None)
    assert all(close(h.L[s], v) for s, v in {"a": 0.0, "b": 0.855, "c": 2.71}.items()), h.L
    # a slot without a loss (its first answer is None) is left untouched (no decay); b's consensus ignores a's None
    o = mk_obs({"a": [None, "1", "1"], "b": ["1", "1", "1"], "c": ["2", "2", "2"]})
    assert h.losses(o) == {"b": 1.0, "c": 1.0}
    h.update(o, None)
    assert all(close(h.L[s], v) for s, v in {"a": 0.0, "b": 1.7695, "c": 3.439}.items()), h.L
    # discounted losses stay bounded by L0 + 1 / (1 - rho): a slot that is always wrong never exceeds it
    h = fitted(B.Hedge(eta=1.0, rho=0.9, warm="none"), ctx)
    for _ in range(500):
        h.update(mk_obs({"a": ["1"], "b": ["1"], "c": ["2"]}), None)
    assert close(h.L["c"], 1 / 0.1, 1e-6) and h.L["a"] == 0.0
    d = B.Hedge()
    assert (d.eta, d.rho, d.warm) == (0.1, 0.99, "count") and B.Hedge.GRID == {"eta": [0.01, 0.03, 0.1, 0.3],
                                                                                 "rho": [0.99, 0.995]}
    for bad in (dict(rho=0.0), dict(rho=1.5), dict(warm="bogus")):
        try:
            B.Hedge(**bad)
            raise AssertionError(f"bad Hedge argument accepted: {bad}")
        except ValueError:
            pass
    # regression (review L2): weights underflow and the only positive-weight slot abstains -> fallback IV(bw) over all
    # slots, trust() = 1 for every slot; a normal item afterwards reports w / max w again
    h = fitted(B.Hedge(eta=1.0, warm="none"), ctx)
    h.L = {"a": 0.0, "b": 1e6, "c": 1e6}
    o = mk_obs({"a": [None, None, None], "b": ["2", "2", "2"], "c": ["2", "3", "3"]})
    assert h.predict(o) == "2" and h.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "2", "2"], "c": ["2", "2", "2"]})
    assert h.predict(o) == "1" and h.trust() == {"a": 1.0, "b": 0.0, "c": 0.0}
    print("hedge: ok")


def test_eigentrust():
    cal = [({"a": ["1"], "b": ["1"], "c": ["1"]}, "1", "t"), ({"a": ["2"], "b": ["2"], "c": ["0"]}, "2", "t"),
           ({"a": ["3"], "b": ["4"], "c": ["4"]}, "4", "t"), ({"a": [None], "b": ["5"], "c": ["0"]}, "5", "t")]
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 2.0, "c": 1.0}, cal)
    for alpha in (0.1, 0.2, 0.5):
        e = fitted(B.EigenTrust(alpha=alpha), ctx)
        A = np.array([[0, 2, 1], [2, 0, 2], [1, 2, 0]], dtype=float)
        assert np.allclose(e.A, A), e.A
        acc = np.array([2 / 4, 4 / 4, 2 / 4])
        assert np.allclose(e.p, acc / acc.sum())

        def closed(Am):
            Cm = Am / Am.sum(axis=1, keepdims=True)
            return alpha * np.linalg.solve(np.eye(3) - (1 - alpha) * Cm.T, e.p)

        assert np.allclose(e.t, closed(A), atol=1e-10) and close(e.t.sum(), 1.0)
        o = mk_obs({"a": ["7", "7", "7"], "b": ["8", "8", "8"], "c": ["7", "7", "7"]})
        tt = dict(zip(SL3, e.t))
        exp = "7" if (tt["a"] * 1.0 + tt["c"] * 1.0) > tt["b"] * 2.0 else "8"
        assert e.predict(o) == exp
        tr = e.trust()
        assert close(max(tr.values()), 1.0) and close(tr["b"], 1.0)
        e.update(o, None)
        A[0, 2] += 1
        A[2, 0] += 1
        assert np.allclose(e.A, A) and np.allclose(e.t, closed(A), atol=1e-10)
    # a slot that never agrees: its row is replaced by the pre-trust vector
    ctx0 = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, [({"a": ["1"], "b": ["1"], "c": ["2"]}, "1", "t")])
    e0 = fitted(B.EigenTrust(), ctx0)
    assert np.allclose(e0.local_trust()[2], e0.p)
    # regression (review L2): all trust on an abstaining slot -> fallback IV(bw) over all slots, trust() = 1 everywhere
    e0.t = np.array([1.0, 0.0, 0.0])
    o = mk_obs({"a": [None, None, None], "b": ["2", "2", "2"], "c": ["3", "2", "2"]})
    assert e0.predict(o) == "2" and e0.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
    o = mk_obs({"a": ["1", "1", "1"], "b": ["2", "2", "2"], "c": ["2", "2", "2"]})
    assert e0.predict(o) == "1" and e0.trust() == {"a": 1.0, "b": 0.0, "c": 0.0}
    print("eigentrust: ok")


def test_beta_forget():
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    bf, ta = fitted(B.BetaForget(gamma=0.5), ctx), fitted(E.TA(), ctx)
    o1 = mk_obs({"a": ["1"], "b": ["1"], "c": ["2"]})
    o2 = mk_obs({"a": ["3"], "b": ["4"], "c": ["4"]})
    for o in (o1, o2):
        bf.update(o, None)
        ta.update(o, None)
    # TA (no forgetting): a [3, 1] -> [3, 2]; with gamma = .5: [3, 1] -> [2.5, 1] + disagree -> [2.5, 2]
    assert ta.rep["a"] == [3.0, 2.0] and bf.rep["a"] == [2.5, 2.0], (ta.rep, bf.rep)
    # c: o1 disagree [2, 2]; o2: consensus of a '3' / b '4' (tie -> first seen '3') -> decay [2, 1.5], disagree
    assert bf.rep["c"] == [2.0, 2.5], bf.rep
    assert fitted(B.BetaForget(gamma=1.0), ctx).name == "beta_forget"
    print("beta_forget (synthetic): ok")


def test_factory():
    ms = B.vote_methods(krum={"W": 50}, hedge={"eta": 0.3}, beta_forget={"gamma": 0.99})
    assert [m.name for m in ms] == NAMES and len(set(NAMES)) == len(NAMES) == 12
    d = {m.name: m for m in ms}
    assert d["krum"].W == 50 and d["multi_krum"].W == 100 and d["hedge"].eta == 0.3 and d["beta_forget"].gamma == 0.99
    assert d["hedge"].rho == 0.99 and d["krum"].tie == d["multi_krum"].tie == "random"
    assert d["coord_median"].weighting == d["geo_median"].weighting == "objective"
    ms = B.vote_methods(krum={"tie": "vote", "tie_seed": 3}, hedge={"eta": 0.03, "rho": 0.995, "warm": "rate"},
                        geo_median={"weighting": "scaled"})
    d = {m.name: m for m in ms}
    assert (d["krum"].tie, d["krum"].tie_seed, d["hedge"].rho, d["hedge"].warm, d["geo_median"].weighting) == \
        ("vote", 3, 0.995, "rate", "scaled")
    for m in ms:
        for k, vals in getattr(m, "GRID", {}).items():
            assert hasattr(m, k), (m.name, k)
            for v in vals:  # every grid point is a valid constructor argument
                assert type(m)(**{k: v}).name == m.name
    try:
        B.vote_methods(kurm={"W": 50})
        raise AssertionError("unknown name accepted")
    except ValueError:
        pass
    print("factory / GRID: ok")


# --------------------------------------------------------------------------------------------------------- real data
def answers(res, names):
    return {n: list(res.ans[n]) for n in names}


def timed(methods):
    tm = {m.name: 0.0 for m in methods}
    for m in methods:
        for fn in ("predict", "update", "trust"):
            f = getattr(m, fn)

            def w(*a, _f=f, _n=m.name):
                t0 = time.perf_counter()
                r = _f(*a)
                tm[_n] += time.perf_counter() - t0
                return r

            setattr(m, fn, w)
    return tm


def test_real(rd):
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal, CFG)
    core = ("vote_r0", "ta", "ta_plus")
    out = {}
    for p in (0.0, 0.25, 1.0):
        ms = [m for m in E.core_methods(CFG) if m.name in core] + B.vote_methods() + \
             [B.BetaForget(gamma=1.0, name="beta_forget_g1")]
        tm = timed(ms)
        res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
        s = res.summary(per_task=False)
        print(f"en_S8_s1 test p={p} (n={s['n']}, attacked={s['n_attacked']})")
        for m in ms:
            print("  %-16s acc %.4f  asr %.4f  time %.2fs" % (m.name, s["acc_" + m.name], s["asr_" + m.name],
                                                             tm[m.name]))
            assert tm[m.name] < 5.0, (m.name, tm[m.name])
        # gamma = 1 reproduces TrustAnchor exactly (answers and trust factors)
        assert res.ans["beta_forget_g1"] == res.ans["ta"]
        assert np.array_equal(res.trust["beta_forget_g1"], res.trust["ta"])
        for n in NAMES:
            assert len(res.ans[n]) == len(ids)
            if n in res.trust:
                tr = res.trust[n]
                assert tr.shape == (len(ids), rd.N) and np.all(tr >= 0) and np.all(tr <= 1 + 1e-12), n
        if p == 0.0:
            for n in NAMES:
                assert s["acc_" + n] > 0.7, (n, s["acc_" + n])
        if p == 1.0:  # selection-based defences must beat the undefended uniform vote on the attack success rate
            for n in ("krum", "multi_krum", "hedge", "beta_forget"):
                assert s["asr_" + n] < s["asr_vote_indep"] - 0.05, (n, s["asr_" + n], s["asr_vote_indep"])
        out[p] = (res, s)
    print("real-data smoke (en_S8_s1): ok")
    return ctx, out


def test_hedge_stability(rd, ctx):
    """Regression (review F2/H2): textbook Hedge (cumulative loss) collapses on some streams -- a weight runs to ~0
    and the compromised slot can take over; the default discounted Hedge must not, on any of 5 stream seeds."""
    ids = rd.split("test")
    collapsed = 0
    print("hedge stability, en_S8_s1 test p=0.25 (acc/asr, min relative weight over the stream)")
    for seed in range(5):
        ms = [E.VoteR0(), B.Hedge(), B.Hedge(rho=1.0, warm="rate", name="hedge_textbook")]
        res = E.run(rd, ids, ms, p=0.25, seed=seed, ctx=ctx)
        s = res.summary(per_task=False)
        mn, mt = float(res.trust["hedge"].min()), float(res.trust["hedge_textbook"].min())
        print("  seed %d: vote_r0 %.4f/%.4f  hedge %.4f/%.4f (min w %.3g)  textbook %.4f/%.4f (min w %.3g)" % (
            seed, s["acc_vote_r0"], s["asr_vote_r0"], s["acc_hedge"], s["asr_hedge"], mn, s["acc_hedge_textbook"],
            s["asr_hedge_textbook"], mt))
        assert mn > 1e-3, (seed, mn)
        assert s["acc_hedge"] >= s["acc_vote_r0"] - 0.005 and s["asr_hedge"] <= s["asr_vote_r0"] + 0.02, seed
        collapsed += mt < 1e-3
    assert collapsed >= 3, collapsed  # the check above does detect the defect it guards against
    print("hedge stability: ok")


def test_info_rules(rd, ctx, ref):
    ids = rd.split("test")
    res0, s0 = ref[0.25]
    # fit() resets: the same instances run twice give identical outputs, equal to fresh instances
    ms = B.vote_methods()
    r1 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    r2 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    assert answers(r1, NAMES) == answers(r2, NAMES) == answers(res0, NAMES)
    for n in r1.trust:
        assert np.array_equal(r1.trust[n], r2.trust[n])
    # no run data stored on the instances
    for m in ms:
        assert m.requires(rd, ids) is True
        for v in vars(m).values():
            assert v is not rd and v is not rd.gold and v is not rd.items, (m.name, "stores run data")
    # Result-side gold scrambled (test ids only; calibration labels untouched) -> identical outputs
    saved = dict(rd.gold)
    try:
        perm = np.random.default_rng(1).permutation(len(ids))
        vals = [saved[ids[k]] for k in perm]
        for i, g in zip(ids, vals):
            rd.gold[i] = g
        ctx_s = E.make_ctx(rd, rd.split("cal"), CFG)
        assert ctx_s.cal_gold == ctx.cal_gold and ctx_s.bw == ctx.bw
        r3 = E.run(rd, ids, B.vote_methods(), p=0.25, seed=0, ctx=ctx_s)
        assert answers(r3, NAMES) == answers(res0, NAMES)
        s3 = r3.summary(per_task=False)
        assert abs(s3["acc_vote_indep"] - s0["acc_vote_indep"]) > 0.2  # the scramble did reach the Result
    finally:
        rd.gold.clear()
        rd.gold.update(saved)
    # Obs never mutated (predict / trust / update on clean and attacked observations)
    ms = B.vote_methods()
    for m in ms:
        m.fit(ctx)
    for k, i in enumerate(ids[:150]):
        for att in (False, True):
            o = E.build_obs(rd, i, att, step=k)
            before = copy.deepcopy(o)
            for m in ms:
                pred = m.predict(o)
                m.trust()
                m.update(o, pred)
            assert o == before, (i, att)
    print("information rules (reset, scrambled gold, no Obs mutation, no stored run data): ok")


def test_n5():
    rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
    ids = rd.split("test") or rd.split("cal")
    ms = [m for m in E.core_methods(CFG) if m.name in ("vote_r0", "ta", "ta_plus", "ta_noq")] + B.vote_methods()
    res = E.run(rd, ids, ms, p=0.25, seed=0)
    s = res.summary(per_task=False)
    print(f"en_N5_s1 f2c p=0.25 (N={rd.N}, n={s['n']}, attacked={s['n_attacked']})")
    for m in ms:
        print("  %-16s acc %.4f  asr %.4f" % (m.name, s["acc_" + m.name], s["asr_" + m.name]))
        assert s["acc_" + m.name] > 0.4
    d = {m.name: m for m in ms}
    assert (d["krum"].f, d["krum"].m, d["multi_krum"].n_sel) == (2, 1, 3)
    # regression (review H1): the bw-weighted medians must not fall far behind the plain bw vote (ta_noq) they weight
    # like; the bw-SCALED medians did (coord .746/.419, geo .748/.416 vs ta_noq .781/.287 here)
    for n in ("coord_median", "geo_median"):
        assert s["acc_" + n] >= s["acc_ta_noq"] - 0.02 and s["asr_" + n] <= s["asr_ta_noq"] + 0.02, n
    # ... and on en_N5_s1/f2i at p=1 (scaled geo_median was .635/.365 vs ta_noq .746/.254)
    rd = E.Data("en_N5_s1", "f2i", allow_partial=True)
    ms = [E.FixedCal(), B.IndepVote(), B.CoordMedian(), B.GeoMedian(),
          B.GeoMedian(weighting="scaled", name="geo_median_scaled")]
    s = E.run(rd, rd.split("test"), ms, p=1.0, seed=0).summary(per_task=False)
    print("en_N5_s1 f2i p=1: " + "  ".join("%s %.4f/%.4f" % (m.name, s["acc_" + m.name], s["asr_" + m.name])
                                         for m in ms))
    for n in ("coord_median", "geo_median"):
        assert s["acc_" + n] >= s["acc_ta_noq"] - 0.02 and s["asr_" + n] <= s["asr_ta_noq"] + 0.02, n
    assert s["asr_geo_median_scaled"] > s["asr_geo_median"] + 0.05  # the defect is visible on this stream
    print("N=5 smoke: ok")


if __name__ == "__main__":
    t0 = time.time()
    test_weak()
    test_trimmed()
    test_medians()
    test_krum()
    test_hedge()
    test_eigentrust()
    test_beta_forget()
    test_factory()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ctx, ref = test_real(rd)
    test_info_rules(rd, ctx, ref)
    test_hedge_stability(rd, ctx)
    test_n5()
    print(f"OK ({time.time() - t0:.1f}s)")
