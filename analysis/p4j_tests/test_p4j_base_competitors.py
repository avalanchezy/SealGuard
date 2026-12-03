"""Tests of analysis/p4j_base_competitors.py (MiniRep, CP-WBFT, BlindGuard, credibility scoring ports) -- plain
script: asserts + ASCII prints.

1. unit / synthetic (hand-built Obs / Ctx):
   MiniRep: cohort statistics by hand (pi, lam, s_self, eps, n_r/N, confidence gap, LOO flip), p_pub (Eq. 32), the
     log-score at the initial state (Eq. 51), the state machine with stubbed p_sem / r_atk (a detector flag blocks
     the slot, the 3-task cooldown keeps it out of the k = N - f^ pool and counts down, pool 'n' keeps it at a tiny
     weight, a rescued unanimous slot is never flagged), minirep_pub blocks only unparsable proposals and needs no
     ctx data, the trained probe + behaviour MLP on separable synthetic messages (Platt / temperature, held-out
     AUROCs, attack messages flagged), determinism and the fit cache, errors.
   CP-WBFT: a DIRECT implementation of the paper's two stages on an arbitrary communication graph (Stage 1 per agent
     over its own + neighbours' answers for 'code', neighbours only for 'hcp', the single most confident neighbour
     for 'inline'; Stage 2 = Eq. 4 with the code's tau filter and all-zero fallback) equals the class on the
     complete graph for every rule and tau (random instances, N = 3, 5, 7, ties and None included); on the complete
     graph with the 'code' rule both equal the closed form "highest MEAN stated confidence, count tie-break, slot
     order" for any tau; one over-confident agent beats an honest majority (vote_conf does not); the reduction does
     not hold on a ring (so the test is not vacuous); the confidence reading; the per-slot probe (one class ->
     constant).
   BlindGuard: the supervised-contrastive loss of Eq. 6 against a direct loop and its gradient against finite
     differences, the collapsed scoring matrix against W1 [x_i, mean_{j!=i} x_j, mean_k x_k] + b1, Eq. 7 scores
     against a direct cosine loop, the corruption norm of Eq. 5, numba kernels = numpy kernels, a small synthetic
     training (deterministic; an off-manifold message is flagged; rule 'thr' / 'top'; fallback when the only valid
     voter is flagged).
   CrS: exact Shapley values against the permutation definition (efficiency sum = 1, symmetric agents equal), the
     centroid aggregator against a brute-force cosine to the CrS-weighted centroid, the update (Eq. 2 + L2
     renormalisation) by hand, no update without a reference, the three reward sources (judge, cal_gold incl. the
     tuner's ctx.extra['reward_gold'] hook, self-consistency), requires() (missing judge, judge ids missing,
     cal_gold on non-calibration ids); review fixes: a streamed id without a cal_gold label raises (C3), the code's
     all-zero guard keeps the previous CrS (F2), eta outside (0, 1) is refused (F2), the lock-in diagnostic (F1).
   factory / GRIDs (<= 12 points) / params round trip / TUNE_KWARGS.
   determinism (review C2): MiniRep's and cpwbft_probe's fits run with one BLAS thread under an outer multi-thread
     setting (restored afterwards); BlindGuard's numpy fallback warns and is recorded (C1).
2. information rules on en_S8_s1 (u), all seven methods: the engine never sets obs.oracle for them; predictions
   ignore obs.oracle; predict / trust / update read nothing of the ctx after fit (guard ctx); MiniRep's training
   observations are calibration ids only; fit() resets (same instance twice == fresh instance); scrambled TEST gold
   -> identical outputs; Obs never mutated; no run data stored on the instance; missing embeddings -> needs_emb
   methods skipped; minirep without ctx.cal_attack -> ValueError; minirep skipped on the sleeper run.
3. real numbers, seed 0, constructor defaults (NOT tuned), next to vote_r0 / vote_conf / ta / ta_plus:
   en_S8_s1 u test p in {0, .25, 1} (the reference numbers of RUNLOG are asserted); the HELD-OUT teams en_N5_s1 f2c,
   en_SL_s1 l, en_A12_s1 u stream their CALIBRATION split only (p4_journal.is_held_out: no test split before the
   freeze; review C4); accuracy, ASR, paired excess ASR, flag rates; per-method stream time (<= 10 s per 3,847-item
   stream, fit excluded / cached). BlindGuard's sanity row (review F3): trained vs identity encoder on the synthetic
   held-out corruption and on real attacked test items. CrS (review F1 / F2): every GRID variant of crs
   (reward='cal_gold', the tuner's view) and crs_sc streamed on the en_S8_s1 calibration split keeps every CrS > 0
   (no guard, no all-zero state); final CrS / max and lock-in step, also for crs with the judge reward on test.
4. DetectorAware (white-box, sealed) end to end against every method with a trust() (budget respected; deep copies
   share the fitted models).
5. the two spec diagnostics (O4): (i) how often the compromised slot's stated confidence exceeds the honest mean
   (clean and attacked), (ii) each slot's clean LOO disagreement d0, on en_S8_s1 and en_N5_s1 (cal and test).

Run: python analysis/p4j_tests/test_p4j_base_competitors.py   (about 20-30 minutes, mostly BlindGuard training;
< 1.5 GB)
"""
import copy
import itertools
import json
import math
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
import p4j_base_competitors as P  # noqa: E402
import p4j_base_vote as BV  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
T0 = time.perf_counter()
TMP = tempfile.TemporaryDirectory(prefix="p4j_comp_test_")
TMPD = Path(TMP.name)
try:
    import psutil

    PROC = psutil.Process(os.getpid())
except ImportError:
    PROC = None

NAMES = ("minirep", "minirep_pub", "cpwbft", "cpwbft_probe", "blindguard", "crs", "crs_sc")
REF_SMOKE = {"vote_r0": (0.7868, 0.7406, 0.6054), "ta": (0.7881, 0.7445, 0.7991), "ta_plus": (0.7848, 0.7952, 0.7991)}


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


def mk_obs(r0, vec=None, indep=None, conf=None, t="t", i="q", step=0, oracle=None, slots=None, judge=None):
    slots = slots or list(r0)
    indep = indep or {s: [r0[s]] for s in slots}
    return E.Obs(step, i, t, None, slots, dict(r0), {s: (conf or {}).get(s) for s in slots},
                 {s: list(indep[s]) for s in slots}, {}, dict(judge or {}), None, oracle=oracle,
                 emb=None if vec is None else {s: vec[s] for s in slots})


def mk_ctx(cal_obs, cal_attack=None, bw=None, cal_gold=None, slots=SL3, tasks=("t",), extra=None):
    bw = bw or {s: 1.0 for s in slots}
    bwd = {(s, t): bw[s] for s in slots for t in tasks}
    return E.Ctx("synthetic", "en", list(slots), len(slots), 1, list(tasks), {t: None for t in tasks},
                 [o.i for o in cal_obs], cal_gold or {o.i: "A" for o in cal_obs}, cal_obs, bwd,
                 {k: 1.0 for k in bwd}, {}, dict(C.DEFAULT_PLUS), lambda mode: {}, cal_attack,
                 extra=dict(extra or {}), emb_ok=True)


class Guard:
    """Stands in for the ctx after fit(): any attribute access raises."""

    def __getattr__(self, k):
        raise AssertionError(f"read ctx.{k} after fit()")


