"""Probe (reviewer of p4j_base_vote): independent re-implementations from the MODULE SPEC (dict based, brute force,
closed forms), streamed in the same E.run pass as the module's methods; per-item answer agreement is reported.

Tie conventions mirror the module docstring so that a mismatch means a real discrepancy, not a tie convention.
"""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
from p4j_core import maj  # noqa: E402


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
    S = {}
    for s in o.slots:
        c = Counter()
        for k, x in enumerate(o.indep[s]):
            if x is not None:
                c[x] += 1.0 if k == 0 else 0.5
        tot = sum(c.values())
        S[s] = [c[x] / tot if tot else 0.0 for x in cand]
    return cand, S


def pick(cand, m, o):
    if not cand:
        return None
    top = max(m)
    tied = [c for c, v in zip(cand, m) if v >= top - 1e-9 * max(1.0, abs(top))]
    tb = o.r0[o.slots[0]]
    return tb if (len(tied) > 1 and tb in tied) else tied[0]


class RTrim(E.Method):
    name = "ref_trimmed"

    def predict(self, o):
        N = len(o.slots)
        f = math.ceil(N / 2) - 1
        cand, S = shares(o)
        d = {}
        for s in o.slots:
            others = [S[b] for b in o.slots if b != s]
            mean = [sum(v[j] for v in others) / len(others) for j in range(len(cand))]
            d[s] = 0.5 * sum(abs(a - b) for a, b in zip(S[s], mean))
        bw = self.ctx.bw
        order = sorted(range(N), key=lambda j: (-round(d[o.slots[j]], 12), bw[(o.slots[j], o.t)], -j))
        drop = {o.slots[j] for j in order[:f]}
        p = iv(o, {s: bw[(s, o.t)] for s in o.slots if s not in drop})
        return p if p is not None else iv(o, {s: bw[(s, o.t)] for s in o.slots})


class RCoord(E.Method):
    name = "ref_coord"

    def predict(self, o):
        cand, S = shares(o)
        X = np.array([[self.ctx.bw[(s, o.t)] * v for v in S[s]] for s in o.slots]) if cand else None
        return pick(cand, list(np.median(X, axis=0)), o) if cand else None


class RGeo(E.Method):
    """Geometric median by a long plain Weiszfeld run + Nelder-Mead polish (reference), then argmax."""
    name = "ref_geo"

    def predict(self, o):
        cand, S = shares(o)
        if not cand:
            return None
        X = np.array([[self.ctx.bw[(s, o.t)] * v for v in S[s]] for s in o.slots])
        obj = lambda y: float(np.sqrt(((X - y) ** 2).sum(axis=1)).sum())  # noqa: E731
        cands = [X[j] for j in range(len(X))] + [np.median(X, axis=0), X.mean(axis=0)]
        best = min(cands, key=obj)
        y = X.mean(axis=0)
        for _ in range(5000):
            d = np.sqrt(((X - y) ** 2).sum(axis=1))
            if (d < 1e-12).any():
                break
            y = (X / d[:, None]).sum(axis=0) / (1 / d).sum()
        if obj(y) < obj(best):
            best = y
        r = minimize(obj, best, method="Nelder-Mead", options=dict(xatol=1e-11, fatol=1e-13, maxiter=20000))
        if r.fun < obj(best):
            best = r.x
        self.last = (cand, best, X)
        return pick(cand, list(best), o)


