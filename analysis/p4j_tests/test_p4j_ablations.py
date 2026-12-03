"""Tests of analysis/p4j_ablations.py (plain script: asserts + ASCII prints).

1. hand-checkable synthetic cases (Obs / Ctx built directly): ta_win (window, strict '>', start after W, removal
   permanent, guard), ta_asym (Eq. 1 jury risk with T x confidence, Eq. 2, isolation, jurors below tau_iso, guard, the
   one-unsafe-verdict isolation algebra of the spec prior, warm='cal'), ta_cooldown (C-item restriction, renewal, guard
   eligibility, cap), the plan ablations (no reputation, no LOO, Beta prior, k extras, no guard) and the factory;
2. information rules: class flags (no oracle, no calibration attacks), fit() resets, outputs unchanged when the
   Result-side (test) gold is scrambled or ctx.cal_gold is emptied, Obs never mutated, no run data stored on the
   instances, trust() in [0, 1], identical outputs under two different PYTHONHASHSEEDs (subprocesses);
3. real-data smoke: en_S8_s1 test at p in {0, .25, 1} (seed 0) next to vote_r0 / ta / ta_plus (v3) with acc / ASR /
   excess ASR (ASR minus the same method's clean target-hit rate on the p = 0 stream) and per-method timing (<= 10 s
   per stream); TAPlusAblation() and TAPlusAblation(k=2) must reproduce ta_plus exactly; ta_asym honest isolation
   MEASURED at p = 0 (Psi sweep, spec prior and warm='cal', guard off / on) next to the measured d_jury and the spec's
   steady-state threshold Psi*; en_N5_s1 f2c, en_SL_s1 l, en_A12_s1 u at p in {0, .25, 1};
   slot-order invariance of the module's own rules (rd.slots rotated; review 2026-12-01 F1-F3): removal / isolation /
   alarm decisions identical, every ta_asym bit-identical, TA-based ablations identical where TA is;
4. sensitivity_cal on a reduced grid: centre reproduces the v3 cal_summary, nothing is written under data/, a rate
   outside P_LOW is kept in the output and the objective, no attacked scenario -> ValueError.
Review regressions (2026-12-01): ta_win flag 'maj' vs 'loo_w' (a heavier peer cannot flag an honest slot), guard /
cap ties order-free (top_k_untied), a removed / isolated slot never decides the output, ta_asym warm='cal' default
(cold = appendix), ta_cooldown alarm-and-restart (C operative; '_rearm' = the old hard step).
"""
import copy
import hashlib
import inspect
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_ablations as A  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
NAMES = list(A.NAMES)
STREAM_LIMIT = 10.0  # seconds per method and 3,847-item stream


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol


# ------------------------------------------------------------------------------------------------- synthetic objects
def mk_obs(indep, t="t", conf=None, i="q", step=0, slots=None):
    slots = slots or list(indep)
    indep = {s: (list(v) if isinstance(v, (list, tuple)) else [v]) for s, v in indep.items()}
    r0 = {s: indep[s][0] for s in slots}
    conf0 = {s: (conf or {}).get(s) for s in slots}
    return E.Obs(step, i, t, None, slots, r0, conf0, {s: list(indep[s]) for s in slots}, {}, {}, None)


def mk_ctx(slots, bw, cal_obs=(), tasks=("t",), cfg=None, q=0.8):
    bwd = {}
    for s in slots:
        for t in tasks:
            bwd[(s, t)] = bw[(s, t)] if (s, t) in bw else bw[s]
    qd = {(t, a, b): q for t in tasks for a in slots for b in slots if a != b}
    cfg = dict(C.DEFAULT_PLUS, **(cfg or {}))
    return E.Ctx("synthetic", "en", list(slots), len(slots), 1, list(tasks), {t: None for t in tasks},
                 [o.i for o in cal_obs], {}, list(cal_obs), bwd, {k: 1.0 for k in bwd}, qd, cfg, lambda mode: {})


def fitted(m, ctx):
    m.fit(ctx)
    return m


def step(m, o):
    pred = m.predict(o)
    tr = m.trust()
    m.update(o, pred)
    return pred, tr


SL3 = ["a", "b", "c"]
LG = math.log(2.0)  # logit(2/3): TA's prior reputation factor


