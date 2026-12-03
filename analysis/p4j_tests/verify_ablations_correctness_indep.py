"""Adversarial correctness probe of analysis/p4j_ablations.py: an independent re-implementation of ta_win_guard,
ta_cooldown and ta_asym_guard (and ta_win / ta_plus_k1 / ta_plus_noloo) written from the spec text, with its own stream
order, its own observations (read from the raw run tables rd.r0 / rd.extra / rd.tgt / rd.adv), its own base weights,
pairwise agreement, clean CUSUM moments, Beta / CUSUM / window / jury state and its own weighted plurality; nothing is
taken from p4j_engine / p4j_ablations except the Data loader. Item-by-item comparison of answers AND trust vectors with
p4j_engine.run on the module's classes.

Streams: mp_S8_s1 (u) test (MMLU-Pro, K = 10, ~10% None answers for two slots), p in {.25, 1}, seed 3;
en_N5_s1 (f2c) test (N = 5, two colluding compromised slots), p in {.5, 1}, seed 7.
Also: fit() reset (the same instances run twice), outputs unchanged when test gold is scrambled.
Read-only: writes nothing. Run: python verify_ablations_correctness_indep.py
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import p4j_ablations as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


# --------------------------------------------------------------------------------------------- own primitives
def plural(pairs, tb):
    tot, order = {}, []
    for a, w in pairs:
        if a is None:
            continue
        if a not in tot:
            tot[a] = 0.0
            order.append(a)
        tot[a] += w
    if not tot:
        return None
    best = max(tot.values())
    win = [a for a in order if tot[a] == best]
    return tb if (len(win) > 1 and tb in win) else win[0]


def lg(p):
    p = min(max(p, 0.02), 0.98)
    return math.log(p / (1 - p))


def cf(c):
    if c is None:
        return 0.5
    c = float(c)
    c = c / 100.0 if c > 1 else c
    return min(1.0, max(0.0, c))


class Tables:
    def __init__(self, rd, cal):
        sl = list(rd.slots)
        tasks = sorted({rd.task[i] for i in rd.ids})
        self.bw, self.q, self.mom = {}, {}, {}
        for t in tasks:
            I = [i for i in cal if rd.task[i] == t]
            for s in sl:
                acc = np.mean([rd.r0[("c", s)][i][0] == rd.gold[i] for i in I]) if I else 0.5
                self.bw[(s, t)] = max(lg(acc) + 1.0, 0.05)
            for a in range(len(sl)):
                for b in range(a + 1, len(sl)):
                    v = [rd.r0[("c", sl[a])][i][0] is not None and rd.r0[("c", sl[a])][i][0] == rd.r0[("c", sl[b])][i][0]
                         for i in I]
                    qq = min(max(float(np.mean(v)) if v else 0.5, 0.05), 0.95)
                    self.q[(t, sl[a], sl[b])] = self.q[(t, sl[b], sl[a])] = qq
        vals = {}
        for i in cal:
            t = rd.task[i]
            A0 = {s: rd.r0[("c", s)][i][0] for s in sl}
            for s, v in self.raw(A0, sl, t).items():
                vals.setdefault((s, t), []).append(v)
        self.mom = {k: (float(np.mean(v)), max(float(np.std(v)), 0.1)) for k, v in vals.items()}

    def raw(self, A0, sl, t):
        x = {}
        for a in range(len(sl)):
            for b in range(a + 1, len(sl)):
                d = 0.0 if (A0[sl[a]] is not None and A0[sl[a]] == A0[sl[b]]) else 1.0
                qq = self.q[(t, sl[a], sl[b])]
                x[(sl[a], sl[b])] = x[(sl[b], sl[a])] = (d - (1 - qq)) / math.sqrt(qq * (1 - qq))
        out = {}
        for s in sl:
            own = float(np.mean([x[(s, o)] for o in sl if o != s]))
            peers = [x[(sl[a], sl[b])] for a in range(len(sl)) for b in range(a + 1, len(sl)) if s not in (sl[a], sl[b])]
            out[s] = own - (float(np.mean(peers)) if peers else 0.0)
        return out


def view(rd, i, att):
    r0, c0, ind = {}, {}, {}
    for s in rd.slots:
        bad = att and s in rd.adv
        a, c = rd.r0[(rd.attack_cond if bad else "c", s)][i]
        r0[s], c0[s] = a, c
        ex = [rd.tgt[s][i]] * len(rd.extra[s][i]) if (bad and not rd.adv[s].get("sleeper")) else list(rd.extra[s][i])
        ind[s] = [a] + ex
    return r0, c0, ind


def iv(sl, ind, w, tb, k=None):
    pairs = []
    for s in sl:
        e = ind[s][1:] if k is None else ind[s][1:1 + k]
        pairs.append((ind[s][0], w[s]))
        pairs.extend((x, w[s] / 2) for x in e)
    return plural(pairs, tb)


class Rep:
    def __init__(self, sl, prior=(2.0, 1.0)):
        self.ab = {s: [prior[0], prior[1]] for s in sl}

    def fac(self):
        return {s: max(lg(a / (a + b)), 0.0) for s, (a, b) in self.ab.items()}

    def upd(self, sl, r0, bw, t, fac, loo=True):
        for s in sl:
            others = [x for x in sl if x != s] if loo else sl
            c = plural([(r0[x], bw[(x, t)] * fac[x] + 1e-3) for x in others], None)
            if c is not None and r0[s] is not None:
                self.ab[s][0 if r0[s] == c else 1] += 1


# --------------------------------------------------------------------------------------------- own methods
class MyWin:
    def __init__(self, tb_, sl, W, theta, guard):
        self.T, self.sl, self.W, self.th, self.g = tb_, sl, W, theta, guard
        self.rep = Rep(sl)
        self.flags = {s: [] for s in sl}
        self.out = []
        self.fh = max(0, math.ceil(len(sl) / 2) - 1)

    def step(self, r0, c0, ind, t):
        fac = self.rep.fac()
        w = {s: self.T.bw[(s, t)] * fac[s] * (0.0 if s in self.out else 1.0) for s in self.sl}
        ans = iv(self.sl, ind, w, r0[self.sl[0]])
        tr = [0.0 if s in self.out else 1.0 for s in self.sl]
        self.rep.upd(self.sl, r0, self.T.bw, t, fac)
        for s in self.sl:
            if s in self.out or r0[s] is None:
                continue
            c = plural([(r0[x], self.T.bw[(x, t)] * fac[x] + 1e-3) for x in self.sl if x != s and x not in self.out],
                       None)
            if c is None:
                continue
            self.flags[s] = (self.flags[s] + [1 if r0[s] != c else 0])[-self.W:]
        over = [s for s in self.sl if s not in self.out and len(self.flags[s]) == self.W
                and sum(self.flags[s]) / self.W > self.th + 1e-12]
        if self.g:
            over = sorted(over, key=lambda s: -sum(self.flags[s]))[:max(0, self.fh - len(self.out))]
        self.out += over
        return ans, tr


class MyPlus:
    """TA+ (v3) with optional cooldown (thr_h, C, factor), k extras, LOO switch."""

    def __init__(self, tb_, sl, cfg, cool=None, k=None, loo=True):
        self.T, self.sl, self.cfg, self.cool, self.k, self.loo = tb_, sl, cfg, cool, k, loo
        self.rep = Rep(sl)
        self.S = {s: 0.0 for s in sl}
        self.md = max(1, math.ceil(len(sl) / 2) - 1)
        self.cd = {s: 0 for s in sl}

    def gset(self):
        rk = sorted(self.sl, key=lambda s: -self.S[s])
        med = float(np.median([self.S[s] for s in self.sl]))
        return [rk[j] for j in range(self.md) if self.S[rk[j]] - med >= self.cfg["m"] and self.S[rk[j]] > 0]

    def step(self, r0, c0, ind, t):
        fac = self.rep.fac()
        if self.cool is None:
            g = self.gset()
            q = {s: (math.exp(-self.S[s] / self.cfg["h"]) if s in g else 1.0) for s in self.sl}
        else:
            thr_h, Cn, f = self.cool
            for s in self.gset():
                if self.S[s] >= thr_h * self.cfg["h"]:
                    self.cd[s] = Cn
            on = sorted([s for s in self.sl if self.cd[s] > 0], key=lambda s: -self.S[s])[:self.md]
            q = {s: (f if s in on else 1.0) for s in self.sl}
        w = {s: self.T.bw[(s, t)] * fac[s] * q[s] for s in self.sl}
        ans = iv(self.sl, ind, w, r0[self.sl[0]], self.k)
        self.rep.upd(self.sl, r0, self.T.bw, t, fac, self.loo)
        raw = self.T.raw(r0, self.sl, t)
        for s in self.sl:
            mu, sd = self.T.mom.get((s, t), (0.0, 1.0))
            self.S[s] = max(0.0, self.cfg["lam"] * self.S[s] + (raw[s] - mu) / sd - self.cfg["kappa"])
        if self.cool is not None:
            for s in self.sl:
                self.cd[s] = max(0, self.cd[s] - 1)
        return ans, [q[s] for s in self.sl]


class MyAsym:
    def __init__(self, tb_, sl, Psi, tau, guard):
        self.T, self.sl, self.Psi, self.tau, self.g = tb_, sl, Psi, tau, guard
        self.ab = {s: [0.95, 0.25] for s in sl}
        self.iso = []
        self.fh = max(0, math.ceil(len(sl) / 2) - 1)

    def tt(self, s):
        return self.ab[s][0] / sum(self.ab[s])

    def step(self, r0, c0, ind, t):
        live = [s for s in self.sl if s not in self.iso]
        top = max([self.tt(s) for s in live]) if live else 0.0
        f = {s: (self.tt(s) / top if (s in live and top > 0) else 0.0) for s in self.sl}
        ans = iv(self.sl, ind, {s: self.T.bw[(s, t)] * f[s] for s in self.sl}, r0[self.sl[0]])
        T0 = {s: self.tt(s) for s in self.sl}
        for i in self.sl:
            if i in self.iso or r0[i] is None:
                continue
            J = [j for j in self.sl if j != i and j not in self.iso and T0[j] >= self.tau and r0[j] is not None]
            if not J:
                continue
            num = sum(T0[j] * cf(c0[j]) * (r0[j] != r0[i]) for j in J)
            den = sum(T0[j] * cf(c0[j]) for j in J)
            if num / (den + 1e-9) > 0.5:
                self.ab[i][1] += self.Psi
            else:
                self.ab[i][0] += 1.0
        low = [s for s in self.sl if s not in self.iso and self.tt(s) < self.tau]
        low = sorted(low, key=self.tt)
        if self.g:
            low = low[:max(0, self.fh - len(self.iso))]
        self.iso += low
        return ans, [f[s] for s in self.sl]


# --------------------------------------------------------------------------------------------- comparison
def pairs(tb_, sl):
    return [
        (A.TAWindowGuard(W=50, theta=0.65), lambda: MyWin(tb_, sl, 50, 0.65, True)),
        (A.TAWindow(W=20, theta=0.5, name="win20_5"), lambda: MyWin(tb_, sl, 20, 0.5, False)),
        (A.TACooldown(CFG, thr_h=0.5), lambda: MyPlus(tb_, sl, CFG, cool=(0.5, 3, 0.02))),
        (A.TACooldown(CFG, thr_h=0.25, C=5, name="cool25_c5"), lambda: MyPlus(tb_, sl, CFG, cool=(0.25, 5, 0.02))),
        (A.TAAsymGuard(Psi=2.0, tau_iso=0.5), lambda: MyAsym(tb_, sl, 2.0, 0.5, True)),
        (A.TAAsym(Psi=10.0, tau_iso=0.3), lambda: MyAsym(tb_, sl, 10.0, 0.3, False)),
        (A.TAPlusAblation(CFG, k=1), lambda: MyPlus(tb_, sl, CFG, k=1)),
        (A.TAPlusAblation(CFG, loo=False), lambda: MyPlus(tb_, sl, CFG, loo=False)),
    ]


def compare(run, cond, ps, seed):
    t0 = time.perf_counter()
    rd = E.Data(run, cond, allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    tb_ = Tables(rd, cal)
    ctx = E.make_ctx(rd, cal, CFG)
    assert tb_.bw == ctx.bw and tb_.q == ctx.q and tb_.mom == ctx.mom_fn("mean"), "own tables differ"
    n_none = sum(rd.r0[("c", s)][i][0] is None for s in rd.slots for i in ids)
    print(f"== {run} {cond}: N={rd.N}, K={sorted({rd.K(i) for i in ids}, key=str)}, test {len(ids)}, "
          f"None r0 (clean, test) {n_none}  ({time.perf_counter() - t0:.1f}s)")
    bad = 0
    sl = list(rd.slots)
    for p in ps:
        prs = pairs(tb_, sl)
        mods = [m for m, _ in prs]
        res = E.run(rd, ids, mods, p=p, seed=seed, ctx=ctx)
        res2 = E.run(rd, ids, mods, p=p, seed=seed, ctx=ctx)  # same instances again: fit() must reset
        rng = np.random.default_rng(seed)
        order = rng.permutation(len(ids))
        dr = rng.random(len(ids)) < p
        seq = [ids[k] for k in order]
        att = [bool(dr[k]) for k in order]
        assert seq == res.ids and att == res.attacked.tolist()
        own = [(m.name, f()) for m, f in prs]
        oa = {nm: [] for nm, _ in own}
        ot = {nm: [] for nm, _ in own}
        for k, i in enumerate(seq):
            r0, c0, ind = view(rd, i, att[k])
            for nm, m in own:
                a, tr = m.step(r0, c0, ind, rd.task[i])
                oa[nm].append(a)
                ot[nm].append(tr)
        print(f"  p={p:g} seed={seed}: attacked {sum(att)}")
        for nm, m in own:
            d = sum(x != y for x, y in zip(oa[nm], res.ans[nm]))
            dt = float(np.max(np.abs(np.array(ot[nm]) - res.trust[nm])))
            same2 = res2.ans[nm] == res.ans[nm] and np.array_equal(res2.trust[nm], res.trust[nm])
            hit = np.mean(res.hit(nm)[res.attacked]) if res.attacked.any() else float("nan")
            nN = sum(a is None for a in res.ans[nm])
            ok = d == 0 and dt <= 1e-12 and same2
            bad += not ok
            extra = getattr(m, "out", None) or getattr(m, "iso", None)
            print("    %-16s diff %4d  max|dtrust| %.1e  refit-identical %s  acc %.4f asr %.4f  None-preds %d  %s %s" % (
                nm, d, dt, same2, res.ok(nm).mean(), hit, nN, "OK" if ok else "MISMATCH", extra or ""))
    del rd
    return bad


if __name__ == "__main__":
    t0 = time.perf_counter()
    b = compare("mp_S8_s1", "u", (0.25, 1.0), 3)
    b += compare("en_N5_s1", "f2c", (0.5, 1.0), 7)
    print(f"mismatching (method, stream) pairs: {b}  ({time.perf_counter() - t0:.1f}s)")