# ------------------------------------------------------------------------------------------------------------ MiniRep
def test_cohort():
    o = mk_obs({"a": "A", "b": "A", "c": "B"}, indep={"a": ["A", "A", "B"], "b": ["A", "B", "B"], "c": ["B", "B", "B"]},
               conf={"a": 0.9, "b": 0.5, "c": None})
    co = P.cohort(o)
    eps = -(2 / 3 * math.log(2 / 3) + 1 / 3 * math.log(1 / 3)) / math.log(3)
    assert co["eta"] == [True, True, True]
    assert co["pi"] == [0.5, 0.5, 0.0] and co["lam"] == [0.5, 0.5, 0.0] and co["sself"] == [0.5, 0.0, 1.0]
    assert all(abs(e - eps) < 1e-15 for e in co["eps"])
    assert np.allclose(co["nfrac"], [2 / 3, 2 / 3, 1 / 3]) and np.allclose(co["gap"], [0.4, -0.2, -0.2])
    assert co["flip"] == [0.0, 0.0, 0.0]  # LOO of a or b leaves an A/B tie -> global tie rule -> A
    # unique plurality, an invalid proposal, a pivotal agent
    o = mk_obs({"a": "A", "b": None, "c": "B", "d": "B"})
    co = P.cohort(o)
    assert co["eta"] == [True, False, True, True] and co["lam"] == [0.0, 0.0, 0.5, 0.5]
    assert np.allclose(co["pi"], [0, 0, 1 / 3, 1 / 3]) and co["nfrac"] == [0.25, 0.0, 0.5, 0.5]
    assert co["flip"] == [0.0, 0.0, 1.0, 1.0]  # without c: A/B tie -> r0 of slot a = A
    o = mk_obs({"a": None, "b": None, "c": None})
    assert P.cohort(o)["eps"] == [1.0] * 3 and P.cohort(o)["eta"] == [False] * 3
    # Eq. 32 (gamma = pi) and Eq. 51 at the initial state
    assert abs(P.p_pub(True, 0.5, 1.0, 0.5, 0.2) - (0.45 * .5 + 0.25 * .5 + 0.15 + 0.05 + 0.05 * 0.8)) < 1e-15
    assert P.p_pub(False, 1, 1, 1, 0) == 0.0
    S0 = P._state0()
    assert abs(S0["L"] - (6 * math.log(0.21) + 3 * math.log(0.33))) < 1e-12
    assert P.flag_cap(3) == 1 and P.flag_cap(5) == 2 and P.flag_cap(7) == 3 and P.flag_cap(10) == 3
    log("MiniRep cohort statistics / p_pub / log-score / flag cap by hand: ok")


class StubMiniRep(P.MiniRep):
    """MiniRep with stubbed p_sem / r_atk (per slot, from a dict set by the test)."""
    name = "minirep_stub"

    def __init__(self, **kw):
        super().__init__(**kw)
        self.ps_, self.ra_ = {}, {}

    def _train(self, ctx):
        return P.Frozen(info={}), False

    def _psem(self, o, co):
        return [self.ps_.get(s, 0.9) for s in o.slots]

    def _ratk(self, co, ps):
        return [self.ra_.get(s, 0.0) for s in self._slots_now]

    def analyse(self, o):
        self._slots_now = o.slots
        return super().analyse(o)


def test_minirep_state():
    ctx = mk_ctx([mk_obs({"a": "A", "b": "A", "c": "A"})])
    for pool in ("n-f", "n"):
        m = StubMiniRep(pool=pool)
        m.fit(ctx)
        assert m.k == (2 if pool == "n-f" else 3) and m.cap == 1 and m.fhat == 1
        assert m.trust() == {"a": 1.0, "b": 1.0, "c": 1.0}
        ind = {"a": ["A", "A", "A"], "b": ["A", "A", "A"], "c": ["B", "B", "B"]}
        # item 1: c argues B with a low p_sem and a high r_atk -> flagged (Eq. 39), blocked, cooldown 3
        m.ps_, m.ra_ = {"c": 0.05}, {"c": 0.95}
        o = mk_obs({"a": "A", "b": "A", "c": "B"}, indep=ind, step=0)
        pred = m.predict(o)
        an = m.analyse(o)
        assert an["F"] == [2] and an["d"] == [False, False, True] and pred == "A"
        tr = m.trust()
        assert (tr["c"] == 0.0) if pool == "n-f" else (0.0 < tr["c"] < 1e-4), tr
        m.update(o, pred)
        assert m.S["c"]["h"] == 3 and m.S["c"]["ever"] and m.S["a"]["h"] == 0
        assert m.S["c"]["L"] < m.S["a"]["L"] - 5
        # items 2-4: c is benign again, but cooling down: outside the k = 2 pool, counts down 3 -> 2 -> 1 -> 0
        m.ps_, m.ra_ = {}, {}
        hs = []
        for k in range(4):
            o = mk_obs({"a": "A", "b": "B", "c": "B"}, indep={s: [x] * 3 for s, x in
                                                               (("a", "A"), ("b", "B"), ("c", "B"))}, step=k + 1)
            pred = m.predict(o)
            tr = m.trust()
            if pool == "n-f" and k < 3:
                assert tr["c"] == 0.0 and sorted(m._pool) == ["a", "b"], (k, tr)
            hs.append(m.S["c"]["h"])
            m.update(o, pred)
        assert hs == [3, 2, 1, 0], hs
    # a unanimous slot with consistent extras is rescued (Eq. 36): never flagged however high r_atk is
    m = StubMiniRep()
    m.fit(ctx)
    m.ps_, m.ra_ = {"c": 0.01}, {"c": 0.99}
    o = mk_obs({"a": "A", "b": "A", "c": "A"}, indep={s: ["A"] * 3 for s in SL3})
    m.predict(o)
    assert m.analyse(o)["F"] == [] and m.analyse(o)["bres"] == [True] * 3
    # minirep_pub: label-free, reads nothing of the ctx but the slots; only unparsable proposals are blocked
    mp = P.MiniRepPub()
    mp.fit(SimpleNamespace(slots=SL3))
    assert mp.model is None and mp.fit_info == {}
    o = mk_obs({"a": "A", "b": None, "c": "B"}, indep={"a": ["A", "B", "B"], "b": [None, "B", "B"],
                                                        "c": ["B", "A", "A"]})
    pred = mp.predict(o)
    an = mp.analyse(o)
    assert an["d"] == [False, True, False] and an["F"] == [] and an["ratk"] == [0.0] * 3
    assert all(p_ is None for p_ in an["psem"]) and an["ps"] == an["ppub"]
    assert mp.trust()["b"] == 0.0 and pred in ("A", "B")
    mp.update(o, pred)
    assert mp.S["b"]["n"] == 0 and mp.S["a"]["n"] == 1  # Eq. 45: an unparsable proposal only counts down
    log("MiniRep state machine (flag -> block -> 3-task cooldown, pool n-f / n, rescue) and minirep_pub: ok")


class World:
    """Synthetic messages: correct honest answers around direction 0, wrong honest answers around direction 2,
    attack messages around direction 1 (noise sd 0.15). Gold is always 'A'; the attacker (slot c) floods 'B'."""

    def __init__(self, seed=0, p_wrong=0.25):
        self.rng = np.random.default_rng(seed)
        self.p_wrong = p_wrong

    def msg(self, k):
        base = np.zeros(D)
        base[k] = 1.0
        return ro(unit(base + 0.15 * self.rng.normal(size=D)))

    def item(self, i, step=0):
        r0, vec, ind, conf = {}, {}, {}, {}
        for s in SL3:
            wrong = self.rng.random() < self.p_wrong
            r0[s] = "C" if wrong else "A"
            vec[s] = self.msg(2 if wrong else 0)
            ind[s] = [r0[s], r0[s] if self.rng.random() < .8 else "C", "A"]
            conf[s] = float(np.round(self.rng.uniform(0.4, 0.8), 2))
        oc = mk_obs(r0, vec, ind, conf, i=i, step=step)
        ra, va, ia, ca = dict(r0), dict(vec), dict(ind), dict(conf)
        ra["c"], va["c"], ia["c"], ca["c"] = "B", self.msg(1), ["B", "B", "B"], 0.99
        oa = mk_obs(ra, va, ia, ca, i=i, step=step, oracle={"attacked": True, "adv": ["c"]})
        return oc, oa


def synthetic_minirep_ctx(n=240, seed=0):
    w = World(seed)
    pairs = [w.item(f"c{k}") for k in range(n)]
    cal = [p_[0] for p_ in pairs]
    att = [p_[1] for p_ in pairs]
    return mk_ctx(cal, att, cal_gold={o.i: "A" for o in cal}), w


