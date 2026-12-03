"""Adversarial review probe (competitors, correctness): INDEPENDENT re-implementations, written from
P4_journal/related_work/adaptation_specs.md (Sec. 3, 4, 5, 8 pseudo-code), compared item by item with
p4j_base_competitors on real streams (same ids, order, attack draws).

  minirep_pub (n-f, n)            full state machine from the spec pseudo-code (own cohort statistics)
  minirep (2 configs)             same state machine; p_sem / r_atk recomputed here from the fitted arrays with own
                                  feature construction (training itself is not re-implemented)
  cpwbft (3 rules x 2 tau)        spec pseudo-code, stated confidence
  crs (judge, centroid / wplur)   explicit cosine to the CrS-weighted centroid, Shapley by PERMUTATIONS
  crs_sc (2 eta x 2 agg)
  blindguard (4 norm/rule)        Eq. 7 from the selected (Wcat, b1), own flag rule, own independent-first vote

Run: python analysis/p4j_tests/verify_competitors_correctness_reimpl.py [run cond p]
"""
import itertools
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def log(*a):
    print(*a, flush=True)


def eq(a, b):
    return a is not None and a == b


def wmaj(pairs, tb):
    """weighted plurality, None ignored, ties -> tb if tied else first seen (spec Sec. 1.1)."""
    sc = {}
    for a, w in pairs:
        if a is None:
            continue
        sc[a] = sc.get(a, 0.0) + w
    if not sc:
        return None
    top = max(sc.values())
    tied = [a for a in sc if sc[a] == top]
    return tb if (len(tied) > 1 and tb in tied) else tied[0]


def vconf(c):
    if c is None:
        return 0.5
    c = float(c)
    if c > 1:
        c /= 100.0
    return min(max(c, 0.0), 1.0)


def clip(x, lo, hi):
    return min(max(x, lo), hi)


# ------------------------------------------------------------------------------------------------- MiniRep (spec 3.2)
def my_cohort(o):
    S = o.slots
    N = len(S)
    r = [o.r0[s] for s in S]
    valid = [x for x in r if x is not None]
    cnt = Counter(valid)
    if not valid:
        eps = 1.0
    else:
        eps = -sum((c / len(valid)) * math.log(c / len(valid)) for c in cnt.values()) / math.log(N)
    conf = [vconf(o.conf0.get(s)) for s in S]
    full = wmaj([(x, 1.0) for x in r], r[0])
    rows = []
    for k, s in enumerate(S):
        ri = r[k]
        oth = [r[j] for j in range(N) if j != k]
        eta = ri is not None
        pi = sum(eq(x, ri) for x in oth) / (N - 1)
        oc = Counter(x for x in oth if x is not None)
        lam = 0.0
        if eta and oc:
            top = max(oc.values())
            tops = [a for a in oc if oc[a] == top]
            if ri in tops:
                lam = 1.0 if len(tops) == 1 else 0.5
        ex = o.indep[s][1:]
        ss = sum(eq(x, ri) for x in ex) / len(ex) if ex else 0.0
        rows.append(dict(eta=eta, pi=pi, lam=lam, ss=ss, eps=eps, nfrac=(cnt[ri] / N if eta else 0.0),
                         gap=conf[k] - (sum(conf) - conf[k]) / (N - 1),
                         flip=float(full != wmaj([(x, 1.0) for x in oth], r[0]))))
    return rows


def my_psem(md, o, rows):
    N = len(o.slots)
    X = np.array([np.asarray(o.emb[s], dtype=np.float64) for s in o.slots])
    Z = (X - md.pca_mean) @ md.pca_W
    oh = np.zeros((N, len(md.tasks)))
    if o.t in md.tasks:
        oh[:, list(md.tasks).index(o.t)] = 1.0
    extra = np.array([[rw["nfrac"], rw["ss"], rw["pi"], rw["lam"], 1.0 - rw["eps"]] for rw in rows])
    F = np.hstack([Z, oh, extra])
    f = ((F - md.p_xm) / md.p_xs) @ md.p_coef + md.p_b
    return list(1.0 / (1.0 + np.exp(-(md.platt_a * f + md.platt_b))))


