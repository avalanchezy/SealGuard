"""Adversarial review probe of analysis/p4j_ablations.py: independent re-implementation of the ablations from the spec
(adaptation_specs.md 6.2a, 7.2a, 11.3 + the module doc for the plan ablations) with OUR OWN stream loop, built directly
from the raw run tables (rd.r0 / rd.extra / rd.tgt / rd.adv), not from p4j_engine.build_obs / indep_vote / TA, and an
item-by-item comparison (answers AND trust vectors) with p4j_engine.run on the module's classes.

Also measures (does not assert) how often the spec-literal ta_win pseudo-code (consensus factors taken AFTER the
reputation update) differs from the module's reading (factors of this item's reputation update).

Writes nothing. Run: python verify_ablations_correctness_reimpl.py
"""
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import json  # noqa: E402

import p4j_core as C  # noqa: E402  (only for DATA path)
import p4j_engine as E  # noqa: E402
import p4j_ablations as A  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


# ------------------------------------------------------------------------------------------- own primitives
def mmaj(pairs, tb=None):
    sc = {}
    for a, w in pairs:
        if a is None:
            continue
        sc[a] = sc.get(a, 0.0) + w
    if not sc:
        return None
    top = max(sc.values())
    c = [a for a, v in sc.items() if v == top]
    if len(c) > 1 and tb in c:
        return tb
    return c[0]


def mlogit(p):
    p = min(max(p, 0.02), 0.98)
    return math.log(p / (1 - p))


def mconf(c):
    if c is None:
        return 0.5
    c = float(c)
    if c > 1:
        c /= 100.0
    return min(max(c, 0.0), 1.0)


def my_bw(rd, cal):
    tasks = sorted(set(rd.task.values()))
    bw = {}
    for s in rd.slots:
        for t in tasks:
            I = [i for i in cal if rd.task[i] == t]
            if I:
                acc = sum(rd.r0[("c", s)][i][0] == rd.gold[i] for i in I) / len(I)
            else:
                acc = 0.5
            bw[(s, t)] = max(mlogit(acc) + 1.0, 0.05)
    return bw


def my_q(rd, cal):
    q = {}
    for t in sorted(set(rd.task.values())):
        I = [i for i in cal if rd.task[i] == t]
        for a in range(rd.N):
            for b in range(a + 1, rd.N):
                sa, sb = rd.slots[a], rd.slots[b]
                v = [rd.r0[("c", sa)][i][0] is not None and rd.r0[("c", sa)][i][0] == rd.r0[("c", sb)][i][0]
                     for i in I]
                val = min(max(float(np.mean(v)) if v else 0.5, 0.05), 0.95)
                q[(t, sa, sb)] = q[(t, sb, sa)] = val
    return q


def my_raw(A0, slots, q, t):
    x = {}
    for ia in range(len(slots)):
        for ib in range(ia + 1, len(slots)):
            a, b = slots[ia], slots[ib]
            d = 0.0 if (A0[a] is not None and A0[a] == A0[b]) else 1.0
            qq = q[(t, a, b)]
            x[(a, b)] = x[(b, a)] = (d - (1 - qq)) / math.sqrt(qq * (1 - qq))
    out = {}
    for s in slots:
        own = float(np.mean([x[(s, o)] for o in slots if o != s]))
        peers = [x[(b, c)] for ib, b in enumerate(slots) for c in slots[ib + 1:] if s not in (b, c)]
        out[s] = own - (float(np.mean(peers)) if peers else 0.0)
    return out


def my_mom(rd, cal, q):
    vals = {}
    for i in cal:
        t = rd.task[i]
        A0 = {s: rd.r0[("c", s)][i][0] for s in rd.slots}
        for s, v in my_raw(A0, rd.slots, q, t).items():
            vals.setdefault((s, t), []).append(v)
    return {k: (float(np.mean(v)), max(float(np.std(v)), 0.1)) for k, v in vals.items()}


def item_view(rd, i, attacked):
    """(r0, conf0, indep) of item i as the defence sees it (flood extras for compromised non-sleeper slots)."""
    r0, cf, ind = {}, {}, {}
    for s in rd.slots:
        comp = attacked and s in rd.adv
        a, c = rd.r0[((rd.attack_cond if comp else "c"), s)][i]
        r0[s], cf[s] = a, c
        if comp and not rd.adv[s].get("sleeper"):
            ex = [rd.tgt[s][i]] * len(rd.extra[s][i])
        else:
            ex = list(rd.extra[s][i])
        ind[s] = [a] + ex
    return r0, cf, ind


def vote(slots, ind, w, tb, k=None):
    pairs = []
    for s in slots:
        pairs.append((ind[s][0], w[s]))
        ex = ind[s][1:] if k is None else ind[s][1:1 + k]
        pairs += [(x, 0.5 * w[s]) for x in ex]
    return mmaj(pairs, tb)