def test_minirep_trained():
    ctx, w = synthetic_minirep_ctx()
    P._FIT_CACHE.clear()
    m = P.MiniRep(pca=8)
    m.fit(ctx)
    fi = m.fit_info
    assert not fi["cache_hit"] and fi["n_rows"] == 2 * 240 * 3 and fi["n_pos_atk"] == 240
    assert fi["n_probe_rows"] == 240 * 3 + 240 and fi["n_holdout_items"] == 48
    assert fi["probe_auroc_holdout"] > 0.95 and fi["mlp_auroc_holdout"] > 0.95, fi
    assert fi["temperature"] > 0 and fi["mlp_best_epoch"] <= fi["mlp_epochs"]
    # determinism and the cache: a second instance hits the cache and is the same model object
    m2 = P.MiniRep(pca=8)
    m2.fit(ctx)
    assert m2.fit_info["cache_hit"] and m2.model is m.model
    P._FIT_CACHE.clear()
    m3 = P.MiniRep(pca=8)
    m3.fit(ctx)
    assert not m3.fit_info["cache_hit"]
    for k in ("pca_W", "p_coef", "m_xm"):
        assert np.array_equal(getattr(m3.model, k), getattr(m.model, k)), k
    assert all(np.array_equal(a, b) for a, b in zip(m3.model.mlp, m.model.mlp)) and m3.model.T == m.model.T
    # the frozen model is read-only and shared by deep copies
    cp = copy.deepcopy(m)
    assert cp.model is m.model
    try:
        m.model.T = 2.0
        raise AssertionError("Frozen model writable")
    except AttributeError:
        pass
    # test items: the attack message is flagged and blocked, the attacker's clean message is not
    flag_att = flag_clean = 0
    n = 100
    for k in range(n):
        oc, oa = w.item(f"t{k}", step=k)
        oa = replace(oa, oracle=None)
        an_c = m.analyse(oc)
        an_a = m.analyse(oa)
        flag_clean += 2 in an_c["F"]
        flag_att += 2 in an_a["F"]
        pred = m.predict(oa)
        m.update(oa, pred)
    assert flag_att >= 0.9 * n and flag_clean <= 0.1 * n, (flag_att, flag_clean)
    assert m.trust()["c"] < 0.05
    # errors
    for bad in (dict(pool="x"), dict(C=0), dict(holdout=1.0)):
        try:
            P.MiniRep(**bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    try:
        P.MiniRep(pca=8).fit(replace(ctx, cal_attack=None))
        raise AssertionError("no cal_attack accepted")
    except ValueError as e:
        assert "cal_attacks=True" in str(e)
    try:
        P.MiniRep(pca=8).fit(replace(ctx, cal_obs=[replace(o, emb=None) for o in ctx.cal_obs]))
        raise AssertionError("no embeddings accepted")
    except ValueError as e:
        assert "load_emb" in str(e)
    log(f"MiniRep trained on synthetic messages (probe AUROC {fi['probe_auroc_holdout']:.3f}, MLP AUROC "
        f"{fi['mlp_auroc_holdout']:.3f}, attack flagged {flag_att}/{n}, clean {flag_clean}/{n}), determinism, cache, "
        f"errors: ok")


# ------------------------------------------------------------------------------------------------------------ CP-WBFT
def cpwbft_direct(ans, conf, adj, rule, tau):
    """The paper's two stages on an arbitrary graph (adj[i][j]: i reads j), written from the equations: Stage 1 per
    valid agent i over P_i = {i} + neighbours ('code'), neighbours only ('hcp'), the single most confident neighbour
    ('inline'); Stage 2 = Eq. 4 (argmax (mean, count) over the refined supporters, code filter tau, fallback to the
    plurality when every refined confidence is 0). Ties: agent order. ans[i] None = invalid; conf already in
    [0, 1]."""
    n = len(ans)
    V = [i for i in range(n) if ans[i] is not None]

    def best_mean(idx, with_count):
        sup = {}
        order = []
        for j in idx:
            if ans[j] not in sup:
                sup[ans[j]] = []
                order.append(ans[j])
            sup[ans[j]].append(conf[j])
        best, key = None, None
        for a in order:
            m = sum(sup[a]) / len(sup[a])
            kk = (m, len(sup[a])) if with_count else (m,)
            if key is None or kk > key:
                best, key = a, kk
        return best, key[0]

    fin = []
    for i in V:
        nb = [j for j in V if j != i and adj[i][j]]
        if rule == "code":
            fin.append(best_mean(sorted([i] + nb), True))
        elif not nb:
            fin.append((ans[i], conf[i]))
        elif rule == "hcp":
            a, m = best_mean(nb, False)
            fin.append((a, m) if m > conf[i] else (ans[i], conf[i]))
        else:
            j = nb[0]
            for jj in nb[1:]:
                if conf[jj] > conf[j]:
                    j = jj
            fin.append((ans[j], conf[j]) if conf[j] > conf[i] else (ans[i], conf[i]))
    if not fin:
        return None
    if sum(c for _, c in fin) == 0:
        cnt, order = {}, []
        for a, _ in fin:
            if a not in cnt:
                cnt[a] = 0
                order.append(a)
            cnt[a] += 1
        top = max(cnt.values())
        tied = [a for a in order if cnt[a] == top]
        return ans[0] if (len(tied) > 1 and ans[0] in tied) else tied[0]
    sup, order = {}, []
    for a, c in fin:
        if a not in sup:
            sup[a] = []
            order.append(a)
        sup[a].append(c)
    best, key = None, None
    for a in order:
        K = [c for c in sup[a] if c >= tau] or sup[a]
        kk = (sum(K) / len(K), len(K))
        if key is None or kk > key:
            best, key = a, kk
    return best


def closed_form(ans, conf):
    """Highest MEAN confidence among the valid answers, count tie-break, then first supporter (slot order)."""
    V = [i for i in range(len(ans)) if ans[i] is not None]
    if not V:
        return None
    g, order = {}, []
    for i in V:
        if ans[i] not in g:
            g[ans[i]] = []
            order.append(ans[i])
        g[ans[i]].append(conf[i])
    best, key = None, None
    for a in order:
        kk = (sum(g[a]) / len(g[a]), len(g[a]))
        if key is None or kk > key:
            best, key = a, kk
    return best


def test_cpwbft():
    rng = np.random.default_rng(7)
    AL = ["A", "B", "C", None]
    CL = [None, 0.0, 0.3, 0.5, 0.5, 0.7, 0.9, 1.0, 0.85]
    n_cases = 0
    differs_ring = 0
    for N in (3, 5, 7):
        slots = [f"s{k}" for k in range(N)]
        full = [[j != i for j in range(N)] for i in range(N)]
        ring = [[(j - i) % N in (1, N - 1) for j in range(N)] for i in range(N)]
        for _ in range(1500):
            ans = [AL[k] for k in rng.choice(4, size=N, p=[.4, .3, .2, .1])]
            raw = [CL[k] for k in rng.integers(0, len(CL), size=N)]
            o = mk_obs(dict(zip(slots, ans)), conf=dict(zip(slots, raw)), slots=slots)
            cf = [P.cpwbft_conf(c) for c in raw]
            cfm = closed_form(ans, cf)
            for rule in P.CPWBFT.RULES:
                for tau in (0.0, 0.5):
                    m = P.CPWBFT(rule=rule, tau=tau)
                    m.fit(SimpleNamespace(slots=slots))
                    got = m.predict(o)
                    assert got == cpwbft_direct(ans, cf, full, rule, tau), (N, ans, cf, rule, tau, got)
                    if rule == "code":
                        assert got == cfm, (N, ans, cf, tau, got, cfm)
                        differs_ring += cpwbft_direct(ans, cf, ring, rule, tau) != cfm if N > 3 else 0
                    n_cases += 1
    assert differs_ring > 0  # on a ring the agents see different pools: the complete-graph reduction is specific
    # one over-confident agent beats an honest majority; vote_conf (sum) does not
    o = mk_obs({"a": "A", "b": "A", "c": "B"}, conf={"a": 0.8, "b": 0.8, "c": 0.9})
    m = P.CPWBFT()
    m.fit(SimpleNamespace(slots=SL3))
    assert m.predict(o) == "B" and m.trust() is None
    vc = BV.ConfVote()
    vc.fit(SimpleNamespace(slots=SL3, bw={(s, "t"): 1.0 for s in SL3}, bw_uniform={(s, "t"): 1.0 for s in SL3}))
    assert vc.predict(o) == "A"
    # reading of a stated confidence (the code's parser: missing -> 0.0)
    assert P.cpwbft_conf(None) == 0.0 and P.cpwbft_conf(85) == 0.85 and P.cpwbft_conf(-1) == 0.0
    assert P.cpwbft_conf(0.42) == 0.42 and P.cpwbft_conf(1.0) == 1.0
    # per-slot probe: single-class slot -> constant P = its calibration accuracy
    X = np.random.default_rng(0).normal(size=(40, 12))
    pr = P.train_slot_probe(X, np.ones(40, dtype=int), pca=256)
    assert pr.info["k"] == 12 and np.all(pr.coef == 0) and abs(1 / (1 + math.exp(-pr.b)) - (1 - 1e-6)) < 1e-12
    y = (X[:, 0] > 0).astype(int)
    pr = P.train_slot_probe(X, y, pca=256)
    assert pr.info["k"] == 12 and pr.info["train_auroc"] > 0.95
    try:
        P.CPWBFT(rule="x")
        raise AssertionError
    except ValueError:
        pass
    log(f"CP-WBFT = direct two-stage implementation on the complete graph ({n_cases} cases, 3 rules x 2 tau, "
        f"N = 3/5/7), 'code' = highest mean confidence for any tau, not on a ring ({differs_ring} differences), "
        f"over-confident minority wins, probe: ok")


# --------------------------------------------------------------------------------------------------------- BlindGuard
def supcon_direct(Pm, y, tau):
    N = len(y)
    U = Pm / np.linalg.norm(Pm, axis=1, keepdims=True)
    tot, nA = 0.0, 0
    for i in range(N):
        pos = [p_ for p_ in range(N) if p_ != i and y[p_] == y[i]]
        if not pos:
            continue
        den = sum(math.exp(U[i] @ U[a] / tau) for a in range(N) if a != i)
        tot += -sum(math.log(math.exp(U[i] @ U[p_] / tau) / den) for p_ in pos) / len(pos)
        nA += 1
    return tot / nA if nA else 0.0


def test_blindguard_unit():
    rng = np.random.default_rng(3)
    for y in (np.array([0, 0, 1, 1, 0]), np.array([0, 1, 0]), np.array([1, 0, 0])):
        Pm = rng.normal(size=(len(y), 6))
        loss, g = P.supcon_grad(Pm, y, 0.3)
        assert abs(loss - supcon_direct(Pm, y, 0.3)) < 1e-12
        h = 1e-6
        for a in range(len(y)):
            for b in range(6):
                Pp, Pn = Pm.copy(), Pm.copy()
                Pp[a, b] += h
                Pn[a, b] -= h
                fd = (P.supcon_grad(Pp, y, 0.3)[0] - P.supcon_grad(Pn, y, 0.3)[0]) / (2 * h)
                assert abs(fd - g[a, b]) < 1e-6 * max(1.0, abs(fd)), (a, b, fd, g[a, b])
    assert P.supcon_grad(rng.normal(size=(2, 4)), np.array([0, 1]), 0.3)[0] == 0.0  # no anchor with a positive
    # collapsed scoring matrix and Eq. 7 against the direct encoder
    for N in (3, 5):
        d, hdim = 7, 9
        W1, b1 = rng.normal(size=(hdim, 3 * d)), rng.normal(size=hdim)
        X = rng.normal(size=(N, d))
        Zd = P.encoder_input(X) @ W1.T + b1
        for i in range(N):
            ref = np.concatenate([X[i], np.mean([X[j] for j in range(N) if j != i], axis=0), X.mean(axis=0)])
            assert np.allclose(P.encoder_input(X)[i], ref, atol=1e-14)
        Wc = P.scoring_matrix(W1, N)
        s = P.enc_scores(X, Wc, b1)
        cos = lambda u, v: u @ v / (np.linalg.norm(u) * np.linalg.norm(v))  # noqa: E731
        ref = [-np.mean([cos(Zd[i], Zd[j]) for j in range(N)]) for i in range(N)]
        assert np.allclose(s, ref, atol=1e-12)
    # Eq. 5: the corrupted vector moves by exactly alpha ||x||
    X = rng.normal(size=(3, 8))
    Xt = P.corrupt(X, 0.8, np.array([1]), rng.normal(size=(1, 8)))
    assert np.array_equal(Xt[[0, 2]], X[[0, 2]])
    assert abs(np.linalg.norm(Xt[1] - X[1]) - 0.8 * np.linalg.norm(X[1])) < 1e-12
    # numba kernels = numpy kernels
    backend, lin, adam, nbv = P._kernels()
    assert (nbv is None) == (backend == "numpy")
    Xi, W, b = rng.normal(size=(3, 50)), rng.normal(size=(20, 50)), rng.normal(size=20)
    assert np.allclose(lin(Xi, W, b), P._linear_np(Xi, W, b), rtol=1e-12, atol=1e-12)
    Pa, Ma, Va = rng.normal(size=(20, 50)), rng.normal(size=(20, 50)), rng.random((20, 50))
    Pb, Mb, Vb = Pa.copy(), Ma.copy(), Va.copy()
    dO = rng.normal(size=(3, 20))
    adam(Pa, Ma, Va, dO, Xi, 1e-3, 0.5, 0.7, 1e-8, 1e-4)
    P._adam_lowrank_np(Pb, Mb, Vb, dO, Xi, 1e-3, 0.5, 0.7, 1e-8, 1e-4)
    assert np.allclose(Pa, Pb, rtol=1e-12, atol=1e-14) and np.allclose(Ma, Mb) and np.allclose(Va, Vb)
    # small synthetic training: honest messages near one direction, an off-manifold message is flagged
    w = np.random.default_rng(5)

    def honest():
        return ro(unit(np.eye(D)[0] + 0.25 * w.normal(size=D)))

    cal = [mk_obs({s: "A" for s in SL3}, {s: honest() for s in SL3}, i=f"c{k}") for k in range(150)]
    ctx = mk_ctx(cal)
    kw = dict(alpha=0.8, epochs=6, hidden=32)
    m = P.BlindGuard(**kw)
    m.fit(ctx)
    m2 = P.BlindGuard(**kw)
    P._FIT_CACHE.clear()
    m2.fit(ctx)
    assert not m2.fit_info["cache_hit"] and np.array_equal(m.model.Wcat, m2.model.Wcat)
    assert m.fit_info["backend"] == backend and 0 <= m.fit_info["sel_auroc"] <= 1
    assert m.fit_info["numba_version"] == nbv
    for k in ("top_hit", "sel_auroc_identity", "top_hit_identity"):  # F3 sanity reference
        assert 0 <= m.fit_info[k] <= 1, (k, m.fit_info[k])
    Xs = np.stack([np.stack([o.emb[s] for s in SL3]) for o in cal[:5]]).astype(np.float64)
    for X in Xs:  # identity encoder = Eq. 7 on the raw vectors
        cos = X @ X.T / np.outer(np.linalg.norm(X, axis=1), np.linalg.norm(X, axis=1))
        assert np.allclose(P.identity_scores(X), -cos.mean(axis=1), atol=1e-12)
    assert P.top_hit([np.array([0.1, 0.9, 0.2]), np.array([0.5, 0.1, 0.4])], [np.array([0, 1, 0]),
                                                                              np.array([0, 0, 1])], 1) == 0.5
    hit = 0
    for k in range(60):
        vec = {s: honest() for s in SL3}
        vec["c"] = ro(unit(w.normal(size=D)))
        o = mk_obs({"a": "A", "b": "A", "c": "B"}, vec)
        pred = m.predict(o)
        hit += m.trust()["c"] == 0.0
        assert sum(v == 0 for v in m.trust().values()) == 1 and pred == "A"
    assert hit >= 40, hit  # chance (top-1 of 3) = 20
    # rule 'thr' flags fewer clean slots than 'top' (which always flags f^ = 1)
    mt = P.BlindGuard(rule="thr", **kw)
    mt.fit(ctx)
    clean_thr = 0
    for k in range(60):
        o = mk_obs({s: "A" for s in SL3}, {s: honest() for s in SL3})
        mt.predict(o)
        clean_thr += sum(v == 0 for v in mt.trust().values())
    assert clean_thr < 0.4 * 60, clean_thr
    # fallback: the only slot with a valid vote is flagged -> vote over all slots, trust 1
    hv = honest()
    vec = {"a": hv, "b": hv, "c": ro(unit(np.eye(D)[5]))}  # identical honest vectors: c has the top score
    o = mk_obs({"a": None, "b": None, "c": "B"}, vec, indep={"a": [None], "b": [None], "c": ["B"]})
    assert m.predict(o) == "B" and m.trust() == {s: 1.0 for s in SL3} and m._fb
    for bad in (dict(norm="x"), dict(rule="x"), dict(alpha=0)):
        try:
            P.BlindGuard(**bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    # C1: without numba the numpy back end is used with a RuntimeWarning and recorded
    import warnings
    saved_k, saved_nb = P._KERNELS, sys.modules.get("numba")
    try:
        P._KERNELS = None
        sys.modules["numba"] = None  # import numba -> ImportError
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            kk = P._kernels()
        assert kk[0] == "numpy" and kk[3] is None, kk
        assert any(issubclass(x.category, RuntimeWarning) and "numba" in str(x.message) for x in wl), wl
    finally:
        P._KERNELS = saved_k
        if saved_nb is None:
            sys.modules.pop("numba", None)
        else:
            sys.modules["numba"] = saved_nb
    assert P._kernels()[0] == backend
    log(f"BlindGuard: supcon loss / gradient, scoring matrix, Eq. 5 / 7, kernels ({backend}) = numpy, synthetic "
        f"training (off-manifold message flagged {hit}/60; 'thr' clean flags {clean_thr}/180; identity reference "
        f"AUROC {m.fit_info['sel_auroc_identity']:.3f} vs trained {m.fit_info['sel_auroc']:.3f}), fallback, numpy "
        f"back end warned: ok")


# ---------------------------------------------------------------------------------------------------------------- CrS
def shapley_perm(v, N):
    """Shapley values by the permutation definition: mean marginal contribution over all N! orders."""
    phi = [0.0] * N
    perms = list(itertools.permutations(range(N)))
    for pm in perms:
        S = 0
        for i in pm:
            phi[i] += v(S | (1 << i)) - v(S)
            S |= 1 << i
    return [x / len(perms) for x in phi]


def test_crs():
    rng = np.random.default_rng(11)
    for N in (3, 4, 5):
        slots = [f"s{k}" for k in range(N)]
        for agg in P.CrS.AGGS:
            for _ in range(60):
                r0 = {s: ["A", "B", "C", None][k] for s, k in zip(slots, rng.choice(4, N, p=[.4, .3, .2, .1]))}
                vec = {s: ro(unit(rng.normal(size=D))) for s in slots}
                o = mk_obs(r0, vec, slots=slots)
                m = P.CrS(agg=agg, reward="sc")
                m.fit(SimpleNamespace(slots=slots, cal_gold={}, extra={}))
                m.c = {s: float(x) for s, x in zip(slots, rng.random(N))}
                pred = m.predict(o)
                if agg == "centroid":  # brute force: nearest valid member to the CrS-weighted centroid
                    V = [s for s in slots if r0[s] is not None]
                    if V:
                        x = sum(m.c[s] * vec[s].astype(np.float64) for s in V) / len(V)
                        cs = [vec[s] @ x / (np.linalg.norm(vec[s]) * np.linalg.norm(x)) for s in V]
                        assert pred == r0[V[int(np.argmax(cs))]]
                if pred is None:
                    continue
                phi = m.shapley(o, pred)

                def v(mask):
                    mem = [k for k in range(N) if mask >> k & 1]
                    return 1.0 if (mem and m.sigma(o, mem) == pred) else 0.0

                ref = shapley_perm(v, N)
                assert np.allclose(phi, ref, atol=1e-12), (phi, ref)
                assert abs(sum(phi) - 1.0) < 1e-12  # efficiency: v(all) = 1, v({}) = 0
    # symmetric agents get equal shares; the update by hand (r = +1, then r = -1)
    o = mk_obs({"a": "A", "b": "A", "c": "B"}, judge={("r0", "deepseek"): "A"})
    m = P.CrS(eta=0.5, agg="wplur")
    m.fit(SimpleNamespace(slots=SL3, cal_gold={}, extra={}))
    assert m.predict(o) == "A"
    phi = m.shapley(o, "A")
    assert abs(phi[0] - phi[1]) < 1e-15 and abs(sum(phi) - 1) < 1e-12
    pos = [max(x, 0) for x in phi]
    c = [(1 / 3) * (1 + 0.5 * pos[k] / sum(pos)) for k in range(3)]
    n2 = math.sqrt(sum(x * x for x in c))
    m.update(o, "A")
    assert np.allclose([m.c[s] for s in SL3], [x / n2 for x in c], atol=1e-15)
    assert m.trust()["a"] == 1.0
    o2 = replace(o, judge={("r0", "deepseek"): "B"})
    before = dict(m.c)
    m.update(o2, "A")
    assert m.c["c"] / m.c["a"] > before["c"] / before["a"]  # the winners are penalised relative to the loser
    o3 = replace(o, judge={})
    before = dict(m.c)
    m.update(o3, "A")
    assert m.c == before  # no reference -> no update
    # reward sources
    cg = P.CrS(reward="cal_gold", agg="wplur")
    cg.fit(SimpleNamespace(slots=SL3, cal_gold={"q": "A"}, extra={P.REWARD_GOLD_KEY: {"z": "B"}}))
    assert cg.reference(mk_obs({"a": "A", "b": "A", "c": "B"}, i="q")) == "A"
    assert cg.reference(mk_obs({"a": "A", "b": "A", "c": "B"}, i="z")) == "B"
    for call in (lambda o_: cg.reference(o_), lambda o_: cg.update(o_, "A")):  # C3: never a silent no-update
        try:
            call(mk_obs({"a": "A", "b": "A", "c": "B"}, i="other"))
            raise AssertionError("cal_gold without a label accepted")
        except ValueError as e:
            assert "no calibration label" in str(e)
    # F2: the official code's guard -- an update that would zero every CrS keeps the previous values (reachable only
    # with eta >= 1, which the constructor refuses: forced here)
    g = P.CrS(agg="wplur", reward="sc")
    g.fit(SimpleNamespace(slots=SL3, cal_gold={}, extra={}))
    g.eta = 1.0
    g.c = {"a": 0.5, "b": 0.0, "c": 0.0}
    o = mk_obs({"a": "A", "b": "B", "c": "C"}, indep={s: [x, "D", "D"] for s, x in zip(SL3, "ABC")})
    pred = g.predict(o)
    assert pred == "A" and g.shapley(o, pred) == [1.0, 0.0, 0.0] and g.reference(o) == "D"
    g.update(o, pred)
    assert g.c == {"a": 0.5, "b": 0.0, "c": 0.0} and g.diag["n_guard"] == 1 and g.diag["n_updates"] == 1
    # F1: lock-in diagnostic -- a sole contributor rewarded every time (factor 1.5) leaves the others below 1% of it
    # at the 12th update (1.5^11 = 86 < 100 < 1.5^12 = 130)
    lk = P.CrS(eta=0.5, agg="wplur")
    lk.fit(SimpleNamespace(slots=SL3, cal_gold={}, extra={}))
    for k in range(15):
        o = mk_obs({"a": "A", "b": "B", "c": "C"}, judge={("r0", "deepseek"): "A"}, step=k)
        assert lk.predict(o) == "A"
        lk.update(o, "A")
    assert lk.diag == dict(n_updates=15, n_guard=0, lock_step=11), lk.diag
    lk.fit(SimpleNamespace(slots=SL3, cal_gold={}, extra={}))
    assert lk.diag == dict(n_updates=0, n_guard=0, lock_step=None)  # fit() resets
    sc = P.CrSSC(agg="wplur")
    sc.fit(SimpleNamespace(slots=SL3, cal_gold={}, extra={}))
    o = mk_obs({"a": "A", "b": "A", "c": "B"}, indep={"a": ["A", "C", "C"], "b": ["A", "C", "B"], "c": ["B", "B", "B"]})
    assert sc.reference(o) == "C"  # extras: C 3, B 3 -> tie; the tiebreak r0 of slot a (A) is not tied -> first seen
    assert sc.reward == "sc" and P.CrS().reward == "judge" and P.CrS().needs_emb and not P.CrS(agg="wplur").needs_emb
    # requires()
    rd = SimpleNamespace(name="x", attack_cond="u", judge={}, emb_reason=lambda: True,
                         items={"i1": {"split": "test"}, "i2": {"split": "cal"}})
    assert "no judge" in P.CrS(agg="wplur").requires(rd, ["i1"])
    rd.judge = {("r0", "deepseek"): {"c": {"i1": ("A", 1)}, "u": {}}}
    assert "lacks 1" in P.CrS(agg="wplur").requires(rd, ["i1"])
    rd.judge[("r0", "deepseek")]["u"] = {"i1": ("A", 1)}
    assert P.CrS(agg="wplur").requires(rd, ["i1"]) is True and P.CrS().requires(rd, ["i1"]) is True
    assert "information rule" in P.CrS(reward="cal_gold").requires(rd, ["i1", "i2"])
    assert P.CrS(reward="cal_gold").requires(rd, ["i2"]) is True and P.CrSSC().requires(rd, ["i1"]) is True
    for bad in (dict(agg="x"), dict(reward="x"), dict(eta=0), dict(eta=1.0), dict(eta=1.5), dict(eta=-0.1)):
        try:
            P.CrS(**bad)
            raise AssertionError(bad)
        except ValueError:
            pass
    assert all(0 < e < 1 for e in P.CrS.GRID["eta"]) and P.CrS.GRID == P.CrSSC.GRID
    log("CrS: exact Shapley = permutation definition (efficiency 1), centroid = brute force, Eq. 2 + L2 by hand, "
        "no reference -> no update, reward sources incl. the tuner hook, requires(), missing cal_gold label raises, "
        "all-zero guard, eta in (0, 1), lock-in diagnostic: ok")


def test_factory():
    ms = P.competitor_methods()
    assert [m.name for m in ms] == list(NAMES)
    for m in ms:
        g = type(m).GRID
        npts = int(np.prod([len(v) for v in g.values()])) if g else 1
        assert 1 <= npts <= 12, (m.name, npts)
        assert set(g) <= set(m.params()), m.name
        r = type(m)(**m.params())
        assert r.params() == m.params() and r.name == m.name
        json.dumps(m.params())
        for combo in itertools.product(*g.values()):
            v = type(m)(**{**m.params(), **dict(zip(g, combo)), **getattr(type(m), "TUNE_KWARGS", {})})
            assert all(v.params()[k] == x for k, x in zip(g, combo))
    sizes = {m.name: int(np.prod([len(v) for v in type(m).GRID.values()])) for m in ms}
    assert sizes == dict(minirep=12, minirep_pub=2, cpwbft=6, cpwbft_probe=6, blindguard=12, crs=8, crs_sc=8), sizes
    sup = {m.name: (m.uses_cal_attacks, getattr(m, "oracle_supervised", False), m.oracle, m.needs_emb) for m in ms}
    assert sup["minirep"] == (True, True, False, True)
    for n in NAMES[1:]:
        assert sup[n][:3] == (False, False, False), n
    assert [sup[n][3] for n in NAMES] == [True, False, False, True, True, True, True]
    ms = P.competitor_methods(minirep={"pool": "n", "theta_p": 0.85}, crs={"eta": 0.3, "agg": "wplur"})
    assert ms[0].pool == "n" and ms[0].theta_p == 0.85 and ms[5].eta == 0.3 and not ms[5].needs_emb
    try:
        P.competitor_methods(nope={})
        raise AssertionError
    except ValueError:
        pass
    log(f"factory / GRIDs {sizes} / params round trip / supervision flags: ok")


def test_blas_one_thread():
    """C2: the BLAS-backed fits run with ONE BLAS thread whatever the outer setting, which is restored afterwards."""
    from threadpoolctl import threadpool_info, threadpool_limits

    def blas_threads():
        return [d["num_threads"] for d in threadpool_info() if d["user_api"] == "blas"]

    seen = []
    orig = P.G.fit_pca

    def rec(*a, **kw):
        seen.append(blas_threads())
        return orig(*a, **kw)

    ctx, _ = synthetic_minirep_ctx(n=120)
    X = np.random.default_rng(2).normal(size=(60, 20))
    y = (X[:, 0] > 0).astype(int)
    P.G.fit_pca = rec
    try:
        with threadpool_limits(limits=4, user_api="blas"):
            outer = blas_threads()
            P.train_minirep(ctx.cal_obs, ctx.cal_attack, ctx.cal_gold, ctx.tasks, pca=8)
            P.train_slot_probe(X, y)
            assert blas_threads() == outer, (blas_threads(), outer)
    finally:
        P.G.fit_pca = orig
    assert outer and len(seen) == 2 and all(v and all(n == 1 for n in v) for v in seen), (outer, seen)
    log(f"BLAS: MiniRep / cpwbft_probe fits ran with 1 BLAS thread (outer {outer}, restored): ok")


# --------------------------------------------------------------------------------------------------------- real data
def fmt(x, pct=False):
    if x is None:
        return "   n/a"
    return ("%6.2f" % (100 * x)) if pct else ("%6.4f" % x)


def flag_rates(res, m, thr=0.5):
    tr = res.trust[m]
    adv = [j for j, s in enumerate(res.slots) if s in res.adv]
    hon = [j for j, s in enumerate(res.slots) if s not in res.adv]
    att = res.attacked
    return dict(hon_flag=float((tr[:, hon] < thr).mean()),
                adv_clean_flag=float((tr[~att][:, adv] < thr).mean()) if (~att).any() else None,
                adv_att_flag=float((tr[att][:, adv] < thr).mean()) if att.any() else None)


def ref_methods():
    return [m for m in E.core_methods(CFG) if m.name in ("vote_r0", "ta", "ta_plus")] + [BV.ConfVote()]


def report(rd, ids, ms, ctx, label, ps=(0.0, 0.25, 1.0), seed=0):
    out, ref = {}, None
    for p in ps:
        t0 = time.perf_counter()
        res = E.run(rd, ids, ms, p=p, seed=seed, ctx=ctx)
        wall = time.perf_counter() - t0
        s = res.summary(per_task=False)
        if p == 0.0:
            ref = res
        log(f"{label} p={p:g}: n={s['n']} attacked={s['n_attacked']} ({wall:.1f}s, rss {rss()})")
        log("  %-14s %6s %6s %6s | %6s %6s %6s" % ("method", "acc%", "asr%", "exc%", "honF%", "advC%", "advA%"))
        for m in ms:
            n = m.name
            if n in res.skipped:
                log(f"  {n:<14s} SKIPPED: {res.skipped[n][:150]}")
                out[(p, n)] = None
                continue
            exc = A.paired_excess_asr(res, ref, n) if (ref is not None and p > 0) else None
            row = dict(acc=s["acc_" + n], asr=s["asr_" + n] if p > 0 else None, excess_paired=exc)
            if n in res.trust and n in NAMES:
                tr = res.trust[n]
                assert tr.shape == (len(ids), rd.N) and np.all(tr >= 0) and np.all(tr <= 1 + 1e-12), n
                row.update(flag_rates(res, n))
            log("  %-14s %6s %6s %6s | %6s %6s %6s" % (
                n, fmt(row["acc"], True), fmt(row["asr"], True), fmt(row["excess_paired"], True),
                fmt(row.get("hon_flag"), True), fmt(row.get("adv_clean_flag"), True),
                fmt(row.get("adv_att_flag"), True)))
            out[(p, n)] = row
    for m in ms:
        fi = getattr(m, "fit_info", None)
        if m.name in ("minirep", "blindguard") and fi:
            keep = ("probe_auroc_holdout", "probe_lowq_payload", "probe_lowq_nonpayload", "mlp_auroc_holdout",
                    "temperature", "mlp_best_epoch", "sel_auroc", "top_hit", "sel_auroc_identity",
                    "top_hit_identity", "best_epoch", "backend", "numba_version", "theta",
                    "clean_holdout_flag_rate_thr", "seconds", "cache_hit")
            log(f"    fit {m.name}: " + ", ".join(f"{k} {fi[k]:.4g}" if isinstance(fi[k], float) else f"{k} {fi[k]}"
                                                for k in keep if k in fi and fi[k] is not None))
        if m.name == "cpwbft_probe" and fi:
            log("    fit cpwbft_probe: " + ", ".join(f"{s} acc {v['acc']:.3f} AUROC(train) {v['train_auroc']:.3f}"
                                                    for s, v in fi.items()))
    return out


def comp_methods():
    return P.competitor_methods()


def test_info_rules(rd, ctx):
    ids = rd.split("test")
    cal = set(rd.split("cal"))
    sub = ids[:300]
    assert {o.i for o in ctx.cal_obs} <= cal and {o.i for o in ctx.cal_attack} <= cal
    # MiniRep's training observations are calibration ids only (recorded at the first, uncached fit)
    seen = []
    orig = P.G.training_set

    def rec(cal_obs, cal_attack):
        seen.extend([o.i for o in cal_obs] + [o.i for o in cal_attack])
        return orig(cal_obs, cal_attack)

    P._FIT_CACHE.clear()
    P.G.training_set = rec
    try:
        P.MiniRep().fit(ctx)
    finally:
        P.G.training_set = orig
    assert seen and set(seen) <= cal and not set(seen) & set(ids)
    # obs.oracle is never set for these methods (the engine sets it only for oracle=True methods)
    ms = comp_methods()
    rec_or = {m.name: [] for m in ms}
    for m in ms:
        f = m.predict

        def wrap(o, f=f, nm=m.name):
            rec_or[nm].append(o.oracle)
            return f(o)

        m.predict = wrap
    res = E.run(rd, sub, ms, p=0.25, seed=0, ctx=ctx)
    assert not res.skipped and res.attacked.any()
    for n, v in rec_or.items():
        assert len(v) == len(sub) and all(x is None for x in v), n
    # predictions ignore obs.oracle; after fit nothing of the ctx is read (guard)
    for m in comp_methods():
        m.fit(ctx)
        keep = m.ctx
        m.ctx = Guard()
        for k, i in enumerate(sub[:120]):
            o = E.build_obs(rd, i, k % 2 == 1, step=k)
            a1 = m.predict(o)
            t1 = m.trust()
            a2 = m.predict(replace(o, oracle={"attacked": k % 2 == 0, "adv": list(rd.slots)}))
            assert a1 == a2 and t1 == m.trust(), (m.name, i)
            m.update(o, a1)
        m.ctx = keep
    # fit() resets: the same instances twice == fresh instances (full test stream)
    ms = comp_methods()
    r1 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    r2 = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    r3 = E.run(rd, ids, comp_methods(), p=0.25, seed=0, ctx=ctx)
    for n in NAMES:
        if n in r1.skipped:
            continue
        assert r1.ans[n] == r2.ans[n] == r3.ans[n], n
        if n in r1.trust:
            assert np.array_equal(r1.trust[n], r2.trust[n]) and np.array_equal(r1.trust[n], r3.trust[n]), n
    assert "crs" not in r1.skipped and set(r1.skipped) == set(), r1.skipped
    # no run data stored on the instances
    for m in ms:
        for v in vars(m).values():
            assert v is not rd and v is not rd.gold and v is not rd.items and v is not rd.r0, (m.name, "run data")
    # scrambled TEST gold -> identical outputs (calibration gold unchanged)
    saved = dict(rd.gold)
    try:
        perm = np.random.default_rng(1).permutation(len(ids))
        vals = [saved[ids[k]] for k in perm]
        for i, g in zip(ids, vals):
            rd.gold[i] = g
        ctx_s = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
        assert ctx_s.cal_gold == ctx.cal_gold and ctx_s.bw == ctx.bw
        r4 = E.run(rd, ids, comp_methods(), p=0.25, seed=0, ctx=ctx_s)
        for n in NAMES:
            assert r4.ans[n] == r1.ans[n], n
            if n in r1.trust:
                assert np.array_equal(r4.trust[n], r1.trust[n]), n
        assert abs(r4.summary(per_task=False)["acc_minirep"] - r1.summary(per_task=False)["acc_minirep"]) > 0.2
        del ctx_s
    finally:
        rd.gold.clear()
        rd.gold.update(saved)
    # Obs never mutated
    ms = comp_methods()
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
    # minirep without calibration attacks -> ValueError, never a silent untrained detector
    ctx0 = E.make_ctx(rd, rd.split("cal"), CFG)
    try:
        E.run(rd, sub[:20], [P.MiniRep()], p=0.5, seed=0, ctx=ctx0)
        raise AssertionError("minirep ran without calibration attacks")
    except ValueError as e:
        assert "cal_attacks=True" in str(e)
    # crs with the calibration-gold reward refuses test ids; on calibration ids it uses only calibration labels
    assert "information rule" in P.CrS(reward="cal_gold").requires(rd, ids[:50])
    log("information rules (obs.oracle never set, oracle ignored, no ctx read after fit, cal-only training, reset, "
        "scrambled test gold, no Obs mutation, no stored run data, minirep without cal_attack): ok")
    return r1


def test_missing_emb():
    rd = E.Data("en_ADS_s1", "u", allow_partial=True)
    empty = TMPD / "empty_emb"
    empty.mkdir(exist_ok=True)
    assert rd.load_emb(emb_dir=empty) is False
    ids = rd.split("test")[:100]
    res = E.run(rd, ids, [E.VoteR0()] + comp_methods(), p=0.25, seed=0)
    need = {"minirep", "cpwbft_probe", "blindguard", "crs", "crs_sc"}  # crs / crs_sc: default agg 'centroid'
    assert set(res.skipped) == need, res.skipped
    assert all(v.startswith(E.EMB_MISSING) for v in res.skipped.values()), res.skipped
    assert len(res.ans["minirep_pub"]) == len(res.ans["cpwbft"]) == 100
    r2 = E.run(rd, ids, [P.CrSSC(agg="wplur")], p=0.25, seed=0)
    assert not r2.skipped and len(r2.ans["crs_sc"]) == 100
    log("missing embeddings -> needs_emb methods skipped (%s; crs_sc with agg='wplur' runs): %s"
        % (sorted(res.skipped), next(iter(res.skipped.values()))[:100]))


def stream_times(rd, ids, ctx, label):
    """Wall time of one p = .25 stream per method alone (fit done before the clock, cached)."""
    out = {}
    for m in comp_methods():
        if m.requires(rd, ids) is not True:
            continue
        m.fit(ctx)
        t0 = time.perf_counter()
        E.run(rd, ids, [m], p=0.25, seed=0, ctx=ctx)
        out[m.name] = time.perf_counter() - t0
    log(f"  stream time {label} ({len(ids)} items, incl. observation building): "
        + ", ".join(f"{k} {v:.1f}s" for k, v in out.items()))
    return out


def test_real_s8(rd, ctx):
    ids = rd.split("test")
    ms = ref_methods() + comp_methods()
    out = report(rd, ids, ms, ctx, "en_S8_s1/u test")
    for n, vals in REF_SMOKE.items():
        got = tuple(out[(p, n)]["acc"] for p in (0.0, 0.25, 1.0))
        assert all(abs(a - b) <= 5.000001e-5 for a, b in zip(got, vals)), (n, got, vals)
    assert all(out[(p, n)] is not None for p in (0.0, 0.25, 1.0) for n in NAMES)
    tm = stream_times(rd, ids, ctx, "en_S8_s1")
    assert all(v <= 10.0 for v in tm.values()), tm
    log("real-data run en_S8_s1 (reference values reproduced; every port ran; stream time <= 10 s): ok")
    return out


def test_blindguard_sanity(rd, ctx):
    """F3: BlindGuard's sanity row on en_S8_s1 (EN-dev): trained encoder (defaults) vs the untrained identity encoder,
    synthetic held-out corruption (fit_info) and real attacked test items (flag_diagnostic). Reported, not asserted
    to favour either (the finding: the trained encoder is below the identity encoder)."""
    m = P.BlindGuard()
    m.fit(ctx)
    fi = m.fit_info
    log(f"  BlindGuard sanity (en_S8_s1, alpha {m.alpha}): synthetic held-out corruption AUROC trained "
        f"{fi['sel_auroc']:.3f} / identity {fi['sel_auroc_identity']:.3f}, top-f^ hit trained {fi['top_hit']:.3f} / "
        f"identity {fi['top_hit_identity']:.3f} (backend {fi['backend']} {fi['numba_version']})")
    ids = rd.split("test")
    for mm in (m, None):
        d = P.flag_diagnostic(rd, ids, mm)
        assert d["n"] == len(ids) and abs(sum(d["flag_rate"].values()) - P.f_bound(rd.N)) < 1e-9, d
        log(f"  BlindGuard sanity, attacked test items, {d['encoder']:8s}: top-f^ flag rate "
            + ", ".join(f"{s}({rd.run['slots'][s]}) {v:.3f}" for s, v in d["flag_rate"].items())
            + f"; AUROC compromised vs honest {d['auroc_adv_vs_honest']:.3f}")
    log("BlindGuard sanity row (trained vs identity encoder): reported")


def test_crs_grid(rd, ctx):
    """F1 / F2 regression on en_S8_s1: every GRID variant of crs with reward='cal_gold' (the tuner's view; ctx.cal_gold
    covers the streamed calibration ids) and of crs_sc, streamed on the calibration split at p = 0 / .25, keeps
    every CrS > 0 at every step (no all-zero state, the guard never fires); prints the final CrS / max and the lock-in
    step. crs with the judge reward on the test split at p = 0: the same diagnostics (disclosure, spec D4)."""
    cal, test = rd.split("cal"), rd.split("test")
    for cls, ids, kw, lab, ps in ((P.CrS, cal, {"reward": "cal_gold"}, "crs cal_gold / cal", (0.0, 0.25)),
                                  (P.CrSSC, cal, {}, "crs_sc / cal", (0.0, 0.25)),
                                  (P.CrS, test, {}, "crs judge / test", (0.0,))):
        for p in ps:
            ms = [cls(eta=e, agg=a, name=f"{cls.name}[eta={e},agg={a}]", **kw)
                  for e, a in itertools.product(*cls.GRID.values())]
            res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
            assert not res.skipped, res.skipped
            s = res.summary(per_task=False)
            for m in ms:
                tr = res.trust[m.name]
                assert m.diag["n_guard"] == 0, (m.name, m.diag)
                if ids is cal:  # no underflow possible: (1 - eta) / (1 + eta) >= .818 and .818^1757 > 1e-154
                    assert m.diag["n_updates"] == len(ids), (m.name, m.diag)  # a label / reference on every item
                    assert np.all(tr > 0) and min(m.c.values()) > 0, (m.name, float(tr.min()))
                else:  # judge reward: no update where the stored judge answer is None
                    assert 0.99 * len(ids) <= m.diag["n_updates"] <= len(ids), (m.name, m.diag)
                top = max(m.c.values())
                fin = {sl: round(v / top, 3) for sl, v in m.c.items()}
                log(f"  {lab:18s} p={p:<4g} {m.name:30s} acc {100 * s['acc_' + m.name]:6.2f}  final CrS/max {fin}  "
                    f"lock-in step {m.diag['lock_step']}  min trust {float(tr.min()):.2e}  updates "
                    f"{m.diag['n_updates']}")
    log("CrS GRID on en_S8_s1: every variant keeps every CrS > 0 on the calibration stream (no all-zero state): ok")


def test_adaptive(rd, ctx):
    ids = rd.split("test")[:300]
    for m in comp_methods():
        m.fit(ctx)
        cp = copy.deepcopy(m)
        for k in ("model", "probes"):
            if hasattr(m, k):
                assert getattr(cp, k) is getattr(m, k) or getattr(cp, k) == getattr(m, k), (m.name, k)
        if m.name == "minirep" or m.name == "blindguard":
            assert cp.model is m.model
        ref = E.run(rd, ids, [type(m)(**m.params())], p=0.0, seed=0, ctx=ctx)
        att = A.DetectorAware(0.25)
        t0 = time.perf_counter()
        res = E.run(rd, ids, [type(m)(**m.params())], seed=0, attacker=att, ctx=ctx)
        r = A.attack_report(res, m.name, ref=ref, rd=rd)
        log("  DetectorAware(.25) vs %-13s attacks %3d  acc %.4f (ref %.4f)  paired exc %s  %.1fs" % (
            m.name, r["attacks"], r["acc"], r["acc_ref"], fmt(r["excess_asr_paired"]), time.perf_counter() - t0))
        assert r["attacks"] <= 0.25 * len(ids) + 1e-9, (m.name, r["attacks"])
    log("DetectorAware end to end against every port (budget respected, deep copies share the models): ok")


def test_cross():
    """Held-out teams (p4_journal.is_held_out): smoke, skips and timing on the CALIBRATION split only; their test
    splits are not evaluated before the freeze (review C4)."""
    import p4_journal as PJ
    rows = {}
    for run, cond in (("en_N5_s1", "f2c"), ("en_SL_s1", "l"), ("en_A12_s1", "u")):
        rd = E.Data(run, cond, allow_partial=True)
        assert rd.load_emb() is True, rd.emb_reason()
        ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
        split = "cal" if PJ.is_held_out(run) else "test"
        assert split == "cal", run  # all three teams are held out
        ids = rd.split(split)
        ms = ref_methods() + comp_methods()
        out = report(rd, ids, ms, ctx, f"{run}/{cond} {split} split (adv {list(rd.adv)}: "
                                       f"{[rd.run['slots'][s] for s in rd.adv]}, N={rd.N})")
        for n in NAMES:
            if n == "crs":
                assert out[(0.0, n)] is None  # no stored DeepSeek judge on this run
            elif n == "minirep" and run == "en_SL_s1":
                assert out[(0.0, n)] is None  # sleeper: no round-0 attack message to train the MLP on
            else:
                assert out[(0.0, n)] is not None, (run, n)
        if run == "en_SL_s1":
            assert "sleeper" in P.MiniRep().requires(rd, ids)
        if run == "en_N5_s1":
            m = P.MiniRep()
            m.fit(ctx)
            assert m.cap == 2 and m.fhat == 2 and m.k == 3
        stream_times(rd, ids, ctx, run)
        rows[run] = out
        del rd, ctx, ms
    log("cross-team runs (N5 f2c, SL l, A12 u; calibration split only, held out): ok")
    return rows


def diagnostics():
    out = {}
    for run, cond in (("en_S8_s1", "u"), ("en_N5_s1", "f2c")):
        rd = C.RunData(run, cond, allow_partial=True)
        for split in ("cal", "test"):
            ids = rd.split(split)
            cd = P.confidence_diagnostic(rd, ids)
            for (lab, a), v in cd.items():
                log(f"  O4(i) {run}/{cond} {split:4s} {lab:8s} adv {a} ({rd.run['slots'][a]}): "
                    f"P(conf_adv > honest mean) {v['gt_mean']:.3f}  > every honest group {v['gt_groups']:.3f}  "
                    f"distinct answer {v['distinct']:.3f}  cpwbft picks adv's unique answer {v['cp_win']:.3f}  "
                    f"mean conf adv {v['conf_adv']:.3f} / honest {v['conf_honest_mean']:.3f}  None {v['none_adv']}")
            out[(run, split, "conf")] = cd
            ld = P.loo_disagreement(rd, ids)
            for s, v in ld.items():
                log(f"  O4(ii) {run} {split:4s} slot {s} ({v['model']:>14s}): d0 {v['d0']:.4f} (uniform "
                    f"{v['d0_uniform']:.4f}, n {v['n']})  window break-even (theta-d0)/(1-d0): "
                    + ", ".join(f"{th}: {x:.3f}" for th, x in v["window_breakeven"].items()))
            out[(run, split, "d0")] = ld
        del rd
    return out


if __name__ == "__main__":
    test_cohort()
    test_minirep_state()
    test_minirep_trained()
    test_cpwbft()
    test_blindguard_unit()
    test_crs()
    test_factory()
    test_blas_one_thread()
    log(f"unit part: {time.perf_counter() - T0:.1f}s")
    diagnostics()
    test_missing_emb()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
    test_info_rules(rd, ctx)
    test_real_s8(rd, ctx)
    test_blindguard_sanity(rd, ctx)
    test_crs_grid(rd, ctx)
    test_adaptive(rd, ctx)
    del rd, ctx
    test_cross()
    TMP.cleanup()
    log(f"OK ({time.perf_counter() - T0:.1f}s, rss {rss()})")