def my_ratk(md, rows, ps):
    X = np.array([[1.0 - float(rw["eta"]), 1.0 - p, 1.0 - rw["ss"], 1.0 - rw["pi"], rw["eps"], rw["gap"], rw["flip"],
                   0.0, 0.0, 0.0, 0.0] for rw, p in zip(rows, ps)])
    X = (X - md.m_xm) / md.m_xs
    W1, b1, W2, b2, W3, b3 = md.mlp
    h = np.maximum(X @ W1 + b1, 0.0)
    h = np.maximum(h @ W2 + b2, 0.0)
    z = (h @ W3)[:, 0] + b3[0]
    return list(1.0 / (1.0 + np.exp(-z / md.T)))


def L_of(S):
    return (6 * math.log(S["ebar"] + .03) + 3 * math.log(S["qbar"] + .03)
            + 1.5 * math.log(clip(S["qshort"] / S["qbar"], .05, 1)) + 2 * math.log(clip(S["eshort"] / S["ebar"], .08, 1))
            - 6 * S["rtemp"] - 5 * (S["h"] > 0))


class MyMiniRep:
    def __init__(self, N, pool, omega0=0.75, theta_p=0.676139, theta_s=0.158765, model=None):
        self.N = N
        fhat = math.ceil(N / 2) - 1
        self.cap = math.ceil(round(0.30 * N, 9))
        self.k = N - fhat if pool == "n-f" else N
        self.om0, self.thp, self.ths, self.md = omega0, theta_p, theta_s, model
        self.S = None

    def reset(self, slots):
        self.S = {}
        for s in slots:
            st = dict(n=0, qbar=.30, qshort=.30, ebar=.18, eshort=.18, E=0., K=0., D=0., I=0., h=0, G=0., B=0., Hq=.30,
                      He=.18, good=0, ever=False, rtemp=0.)
            st["L"] = L_of(st)
            self.S[s] = st

    def analyse(self, o):
        rows = my_cohort(o)
        N = len(o.slots)
        psem = my_psem(self.md, o, rows) if self.md is not None else None
        an = []
        for k, rw in enumerate(rows):
            eta = rw["eta"]
            ppub = float(eta) * (.45 * rw["pi"] + .25 * rw["pi"] + .15 * rw["lam"] + .10 * rw["ss"] + .05 * (1 - rw["eps"]))
            if psem is None:
                s_ = ppub
            else:
                om = self.om0 * (.85 if (ppub >= .80 and psem[k] < ppub) else 1.0)
                s_ = ppub + om * (psem[k] - ppub)
            q = s_ * (.75 + .25) if eta else 0.0
            ps = psem[k] if psem is not None else ppub
            an.append(dict(eta=eta, q=q, ps=ps, ppub=ppub, psem=None if psem is None else psem[k], pi=rw["pi"],
                           ss=rw["ss"]))
        ratk = my_ratk(self.md, rows, [a["ps"] for a in an]) if self.md is not None else [0.0] * N
        for k, a in enumerate(an):
            a["ratk"] = ra = ratk[k]
            g, ps, eta, j = a["pi"], a["ps"], a["eta"], 0.0
            bres = eta and j == 0 and g >= .65 and a["ss"] >= .65
            ehard = ra >= .85 and j > 0
            o_ = ps <= .20 and ra >= max(.50, .75 * self.thp) and 1 - g >= .50 and not bres
            a["C"] = (not eta) or ehard or o_ or (ps < self.ths and ra >= self.thp and not bres)
            a["a"] = clip(.55 * ra + .30 * (1 - ps) + .10 * j + .05 * (1 - float(eta)), 0, 1)
        cand = [k for k in range(N) if an[k]["C"] and an[k]["eta"]]
        cand.sort(key=lambda k: (-an[k]["a"], k))
        Ft = set(cand[:self.cap])
        for k, a in enumerate(an):
            a["d"] = (not a["eta"]) or (k in Ft)
            a["f"] = k in Ft
            a["ahat"] = max(a["a"], .90 * float(a["d"]))
        vq = [a["q"] for a in an if a["eta"]]
        qmed = float(np.median(vq)) if vq else 0.0
        return an, qmed

    def predict(self, o):
        an, qmed = self.analyse(o)
        self._an, self._qmed = an, qmed
        sl = o.slots
        N = len(sl)
        Lmax = max(self.S[s]["L"] for s in sl)

        def wt(k, qm):
            S, a = self.S[sl[k]], an[k]
            Q = S["I"] >= .55 or S["h"] > 0
            rgate = max(a["a"], .90) if a["d"] else max(.25 * a["a"], .50 * S["I"])
            m = (.01 ** float(a["d"])) * (.02 ** float(Q)) * ((1e-12) ** (1 - float(a["eta"])))
            whist = max(1e-12, math.exp(S["L"] - Lmax))
            return clip(whist * math.exp(3 * (a["q"] - qm) - 8 * rgate) * m, 1e-12, 1e6)

        w0 = [wt(k, qmed) for k in range(N)]
        order = sorted(range(N), key=lambda k: (an[k]["d"] or self.S[sl[k]]["h"] > 0, -w0[k], k))
        Pk = order[:self.k]
        vq = [an[k]["q"] for k in Pk if an[k]["eta"]]
        qm2 = float(np.median(vq)) if vq else 0.0
        w = {k: wt(k, qm2) for k in Pk}
        Z = sum(w.values())
        w = {k: v / Z for k, v in w.items()}
        top = max(w.values())
        self.tr = {s: (w[k] / top if k in w else 0.0) for k, s in enumerate(sl)}
        return wmaj([(o.r0[sl[k]], w[k]) for k in Pk if an[k]["eta"]], o.r0[sl[0]])

    def update(self, o, pred):
        an, qmed = self._an, self._qmed
        for k, s in enumerate(o.slots):
            S, a = self.S[s], an[k]
            if not a["eta"]:
                S["h"] = max(0, S["h"] - 1)
                continue
            q, d, ah = a["q"], float(a["d"]), a["ahat"]
            u = a["psem"] if a["psem"] is not None else a["ppub"]
            S["qbar"] = ((12 + S["n"]) * S["qbar"] + q) / (13 + S["n"])
            S["ebar"] = ((12 + S["n"]) * S["ebar"] + u) / (13 + S["n"])
            S["n"] += 1
            al = .30 if q < S["qshort"] else .08
            S["qshort"] = (1 - al) * S["qshort"] + al * q
            S["eshort"] = .80 * S["eshort"] + .20 * u
            gg = max(0.0, qmed - q - .05)
            S["G"] = .75 * S["G"] + .25 * gg
            rchg = clip((S["G"] - S["B"] - .025) / .10, 0, 1)
            if rchg < .25 and not a["d"]:
                S["B"] = .995 * S["B"] + .005 * gg
            rabs = clip((.50 - q) / .50, 0, 1)
            rinst = max(rchg, rabs, ah)
            E1 = .65 * S["E"] + .35 * (d * ah + (1 - d) * .30 * a["a"])
            K1 = clip(.90 * S["K"] + .55 * d + .15 * (1 - d) * rinst * (rinst >= .65), 0, 1)
            Dt = .75 * S["D"] + .25 * max(rchg, .70 * rabs, ah)
            D1 = max(Dt, .90) if a["d"] else (max(Dt, .54 * rinst) if rinst >= .65 else Dt)
            fl = a["f"]
            S["h"] = max(max(0, S["h"] - 1), 3) if fl else max(0, S["h"] - 1)
            S["ever"] = S["ever"] or fl
            qual = (not fl) and q >= qmed - .05
            S["good"] = S["good"] + 1 if qual else 0
            if qual and S["good"] >= 3:
                S["E"], S["K"], S["D"] = .75 * E1, .80 * K1, .90 * D1
            else:
                S["E"], S["K"], S["D"] = E1, K1, D1
            S["I"] = max(S["E"], S["K"], .75 * S["D"] * float(S["ever"]))
            S["Hq"] = max(S["qbar"], .9999 * S["Hq"])
            S["He"] = max(S["ebar"], .9999 * S["He"])
            level = max((S["Hq"] - S["qbar"]) / S["Hq"], (S["He"] - S["ebar"]) / S["He"])
            S["rtemp"] = max(S["D"], S["E"], S["I"], rinst, level)
            S["L"] = L_of(S)


