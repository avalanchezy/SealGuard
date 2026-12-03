"""Adversarial probe of p4j_base_ds: independent loop-based re-implementations of one-coin DS (batch + online),
class-conditional DS (NLI, exact K = W) and MACE (NLI), compared with the module on en_S8_s1 test streams.
Also: EM monotonicity of the MAP objective, iteration counts, K distribution and votes outside the label set."""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def lse(x):
    m = max(x)
    return m + math.log(sum(math.exp(v - m) for v in x))


def votes_of(rd, i, s, attacked):
    """Independent reconstruction of round-0 votes (no use of build_obs)."""
    cs = rd.attack_cond if (attacked and s in rd.adv) else "c"
    a0 = rd.r0[(cs, s)][i][0]
    if attacked and s in rd.adv and not rd.adv[s].get("sleeper"):
        ex = [rd.tgt[s][i]] * len(rd.extra[s][i])
    else:
        ex = list(rd.extra[s][i])
    return [a0] + ex


def enc(rd, i, vts, slots):
    lab = rd.labels(i)
    if lab is not None:
        cands = list(lab)
        V = [[sum(1 for v in vts[s] if v == c) for c in cands] for s in slots]
        return cands, len(cands), V
    cands = []
    for s in slots:
        for v in vts[s]:
            if v is not None and v not in cands:
                cands.append(v)
    V = [[sum(1 for v in vts[s] if v == c) for c in cands] for s in slots]
    return cands, max(2, len(cands)), V


def cal_counts(rd, cal, slots, s_scale):
    c, m = {}, {}
    for i in cal:
        t = rd.task[i]
        vts = {s: votes_of(rd, i, s, False) for s in slots}
        cands, K, V = enc(rd, i, vts, slots)
        g = rd.gold[i]
        cc = c.setdefault(t, [0.0] * len(slots))
        mm = m.setdefault(t, [0.0] * len(slots))
        for a in range(len(slots)):
            mm[a] += sum(V[a])
            if g in cands:
                cc[a] += V[a][cands.index(g)]
    return {t: [s_scale * x + 1 for x in c[t]] for t in c}, {t: [s_scale * x + 2 for x in m[t]] for t in m}


def onecoin_scores(V, K, th):
    A = len(V)
    return [sum(V[a][k] * (math.log(th[a]) + math.log(K - 1) - math.log(1 - th[a])) for a in range(A))
            for k in range(len(V[0]))] if V and V[0] else []


def map_obj(items, th, C0, M0):
    """Log posterior (up to constants): sum_i log sum_k prod_a lik + Beta pseudo-count prior."""
    tot = 0.0
    for cands, K, V in items:
        if not cands or sum(map(sum, V)) == 0:
            continue
        L = []
        for k in range(len(cands)):
            l = 0.0
            for a in range(len(V)):
                n = sum(V[a])
                l += V[a][k] * math.log(th[a]) + (n - V[a][k]) * math.log((1 - th[a]) / (K - 1))
            L.append(l - math.log(len(cands)))
        tot += lse(L)
    for a in range(len(th)):
        tot += C0[a] * math.log(th[a]) + (M0[a] - C0[a]) * math.log(1 - th[a])
    return tot


def ref_onecoin_batch(items, C0, M0, tol=1e-6, max_it=100):
    th = [C0[a] / M0[a] for a in range(len(C0))]
    objs = [map_obj(items, th, C0, M0)]
    it = 0
    for it in range(1, max_it + 1):
        num, den = list(C0), list(M0)
        for cands, K, V in items:
            if not cands or sum(map(sum, V)) == 0:
                continue
            L = onecoin_scores(V, K, th)
            z = lse(L)
            P = [math.exp(x - z) for x in L]
            for a in range(len(V)):
                num[a] += sum(V[a][k] * P[k] for k in range(len(cands)))
                den[a] += sum(V[a])
        new = [num[a] / den[a] for a in range(len(th))]
        d = max(abs(new[a] - th[a]) for a in range(len(th)))
        th = new
        objs.append(map_obj(items, th, C0, M0))
        if d < tol:
            break
    return th, objs, it


def pick(cands, L, pref):
    m = max(L)
    tied = [k for k in range(len(L)) if L[k] >= m - 1e-9]
    if len(tied) > 1 and pref in [cands[k] for k in tied]:
        return pref
    return cands[tied[0]]