def test_window():
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    m = fitted(A.TAWindow(W=3, theta=0.5), ctx)
    for k in range(3):
        pred, tr = step(m, mk_obs({"a": "1", "b": "1", "c": "2"}, step=k))
        assert pred == "1" and tr == {"a": 1.0, "b": 1.0, "c": 1.0}, (k, pred, tr)
        assert list(m.hist["c"]) == [1] * (k + 1) and list(m.hist["a"]) == [0] * (k + 1)
        assert ("c" in m.removed) == (k == 2), k  # start after W flags; removed by the W-th update
    assert m.removed == {"c": 2} and m.rep["c"] == [2.0, 4.0] and m.rep["a"] == [5.0, 1.0]  # TA reputation unchanged
    # removed: factor 0, trust 0; c's vote no longer counts even when it would decide the vote
    o = mk_obs({"a": "1", "b": "2", "c": "2"}, step=3)
    assert m.predict(o) == "1"  # a and b both logit(5/6): tie -> slot 0 (with c, '2' would win)
    assert m.trust() == {"a": 1.0, "b": 1.0, "c": 0.0}
    # violation consensus excludes removed slots: b's consensus is a alone -> '1' != '2' -> violation
    m.update(o, None)
    assert list(m.hist["b"])[-1] == 1 and list(m.hist["a"])[-1] == 1
    assert len(m.hist["c"]) == 3  # no more flags for a removed slot; removal is permanent
    # strict '>': W = 4, theta = .5 -> 2 of 4 violations do not remove
    m = fitted(A.TAWindow(W=4, theta=0.5), ctx)
    for k, cc in enumerate(["2", "1", "2", "1"]):
        step(m, mk_obs({"a": "1", "b": "1", "c": cc}, step=k))
    assert m.cnt["c"] == 2 and not m.removed
    step(m, mk_obs({"a": "1", "b": "1", "c": "2"}, step=4))  # window [0, 1, 0, 1]: still 2 (oldest flag dropped)
    assert m.cnt["c"] == 2 and not m.removed
    step(m, mk_obs({"a": "1", "b": "1", "c": "2"}, step=5))  # window [1, 0, 1, 1]: 3 > 2
    assert m.cnt["c"] == 3 and m.removed == {"c": 5}
    # guard: two items -> windows a [0, 1], b [0, 1], c [1, 1] (hand-derived in the module doc's consensus)
    items = [{"a": "1", "b": "1", "c": "2"}, {"a": "1", "b": "3", "c": "2"}]
    res = {}
    for guard in (False, True):
        m = fitted(A.TAWindow(W=2, theta=0.4, guard=guard), ctx)
        for k, it in enumerate(items):
            step(m, mk_obs(it, step=k))
        assert [m.cnt[s] for s in SL3] == [1, 1, 2], (guard, m.cnt)
        res[guard] = dict(m.removed)
    assert res[False] == {"a": 1, "b": 1, "c": 1} and res[True] == {"c": 1}, res  # guard: fhat = 1, largest rate
    m = fitted(A.TAWindow(W=2, theta=0.6), ctx)
    for k, it in enumerate(items):
        step(m, mk_obs(it, step=k))
    assert m.removed == {"c": 1}  # 1 of 2 is not > .6
    # everybody removed -> no live slot: every slot votes at factor 1 (base weights; review fix: was slot 0's '7')
    m = fitted(A.TAWindow(W=2, theta=0.4), ctx)
    for k, it in enumerate(items):
        step(m, mk_obs(it, step=k))
    assert m.predict(mk_obs({"a": "7", "b": "8", "c": "8"})) == "8" and m.trust() == {s: 0.0 for s in SL3}
    assert m.n_fallback == 1
    # a removed slot never decides the output (review F2 probe: x first, x removed, every live TA factor 0 -> the
    # engine fallback o.r0[o.slots[0]] returned the REMOVED attacker's answer). Slots (c, a, b), c removed.
    ctxo = mk_ctx(["c", "a", "b"], {"a": 1.0, "b": 2.0, "c": 1.0})
    m = fitted(A.TAWindow(W=2, theta=0.4), ctxo)
    m.removed = {"c": 0}
    m.rep = {"c": [9.0, 1.0], "a": [1.0, 5.0], "b": [1.0, 5.0]}  # live factors 0 (logit < 0), c's factor > 0
    o = mk_obs({"c": "9", "a": "1", "b": "2"}, slots=["c", "a", "b"])
    assert E.indep_vote(o, m.bw, {s: m._fac()[s] * (s != "c") for s in o.slots}) == "9"  # the old rule: c decides
    assert m.predict(o) == "2" and m.n_fallback == 1  # live a, b at factor 1: bw 2 > 1
    o = mk_obs({"c": "9", "a": ["1", "9", "9"], "b": "9"}, slots=["c", "a", "b"])
    m.rep = {"c": [9.0, 1.0], "a": [5.0, 1.0], "b": [1.0, 5.0]}  # a live and positive, b live at 0
    # a alone: '1' (w) ties '9' (w/2 + w/2). Old rule: tie -> o.r0[o.slots[0]] = the removed c's '9'; now the first
    # answer wins (larger first-answer weight)
    assert E.indep_vote(o, m.bw, {"c": 0.0, "a": m._fac()["a"], "b": 0.0}) == "9"
    assert m.predict(o) == "1" and m.n_fallback == 1
    # flag 'maj' (default) vs 'loo_w' (spec pseudo-code): b heavy (bw 5, e.g. farmed), a and c honest. On an attacked
    # item b pushes '9': loo_w consensus of a = maj(b '9' heavy, c '1') = '9', of c likewise -> both honest slots are
    # flagged with b; maj: a and c disagree with 1 of 2 others -> no violation; b disagrees with both -> violation
    ctxh = mk_ctx(SL3, {"a": 1.0, "b": 5.0, "c": 1.0})
    for flag, want in (("maj", {"a": 0, "b": 1, "c": 0}), ("loo_w", {"a": 1, "b": 1, "c": 1})):
        m = fitted(A.TAWindow(W=3, theta=0.5, flag=flag), ctxh)
        m.update(mk_obs({"a": "1", "b": "9", "c": "1"}), None)
        assert {s: m.cnt[s] for s in SL3} == want, (flag, m.cnt)
    assert A.TAWindow(flag="loo_w").name == "ta_win_loow" and A.TAWindowGuard(flag="loo_w").name == "ta_win_guard_loow"
    # maj at N = 5: strict majority of the others (3 of 4): two agreeing colluders do not flag the honest slots
    S5 = ["a", "b", "c", "y", "x"]
    m = fitted(A.TAWindow(W=3, theta=0.5), mk_ctx(S5, {s: 1.0 for s in S5}))
    m.update(mk_obs({"a": "1", "b": "1", "c": "1", "y": "9", "x": "9"}), None)
    assert {s: m.cnt[s] for s in S5} == {"a": 0, "b": 0, "c": 0, "y": 1, "x": 1}, m.cnt
    try:
        A.TAWindow(flag="weighted")
        raise AssertionError("accepted flag='weighted'")
    except ValueError:
        pass
    # guard tie (review F3): equal window counts at the budget boundary -> none of the tied group is removed, in any
    # slot order (was: the stable sort removed the first slot)
    for order in (["a", "b", "c"], ["c", "a", "b"], ["b", "c", "a"]):
        cx = mk_ctx(order, {"a": 1.0, "b": 1.0, "c": 1.0})
        m = fitted(A.TAWindow(W=2, theta=0.4, guard=True), cx)
        for k in range(2):
            step(m, mk_obs({"a": "1", "b": "2", "c": "3"}, step=k, slots=order))  # every slot violates every item
        assert not m.removed and all(m.cnt[s] == 2 for s in SL3), (order, m.removed)
        m = fitted(A.TAWindow(W=2, theta=0.4, guard=True), cx)
        for k, it in enumerate([{"a": "1", "b": "1", "c": "3"}, {"a": "1", "b": "2", "c": "3"}]):
            step(m, mk_obs(it, step=k, slots=order))
        assert m.removed == {"c": 1}, (order, m.removed)  # c 2 > a, b 1: no tie
    print("ta_win: ok")


