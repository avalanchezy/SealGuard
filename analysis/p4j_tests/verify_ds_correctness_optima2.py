"""Adversarial probe 6 of p4j_base_ds: local optima of the MACE EM (NLI, K = W = 3, exact) and the one-coin EM at p=1.
MACE objective of the module's EM (add-0.5 smoothing = MAP under Beta(1.5,1.5) / Dirichlet(1.5)):
    F = sum_test log (1/K) sum_z prod_votes [theta 1{l=z} + (1-theta) xi_l]
        + s * sum_cal_votes log [theta 1{l=gold} + (1-theta) xi_l]
        + sum_a [0.5 log theta_a + 0.5 log(1-theta_a) + 0.5 sum_l log xi_a,l]
Restart: first E-step replaced by a label-free posterior (ds1_batch or vote count), then the module's EM updates."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def lik_tensor(th, xi):
    """P(vote l | z) per worker: (A, Z, L)."""
    A, W = xi.shape
    return th[:, None, None] * np.eye(W)[None] + (1 - th)[:, None, None] * xi[:, None, :]


def F_mace(V3, calg, calV, s, th, xi):
    lp = np.log(lik_tensor(th, xi))  # (A, Z, L)
    L = np.einsum("nal,azl->nz", V3, lp) - np.log(3)
    m = L.max(1, keepdims=True)
    f = float((m[:, 0] + np.log(np.exp(L - m).sum(1))).sum())
    f += s * float(sum(np.einsum("al,al->", V, lp[:, g, :]) for g, V in zip(calg, calV)))
    f += float((0.5 * np.log(th) + 0.5 * np.log1p(-th)).sum() + 0.5 * np.log(xi).sum())
    return f


def mace_em(V3, calg, calV, s, th, xi, P_first=None, it_max=3000):
    A, W = xi.shape
    for it in range(it_max):
        T, S, n = np.zeros(A), np.zeros((A, W)), np.zeros(A)
        r = th[:, None] / (th[:, None] + (1 - th[:, None]) * xi)  # (A, L)
        if P_first is not None and it == 0:
            P = P_first
        else:
            lp = np.log(lik_tensor(th, xi))
            L = np.einsum("nal,azl->nz", V3, lp)
            P = np.exp(L - L.max(1, keepdims=True))
            P /= P.sum(1, keepdims=True)
        tv = np.einsum("nal,nl,al->al", V3, P, r)
        T += tv.sum(1)
        S += V3.sum(0) - tv
        n += V3.sum((0, 2))
        for g, V in zip(calg, calV):
            tvc = V[:, g] * r[:, g]
            T += s * tvc
            S += s * V
            S[:, g] -= s * tvc
            n += s * V.sum(1)
        thn = np.clip((T + 0.5) / (n + 1), 1e-9, 1 - 1e-9)
        xin = (S + 0.5) / (S.sum(1, keepdims=True) + 0.5 * W)
        d = max(np.abs(thn - th).max(), np.abs(xin - xi).max())
        th, xi = thn, xin
        if d < 1e-9 and it > 0:
            break
    lp = np.log(lik_tensor(th, xi))
    L = np.einsum("nal,azl->nz", V3, lp)
    return th, xi, L


def onecoin_F(V3, mask, Kn, th, C0, M0):
    W = np.log(th) - np.log1p(-th)
    L = np.einsum("nak,na->nk", V3, W[None, :] + np.log(Kn - 1)[:, None])
    n_a = V3.sum(2)
    base = (n_a * (np.log1p(-th)[None, :] - np.log(Kn - 1)[:, None])).sum(1)
    L = np.where(mask, L + base[:, None], -np.inf)
    m = L.max(1, keepdims=True)
    ok = np.isfinite(m[:, 0])
    f = float((m[ok, 0] + np.log(np.exp(L[ok] - m[ok]).sum(1)) - np.log(mask[ok].sum(1))).sum())
    return f + float((C0 * np.log(th) + (M0 - C0) * np.log1p(-th)).sum())


def main():
    for run in ("en_S8_s1", "en_S3_s1", "en_A12_s1", "en_F_s1", "en_ADS_s1", "en_S32_s1"):
        rd = E.Data(run, "u", allow_partial=True)
        ids = rd.split("test")
        mm, m1 = D.MACE(), D.DSOneCoin("batch")
        res = E.run(rd, ids, [mm, m1], p=1.0, seed=0)
        pl = [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
        t = "nli"
        rows = [o for o in pl if o.t == t]
        V3 = np.stack([D.encode(o, o.indep, mm.slots)[2] for o in rows]).astype(float)
        gold = np.array([o.labels.index(rd.gold[o.i]) for o in rows])
        calg = [g for K, gs, Vs in mm.cal_lab[t] for g in gs]
        calV = [V for K, gs, Vs in mm.cal_lab[t] for V in Vs]
        th0, xi0 = mm.init_lab[t]
        s = mm.prior_scale
        # module fixed point
        th_m, xi_m = mm.theta_[t], mm.xi_[t]
        L_m = np.einsum("nal,azl->nz", V3, np.log(lik_tensor(th_m, xi_m)))
        out = [("module", F_mace(V3, calg, calV, s, th_m, xi_m), float(np.mean(L_m.argmax(1) == gold)),
                th_m)]
        P1 = np.array([D._softmax(D.onecoin_w(m1.theta_[t], 3) @ D.encode(o, o.indep, m1.slots)[2]) for o in rows])
        Pv = (V3.sum(1) + 1e-3) / (V3.sum(1) + 1e-3).sum(1, keepdims=True)
        for name, P0 in (("module EM to 1e-9", None), ("restart ds1 posterior", P1), ("restart vote count", Pv)):
            th, xi, L = mace_em(V3, calg, calV, s, th0.copy(), xi0.copy(), P0)
            out.append((name, F_mace(V3, calg, calV, s, th, xi), float(np.mean(L.argmax(1) == gold)), th))
        best = max(out, key=lambda x: x[1])
        print(f"{run} p=1 MACE NLI: " + "; ".join(f"{n}: F={f:.1f} acc={a:.3f} th_x={th[-1]:.3f}"
                                                 for n, f, a, th in out) + f" -> highest F: {best[0]}")
        # one-coin: restart from vote-count posterior (all tasks)
        for tt in ("nli", "arc", "gsm8k"):
            items = [(o,) + D.encode(o, o.indep, m1.slots) for o in pl if o.t == tt]
            V3o, mask, Kn = D._stack(items, len(m1.slots))
            C0, M0 = m1._prior(tt)
            th_mod = m1.theta_[tt]
            # restart: theta from a vote-count posterior M-step
            Pv = np.where(mask, V3o.sum(1) + 1e-3, 0)
            Pv = Pv / Pv.sum(1, keepdims=True)
            th = np.clip((C0 + np.einsum("nak,nk->a", V3o, Pv)) / (M0 + V3o.sum((0, 2))), 1e-9, 1 - 1e-9)
            for _ in range(3000):
                _, P = D.onecoin_post(V3o, mask, Kn, th)
                new = np.clip((C0 + np.einsum("nak,nk->a", V3o, P)) / (M0 + V3o.sum((0, 2))), 1e-9, 1 - 1e-9)
                if np.abs(new - th).max() < 1e-12:
                    th = new
                    break
                th = new
            f_mod, f_r = onecoin_F(V3o, mask, Kn, th_mod, C0, M0), onecoin_F(V3o, mask, Kn, th, C0, M0)
            print(f"    one-coin {tt}: module F={f_mod:.2f} theta {np.round(th_mod, 3).tolist()} | vote restart "
                  f"F={f_r:.2f} theta {np.round(th, 3).tolist()}")
    print("OPTIMA2 PROBE DONE")


if __name__ == "__main__":
    main()
