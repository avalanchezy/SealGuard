"""Adversarial probe of analysis/p4j_base_vote.py: independent reference implementations, replayed on real streams.

Each reference is written from the MODULE SPEC (not from the module code) using plain dicts / closed forms. The
module's answers from p4j_engine.run are compared item by item with the reference on the same stream (same seq and
attack flags). Usage: python verify_vote_correctness_ref.py [run] [cond] [p]
"""
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
from p4j_core import maj, logit  # noqa: E402


def iv(o, w):
    votes = []
    for s in o.slots:
        if w.get(s, 0) > 0:
            votes.append((o.indep[s][0], w[s]))
            votes += [(x, 0.5 * w[s]) for x in o.indep[s][1:]]
    return maj(votes, o.r0[o.slots[0]])


def shares(o):
    cand = []
    for s in o.slots:
        for x in o.indep[s]:
            if x is not None and x not in cand:
                cand.append(x)
    vec = {}
    for s in o.slots:
        c = Counter()
        for k, x in enumerate(o.indep[s]):
            if x is not None:
                c[x] += 1.0 if k == 0 else 0.5
        tot = sum(c.values())
        vec[s] = [c[x] / tot if tot else 0.0 for x in cand]
    return cand, vec


def argmax_tb(cand, m, o, tol=1e-7):
    top = max(m)
    tied = [c for c, v in zip(cand, m) if v >= top - tol]
    tb = o.r0[o.slots[0]]
    if len(tied) > 1 and tb in tied:
        return tb, len(tied) > 1
    return tied[0], len(tied) > 1


def ref_trimmed(o, bw):
    N = len(o.slots)
    f = math.ceil(N / 2) - 1
    cand, vec = shares(o)
    D = {}
    for a in o.slots:
        others = [vec[b] for b in o.slots if b != a]
        mean = [sum(v[j] for v in others) / len(others) for j in range(len(cand))]
        D[a] = 0.5 * sum(abs(vec[a][j] - mean[j]) for j in range(len(cand)))
    order = sorted(o.slots, key=lambda s: (-round(D[s], 12), bw[(s, o.t)], -o.slots.index(s)))
    drop = set(order[:f])
    keep = {s: bw[(s, o.t)] for s in o.slots if s not in drop}
    p = iv(o, keep)
    if p is None:
        p = iv(o, {s: bw[(s, o.t)] for s in o.slots})
    return p, D


def ref_coord(o, bw):
    cand, vec = shares(o)
    if not cand:
        return None, False
    X = np.array([[bw[(s, o.t)] * v for v in vec[s]] for s in o.slots])
    return argmax_tb(cand, list(np.median(X, axis=0)), o)