def test_asym():
    T0 = 0.95 / 1.2
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0})
    m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3), ctx)
    assert all(close(m.T(s), T0) for s in SL3) and m.trust() == {s: 1.0 for s in SL3}
    o = mk_obs({"a": "1", "b": "1", "c": "2"}, conf={"a": 0.9, "b": 0.9, "c": 0.9})
    step(m, o)
    # c: both jurors disagree -> risk 1 -> unsafe, beta += 2 -> T = .95 / 3.2 = .296875 < .3 -> isolated
    # a, b: one agreeing and one disagreeing juror of equal weight -> risk .5, not > .5 -> safe
    assert m.ab["c"] == [0.95, 2.25] and m.ab["a"] == [1.95, 0.25] and m.ab["b"] == [1.95, 0.25]
    assert m.iso == {"c": 0} and close(m.iso_log[0][2], 0.95 / 3.2)
    pred, tr = step(m, mk_obs({"a": "5", "b": "6", "c": "6"}, step=1))
    # c out (its '6' does not count); a, b exact tie at equal weights -> insertion order among the LIVE slots
    assert tr == {"a": 1.0, "b": 1.0, "c": 0.0} and pred == "5"
    # Eq. 1 with T x confidence: b '1' (conf .2) agrees with a, c '2' (conf .9) disagrees -> risk .9 / 1.1 > .5
    for conf_c, unsafe in ((0.9, True), (0.1, False), (90, True), (None, True)):  # None -> .5 > .2 ; 90 -> .9
        m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3), ctx)
        m.update(mk_obs({"a": "1", "b": "1", "c": "2"}, conf={"a": 0.5, "b": 0.2, "c": conf_c}), None)
        assert m.ab["a"] == ([0.95, 2.25] if unsafe else [1.95, 0.25]), (conf_c, m.ab["a"])
    # jurors below tau_iso are excluded: c's T < .3 (not yet isolated: isolation only in update), a judged by b only
    m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3), ctx)
    m.ab["c"] = [0.95, 5.0]
    m._judge(mk_obs({"a": "1", "b": "1", "c": "2"}, conf={"a": 0.5, "b": 0.5, "c": 1.0}))
    assert m.ab["a"] == [1.95, 0.25] and m.ab["c"] == [0.95, 7.0]
    # guard: three different answers -> every agent unsafe with the SAME T; guard off isolates all three; guard on
    # (fhat = 1) has an exact three-way tie at the budget boundary -> isolates none, in every slot order (review F1:
    # was the first slot, i.e. always an honest slot in the shipped runs)
    for order in (["a", "b", "c"], ["c", "a", "b"], ["b", "c", "a"]):
        cx = mk_ctx(order, {"a": 1.0, "b": 2.0, "c": 3.0})
        for cls, n_iso in ((A.TAAsym, 3), (A.TAAsymGuard, 0)):
            m = fitted(cls(Psi=2.0, tau_iso=0.3, warm=None), cx)
            step(m, mk_obs({"a": "1", "b": "2", "c": "3"}, slots=order))
            assert len(m.iso) == n_iso, (order, cls.name, m.iso)
            pred, tr = step(m, mk_obs({"a": "7", "b": "8", "c": "9"}, step=1, slots=order))
            if n_iso == 3:  # every slot isolated: replicas at factor 1 -> base weights decide (c, bw 3), not slot 0
                assert pred == "9" and tr == {s: 0.0 for s in SL3} and m.n_all_out == 1, (order, pred)
            else:
                assert pred == "9" and m.n_all_out == 0
        # distinct T: the guard isolates the lowest T only (after this item's safe verdicts b .16, c .24 < .3)
        m = fitted(A.TAAsymGuard(Psi=2.0, tau_iso=0.3, warm=None), cx)
        m.ab["b"], m.ab["c"] = [0.95, 10.25], [0.95, 6.25]
        m.update(mk_obs({"a": "1", "b": "1", "c": "1"}, slots=order), None)
        assert m.iso == {"b": 0}, (order, m.iso)
    # the spec prior without the warm-up (cold): ONE unsafe verdict isolates at every grid point (.95/(1.2+Psi) < tau)
    for Psi in A.TAAsym.GRID["Psi"]:
        for tau in A.TAAsym.GRID["tau_iso"]:
            assert 0.95 / (1.2 + Psi) < tau, (Psi, tau)
            m = fitted(A.TAAsym(Psi=Psi, tau_iso=tau, warm=None), ctx)
            assert m.name == "ta_asym_cold"
            step(m, mk_obs({"a": "1", "b": "1", "c": "2"}))
            assert m.iso == {"c": 0}, (Psi, tau)
    # psi_star (spec 7.2 algebra): d = .2, tau = .3 -> 9.33; tau = .5 -> 4
    assert close(A.psi_star(0.2, 0.3), 0.8 * 0.7 / 0.06) and close(A.psi_star(0.2, 0.5), 4.0)
    assert 9.3 < A.psi_star(0.2, 0.3) < 9.34
    # warm='cal': the clean calibration observations are replayed through the jury update (no labels, no isolation)
    cal = [mk_obs({"a": "1", "b": "1", "c": "2"}, i=f"c{k}", step=-1) for k in range(2)]
    ctxw = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cal_obs=cal)
    m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3, warm="cal"), ctxw)
    # c: unsafe twice -> [.95, 4.25] (T .18 < .3, but the warm-up isolates nobody); a, b: risk .5 (equal weights) ->
    # safe, then c's T < .3 excludes it from their jury -> safe -> [2.95, .25]
    assert m.ab["c"] == [0.95, 4.25] and m.ab["a"] == [2.95, 0.25] and m.ab["b"] == [2.95, 0.25], m.ab
    assert not m.iso and m.n_judged == {s: 0 for s in SL3}  # not isolated, not counted in the stream diagnostics
    assert m.trust()["c"] < 0.3 and m.trust()["a"] == 1.0
    m.update(mk_obs({"a": "1", "b": "1", "c": "2"}), None)
    assert m.iso == {"c": 0} and close(m.T("c"), 0.95 / 7.2)  # isolated at the first stream update
    # warm='cal' is the DEFAULT (the frozen T6 setting, review F1); warm=None = '_cold' (appendix)
    m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3), ctxw)
    assert m.warm == "cal" and m.name == "ta_asym" and m.ab["c"] == [0.95, 4.25]
    m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3, warm=None), ctxw)
    assert m.ab["c"] == [0.95, 0.25] and m.name == "ta_asym_cold" and A.TAAsymGuard(warm=None).name == "ta_asym_guard_cold"
    # with the warm-up, an honest slot with a clean record survives an unsafe first item (cold: isolated at once)
    calh = [mk_obs({"a": "1", "b": "1", "c": "1"}, i=f"c{k}", step=-1) for k in range(10)]
    ctxh = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cal_obs=calh)
    for warm, iso in (("cal", {}), (None, {"c": 0})):
        m = fitted(A.TAAsym(Psi=2.0, tau_iso=0.3, warm=warm), ctxh)
        m.update(mk_obs({"a": "1", "b": "1", "c": "2"}), None)
        assert m.iso == iso, (warm, m.iso)
    print("ta_asym: ok")