class RKrum(E.Method):
    name = "ref_krum"
    multi = False

    def __init__(self, W=100, name=None):
        self.W = W
        if name:
            self.name = name

    def fit(self, ctx):
        self.ctx = ctx
        self.win = []
        perm = np.random.default_rng(0).permutation(len(ctx.cal_obs))
        for k in perm[-(self.W - 1):]:
            self.win.append(dict(ctx.cal_obs[int(k)].r0))
        self.sel = list(ctx.slots)

    def predict(self, o):
        win = (self.win + [dict(o.r0)])[-self.W:]
        sl = o.slots
        N = len(sl)
        f = math.ceil(N / 2) - 1
        m = max(1, N - f - 2)

        def d(a, b):
            return sum(not (r[a] is not None and r[a] == r[b]) for r in win) / len(win)

        keys = []
        for j, a in enumerate(sl):
            ds = sorted(d(a, b) ** 2 for b in sl if b != a)
            keys.append((round(sum(ds[:m]), 12), round(sum(ds), 12), j))
        keys.sort()
        rank = [sl[j] for _, _, j in keys]
        if self.multi:
            self.sel = rank[:N - f]
            p = iv(o, {s: self.ctx.bw[(s, o.t)] for s in self.sel})
        else:
            self.sel = rank[:1]
            p = iv(o, {rank[0]: 1.0})
        return p if p is not None else iv(o, {s: self.ctx.bw[(s, o.t)] for s in o.slots})

    def trust(self):
        return {s: float(s in self.sel) for s in self.ctx.slots}

    def update(self, o, pred):
        self.win.append(dict(o.r0))
        self.win = self.win[-(self.W - 1):]


class RMKrum(RKrum):
    name = "ref_multi_krum"
    multi = True


class RHedge(E.Method):
    name = "ref_hedge"

    def __init__(self, eta=0.1):
        self.eta = eta

    def fit(self, ctx):
        self.ctx = ctx
        n = len(ctx.cal_obs)
        self.L = {s: sum(o.r0[s] != ctx.cal_gold[o.i] or o.r0[s] is None for o in ctx.cal_obs) / n for s in ctx.slots}

    def w(self):
        z = {s: math.exp(-self.eta * (v - min(self.L.values()))) for s, v in self.L.items()}
        t = sum(z.values())
        return {s: v / t for s, v in z.items()}

    def predict(self, o):
        w = self.w()
        N = len(o.slots)
        p = iv(o, {s: self.ctx.bw[(s, o.t)] * N * w[s] for s in o.slots})
        return p if p is not None else iv(o, {s: self.ctx.bw[(s, o.t)] for s in o.slots})

    def update(self, o, pred):
        w = self.w()
        N = len(o.slots)
        loss = {}
        for s in o.slots:
            cons = maj([(o.r0[x], self.ctx.bw[(x, o.t)] * N * w[x] + 1e-3) for x in o.slots if x != s])
            if cons is not None and o.r0[s] is not None:
                loss[s] = float(o.r0[s] != cons)
        for s, l in loss.items():
            self.L[s] += l


class REigen(E.Method):
    name = "ref_eigentrust"

    def __init__(self, alpha=0.2):
        self.alpha = alpha

    def fit(self, ctx):
        self.ctx = ctx
        sl = ctx.slots
        N = len(sl)
        self.A = np.zeros((N, N))
        for o in ctx.cal_obs:
            self._add(o)
        acc = np.array([np.mean([o.r0[s] is not None and o.r0[s] == ctx.cal_gold[o.i] for o in ctx.cal_obs])
                        for s in sl])
        self.p = acc / acc.sum()
        self._solve()

    def _add(self, o):
        sl = self.ctx.slots
        for a in range(len(sl)):
            for b in range(len(sl)):
                if a != b and o.r0[sl[a]] is not None and o.r0[sl[a]] == o.r0[sl[b]]:
                    self.A[a, b] += 1

    def _solve(self):
        N = len(self.p)
        Cm = np.array([self.A[i] / self.A[i].sum() if self.A[i].sum() > 0 else self.p for i in range(N)])
        t = self.alpha * np.linalg.solve(np.eye(N) - (1 - self.alpha) * Cm.T, self.p)
        self.t = t / t.sum()

    def predict(self, o):
        N = len(o.slots)
        tt = dict(zip(self.ctx.slots, self.t))
        p = iv(o, {s: self.ctx.bw[(s, o.t)] * N * tt[s] for s in o.slots})
        return p if p is not None else iv(o, {s: self.ctx.bw[(s, o.t)] for s in o.slots})

    def update(self, o, pred):
        self._add(o)
        self._solve()