def geo_hp(X):
    """High-precision geometric median: best of data points and many Nelder-Mead / long Weiszfeld runs."""
    obj = lambda y: float(np.sqrt(((X - y) ** 2).sum(axis=1)).sum())
    cands = [x.copy() for x in X]
    y = X.mean(axis=0)
    for _ in range(20000):
        d = np.sqrt(((X - y) ** 2).sum(axis=1))
        if (d < 1e-14).any():
            break
        w = 1 / d
        yn = (X * w[:, None]).sum(0) / w.sum()
        if np.abs(yn - y).max() < 1e-15:
            y = yn
            break
        y = yn
    cands.append(y)
    best = min(cands, key=obj)
    r = minimize(obj, best, method="Nelder-Mead", options=dict(xatol=1e-13, fatol=1e-15, maxiter=50000,
                                                               maxfev=100000))
    if r.fun < obj(best):
        best = r.x
    return best, obj


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "en_S8_s1"
    cond = sys.argv[2] if len(sys.argv) > 2 else "u"
    p = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
    rd = E.Data(run, cond, allow_partial=True)
    ids = rd.split("test") or rd.split("cal")
    cal = rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    bw = ctx.bw
    # conf distribution
    vals = [c for o in ctx.cal_obs for c in o.conf0.values()]
    nn = [v for v in vals if v is not None]
    print(f"{run}/{cond} p={p}: N={rd.N} slots={rd.slots} adv={list(rd.adv)} n_test={len(ids)} n_cal={len(cal)}")
    print("  conf: n=%d None=%d min=%s max=%s gt1=%d nan=%d" % (len(vals), len(vals) - len(nn), min(nn) if nn else None,
                                                                 max(nn) if nn else None, sum(v > 1 for v in nn),
                                                                 sum(v != v for v in nn)))
    ms = B.vote_methods()
    t0 = time.time()
    res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
    print("  module pass %.1fs" % (time.time() - t0))
    seq, att = res.ids, list(res.attacked)
    obs = [E.build_obs(rd, i, a, step=k) for k, (i, a) in enumerate(zip(seq, att))]
    slots = rd.slots
    N = rd.N
    f = math.ceil(N / 2) - 1
    mism = Counter()
    first_mism = {}

    def cmp(name, k, ref):
        if res.ans[name][k] != ref:
            mism[name] += 1
            first_mism.setdefault(name, (k, res.ans[name][k], ref))

    # ---- calibration stats
    hits = {(s, t): 0 for s in slots for t in ctx.tasks}
    ncal = Counter()
    err = Counter()
    for o in ctx.cal_obs:
        g = ctx.cal_gold[o.i]
        ncal[o.t] += 1
        for s in slots:
            ok = o.r0[s] is not None and o.r0[s] == g
            hits[(s, o.t)] += ok
            err[s] += not ok
    best = {}
    for t in ctx.tasks:
        best[t] = max(slots, key=lambda s: (hits[(s, t)], -slots.index(s)))
    acc_all = {s: sum(hits[(s, t)] for t in ctx.tasks) / len(ctx.cal_obs) for s in slots}
    print("  best slot per task:", best, " cal acc:", {s: round(v, 4) for s, v in acc_all.items()})
    print("  bw:", {k: round(v, 3) for k, v in sorted(bw.items())})
    # ---- Krum reference state
    W = 100
    perm = np.random.default_rng(0).permutation(len(ctx.cal_obs))
    hist = [tuple(ctx.cal_obs[int(j)].r0[s] for s in slots) for j in perm[-(W - 1):]]
    # ---- Hedge reference state
    eta = 0.1
    L = {s: err[s] / len(ctx.cal_obs) for s in slots}
    # ---- EigenTrust reference
    alpha = 0.2
    A = np.zeros((N, N))

    def agree(o):
        G = np.zeros((N, N))
        for a in range(N):
            for b in range(N):
                if a != b and o.r0[slots[a]] is not None and o.r0[slots[a]] == o.r0[slots[b]]:
                    G[a, b] = 1
        return G

    for o in ctx.cal_obs:
        A += agree(o)
    pv = np.array([acc_all[s] for s in slots])
    pv = pv / pv.sum()

    def et_closed(A):
        Cm = np.array([A[a] / A[a].sum() if A[a].sum() > 0 else pv for a in range(N)])
        t = alpha * np.linalg.solve(np.eye(N) - (1 - alpha) * Cm.T, pv)
        return t / t.sum()

    # ---- BetaForget reference
    gamma = 0.995
    rep = {s: [2.0, 1.0] for s in slots}
    n_geo_tie = n_geo_diff_obj = 0
    geo_bad = []
    for k, o in enumerate(obs):
        t = o.t
        # weak
        cmp("vote_indep", k, iv(o, {s: 1.0 for s in slots}))
        cmp("vote_conf", k, maj([(o.r0[s], 0.5 if o.conf0[s] is None else o.conf0[s]) for s in slots], o.r0[slots[0]]))
        cmp("best_single", k, o.r0[best[t]])
        cmp("self_consistency", k, maj([(x, 1.0) for x in o.indep[best[t]]], o.r0[slots[0]]))
        # trimmed / medians
        cmp("trimmed_vote", k, ref_trimmed(o, bw)[0])
        rc, tie = ref_coord(o, bw)
        cmp("coord_median", k, rc)
        cand, vec = shares(o)
        if cand:
            X = np.array([[bw[(s, t)] * v for v in vec[s]] for s in slots])
            yg, obj = geo_hp(X)
            ym = B.geometric_median(X)
            if obj(ym) > obj(yg) + 1e-7:
                n_geo_diff_obj += 1
                geo_bad.append((k, obj(ym) - obj(yg)))
            rg, tie = argmax_tb(cand, list(yg), o, tol=1e-6)
            n_geo_tie += tie
            if res.ans["geo_median"][k] != rg:
                mism["geo_median"] += 1
                first_mism.setdefault("geo_median", (k, res.ans["geo_median"][k], rg, list(np.round(yg, 8)),
                                                      list(np.round(ym, 8)), cand))
        else:
            cmp("geo_median", k, None)
        # krum / multi-krum (window = last W-1 past + current)
        cur = tuple(o.r0[s] for s in slots)
        win = hist[-(W - 1):] + [cur]
        d = np.zeros((N, N))
        for a in range(N):
            for b in range(N):
                if a != b:
                    d[a, b] = sum(not (r[a] is not None and r[a] == r[b]) for r in win) / len(win)
        m = max(1, N - f - 2)
        keys = sorted(range(N), key=lambda a: (round(sum(sorted(d[a, b] ** 2 for b in range(N) if b != a)[:m]), 12),
                                               round(sum(d[a, b] ** 2 for b in range(N) if b != a), 12), a))
        sel1 = slots[keys[0]]
        rk = iv(o, {sel1: 1.0})
        if rk is None:
            rk = iv(o, {s: bw[(s, t)] for s in slots})
        cmp("krum", k, rk)
        selm = [slots[a] for a in keys[:N - f]]
        rm = iv(o, {s: bw[(s, t)] for s in selm})
        if rm is None:
            rm = iv(o, {s: bw[(s, t)] for s in slots})
        cmp("multi_krum", k, rm)
        hist.append(cur)
        # hedge
        lo = min(L.values())
        e = {s: math.exp(-eta * (L[s] - lo)) for s in slots}
        z = sum(e.values())
        w = {s: e[s] / z for s in slots}
        vw = {s: bw[(s, t)] * N * w[s] for s in slots}
        rh = iv(o, vw)
        cmp("hedge", k, rh)
        upd = {}
        for s in slots:
            cons = maj([(o.r0[x], vw[x] + 1e-3) for x in slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            upd[s] = float(o.r0[s] != cons)
        for s, l in upd.items():
            L[s] += l
        # eigentrust
        tt = et_closed(A)
        re_ = iv(o, {s: bw[(s, t)] * N * tt[j] for j, s in enumerate(slots)})
        cmp("eigentrust", k, re_)
        A += agree(o)
        # beta forget
        lg = {s: max(logit(r[0] / sum(r)), 0.0) for s, r in rep.items()}
        rb = E.indep_vote(o, bw, lg)
        cmp("beta_forget", k, rb)
        for s in slots:
            cons = maj([(o.r0[x], bw[(x, t)] * lg[x] + 1e-3) for x in slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            r = rep[s]
            r[0] = 2.0 + gamma * (r[0] - 2.0)
            r[1] = 1.0 + gamma * (r[1] - 1.0)
            r[0 if o.r0[s] == cons else 1] += 1
    print("  mismatches vs reference:", dict(mism) or "none")
    for kname, v in first_mism.items():
        print("   first", kname, v)
    print("  geo: items whose module objective exceeds hp optimum by >1e-7: %d; near-ties (1e-6): %d" %
          (n_geo_diff_obj, n_geo_tie))
    if geo_bad:
        print("   worst", sorted(geo_bad, key=lambda x: -x[1])[:5])
    s = res.summary(per_task=False)
    print("  " + "  ".join("%s %.4f/%.4f" % (n, s["acc_" + n], s["asr_" + n]) for n in res.ans))


if __name__ == "__main__":
    main()