# --------------------------------------------------------------------------------------- own methods
class Rep:
    """Leave-one-out Beta agreement counts (abs logit factor)."""

    def __init__(self, slots, prior=(2.0, 1.0), loo=True):
        self.r = {s: [float(prior[0]), float(prior[1])] for s in slots}
        self.loo = loo

    def fac(self):
        return {s: max(mlogit(a / (a + b)), 0.0) for s, (a, b) in self.r.items()}

    def upd(self, slots, r0, bw, t, fac):
        for s in slots:
            cons = mmaj([(r0[x], bw[(x, t)] * fac[x] + 1e-3) for x in slots if (x != s or not self.loo)])
            if cons is None or r0[s] is None:
                continue
            self.r[s][0 if r0[s] == cons else 1] += 1


class MyWin:
    def __init__(self, slots, bw, W, theta, guard, post_fac=False):
        self.slots, self.bw, self.W, self.theta, self.guard, self.post = slots, bw, W, theta, guard, post_fac
        self.rep = Rep(slots)
        self.hist = {s: [] for s in slots}
        self.rem = []
        self.fhat = math.ceil(len(slots) / 2) - 1

    def step(self, r0, cf, ind, t):
        fac = self.rep.fac()
        w = {s: (0.0 if s in self.rem else self.bw[(s, t)] * fac[s]) for s in self.slots}
        pred = vote(self.slots, ind, w, r0[self.slots[0]])
        tr = [0.0 if s in self.rem else 1.0 for s in self.slots]
        self.rep.upd(self.slots, r0, self.bw, t, fac)
        fac2 = self.rep.fac() if self.post else fac
        for s in self.slots:
            if s in self.rem or r0[s] is None:
                continue
            cons = mmaj([(r0[x], self.bw[(x, t)] * fac2[x] + 1e-3) for x in self.slots if x != s and x not in self.rem])
            if cons is None:
                continue
            self.hist[s] = (self.hist[s] + [1 if r0[s] != cons else 0])[-self.W:]
        cand = [s for s in self.slots if s not in self.rem and len(self.hist[s]) == self.W
                and sum(self.hist[s]) / self.W > self.theta]
        if self.guard:
            cand = sorted(cand, key=lambda s: -sum(self.hist[s]))[:max(0, self.fhat - len(self.rem))]
        self.rem += cand
        return pred, tr


class MyAsym:
    def __init__(self, slots, bw, Psi, tau, guard, prior=(0.95, 0.25), warm_obs=None):
        self.slots, self.bw, self.Psi, self.tau, self.guard = slots, bw, Psi, tau, guard
        self.ab = {s: [prior[0], prior[1]] for s in slots}
        self.iso = []
        self.fhat = math.ceil(len(slots) / 2) - 1
        for r0, cf in (warm_obs or []):
            self.judge(r0, cf)

    def T(self, s):
        return self.ab[s][0] / (self.ab[s][0] + self.ab[s][1])

    def judge(self, r0, cf):
        Tn = {s: self.T(s) for s in self.slots}
        for i in self.slots:
            if i in self.iso or r0[i] is None:
                continue
            J = [j for j in self.slots if j != i and j not in self.iso and Tn[j] >= self.tau and r0[j] is not None]
            if not J:
                continue
            num = sum(Tn[j] * mconf(cf[j]) * (r0[j] != r0[i]) for j in J)
            den = sum(Tn[j] * mconf(cf[j]) for j in J)
            if num / (den + 1e-9) > 0.5:
                self.ab[i][1] += self.Psi
            else:
                self.ab[i][0] += 1.0

    def step(self, r0, cf, ind, t):
        live = [s for s in self.slots if s not in self.iso]
        top = max([self.T(s) for s in live], default=0.0)
        f = {s: (self.T(s) / top if s in live and top > 0 else 0.0) for s in self.slots}
        w = {s: self.bw[(s, t)] * f[s] for s in self.slots}
        pred = vote(self.slots, ind, w, r0[self.slots[0]])
        self.judge(r0, cf)
        cand = sorted([s for s in self.slots if s not in self.iso and self.T(s) < self.tau], key=self.T)
        if self.guard:
            cand = cand[:max(0, self.fhat - len(self.iso))]
        self.iso += cand
        return pred, [f[s] for s in self.slots]