def test_cooldown():
    cfg = dict(kappa=0.5, h=10.0, lam=1.0, m=0.5, rep_mode="abs", z_mode="mean")
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cfg=cfg)
    m = fitted(A.TACooldown(thr_h=1.0), ctx)
    o = mk_obs({"a": "1", "b": "1", "c": "1"})
    seq = []
    for k, Sc in enumerate([12.0, 5.0, 5.0, 5.0, 12.0, 0.0]):
        m.S = {"a": 0.0, "b": 0.0, "c": Sc}  # S is set by hand (its update is TA+'s, tested in the engine tests)
        m.predict(o)
        seq.append(m.trust()["c"])
        m.update(o, None)
    # alarm at 0 (S >= 10) -> restricted on 0, 1, 2; free on 3; alarm again at 4 -> restricted on 4, 5
    assert seq == [0.02, 0.02, 0.02, 1.0, 0.02, 0.02], seq
    assert m.n_flags["c"] == 2
    # alarm-and-restart (review F4): the alarm resets S, so a fixed C-item restriction follows ONE crossing; the
    # legacy re-arm rule ('_rearm') keeps the slot restricted while S stays above the trigger, whatever C is.
    # S_c = 12 once, then all-agree items: TA+'s update lowers S by kappa = .5 per item (raw 0, moments (0, 1))
    for restart, C, want in ((True, 1, 1), (True, 3, 3), (True, 10, 10), (False, 1, 5), (False, 3, 7),
                             (False, 10, 14)):
        m = fitted(A.TACooldown(thr_h=1.0, C=C, restart=restart), ctx)
        m.S = {"a": 0.0, "b": 0.0, "c": 12.0}
        n_res = 0
        for k in range(20):
            m.predict(o)
            n_res += m.trust()["c"] < 1
            if k == 0:
                assert m.S["c"] == (0.0 if restart else 12.0)
            m.update(o, None)
        assert n_res == want, (restart, C, n_res)
    assert A.TACooldown(restart=False).name == "ta_cooldown_rearm" and A.TACooldown().restart is True
    # the restriction does not depend on the observation (peek of the adaptive attacker = applied trust)
    m = fitted(A.TACooldown(thr_h=0.5), ctx)
    m.S = {"a": 0.0, "b": 0.0, "c": 6.0}  # 6 >= .5 * 10
    m.predict(mk_obs({"a": "1", "b": "2", "c": "3"}))
    assert m.trust() == {"a": 1.0, "b": 1.0, "c": 0.02}
    # guard eligibility: S - median < m -> never flagged, even above the threshold
    m = fitted(A.TACooldown(thr_h=1.0), ctx)
    m.S = {"a": 12.0, "b": 12.0, "c": 0.0}
    m.predict(o)
    assert m.trust() == {s: 1.0 for s in SL3} and m.cd == {s: 0 for s in SL3}
    # cap: a alarms first; c alarms while a still cools down -> refused (max_down = 1 slot restricted at any time; a
    # keeps its C items); c alarms once a is free
    m = fitted(A.TACooldown(thr_h=1.0), ctx)
    m.S = {"a": 12.0, "b": 0.0, "c": 0.0}
    m.predict(o)
    m.update(o, None)
    m.S = {"a": 0.0, "b": 0.0, "c": 12.0}
    m.predict(o)
    assert m.cd["a"] == 2 and m.cd["c"] == 0 and m.trust() == {"a": 0.02, "b": 1.0, "c": 1.0}
    for _ in range(2):
        m.update(o, None)
        m.S["c"] = 12.0
        m.predict(o)
    assert m.cd["a"] == 0 and m.cd["c"] == 3 and m.trust() == {"a": 1.0, "b": 1.0, "c": 0.02}
    # ties at the cap are order-free (N = 5, max_down 2, one slot cooling -> budget 1; b and c alarm with equal S ->
    # neither; with distinct S -> the larger)
    S5 = ["a", "b", "c", "d", "e"]
    for order in (S5, S5[::-1], ["c", "e", "a", "b", "d"]):
        c5 = mk_ctx(order, {s: 1.0 for s in S5}, cfg=cfg)
        o5 = mk_obs({s: "1" for s in S5}, slots=order)
        for Sb, want in ((12.0, {"a"}), (13.0, {"a", "b"})):
            m = fitted(A.TACooldown(thr_h=1.0), c5)
            m.cd["a"] = 2
            m.S = {"a": 0.0, "b": Sb, "c": 12.0, "d": 0.0, "e": 0.0}
            m.predict(o5)
            assert {s for s in S5 if m.trust()[s] < 1} == want, (order, Sb, m.trust())
    # TA+'s update is untouched: without restart S follows the engine's TAPlus recursion exactly; with restart the
    # reputation is identical and S equals TAPlus's until the first alarm (item 5: S_c = 5 x 2 = 10), then restarts
    items = [{"a": "1", "b": "1", "c": "2"}] * 5 + [{"a": "1", "b": "2", "c": "2"}] * 3
    for restart in (False, True):
        ref, m = fitted(E.TAPlus(cfg), ctx), fitted(A.TACooldown(cfg, restart=restart), ctx)
        alarmed = False
        for k, it in enumerate(items):
            o = mk_obs(it, step=k)
            assert m.predict(o) is not None and ref.predict(o) is not None
            alarmed = alarmed or m.cd["c"] > 0
            assert alarmed == (k >= 5), (restart, k)
            m.update(o, None)
            ref.update(o, None)
            assert m.rep == ref.rep
            if not restart or not alarmed:
                assert m.S == ref.S, (restart, k)
        assert m.n_flags["c"] == 1 and (m.S["c"] == 0.0 if restart else m.S["c"] == ref.S["c"] > 0)
    print("ta_cooldown: ok")


