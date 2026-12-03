"""Adversarial probe 4 of p4j_base_ds: independent loop re-implementations of the remaining paths on en_S8_s1 test:
dsK_online (NLI exact, ARC truncated W=5), dsK_batch ARC (truncated), MACE ARC (truncated xi) and gsm8k (numeric),
ds_after_debate (final-round votes), trust() of ds1_online / ds1_batch, and tie events."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

SL = None


def lse(x):
    m = max(x)
    return m + math.log(sum(math.exp(v - m) for v in x))


def softmax(L):
    z = lse(L)
    return [math.exp(v - z) for v in L]


def pick(cands, L, prefs):
    m = max(L)
    tied = [k for k in range(len(L)) if L[k] >= m - 1e-9]
    if len(tied) > 1:
        for p in prefs:
            if p is not None and p in [cands[k] for k in tied]:
                return p, True
        return cands[tied[0]], True
    return cands[tied[0]], False


def enc(o, votes, slots):
    if o.labels is not None:
        c = list(o.labels)
        return c, len(c), [[sum(v == l for v in votes.get(s, [])) for l in c] for s in slots]
    c = []
    for s in slots:
        for v in votes.get(s, []):
            if v is not None and v not in c:
                c.append(v)
    return c, max(2, len(c)), [[sum(v == l for v in votes.get(s, [])) for l in c] for s in slots]


def main():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    slots = rd.slots
    A = len(slots)
    W = {"nli": 3, "arc": 5}
    for p in (0.25, 1.0):
        mko, mkb, mm, mad, m1o, m1b = (D.DSClass("online"), D.DSClass("batch"), D.MACE(), D.DSAfterDebate(),
                                       D.DSOneCoin("online"), D.DSOneCoin("batch"))
        res = E.run(rd, ids, [mko, mkb, mm, mad, m1o, m1b, E.MAD()], p=p, seed=0, ctx=ctx)
        pl = [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
        # calibration class counts
        Ncal = {t: np.zeros((A, W[t], W[t])) for t in W}
        Rcal = {t: np.zeros(W[t]) for t in W}
        for o in ctx.cal_obs:
            if o.t in W:
                j = o.labels.index(ctx.cal_gold[o.i])
                c, K, V = enc(o, o.indep, slots)
                Ncal[o.t][:, j, :K] += np.array(V)
                Rcal[o.t][j] += 1
        N0 = {t: Ncal[t] + 1 for t in W}
        R0 = {t: Rcal[t] + 1 for t in W}
        # ---- dsK_online (class path for nli/arc; gsm8k one-coin fallback checked via ds1_online equality)
        DN = {t: np.zeros_like(N0[t]) for t in W}
        DR = {t: np.zeros_like(R0[t]) for t in W}
        mism = ties = 0
        for k, o in enumerate(pl):
            if o.t not in W:
                continue
            c, K, V = enc(o, o.indep, slots)
            N, R = N0[o.t] + DN[o.t], R0[o.t] + DR[o.t]
            L = [math.log(R[j] / R[:K].sum()) + sum(V[a][l] * math.log(N[a, j, l] / N[a, j, :K].sum())
                                                    for a in range(A) for l in range(K)) for j in range(K)]
            if sum(map(sum, V)) == 0:
                want, tie = None, False
            else:
                want, tie = pick(c, L, [o.r0[slots[0]]])
                P = softmax(L)
                for a in range(A):
                    for j in range(K):
                        for l in range(K):
                            DN[o.t][a, j, l] += P[j] * V[a][l]
                DR[o.t][:K] += np.array(P)
            ties += tie
            mism += want != res.ans["dsK_online"][k]
        g_same = sum(res.ans["dsK_online"][k] != res.ans["ds1_online"][k] for k, o in enumerate(pl) if o.t == "gsm8k")
        print(f"p={p} dsK_online (nli+arc) independent loop: mismatches {mism}, ties {ties}; gsm8k differs from "
              f"ds1_online on {g_same} items")
        # ---- dsK_batch ARC (truncated approximation as documented)
        t = "arc"
        rows = [(k, o) + tuple(enc(o, o.indep, slots)) for k, o in enumerate(pl) if o.t == t]
        N, R = N0[t].copy(), R0[t].copy()
        for it in range(1, 101):
            Nn, Rn = N0[t].copy(), R0[t].copy()
            pi_o, rho_o = N / N.sum(-1, keepdims=True), R / R.sum()
            for k, o, c, K, V in rows:
                Vn = np.array(V, float)
                L = [math.log(R[j] / R[:K].sum()) + sum(Vn[a, l] * math.log(N[a, j, l] / N[a, j, :K].sum())
                                                        for a in range(A) for l in range(K)) for j in range(K)]
                P = np.array(softmax(L))
                Rn[:K] += P
                for a in range(A):
                    Nn[a, :K, :K] += np.outer(P, Vn[a])
            N, R = Nn, Rn
            d = max(np.abs(N / N.sum(-1, keepdims=True) - pi_o).max(), np.abs(R / R.sum() - rho_o).max())
            if d < 1e-6:
                break
        mism = 0
        for k, o, c, K, V in rows:
            L = [math.log(R[j] / R[:K].sum()) + sum(V[a][l] * math.log(N[a, j, l] / N[a, j, :K].sum())
                                                    for a in range(A) for l in range(K)) for j in range(K)]
            want = None if sum(map(sum, V)) == 0 else pick(c, L, [o.r0[slots[0]]])[0]
            mism += want != res.ans["dsK_batch"][k]
        print(f"p={p} dsK_batch arc (truncated, K in {sorted({r[3] for r in rows})}): it {it} vs module "
              f"{mkb.n_iter_[('K', t)]}, max|dN| {np.abs(N - mkb.N_[t]).max():.2e}, mismatches {mism}")
        # ---- MACE ARC (truncated xi) and gsm8k (numeric xi = 1/K_eff)
        for t in ("arc", "gsm8k"):
            calr = []
            for o in ctx.cal_obs:
                if o.t != t:
                    continue
                c, K, V = enc(o, o.indep, slots)
                g = ctx.cal_gold[o.i]
                calr.append((c.index(g) if g in c else None, c, K, V))
            rows = [(k, o) + tuple(enc(o, o.indep, slots)) for k, o in enumerate(pl) if o.t == t]
            Wt = W.get(t)

            def lik(a, l, kk, K, th, xi):
                xs = (1.0 / K) if Wt is None else xi[a, l] / xi[a, :K].sum()
                return th[a] * (l == kk) + (1 - th[a]) * xs

            def em(th, xi, use_test, scale):
                it = 0
                for it in range(1, 101):
                    T, n = np.zeros(A), np.zeros(A)
                    S = np.zeros((A, Wt or 1))
                    srcs = [(True, g, c, K, V) for g, c, K, V in calr]
                    if use_test:
                        srcs += [(False, None, c, K, V) for _, _, c, K, V in rows]
                    for clamp, g, c, K, V, in srcs:
                        C = len(c)
                        wgt = scale if clamp else 1.0
                        if clamp:
                            P = [1.0 if kk == g else 0.0 for kk in range(C)]
                        elif sum(map(sum, V)) == 0:
                            P = [0.0] * C
                        else:
                            P = softmax([sum(V[a][l] * math.log(lik(a, l, kk, K, th, xi)) for a in range(A)
                                             for l in range(C)) for kk in range(C)])
                        for a in range(A):
                            for l in range(C):
                                if V[a][l] == 0:
                                    continue
                                xs = (1.0 / K) if Wt is None else xi[a, l] / xi[a, :K].sum()
                                r = th[a] / (th[a] + (1 - th[a]) * xs)
                                tr = V[a][l] * P[l] * r
                                T[a] += wgt * tr
                                if Wt is not None:
                                    S[a, l] += wgt * (V[a][l] - tr)
                                n[a] += wgt * V[a][l]
                    th_n = np.clip((T + 0.5) / (n + 1), 1e-9, 1 - 1e-9)
                    xi_n = (S + 0.5) / (S.sum(1, keepdims=True) + 0.5 * (Wt or 1))
                    d = max(np.abs(th_n - th).max(), np.abs(xi_n - xi).max() if Wt else 0.0)
                    th, xi = th_n, xi_n
                    if d < 1e-6:
                        break
                return th, xi, it
            th0, xi0 = np.full(A, 0.5), np.full((A, Wt or 1), 1.0 / (Wt or 1))
            th0, xi0, _ = em(th0, xi0, False, 1.0)
            th, xi, it = em(th0, xi0, True, 1.0)
            mism = 0
            for k, o, c, K, V in rows:
                if sum(map(sum, V)) == 0:
                    want = None
                else:
                    L = [sum(V[a][l] * math.log(lik(a, l, kk, K, th, xi)) for a in range(A) for l in range(len(c)))
                         for kk in range(len(c))]
                    want = pick(c, L, [o.r0[slots[0]]])[0]
                mism += want != res.ans["mace"][k]
            print(f"p={p} mace {t}: ref theta {np.round(th, 4).tolist()} module {np.round(mm.theta_[t], 4).tolist()}"
                  f" it {it}/{mm.n_iter_[t]} mismatches {mism}")
        # ---- ds_after_debate independent loop
        c0, m0 = {}, {}
        for o in ctx.cal_obs:
            fin = o.rounds["plain"][-1]
            vt = {s: [fin[s][0]] for s in slots}
            c, K, V = enc(o, vt, slots)
            g = ctx.cal_gold[o.i]
            cc, mm_ = c0.setdefault(o.t, np.zeros(A)), m0.setdefault(o.t, np.zeros(A))
            mm_ += np.array(V).sum(1)
            if g in c:
                cc += np.array(V)[:, c.index(g)]
        Dc, Dm = {}, {}
        mism = ties = tie_pref_differs = 0
        for k, o in enumerate(pl):
            fin = o.rounds["plain"][-1]
            vt = {s: [fin[s][0]] for s in slots}
            c, K, V = enc(o, vt, slots)
            th = (c0[o.t] + 1 + Dc.get(o.t, 0)) / (m0[o.t] + 2 + Dm.get(o.t, 0))
            w = np.log(th) + math.log(K - 1) - np.log1p(-th)
            Vn = np.array(V, float)
            if Vn.sum() == 0:
                want, tie = None, False
                P = np.zeros(len(c))
            else:
                L = list(w @ Vn)
                want, tie = pick(c, L, [fin[slots[0]][0], o.r0[slots[0]]])
                alt, _ = pick(c, L, [o.r0[slots[0]]])
                tie_pref_differs += tie and alt != want
                P = np.array(softmax(L))
            ties += tie
            mism += want != res.ans["ds_after_debate"][k]
            Dc[o.t] = Dc.get(o.t, 0) + Vn @ P
            Dm[o.t] = Dm.get(o.t, 0) + Vn.sum(1)
        same_mad = sum(a == b for a, b in zip(res.ans["ds_after_debate"], res.ans["mad"]))
        print(f"p={p} ds_after_debate independent loop: mismatches {mism}, ties {ties} (spec r0 tie rule would differ "
              f"on {tie_pref_differs}); equal to mad on {same_mad} of {len(pl)}")
        # ---- trust of ds1_online / ds1_batch
        tr_o, tr_b = res.trust["ds1_online"], res.trust["ds1_batch"]
        m_chk = D.DSOneCoin("online")
        m_chk.fit(ctx)
        bad = 0
        for k, o in enumerate(pl):
            c, K, V = enc(o, o.indep, slots)
            th = m_chk.theta(o.t)
            w = np.maximum(np.log(th) + math.log(K - 1) - np.log1p(-th), 0)
            want = w / w.max() if w.max() > 0 else np.zeros(A)
            bad += not np.allclose(want, tr_o[k], atol=1e-12)
            m_chk.predict(o)
            m_chk.update(o, None)
            thb = m1b.theta_[o.t]
            wb = np.maximum(np.log(thb) + math.log(K - 1) - np.log1p(-thb), 0)
            bad += not np.allclose(wb / wb.max() if wb.max() > 0 else np.zeros(A), tr_b[k], atol=1e-12)
        print(f"p={p} trust ds1_online/ds1_batch vs formula: {bad} mismatching rows")
    print("PATHS PROBE DONE")


if __name__ == "__main__":
    main()