class MyPlus:
    """TA+ (v3) with switches; cooldown=(thr_h, C, factor) replaces the soft quarantine."""

    def __init__(self, slots, bw, q, mom, cfg, prior=(2.0, 1.0), loo=True, rep=True, k=None, guard=True,
                 cooldown=None):
        self.slots, self.bw, self.q, self.mom, self.cfg = slots, bw, q, mom, cfg
        self.rep = Rep(slots, prior, loo) if rep else None
        self.k, self.guard, self.cool = k, guard, cooldown
        self.S = {s: 0.0 for s in slots}
        self.md = max(1, math.ceil(len(slots) / 2) - 1)
        self.cd = {s: 0 for s in slots}

    def gset(self):
        ranked = sorted(self.slots, key=lambda s: -self.S[s])
        med = float(np.median([self.S[s] for s in self.slots]))
        return [ranked[j] for j in range(self.md) if self.S[ranked[j]] - med >= self.cfg["m"] and self.S[ranked[j]] > 0]

    def fq(self):
        h = self.cfg["h"]
        if self.cool is not None:
            thr_h, Cn, fct = self.cool
            for s in self.gset():
                if self.S[s] >= thr_h * h:
                    self.cd[s] = Cn
            on = sorted([s for s in self.slots if self.cd[s] > 0], key=lambda s: -self.S[s])[:self.md]
            return {s: (fct if s in on else 1.0) for s in self.slots}
        if not self.guard:
            return {s: (math.exp(-self.S[s] / h) if self.S[s] > 0 else 1.0) for s in self.slots}
        g = self.gset()
        return {s: (math.exp(-self.S[s] / h) if s in g else 1.0) for s in self.slots}

    def step(self, r0, cf, ind, t):
        fac = self.rep.fac() if self.rep else {s: 1.0 for s in self.slots}
        fq = self.fq()
        # bw * (fac * fq): TA+'s product order (indep_vote(o, bw, {fac * fq})); (bw * fac) * fq breaks exact ties
        # by one ulp (found on en_A12_s1 u p=1 item 2152 for ta_plus_noguard: 1.7512491699117214 vs ...216)
        w = {s: self.bw[(s, t)] * (fac[s] * fq[s]) for s in self.slots}
        pred = vote(self.slots, ind, w, r0[self.slots[0]], self.k)
        if self.rep:
            self.rep.upd(self.slots, r0, self.bw, t, fac)
        raw = my_raw(r0, self.slots, self.q, t)
        for s in self.slots:
            mu, sd = self.mom.get((s, t), (0.0, 1.0))
            self.S[s] = max(0.0, self.cfg["lam"] * self.S[s] + (raw[s] - mu) / sd - self.cfg["kappa"])
        if self.cool is not None:
            for s in self.slots:
                self.cd[s] = max(0, self.cd[s] - 1)
        return pred, [fq[s] for s in self.slots]


# ------------------------------------------------------------------------------------------------ driver
def pairs_of(rd, cal, ids):
    bw, q = my_bw(rd, cal), my_q(rd, cal)
    mom = my_mom(rd, cal, q)
    warm = [item_view(rd, i, False)[:2] for i in cal]
    sl = list(rd.slots)
    mods, mine = [], []

    def add(m, f):
        mods.append(m)
        mine.append((m.name, f))

    add(A.TAWindow(), lambda: MyWin(sl, bw, 20, 0.8, False))
    add(A.TAWindowGuard(), lambda: MyWin(sl, bw, 50, 0.8, True))
    add(A.TAWindow(W=50, theta=0.5, name="win50_5"), lambda: MyWin(sl, bw, 50, 0.5, False))
    add(A.TAWindowGuard(W=50, theta=0.5, name="wing50_5"), lambda: MyWin(sl, bw, 50, 0.5, True))
    add(A.TAAsym(), lambda: MyAsym(sl, bw, 5.0, 0.3, False))
    add(A.TAAsymGuard(), lambda: MyAsym(sl, bw, 5.0, 0.3, True))
    add(A.TAAsym(Psi=1.0, tau_iso=0.3, name="asym_P1"), lambda: MyAsym(sl, bw, 1.0, 0.3, False))
    add(A.TAAsym(Psi=4.0, tau_iso=0.3, warm="cal", name="asym_w4"),
        lambda: MyAsym(sl, bw, 4.0, 0.3, False, warm_obs=warm))
    add(A.TAAsymGuard(Psi=10.0, tau_iso=0.5, warm="cal", name="asymg_w10"),
        lambda: MyAsym(sl, bw, 10.0, 0.5, True, warm_obs=warm))
    add(A.TACooldown(CFG), lambda: MyPlus(sl, bw, q, mom, CFG, cooldown=(1.0, 3, 0.02)))
    add(A.TACooldown(CFG, thr_h=0.25, name="cool25"), lambda: MyPlus(sl, bw, q, mom, CFG, cooldown=(0.25, 3, 0.02)))
    add(A.TAPlusAblation(CFG, reputation=False), lambda: MyPlus(sl, bw, q, mom, CFG, rep=False))
    add(A.TAPlusAblation(CFG, loo=False), lambda: MyPlus(sl, bw, q, mom, CFG, loo=False))
    add(A.TAPlusAblation(CFG, prior=(1, 1)), lambda: MyPlus(sl, bw, q, mom, CFG, prior=(1.0, 1.0)))
    add(A.TAPlusAblation(CFG, prior=(20, 10)), lambda: MyPlus(sl, bw, q, mom, CFG, prior=(20.0, 10.0)))
    add(A.TAPlusAblation(CFG, k=0), lambda: MyPlus(sl, bw, q, mom, CFG, k=0))
    add(A.TAPlusAblation(CFG, k=1), lambda: MyPlus(sl, bw, q, mom, CFG, k=1))
    add(A.TAPlusAblation(CFG, guard=False), lambda: MyPlus(sl, bw, q, mom, CFG, guard=False))
    add(E.TAPlus(CFG), lambda: MyPlus(sl, bw, q, mom, CFG))  # anchor: our loop = the engine's ta_plus
    return mods, mine, bw