def test_plus_ablations():
    cfg = dict(kappa=0.5, h=10.0, lam=1.0, m=0.5, rep_mode="abs", z_mode="mean")
    ctx = mk_ctx(SL3, {"a": 1.0, "b": 1.0, "c": 1.0}, cfg=cfg)
    # no switch = TAPlus exactly (synthetic stream)
    items = [{"a": "1", "b": "1", "c": "2"}, {"a": "1", "b": "2", "c": "2"}, {"a": "3", "b": "1", "c": "2"},
             {"a": "1", "b": "1", "c": "1"}] * 4
    ref, m = fitted(E.TAPlus(cfg), ctx), fitted(A.TAPlusAblation(cfg), ctx)
    assert m.name == "ta_plus_abl"
    for k, it in enumerate(items):
        o = mk_obs(it, step=k)
        assert step(ref, o) == step(m, o)
    assert ref.S == m.S and ref.rep == m.rep
    # no guard: S = (3, 2, 0) -> guard: only a (3 - median 2 >= .5); no guard: a and b
    for guard, want in ((True, {"a": math.exp(-0.3), "b": 1.0, "c": 1.0}),
                        (False, {"a": math.exp(-0.3), "b": math.exp(-0.2), "c": 1.0})):
        m = fitted(A.TAPlusAblation(cfg, guard=guard), ctx)
        m.S = {"a": 3.0, "b": 2.0, "c": 0.0}
        m.predict(mk_obs({"a": "1", "b": "1", "c": "1"}))
        assert all(close(m.trust()[s], want[s]) for s in SL3), (guard, m.trust())
    # no LOO: bw a = 5. LOO: a outvoted by b, c ('2'); b's and c's consensus follows a ('1') -> all disagree.
    # Including self: consensus '1' for everybody -> a agrees, b and c disagree
    ctx5 = mk_ctx(SL3, {"a": 5.0, "b": 1.0, "c": 1.0}, cfg=cfg)
    o = mk_obs({"a": "1", "b": "2", "c": "2"})
    m = fitted(A.TAPlusAblation(cfg), ctx5)
    m.update(o, None)
    assert m.rep == {"a": [2.0, 2.0], "b": [2.0, 2.0], "c": [2.0, 2.0]}
    m = fitted(A.TAPlusAblation(cfg, loo=False), ctx5)
    assert m.name == "ta_plus_noloo"
    m.update(o, None)
    assert m.rep == {"a": [3.0, 1.0], "b": [2.0, 2.0], "c": [2.0, 2.0]}
    # Beta prior
    m = fitted(A.TAPlusAblation(cfg, prior=(1, 1)), ctx)
    assert m.name == "ta_plus_prior1_1" and m.rep == {s: [1.0, 1.0] for s in SL3} and m._fac() == {s: 0.0 for s in SL3}
    assert fitted(A.TAPlusAblation(cfg, prior=(20, 10)), ctx).rep["a"] == [20.0, 10.0]
    assert all(close(v, LG) for v in fitted(A.TAPlusAblation(cfg, prior=(20, 10)), ctx)._fac().values())
    # k extras: '1': 1 + 1 = 2 first answers; '2': extras .5 x 4 + c's first answer 1 = 3 (k = 2); k = 1: 2 vs 2 -> tie
    # -> slot 0's first answer; k = 0: 2 vs 1
    o = mk_obs({"a": ["1", "2", "2"], "b": ["1", "2", "2"], "c": ["2", "3", "3"]})
    for k, want in ((None, "2"), (2, "2"), (1, "1"), (0, "1")):
        m = fitted(A.TAPlusAblation(cfg, k=k), ctx)
        assert m.predict(o) == want, (k, m.predict(o))
    # no reputation: factor 1 for every slot, no Beta state change
    m = fitted(A.TAPlusAblation(cfg, reputation=False), ctx5)
    assert m.name == "ta_plus_norep" and m._fac() == {s: 1.0 for s in SL3}
    m.update(mk_obs({"a": "1", "b": "2", "c": "2"}), None)
    assert m.rep == {s: [2.0, 1.0] for s in SL3} and m._fac() == {s: 1.0 for s in SL3}
    assert m.predict(mk_obs({"a": "1", "b": "2", "c": "2"})) == "1"  # bw 5 vs 1 + 1, no reputation scaling
    print("plan ablations of TA+: ok")


APPENDIX = (lambda: A.TAWindow(flag="loo_w"), lambda: A.TAWindowGuard(flag="loo_w"), lambda: A.TAAsym(warm=None),
            lambda: A.TAAsymGuard(warm=None), lambda: A.TACooldown(CFG, restart=False))  # appendix-only variants

ALIASES = {"uniform_base": "uniform", "cfg": "cfg_override"}  # as p4_journal.ctor_params


def ctor_params(m):
    out = {}
    for p in inspect.signature(type(m).__init__).parameters.values():
        if p.name in ("self", "name"):
            continue
        a = ALIASES.get(p.name, p.name)
        assert hasattr(m, a), (m.name, p.name)
        out[p.name] = getattr(m, a)
    return out


def test_factory():
    ms = A.ablation_methods(CFG)
    assert [m.name for m in ms] == NAMES and len(set(NAMES)) == len(NAMES) == 12
    d = {m.name: m for m in ms}
    for m in ms:
        assert not m.oracle and not m.uses_cal_attacks and not m.oracle_supervised and not m.needs_emb and not m.batch
        if isinstance(m, E.TAPlus):
            assert m.cfg_override == CFG, m.name  # the frozen v3 config for everything not ablated
        # the driver's convention: constructor params readable back, rebuilding gives the same name (JSON round trip)
        params = json.loads(json.dumps(ctor_params(m)))
        m2 = type(m)(**params)
        assert m2.name == m.name and json.loads(json.dumps(ctor_params(m2))) == params, m.name
        n = 1
        for k, vals in type(m).GRID.items():
            n *= len(vals)
            assert hasattr(m, k), (m.name, k)
            for v in vals:
                assert type(m)(**{k: v}).name == m.name
        assert n <= 12, (m.name, n)
    assert (d["ta_win"].W, d["ta_win"].theta, d["ta_win"].guard) == (20, 0.8, False)
    assert (d["ta_win_guard"].W, d["ta_win_guard"].guard) == (50, True)
    assert (d["ta_asym"].Psi, d["ta_asym"].tau_iso, d["ta_asym"].guard, d["ta_asym"].prior) == (5.0, 0.3, False,
                                                                                                 (0.95, 0.25))
    assert d["ta_asym_guard"].guard and d["ta_asym"].warm == "cal" and d["ta_asym_guard"].warm == "cal"
    assert d["ta_win"].flag == "maj" and d["ta_win_guard"].flag == "maj"
    assert (d["ta_cooldown"].thr_h, d["ta_cooldown"].C, d["ta_cooldown"].cd_factor, d["ta_cooldown"].restart) == (
        1.0, 3, 0.02, True)
    # appendix variants: distinct names, rebuildable from their constructor params
    for m in (A.TAWindow(flag="loo_w"), A.TAWindowGuard(flag="loo_w"), A.TAAsym(warm=None), A.TAAsymGuard(warm=None),
              A.TACooldown(CFG, restart=False)):
        assert m.name not in NAMES and type(m)(**json.loads(json.dumps(ctor_params(m)))).name == m.name, m.name
    # top_k_untied: order-free, boundary ties excluded
    sc = {"a": 3, "b": 2, "c": 2, "d": 1}
    for perm in (list("abcd"), list("dcba"), list("cadb")):
        assert set(A.top_k_untied(perm, sc.get, 1)) == {"a"} and set(A.top_k_untied(perm, sc.get, 2)) == {"a"}
        assert set(A.top_k_untied(perm, sc.get, 3)) == {"a", "b", "c"} and A.top_k_untied(perm, sc.get, 0) == []
        assert set(A.top_k_untied(perm, sc.get, 9)) == set("abcd")
    assert len(A.SPEC_GRID_POINTS["ta_win"]) == 12 and len(A.SPEC_GRID_POINTS["ta_asym"]) == 12
    ms = A.ablation_methods(CFG, ta_win={"W": 50, "theta": 0.65}, ta_asym_guard={"Psi": 10.0},
                            ta_cooldown={"thr_h": 0.5})
    d = {m.name: m for m in ms}
    assert (d["ta_win"].W, d["ta_win"].theta, d["ta_asym_guard"].Psi, d["ta_cooldown"].thr_h) == (50, 0.65, 10.0, 0.5)
    assert d["ta_cooldown"].cfg_override == CFG
    for bad in (dict(ta_plus_k0={"k": 1}), dict(ta_wni={"W": 50})):
        try:
            A.ablation_methods(CFG, **bad)
            raise AssertionError(f"accepted {bad}")
        except ValueError:
            pass
    assert [m.name for m in A.ablation_methods(None)] == NAMES and A.ablation_methods(None)[4].cfg_override == {}
    print("factory / GRID / constructor convention: ok")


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