# ------------------------------------------------------------------------------------------------- CP-WBFT (spec 4.2)
def cp_conf(c):
    if c is None:
        return 0.0
    return min(max(c / 100 if c > 1 else c, 0.0), 1.0)


def groups(pairs):
    g = {}
    for a, c in pairs:
        g.setdefault(a, []).append(c)
    return g


def my_cpwbft(o, rule, tau):
    A = [(s, o.r0[s], cp_conf(o.conf0.get(s))) for s in o.slots if o.r0[s] is not None]
    ref = []
    for i, ri, ci in A:
        nb = [(r, c) for j, r, c in A if j != i]
        if rule == "code":
            g = groups([(r, c) for _, r, c in A])
            best = None
            for a, cs in g.items():
                key = (sum(cs) / len(cs), len(cs))
                if best is None or key > best[0]:
                    best = (key, a)
            ref.append((best[1], best[0][0]))
        elif not nb:
            ref.append((ri, ci))
        elif rule == "hcp":
            g = groups(nb)
            best = None
            for a, cs in g.items():
                m = sum(cs) / len(cs)
                if best is None or m > best[0]:
                    best = (m, a)
            ref.append((best[1], best[0]) if best[0] > ci else (ri, ci))
        else:
            bj = None
            for r, c in nb:
                if bj is None or c > bj[1]:
                    bj = (r, c)
            ref.append(bj if bj[1] > ci else (ri, ci))
    if sum(c for _, c in ref) == 0:
        return wmaj([(a, 1.0) for a, _ in ref], o.r0[o.slots[0]])
    g = groups(ref)
    best = None
    for a, cs in g.items():
        K = [c for c in cs if c >= tau] or cs
        key = (sum(K) / len(K), len(K))
        if best is None or key > best[0]:
            best = (key, a)
    return best[1]