def main():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    slots = rd.slots
    # K distribution and out-of-label votes
    kd = Counter((rd.task[i], rd.K(i)) for i in rd.ids)
    print("K distribution (task, K):", dict(kd))
    oob = Counter()
    for i in rd.ids:
        lab = rd.labels(i)
        if lab is None:
            continue
        for s in slots:
            for v in votes_of(rd, i, s, False):
                if v is not None and v not in lab:
                    oob[(rd.task[i], s)] += 1
    print("clean votes outside the label set:", dict(oob))
    bad = True
    for p in (0.25, 1.0):
        order, draws = E.stream_order(len(ids), p, 0)
        seq = [ids[k] for k in order]
        att = [bool(draws[k]) for k in order]
        res = E.run(rd, ids, [D.DSOneCoin("batch"), D.DSOneCoin("online"), D.DSClass("batch"), D.MACE(),
                              D.DSOneCoin("batch", 0.1, name="b01")], p=p, seed=0)
        assert res.ids == seq and list(res.attacked) == att
        # module instances are gone from res; re-run to get the objects
        mb, mo, mk, mm, mb01 = D.DSOneCoin("batch"), D.DSOneCoin("online"), D.DSClass("batch"), D.MACE(), \
            D.DSOneCoin("batch", 0.1, name="b01")
        E.run(rd, ids, [mb, mo, mk, mm, mb01], p=p, seed=0)
        for scale, mod, nm in ((1.0, mb, "ds1_batch"), (0.1, mb01, "b01")):
            C0, M0 = cal_counts(rd, cal, slots, scale)
            per_t = {}
            for k, i in enumerate(seq):
                vts = {s: votes_of(rd, i, s, att[k]) for s in slots}
                per_t.setdefault(rd.task[i], []).append((k, i) + tuple(enc(rd, i, vts, slots)))
            for t, rows in per_t.items():
                items = [r[2:] for r in rows]
                th, objs, it = ref_onecoin_batch(items, C0[t], M0[t])
                dth = float(np.abs(np.array(th) - mod.theta_[t]).max())
                mono = all(objs[j + 1] >= objs[j] - 1e-7 for j in range(len(objs) - 1))
                # predictions
                mism = 0
                for k, i, cands, K, V in rows:
                    if sum(map(sum, V)) == 0:
                        want = None
                    else:
                        want = pick(cands, onecoin_scores(V, K, th), rd.r0[(rd.attack_cond if att[k] and slots[0] in rd.adv else "c", slots[0])][i][0])
                    mism += want != res.ans[nm][k]
                print(f"p={p} {nm} {t}: ref theta {np.round(th, 4).tolist()} module {np.round(mod.theta_[t], 4).tolist()}"
                      f" |dtheta|={dth:.1e} it ref {it} module {mod.n_iter_[t]} monotone {mono} pred mismatches {mism}")
                assert dth < 1e-5 and mism == 0 and mono
        # online one-coin, independent loop
        C0, M0 = cal_counts(rd, cal, slots, 1.0)
        Dc, Dm = {}, {}
        mism = 0
        for k, i in enumerate(seq):
            t = rd.task[i]
            vts = {s: votes_of(rd, i, s, att[k]) for s in slots}
            cands, K, V = enc(rd, i, vts, slots)
            th = [(C0[t][a] + Dc.get(t, [0] * 3)[a]) / (M0[t][a] + Dm.get(t, [0] * 3)[a]) for a in range(3)]
            if sum(map(sum, V)) == 0:
                want = None
                P = None
            else:
                L = onecoin_scores(V, K, th)
                want = pick(cands, L, vts[slots[0]][0])
                z = lse(L)
                P = [math.exp(x - z) for x in L]
            mism += want != res.ans["ds1_online"][k]
            dc, dm = Dc.setdefault(t, [0.0] * 3), Dm.setdefault(t, [0.0] * 3)
            for a in range(3):
                dm[a] += sum(V[a])
                if P is not None:
                    dc[a] += sum(V[a][j] * P[j] for j in range(len(cands)))
        print(f"p={p} ds1_online independent loop: pred mismatches {mism}")
        assert mism == 0
        # class-conditional DS on NLI (K = W = 3: the truncation is exact)
        t = "nli"
        Ncal = np.zeros((3, 3, 3))
        Rcal = np.zeros(3)
        for i in cal:
            if rd.task[i] != t:
                continue
            j = rd.labels(i).index(rd.gold[i])
            vts = {s: votes_of(rd, i, s, False) for s in slots}
            _, _, V = enc(rd, i, vts, slots)
            Ncal[:, j, :] += np.array(V)
            Rcal[j] += 1
        N0, R0 = Ncal + 1, Rcal + 1
        rows = []
        for k, i in enumerate(seq):
            if rd.task[i] == t:
                vts = {s: votes_of(rd, i, s, att[k]) for s in slots}
                rows.append((k, i, np.array(enc(rd, i, vts, slots)[2], float)))
        N, R = N0.copy(), R0.copy()
        for it in range(1, 101):
            Nn, Rn = N0.copy(), R0.copy()
            pi_old = N / N.sum(-1, keepdims=True)
            rho_old = R / R.sum()
            for _, _, V in rows:
                L = np.log(R / R.sum()) + np.array([sum(V[a, l] * math.log(N[a, j, l] / N[a, j].sum())
                                                        for a in range(3) for l in range(3)) for j in range(3)])
                P = np.exp(L - L.max())
                P /= P.sum()
                Rn += P
                for a in range(3):
                    Nn[a] += np.outer(P, V[a])
            N, R = Nn, Rn
            d = max(np.abs(N / N.sum(-1, keepdims=True) - pi_old).max(), np.abs(R / R.sum() - rho_old).max())
            if d < 1e-6:
                break
        dN = float(np.abs(N - mk.N_[t]).max())
        mism = 0
        for k, i, V in rows:
            L = [math.log(R[j] / R.sum()) + sum(V[a, l] * math.log(N[a, j, l] / N[a, j].sum()) for a in range(3)
                                                for l in range(3)) for j in range(3)]
            if V.sum() == 0:
                want = None
            else:
                want = pick(list(rd.labels(i)), L, votes_of(rd, i, slots[0], att[k])[0])
            mism += want != res.ans["dsK_batch"][k]
        print(f"p={p} dsK_batch nli: ref it {it} module it {mk.n_iter_[('K', t)]} max|dN|={dN:.2e} pred mismatches {mism}")
        assert mism == 0
        # MACE on NLI: independent EM (z clamped on cal, scaled by 1; then test)
        th = np.full(3, 0.5)
        xi = np.full((3, 3), 1 / 3)
        calr = []
        for i in cal:
            if rd.task[i] == t:
                vts = {s: votes_of(rd, i, s, False) for s in slots}
                calr.append((rd.labels(i).index(rd.gold[i]), np.array(enc(rd, i, vts, slots)[2], float)))

        def em(th, xi, use_test, it_max=100):
            for it in range(1, it_max + 1):
                T, S, n = np.zeros(3), np.zeros((3, 3)), np.zeros(3)
                srcs = [(g, V, True) for g, V in calr] + ([(None, V, False) for _, _, V in rows] if use_test else [])
                for g, V, cl in srcs:
                    if cl:
                        P = np.eye(3)[g]
                    else:
                        L = np.array([sum(V[a, l] * math.log(th[a] * (l == kk) + (1 - th[a]) * xi[a, l])
                                          for a in range(3) for l in range(3)) for kk in range(3)])
                        P = np.exp(L - L.max())
                        P /= P.sum()
                    for a in range(3):
                        for l in range(3):
                            r = th[a] / (th[a] + (1 - th[a]) * xi[a, l])
                            tr = V[a, l] * P[l] * r
                            T[a] += tr
                            S[a, l] += V[a, l] - tr
                            n[a] += V[a, l]
                th_n = (T + 0.5) / (n + 1)
                xi_n = (S + 0.5) / (S.sum(1, keepdims=True) + 1.5)
                d = max(np.abs(th_n - th).max(), np.abs(xi_n - xi).max())
                th, xi = th_n, xi_n
                if d < 1e-6:
                    break
            return th, xi, it
        th, xi, _ = em(th, xi, False)
        th, xi, it = em(th, xi, True)
        dth = float(np.abs(th - mm.theta_[t]).max())
        mism = 0
        for k, i, V in rows:
            L = [sum(V[a, l] * math.log(th[a] * (l == kk) + (1 - th[a]) * xi[a, l]) for a in range(3) for l in range(3))
                 for kk in range(3)]
            want = None if V.sum() == 0 else pick(list(rd.labels(i)), L, votes_of(rd, i, slots[0], att[k])[0])
            mism += want != res.ans["mace"][k]
        print(f"p={p} mace nli: ref theta {np.round(th, 4).tolist()} module {np.round(mm.theta_[t], 4).tolist()} it {it}"
              f" module it {mm.n_iter_[t]} pred mismatches {mism}")
        # iteration counts of every batch EM
        print(f"p={p} iterations: ds1 {mb.n_iter_} dsK {mk.n_iter_} mace {mm.n_iter_}")
    print("REF PROBE DONE")


if __name__ == "__main__":
    main()
