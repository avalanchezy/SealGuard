"""Adversarial probe 5 of p4j_base_ds: dsK_batch (class-conditional EM) fixed points on NLI at p=1.
Objective whose EM the module performs (M-step N = N0 + soft counts):
    F = sum_i log sum_j rho_j prod_a prod_l pi_a[j,l]^V  +  sum N0 log pi  +  sum R0 log rho     (NLI: K = W, exact)
Compares the module's fixed point with fixed points reached from (a) gold (diagnosis only), (b) the label-free
one-coin ds1_batch posteriors, (c) the label-free plain vote-count posterior. A higher F at a better-accuracy fixed
point means the module's calibration initialisation lands in an inferior local optimum."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def F(V3, N, R, N0, R0):
    logpi = np.log(N) - np.log(N.sum(-1, keepdims=True))
    logrho = np.log(R) - np.log(R.sum())
    L = logrho[None, :] + np.einsum("nal,ajl->nj", V3, logpi)
    m = L.max(1, keepdims=True)
    return float((m[:, 0] + np.log(np.exp(L - m).sum(1))).sum() + (N0 * logpi).sum() + (R0 * logrho).sum())


def em_from_P(V3, P, N0, R0, it=2000):
    for _ in range(it):
        N, R = N0 + np.einsum("nj,nal->ajl", P, V3), R0 + P.sum(0)
        logpi = np.log(N) - np.log(N.sum(-1, keepdims=True))
        L = np.log(R / R.sum())[None, :] + np.einsum("nal,ajl->nj", V3, logpi)
        Pn = np.exp(L - L.max(1, keepdims=True))
        Pn /= Pn.sum(1, keepdims=True)
        if np.abs(Pn - P).max() < 1e-10:
            P = Pn
            break
        P = Pn
    N, R = N0 + np.einsum("nj,nal->ajl", P, V3), R0 + P.sum(0)
    return N, R, P


def main():
    for run in ("en_S3_s1", "en_A12_s1", "en_S8_s1", "en_ADS_s1", "en_F_s1"):
        rd = E.Data(run, "u", allow_partial=True)
        ids = rd.split("test")
        mk, m1 = D.DSClass("batch"), D.DSOneCoin("batch")
        res = E.run(rd, ids, [mk, m1], p=1.0, seed=0)
        pl = [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
        t = "nli"
        rows = [o for o in pl if o.t == t]
        V3 = np.stack([D.encode(o, o.indep, mk.slots)[2] for o in rows])
        G = np.zeros((len(rows), 3))
        for r, o in enumerate(rows):
            G[r, o.labels.index(rd.gold[o.i])] = 1
        N0, R0 = mk.N0[t], mk.R0[t]
        gold_idx = G.argmax(1)
        out = []
        Nm, Rm = mk.N_[t], mk.R_[t]
        Lm = D.class_estep([(3, np.arange(len(rows)), V3)], len(rows), 3, Nm, Rm)[0]
        out.append(("module(cal init)", F(V3, Nm, Rm, N0, R0), float(np.mean(Lm.argmax(1) == gold_idx))))
        # one-coin posteriors (label free)
        cands_P = []
        for o in rows:
            c, K, V = D.encode(o, o.indep, m1.slots)
            w = D.onecoin_w(m1.theta_[t], K)
            cands_P.append(D._softmax(w @ V))
        for name, P0 in (("gold (diagnosis)", G), ("ds1_batch posterior", np.array(cands_P)),
                         ("vote-count posterior", (V3.sum(1) + 1e-3) / (V3.sum(1) + 1e-3).sum(1, keepdims=True))):
            N, R, P = em_from_P(V3, P0, N0, R0)
            out.append((name, F(V3, N, R, N0, R0), float(np.mean(P.argmax(1) == gold_idx))))
        best = max(out, key=lambda x: x[1])
        print(f"{run} p=1 dsK NLI fixed points (F, acc): " +
              "; ".join(f"{n}: F={f:.1f} acc={a:.3f}" for n, f, a in out) + f"  -> highest F: {best[0]}")
    print("OPTIMA PROBE DONE")


if __name__ == "__main__":
    main()