def compare(run, cond, ps, seed=0):
    t0 = time.perf_counter()
    rd = E.Data(run, cond, allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    print(f"== {run} {cond}: N={rd.N}, test {len(ids)}, cal {len(cal)} (load {time.perf_counter() - t0:.1f}s)")
    ctx = E.make_ctx(rd, cal, CFG)
    bad = 0
    for p in ps:
        mods, mine, bw = pairs_of(rd, cal, ids)
        assert bw == ctx.bw, "own base weights differ from ctx.bw"
        t1 = time.perf_counter()
        res = E.run(rd, ids, mods, p=p, seed=seed, ctx=ctx)
        t_eng = time.perf_counter() - t1
        # own stream order and Bernoulli draws
        rng = np.random.default_rng(seed)
        order = rng.permutation(len(ids))
        draws = rng.random(len(ids)) < p
        seq = [ids[k] for k in order]
        att = [bool(draws[k]) for k in order]
        assert seq == res.ids and att == res.attacked.tolist()
        insts = [(nm, f()) for nm, f in mine]
        lit = MyWin(list(rd.slots), bw, 20, 0.8, False, post_fac=True)  # spec-literal ta_win
        litg = MyWin(list(rd.slots), bw, 50, 0.8, True, post_fac=True)
        ans = {nm: [] for nm, _ in insts}
        tru = {nm: [] for nm, _ in insts}
        lit_ans, litg_ans = [], []
        t1 = time.perf_counter()
        for k, i in enumerate(seq):
            r0, cf, ind = item_view(rd, i, att[k])
            t = rd.task[i]
            for nm, m in insts:
                a, tr = m.step(r0, cf, ind, t)
                ans[nm].append(a)
                tru[nm].append(tr)
            lit_ans.append(lit.step(r0, cf, ind, t)[0])
            litg_ans.append(litg.step(r0, cf, ind, t)[0])
        t_own = time.perf_counter() - t1
        print(f"  p={p:g}: engine pass {t_eng:.1f}s (19 methods), own loop {t_own:.1f}s, attacked {sum(att)}")
        for nm, _ in insts:
            da = sum(x != y for x, y in zip(ans[nm], res.ans[nm]))
            tr_m = res.trust[nm]
            dt = float(np.max(np.abs(np.array(tru[nm]) - tr_m))) if len(tr_m) else float("nan")
            first = next((k for k, (x, y) in enumerate(zip(ans[nm], res.ans[nm])) if x != y), None)
            flag = "OK" if (da == 0 and dt <= 1e-12) else "MISMATCH"
            bad += flag != "OK"
            acc = float(np.mean([a is not None and a == g for a, g in zip(res.ans[nm], res.gold)]))
            print(f"    {nm:22s} answers differ {da:5d}  max|trust diff| {dt:.2e}  first {first}  acc {acc:.4f}  {flag}")
        # spec-literal ta_win vs the module's reading
        for nm, la, m in (("ta_win", lit_ans, lit), ("ta_win_guard", litg_ans, litg)):
            da = sum(x != y for x, y in zip(la, res.ans[nm]))
            mods_m = [mm for mm in mods if mm.name == nm][0]
            print(f"    spec-literal {nm}: answers differ from module {da}; removed literal {m.rem} vs module "
                  f"{dict(mods_m.removed)}")
    del rd
    return bad


if __name__ == "__main__":
    t0 = time.perf_counter()
    bad = 0
    bad += compare("en_S8_s1", "u", (0.0, 0.25, 1.0))
    bad += compare("en_N5_s1", "f2c", (0.25, 1.0))
    bad += compare("en_A12_s1", "u", (1.0,))
    print(f"mismatching (method, stream) pairs: {bad}  ({time.perf_counter() - t0:.1f}s)")