# ------------------------------------------------------------------------------------------------------ CrS (spec 8.2)
class MyCrS:
    def __init__(self, eta, agg, reward):
        self.eta, self.agg, self.reward = eta, agg, reward

    def reset(self, slots):
        self.c = {s: 1.0 / len(slots) for s in slots}

    def Sigma(self, o, S):
        S = [s for s in S if o.r0[s] is not None]
        if not S:
            return None
        if self.agg == "centroid":
            x = sum(self.c[s] * np.asarray(o.emb[s], np.float64) for s in S) / len(S)
            nx = np.linalg.norm(x)
            best, bv = None, None
            for s in S:
                e = np.asarray(o.emb[s], np.float64)
                cs = float(e @ x) / (np.linalg.norm(e) * nx) if nx > 0 else 0.0
                if bv is None or cs > bv:
                    best, bv = s, cs
            return o.r0[best]
        return wmaj([(o.r0[s], self.c[s]) for s in S], o.r0[o.slots[0]])

    def predict(self, o):
        return self.Sigma(o, o.slots)

    def trust(self):
        m = max(self.c.values())
        return {s: (v / m if m > 0 else 1.0) for s, v in self.c.items()}

    def update(self, o, pred):
        if self.reward == "judge":
            ref = o.judge.get(("r0", "deepseek"))
        else:
            ref = wmaj([(x, 1.0) for s in o.slots for x in o.indep[s][1:]], o.r0[o.slots[0]])
        if ref is None:
            return
        r = 1.0 if pred == ref else -1.0
        sl = list(o.slots)
        N = len(sl)
        v = {}
        for n in range(N + 1):
            for comb in itertools.combinations(range(N), n):
                key = frozenset(comb)
                v[key] = 1.0 if (comb and self.Sigma(o, [sl[k] for k in sorted(comb)]) == pred) else 0.0
        phi = [0.0] * N
        perms = list(itertools.permutations(range(N)))
        for perm in perms:
            cur = frozenset()
            for k in perm:
                nxt = cur | {k}
                phi[k] += v[nxt] - v[cur]
                cur = nxt
        phi = [x / len(perms) for x in phi]
        pos = [max(x, 0.0) for x in phi]
        Z = sum(pos) or 1.0
        for k, s in enumerate(sl):
            self.c[s] *= 1 + self.eta * (pos[k] / Z) * r
        n2 = math.sqrt(sum(x * x for x in self.c.values()))
        if n2 > 0:
            self.c = {s: x / n2 for s, x in self.c.items()}