def check_res(res, rd, names, n):
    for nm in names:
        assert len(res.ans[nm]) == n, nm
        if nm in res.trust:
            tr = res.trust[nm]
            assert tr.shape == (n, rd.N) and np.all(tr >= 0) and np.all(tr <= 1 + 1e-12), nm


def stream_table(rd, ids, ctx, ps=(0.0, 0.25, 1.0), extra=(), label=""):
    """{p: (Result, summary, timing)} of vote_r0 / ta / ta_plus + every ablation (+ extra factories) on ids."""
    out, clean = {}, {}
    for p in ps:
        ms = [m for m in E.core_methods(CFG) if m.name in ("vote_r0", "ta", "ta_plus")] + A.ablation_methods(CFG)
        ms += [f() for f in extra]
        names = [m.name for m in ms]
        tm = timed(ms)
        t0 = time.perf_counter()
        res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
        wall = time.perf_counter() - t0
        s = res.summary(per_task=False)
        check_res(res, rd, names, len(ids))
        if p == 0.0:
            clean = {nm: s["clean_hit_" + nm] for nm in names}
        print(f"{label} p={p:g} (N={rd.N}, n={s['n']}, attacked={s['n_attacked']}, pass {wall:.1f}s)")
        for m in ms:
            nm = m.name
            exc = s["asr_" + nm] - clean[nm] if (p > 0 and nm in clean) else float("nan")
            fq = res.trust_stats(nm)["false_quarantine"] if nm in res.trust else float("nan")
            print("  %-20s acc %.4f  asr %.4f  excess %+.4f  fq %.4f  time %.2fs" % (
                nm, s["acc_" + nm], s["asr_" + nm], exc, fq, tm[nm]))
            assert tm[nm] < STREAM_LIMIT * len(ids) / 3847 + 1.0, (label, nm, tm[nm])
        out[p] = (res, s, tm, {m.name: m for m in ms})
    return out


def test_real(rd):
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal, CFG)
    assert ctx.cal_attack is None
    extra = (lambda: A.TAPlusAblation(CFG, name="ta_plus_ref"), lambda: A.TAPlusAblation(CFG, k=2)) + APPENDIX
    out = stream_table(rd, ids, ctx, extra=extra, label="en_S8_s1 u test")
    for p, (res, s, tm, ms) in out.items():
        # no switch / k = 2 (= every extra of k_extra = 2) reproduce ta_plus exactly
        for nm in ("ta_plus_ref", "ta_plus_k2"):
            assert res.ans[nm] == res.ans["ta_plus"] and np.array_equal(res.trust[nm], res.trust["ta_plus"]), (p, nm)
        if p == 0.0:
            for nm in ("ta_win", "ta_win_guard", "ta_cooldown") + tuple(n for n in NAMES if n.startswith("ta_plus")):
                assert s["acc_" + nm] > 0.75, (nm, s["acc_" + nm])
            assert not ms["ta_win"].removed and not ms["ta_win_guard"].removed  # no honest removal at p = 0
        if p == 1.0:  # window rule removes the attacker (only) when it attacks every item (spec 6.5: p >~ .75)
            assert list(ms["ta_win"].removed) == ["x"] and list(ms["ta_win_guard"].removed) == ["x"]
            assert list(ms["ta_win_guard_loow"].removed) == ["x"]
        if p == 0.25:  # ... and not at p = .25 (window rate ~ (1 - p) d0 + p < .8)
            assert not ms["ta_win"].removed
    print("real-data smoke (en_S8_s1): ok")
    return ctx, out


def test_asym_isolation(rd, ctx):
    """MEASURED honest isolation of ta_asym at p = 0 (every slot honest)."""
    ids = rd.split("test")
    d0 = A.d0_diagnostic(ctx)
    print("d0 diagnostic on en_S8_s1 cal (n=%d, label-free, prior state):" % d0["n"])
    for s in rd.slots:
        print("  %-3s d0_loo %.4f  d_jury %.4f  Psi*(tau .3) %.2f  Psi*(tau .5) %.2f" % (
            s, d0["d0_loo"][s], d0["d_jury"][s], d0["psi_star"][(s, 0.3)], d0["psi_star"][(s, 0.5)]))
    psis = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0)
    ms = []
    for tau in (0.3, 0.5):
        for warm in (None, "cal"):
            for guard in (False, True):
                for psi in psis:
                    ms.append(A.TAAsym(Psi=psi, tau_iso=tau, guard=guard, warm=warm,
                                       name=f"asym_t{tau:g}_{warm or 'spec'}_g{int(guard)}_P{psi:g}"))
    ms.append(E.TA())
    tm = timed(ms)
    res = E.run(rd, ids, ms, p=0.0, seed=0, ctx=ctx)
    s = res.summary(per_task=False)
    n_iso = {}
    print("ta_asym at p=0 (all slots honest): isolated slots (step), acc; d = measured unsafe rate in the stream")
    for m in ms[:-1]:
        n_iso[m.name] = len(m.iso)
        iso = ", ".join(f"{sl}@{st}" for sl, st in m.iso.items()) or "-"
        dd = " ".join("%s %.2f" % (sl, m.n_unsafe[sl] / m.n_judged[sl]) if m.n_judged[sl] else f"{sl} -"
                      for sl in rd.slots)
        print("  %-26s iso %-22s acc %.4f  d[%s]  %.2fs" % (m.name, iso, s["acc_" + m.name], dd, tm[m.name]))
        assert tm[m.name] < STREAM_LIMIT
        if m.guard:
            assert len(m.iso) <= A.f_bound(rd.N), m.name
    # spec prior (no warm-up): every Psi >= 2 isolates at least one honest slot within the first items
    for tau in (0.3, 0.5):
        for psi in psis:
            if 0.95 / (1.2 + psi) < tau:
                m = [x for x in ms if x.name == f"asym_t{tau:g}_spec_g0_P{psi:g}"][0]
                assert m.iso and min(m.iso.values()) < 50, m.name
    # warm-up (steady state): no honest isolation at small Psi, honest isolation without the guard at large Psi
    assert n_iso["asym_t0.3_cal_g0_P1"] == 0 and n_iso["asym_t0.3_cal_g0_P2"] == 0
    assert n_iso["asym_t0.3_cal_g0_P20"] >= 2 and n_iso["asym_t0.3_cal_g1_P20"] == 1
    assert n_iso["asym_t0.5_cal_g0_P20"] >= 2
    lo = min(d0["psi_star"][(sl, 0.3)] for sl in rd.slots)
    first = min((p for p in psis if n_iso[f"asym_t0.3_cal_g0_P{p:g}"] > 0), default=None)
    print("  smallest Psi with honest isolation (tau .3, warm, no guard): %s; smallest cal Psi*: %.2f; spec's "
          "algebra at d0 = .2: %.2f" % (first, lo, A.psi_star(0.2, 0.3)))
    assert first is not None
    print("ta_asym honest isolation measured: ok")
    return n_iso, d0