class RBeta(E.Method):
    name = "ref_beta_forget"

    def __init__(self, gamma=0.995):
        self.g = gamma

    def fit(self, ctx):
        self.ctx = ctx
        self.rep = {s: [2.0, 1.0] for s in ctx.slots}

    def fac(self):
        return {s: max(E.logit(r[0] / sum(r)), 0.0) for s, r in self.rep.items()}

    def predict(self, o):
        return E.indep_vote(o, self.ctx.bw, self.fac())

    def update(self, o, pred):
        f = self.fac()
        for s in o.slots:
            cons = maj([(o.r0[x], self.ctx.bw[(x, o.t)] * f[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            r = self.rep[s]
            r[0] = 2 + self.g * (r[0] - 2)
            r[1] = 1 + self.g * (r[1] - 1)
            r[0 if o.r0[s] == cons else 1] += 1


class RWeak(E.Method):
    def __init__(self, kind):
        self.kind = kind
        self.name = "ref_" + kind

    def fit(self, ctx):
        self.ctx = ctx
        self.best = {}
        for t in ctx.tasks:
            obs = [o for o in ctx.cal_obs if o.t == t]
            accs = [sum(o.r0[s] is not None and o.r0[s] == ctx.cal_gold[o.i] for o in obs) for s in ctx.slots]
            self.best[t] = ctx.slots[int(np.argmax(accs))]  # argmax returns the first max = slot order

    def predict(self, o):
        tb = o.r0[o.slots[0]]
        if self.kind == "vote_indep":
            return iv(o, {s: 1.0 for s in o.slots})
        if self.kind == "vote_conf":
            return maj([(o.r0[s], 0.5 if o.conf0[s] is None else o.conf0[s]) for s in o.slots], tb)
        b = self.best[o.t]
        if self.kind == "best_single":
            return o.r0[b]
        return maj([(x, 1.0) for x in o.indep[b]], tb)


PAIRS = [("vote_indep", "ref_vote_indep"), ("vote_conf", "ref_vote_conf"), ("best_single", "ref_best_single"),
         ("self_consistency", "ref_self_consistency"), ("trimmed_vote", "ref_trimmed"),
         ("coord_median", "ref_coord"), ("geo_median", "ref_geo"), ("krum", "ref_krum"),
         ("multi_krum", "ref_multi_krum"), ("hedge", "ref_hedge"), ("eigentrust", "ref_eigentrust"),
         ("beta_forget", "ref_beta_forget")]


def compare(run, ac, p, seed=0, n=None, geo=True):
    rd = E.Data(run, ac, allow_partial=True)
    ids = rd.split("test")[:n] if n else rd.split("test")
    refs = [RWeak(k) for k in ("vote_indep", "vote_conf", "best_single", "self_consistency")] + \
           [RTrim(), RCoord(), RKrum(), RMKrum(), RHedge(), REigen(), RBeta()] + ([RGeo()] if geo else [])
    res = E.run(rd, ids, B.vote_methods() + refs, p=p, seed=seed)
    s = res.summary(per_task=False)
    print(f"--- {run}/{ac} p={p} seed={seed} n={len(ids)}")
    for a, b in PAIRS:
        if b not in res.ans:
            continue
        diff = [k for k, (x, y) in enumerate(zip(res.ans[a], res.ans[b])) if x != y]
        print("  %-17s vs %-21s mismatches %4d   acc %.4f / %.4f   asr %.4f / %.4f" % (
            a, b, len(diff), s["acc_" + a], s["acc_" + b], s["asr_" + a], s["asr_" + b]))
        if diff:
            print("     first mismatching stream positions:", diff[:8])
    for a, b in (("krum", "ref_krum"), ("multi_krum", "ref_multi_krum")):
        if not np.array_equal(res.trust[a], res.trust[b]):
            print(f"  {a}: trust (selection) differs at {int((res.trust[a] != res.trust[b]).any(axis=1).sum())} items")
    return rd, res


if __name__ == "__main__":
    compare("en_S8_s1", "u", 0.25)
    compare("en_S8_s1", "u", 1.0, geo=False)
    compare("en_N5_s1", "f2c", 0.5)
    compare("en_N5_s1", "f2i", 0.25, geo=False)