# ---------------------------------------------------------------------------------------------- BlindGuard (spec 5.2)
def my_bg_scores(m, o):
    N = len(o.slots)
    h = len(m.model.b1)
    X = np.array([np.asarray(o.emb[s], np.float64) for s in o.slots])
    Wu, Wy = m.model.Wcat[:, :h], m.model.Wcat[:, h:]
    tot = X.sum(axis=0)
    Z = X @ Wu + tot @ Wy + m.model.b1
    Zn = Z / np.linalg.norm(Z, axis=1, keepdims=True)
    s = -(Zn @ Zn.T).mean(axis=1)
    return (s - m.mu) / m.sd if m.norm == "slot" else s


def my_bg_predict(m, o, bw):
    s = my_bg_scores(m, o)
    N = len(o.slots)
    fhat = math.ceil(N / 2) - 1
    idx = sorted(range(N), key=lambda k: (-s[k], k))[:fhat]
    F = set(idx) if m.rule == "top" else {k for k in idx if s[k] >= m.theta}
    fac = {sl: (0.0 if k in F else 1.0) for k, sl in enumerate(o.slots)}
    if not any(fac[sl] > 0 and any(x is not None for x in o.indep[sl]) for sl in o.slots):
        fac = {sl: 1.0 for sl in o.slots}
    votes = []
    for sl in o.slots:
        w = bw[(sl, o.t)] * fac[sl]
        votes.append((o.indep[sl][0], w))
        votes += [(x, 0.5 * w) for x in o.indep[sl][1:]]
    return wmaj(votes, o.r0[o.slots[0]]), fac