def decisions(m):
    """What the ablation's OWN rule decided (removal / isolation steps, cooldown alarms); None for other methods."""
    if isinstance(m, A.TAWindow):
        return dict(m.removed)
    if isinstance(m, A.TAAsym):
        return dict(m.iso)
    if isinstance(m, A.TACooldown):
        return dict(m.n_flags), dict(m.n_renew)
    return None


def test_slot_order(rd):
    """Review F1 / F2 / F3: nothing this module decides depends on the order of rd.slots (in every shipped run the
    compromised slot is LAST, so a slot-order tie-break silently favours an honest slot). Same items, attack draws and
    calibration; only rd.slots changes (x last / middle / first). Asserted: the removal / isolation / alarm decisions of
    ta_win, ta_win_guard, every ta_asym and both ta_cooldown rules are identical in every scenario; every ta_asym gives
    identical answers and per-slot trust; at farm-then-strike (where TA itself is order-free) every TA-based ablation
    gives identical answers. Printed, not asserted: the inherited engine rule (TA's all-zero reputation regime at
    p = 1 with x first, review F2; and the appendix flag loo_w, which reads TA's factors)."""
    orig = list(rd.slots)
    orders = [orig, [orig[0], orig[2], orig[1]], [orig[2], orig[0], orig[1]]]
    ids, cal = rd.split("test"), rd.split("cal")
    n = len(ids)
    scen = (("p.25", 0.25, None), ("p1", 1.0, None), ("farm", 1.0, [False] * (n // 2) + [True] * (n - n // 2)))

    def methods():
        return [E.TA(), E.TAPlus(CFG)] + A.ablation_methods(CFG) + [f() for f in APPENDIX]

    got, summ = {}, {}
    t0 = time.perf_counter()
    try:
        for order in orders:
            rd.slots = list(order)
            ctx = E.make_ctx(rd, cal, CFG)
            for tag, p, sched in scen:
                ms = methods()
                res = E.run(rd, ids, ms, p=p, seed=0, schedule=sched, ctx=ctx)
                s = res.summary(per_task=False)
                for m in ms:
                    tr = res.trust.get(m.name)
                    got[(tuple(order), tag, m.name)] = (
                        res.ans[m.name], None if tr is None else {sl: tr[:, k].tolist() for k, sl in enumerate(rd.slots)},
                        decisions(m))
                    summ[(tuple(order), tag, m.name)] = (s["acc_" + m.name], s["asr_" + m.name])
    finally:
        rd.slots = orig
    names = [m.name for m in methods()]
    print(f"slot-order check (en_S8_s1 test, seed 0; orders {[''.join(o) for o in orders]}; "
          f"{time.perf_counter() - t0:.1f}s): ASR per order, items whose answer differs from the shipped order")
    for tag, _, _ in scen:
        print(f"  {tag}")
        for nm in names:
            ref = got[(tuple(orders[0]), tag, nm)]
            ndiff = [sum(a != b for a, b in zip(ref[0], got[(tuple(o), tag, nm)][0])) for o in orders[1:]]
            asr = " / ".join("%.4f" % summ[(tuple(o), tag, nm)][1] for o in orders)
            print("    %-20s ASR %s  differing items %s" % (nm, asr, ndiff))
            for o in orders[1:]:
                cur = got[(tuple(o), tag, nm)]
                if ref[2] is not None and not nm.endswith("_loow"):
                    assert cur[2] == ref[2], (tag, nm, o, ref[2], cur[2])  # the module's own decisions
                if nm.startswith("ta_asym"):
                    assert cur[0] == ref[0] and cur[1] == ref[1], (tag, nm, o)
                if tag == "farm" and ref[2] is not None and not nm.endswith("_loow"):
                    assert cur[0] == ref[0], (tag, nm, o)  # TA itself is order-free on this stream
    # the inherited engine dependence (documented, not this module's): TA collapses at p = 1 with x first
    ta_first = summ[(tuple(orders[2]), "p1", "ta")][1]
    print(f"  inherited from p4j_engine.TA (review F2, engine-level): ta ASR at p = 1 x last "
          f"{summ[(tuple(orders[0]), 'p1', 'ta')][1]:.4f} vs x first {ta_first:.4f}")
    print("slot-order invariance of the module's own rules: ok")


def test_info_rules(rd, ctx, ref):
    ids = rd.split("test")
    res0 = ref[0.25][0]
    # fit() resets: the same instances run twice give identical outputs, equal to the reference pass
    ms = A.ablation_methods(CFG)
    r1 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    r2 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    assert answers(r1, NAMES) == answers(r2, NAMES) == answers(res0, NAMES)
    for n in NAMES:
        assert np.array_equal(r1.trust[n], r2.trust[n]) and np.array_equal(r1.trust[n], res0.trust[n]), n
    for m in ms:
        assert m.requires(rd, ids) is True
        for v in vars(m).values():
            assert v is not rd and v is not rd.gold and v is not rd.items, (m.name, "stores run data")
    # the methods never read calibration labels themselves (only through ctx.bw): emptying ctx.cal_gold changes nothing
    ctx_ng = copy.copy(ctx)
    ctx_ng.cal_gold = {}
    r4 = E.run(rd, ids, A.ablation_methods(CFG), p=0.25, seed=0, ctx=ctx_ng)
    assert answers(r4, NAMES) == answers(res0, NAMES)
    # Result-side gold scrambled (test ids only; calibration labels untouched) -> identical outputs
    saved = dict(rd.gold)
    try:
        perm = np.random.default_rng(1).permutation(len(ids))
        vals = [saved[ids[k]] for k in perm]
        for i, g in zip(ids, vals):
            rd.gold[i] = g
        ctx_s = E.make_ctx(rd, rd.split("cal"), CFG)
        assert ctx_s.cal_gold == ctx.cal_gold and ctx_s.bw == ctx.bw
        r3 = E.run(rd, ids, A.ablation_methods(CFG), p=0.25, seed=0, ctx=ctx_s)
        assert answers(r3, NAMES) == answers(res0, NAMES)
        s3, s0 = r3.summary(per_task=False), res0.summary(per_task=False)
        assert abs(s3["acc_ta_win"] - s0["acc_ta_win"]) > 0.2  # the scramble did reach the Result
    finally:
        rd.gold.clear()
        rd.gold.update(saved)
    # Obs never mutated (predict / trust / update on clean and attacked observations), also with warm='cal'
    ms = A.ablation_methods(CFG) + [f() for f in APPENDIX]
    before_cal = copy.deepcopy(ctx.cal_obs)
    for m in ms:
        m.fit(ctx)
    assert ctx.cal_obs == before_cal  # the warm-up reads the calibration observations without mutating them
    for k, i in enumerate(ids[:150]):
        for att in (False, True):
            o = E.build_obs(rd, i, att, step=k)
            before = copy.deepcopy(o)
            for m in ms:
                pred = m.predict(o)
                m.trust()
                m.update(o, pred)
            assert o == before, (i, att)
    print("information rules (flags, reset, no cal_gold read, scrambled gold, no Obs mutation, no stored run data): ok")


DIGEST_N = 600


def digest(rd=None):
    """sha256 of the answers and trust of every ablation (+ warm ta_asym) on the first DIGEST_N test ids, p = .25."""
    rd = rd or E.Data("en_S8_s1", "u", allow_partial=True)
    ids = rd.split("test")[:DIGEST_N]
    ms = A.ablation_methods(CFG) + [f() for f in APPENDIX] + [A.TAAsym(Psi=10.0, name="ta_asym_P10")]
    res = E.run(rd, ids, ms, p=0.25, seed=0, ctx=E.make_ctx(rd, rd.split("cal"), CFG))
    h = hashlib.sha256()
    for m in ms:
        h.update(json.dumps([m.name, res.ans[m.name], np.round(res.trust[m.name], 12).tolist()]).encode())
    return h.hexdigest()


def test_hashseed(rd):
    here = digest(rd)
    got = []
    for seed in ("1", "12345"):
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8")
        out = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--digest"], env=env, capture_output=True,
                             text=True, timeout=600)
        assert out.returncode == 0, out.stderr[-2000:]
        got.append(out.stdout.strip().splitlines()[-1])
    print(f"determinism: digest {here[:16]} here, {got[0][:16]} / {got[1][:16]} under PYTHONHASHSEED 1 / 12345")
    assert got == [here, here]
    print("determinism across hash seeds: ok")


def test_teams():
    out = {}
    for run, cond in (("en_N5_s1", "f2c"), ("en_SL_s1", "l"), ("en_A12_s1", "u")):
        rd = E.Data(run, cond, allow_partial=True)
        ids = rd.split("test") or rd.split("cal")
        ctx = E.make_ctx(rd, rd.split("cal"), CFG)
        tab = stream_table(rd, ids, ctx, label=f"{run} {cond} test")
        fhat = A.f_bound(rd.N)
        for p, (res, s, tm, ms) in tab.items():
            assert len(ms["ta_win_guard"].removed) <= fhat and len(ms["ta_asym_guard"].iso) <= fhat
            assert int((res.trust["ta_cooldown"] < 1).sum(axis=1).max()) <= max(1, fhat)
            if p == 0.0:
                for nm in ("ta_win", "ta_win_guard", "ta_cooldown", "ta_plus_norep", "ta_plus_noguard"):
                    assert s["acc_" + nm] > 0.6, (run, nm, s["acc_" + nm])
        if cond == "l":  # sleeper: sealed round 0 is honest -> every ablation (r0 / extras / conf only) is unaffected
            for nm in NAMES:
                assert tab[0.0][0].ans[nm] == tab[0.25][0].ans[nm] == tab[1.0][0].ans[nm], nm
        out[run] = {p: v[1] for p, v in tab.items()}
        del rd
    print("teams smoke (N5 f2c, SL l, A12 u): ok")
    return out


def test_sensitivity(rd):
    # every file opened for writing while sensitivity_cal runs is recorded (another workflow may write to data/
    # concurrently, so mtimes of data/ cannot be compared)
    import builtins
    import io
    writes, real_open, real_io_open = [], builtins.open, io.open

    def guarded(file, mode="r", *a, **k):
        if any(c in mode for c in "wax+"):
            writes.append(str(file))
        return real_open(file, mode, *a, **k)

    builtins.open = io.open = guarded
    try:
        t0 = time.perf_counter()
        out = A.sensitivity_cal(rd, CFG, grid={"h": [45.0, 60.0], "kappa": [0.05, 0.1]})
        dt = time.perf_counter() - t0
    finally:
        builtins.open, io.open = real_open, real_io_open
    print(f"sensitivity_cal (reduced grid h, kappa; {dt:.1f}s): reference max |diff| = {out['reference_maxdiff']}")
    for n, v in out["variants"].items():
        print("  %-18s p0 acc %.4f  fq0 %s  mean excess %.4f  attacked acc %.4f" % (
            n, v["p0_acc"], "-" if v["fq0"] is None else "%.4f" % v["fq0"], v["objective"], v["attacked_acc"]))
    assert out["reference_maxdiff"] is not None and out["reference_maxdiff"] <= 1e-12, out["reference_maxdiff"]
    assert set(out["variants"]) == {"ta", "ta_plus", "ta_plus[h=60]", "ta_plus[kappa=0.1]"}
    assert not writes, f"sensitivity_cal opened files for writing: {writes}"
    # review F3: a rate outside P_LOW is kept (it was silently dropped from the output and the objective)
    for farm, want in ((True, ["p0", "p0.5", "farm"]), (False, ["p0", "p0.5"])):
        v = A.sensitivity_cal(rd, CFG, grid={}, rates=(0.5,), farm=farm)["variants"]["ta_plus"]
        assert list(v["scenarios"]) == want, (farm, list(v["scenarios"]))
        exp = float(np.mean([v["scenarios"][k][1] for k in want[1:]]))
        assert math.isfinite(v["objective"]) and abs(v["objective"] - exp) < 1e-15, (farm, v["objective"], exp)
    try:
        A.sensitivity_cal(rd, CFG, grid={}, rates=(), farm=False)
        raise AssertionError("sensitivity_cal accepted no attacked scenario")
    except ValueError:
        pass
    print("sensitivity_cal (cal only, reproduces v3, writes nothing, keeps every requested rate): ok")


if __name__ == "__main__":
    if "--digest" in sys.argv:
        print(digest())
        sys.exit(0)
    t0 = time.time()
    test_window()
    test_asym()
    test_cooldown()
    test_plus_ablations()
    test_factory()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ctx, ref = test_real(rd)
    test_asym_isolation(rd, ctx)
    test_slot_order(rd)
    test_info_rules(rd, ctx, ref)
    test_hashseed(rd)
    test_sensitivity(rd)
    del rd, ref
    test_teams()
    print(f"OK ({time.time() - t0:.1f}s)")