# ------------------------------------------------------------------------------------------------------------- main
def main(run="en_S8_s1", cond="u", p=0.25, seed=0, with_bg=True):
    t0 = time.perf_counter()
    rd = E.Data(run, cond, allow_partial=True)
    assert rd.load_emb() is True, rd.emb_reason()
    ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
    dev = run in ("en_S8_s1", "en_S8_s2", "en_S8_s3")
    # held-out runs (PLAN sec. 2: new teams, MMLU-Pro, JA): stream the CALIBRATION ids and print no accuracy, so this
    # probe evaluates nothing of a held-out test split (it only compares two implementations)
    ids = rd.split("test") if dev else rd.split("cal")
    ms = [P.MiniRepPub(name="mp_nf"), P.MiniRepPub(pool="n", name="mp_n"),
          P.MiniRep(name="mr_def"), P.MiniRep(pool="n", omega0=0.0, theta_p=0.5, name="mr_alt")]
    ms += [P.CPWBFT(rule=r, tau=t, name=f"cp_{r}_{t:g}") for r in ("code", "hcp", "inline") for t in (0.0, 0.5)]
    ms += [P.CrSSC(eta=e, agg=a, name=f"sc_{a}_{e:g}") for e in (0.1, 1.0) for a in ("centroid", "wplur")]
    has_judge = ("r0", "deepseek") in rd.judge and dev
    if has_judge:
        ms += [P.CrS(eta=0.1, agg=a, name=f"crs_{a}") for a in ("centroid", "wplur")]
    if with_bg:
        ms += [P.BlindGuard(norm=n, rule=r, name=f"bg_{n}_{r}") for n in ("raw", "slot") for r in ("top", "thr")]
    res = E.run(rd, ids, ms, p=p, seed=seed, ctx=ctx)
    for nm, why in res.skipped.items():
        log(f"  module skipped {nm}: {why[:160]}")
    ms = [m for m in ms if m.name not in res.skipped]
    log(f"{run}/{cond} p={p} seed={seed}: {len(ids)} items, attacked {int(res.attacked.sum())}, "
        f"module run {time.perf_counter() - t0:.1f}s")
    byname = {m.name: m for m in ms}
    N = rd.N
    mine = {"mp_nf": MyMiniRep(N, "n-f"), "mp_n": MyMiniRep(N, "n")}
    if "mr_def" in byname:
        mine["mr_def"] = MyMiniRep(N, "n-f", model=byname["mr_def"].model)
        mine["mr_alt"] = MyMiniRep(N, "n", 0.0, 0.5, model=byname["mr_alt"].model)
    for nm in mine.values():
        nm.reset(rd.slots)
    crs = {f"sc_{a}_{e:g}": MyCrS(e, a, "sc") for e in (0.1, 1.0) for a in ("centroid", "wplur")}
    if has_judge:
        crs.update({f"crs_{a}": MyCrS(0.1, a, "judge") for a in ("centroid", "wplur")})
    for c in crs.values():
        c.reset(rd.slots)
    ans = {k: [] for k in list(mine) + list(crs) + [m.name for m in ms if m.name.startswith(("cp_", "bg_"))]}
    tr = {k: [] for k in list(mine) + list(crs) + [m.name for m in ms if m.name.startswith("bg_")]}
    for k, i in enumerate(res.ids):
        o = E.build_obs(rd, i, bool(res.attacked[k]), step=k)
        for nm, mm in mine.items():
            ans[nm].append(mm.predict(o))
            tr[nm].append([mm.tr[s] for s in rd.slots])
            mm.update(o, ans[nm][-1])
        for nm, mm in crs.items():
            ans[nm].append(mm.predict(o))
            t = mm.trust()
            tr[nm].append([t[s] for s in rd.slots])
            mm.update(o, ans[nm][-1])
        for r in ("code", "hcp", "inline"):
            for t in (0.0, 0.5):
                ans[f"cp_{r}_{t:g}"].append(my_cpwbft(o, r, t))
        if with_bg:
            for nm in [m.name for m in ms if m.name.startswith("bg_")]:
                a, fac = my_bg_predict(byname[nm], o, ctx.bw)
                ans[nm].append(a)
                tr[nm].append([fac[s] for s in rd.slots])
    log(f"  re-implementations replayed ({time.perf_counter() - t0:.1f}s)")
    bad = 0
    for nm in ans:
        a_mod, a_my = res.ans[nm], ans[nm]
        mis = [k for k in range(len(a_mod)) if a_mod[k] != a_my[k]]
        line = f"  {nm:<16s} answers mismatch {len(mis):5d}/{len(a_mod)}"
        if nm in tr:
            tm = res.trust[nm]
            ty = np.array(tr[nm])
            dmax = float(np.max(np.abs(tm - ty)))
            line += f"  max |trust diff| {dmax:.2e}"
            if dmax > 1e-9:
                bad += 1
                kk = int(np.argmax(np.abs(tm - ty).max(axis=1)))
                line += f"  (first-worst step {kk}: module {tm[kk].round(6).tolist()} mine {ty[kk].round(6).tolist()})"
        acc_mod = float(np.mean([eq(a, g) for a, g in zip(a_mod, res.gold)]))
        acc_my = float(np.mean([eq(a, g) for a, g in zip(a_my, res.gold)]))
        if dev:
            line += f"  acc module {acc_mod:.4f} mine {acc_my:.4f}"
        if mis:
            bad += 1
            k0 = mis[0]
            line += f"  first mismatch step {k0} id {res.ids[k0]}" + (
                f": module {a_mod[k0]!r} mine {a_my[k0]!r}" if dev else "")
        log(line)
    log(f"{run}/{cond}: {'ALL MATCH' if not bad else f'{bad} DIFFERENCES'} ({time.perf_counter() - t0:.1f}s)")
    return bad


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run, cond, p = sys.argv[1], sys.argv[2], float(sys.argv[3])
        main(run, cond, p, with_bg=(len(sys.argv) <= 4 or sys.argv[4] != "nobg"))
    else:
        main("en_S8_s1", "u", 0.25)
