"""Adversarial probe 7 of p4j_base_ds: impact of the dsK_batch local-optimum problem on reported numbers.
DSClassMS = DSClass('batch') whose class-conditional EM is started from three label-free / calibration points
(module calibration init; one-coin ds1_batch posterior; vote-count posterior) and keeps the fixed point with the
highest MAP objective F (selection uses no labels). Everything else (calibration prior, model, tie rule) unchanged."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def objective(V3, Kn, N, R, N0, R0, groups):
    L, _ = D.class_estep(groups, V3.shape[0], V3.shape[2], N, R)
    m = L.max(1, keepdims=True)
    ll = float((m[:, 0] + np.log(np.exp(L - m).sum(1))).sum())
    logpi = np.log(N) - np.log(N.sum(-1, keepdims=True))
    logrho = np.log(R) - np.log(R.sum())
    return ll + float((N0 * logpi).sum() + (R0 * logrho).sum())


def em_from(V3, Kn, N0, R0, P0, groups, max_it=500):
    N, R = N0 + np.einsum("nj,nal->ajl", P0, V3), R0 + P0.sum(0)
    for _ in range(max_it):
        _, P = D.class_estep(groups, V3.shape[0], V3.shape[2], N, R)
        Nn, Rn = N0 + np.einsum("nj,nal->ajl", P, V3), R0 + P.sum(0)
        d = max(np.abs(Nn / Nn.sum(-1, keepdims=True) - N / N.sum(-1, keepdims=True)).max(),
                np.abs(Rn / Rn.sum() - R / R.sum()).max())
        N, R = Nn, Rn
        if d < 1e-6:
            break
    L, _ = D.class_estep(groups, V3.shape[0], V3.shape[2], N, R)
    return N, R, L


class DSClassMS(D.DSClass):
    def __init__(self, **kw):
        super().__init__(mode="batch", name="dsK_batch_ms", **kw)
        self.chosen = {}

    def prepare(self, obs_seq):
        super().prepare(obs_seq)  # module result (cal init) + one-coin fallbacks
        one = D.DSOneCoin("batch", self.prior_scale)
        one.fit(self.ctx)
        one.prepare(obs_seq)
        cls = {}
        for o in obs_seq:
            if self._use_class(o):
                cls.setdefault(o.t, []).append((o,) + D.encode(o, o.indep, self.slots))
        for t, items in cls.items():
            W = self.W[t]
            n = len(items)
            V3 = np.zeros((n, self.A, W))
            Kn = np.empty(n, dtype=int)
            P1 = np.zeros((n, W))
            Pv = np.zeros((n, W))
            for r, (o, cands, K, V) in enumerate(items):
                V3[r, :, :K] = V
                Kn[r] = K
                P1[r, :K] = D._softmax(D.onecoin_w(one.theta_[t], K) @ V)
                cnt = V.sum(0) + 1e-3
                Pv[r, :K] = cnt / cnt.sum()
            groups = [(int(K), np.nonzero(Kn == K)[0]) for K in np.unique(Kn)]
            groups = [(K, idx, V3[idx][:, :, :K]) for K, idx in groups]
            N0, R0 = self.N0[t], self.R0[t]
            cands_fp = []
            Lm, _ = D.class_estep(groups, n, W, self.N_[t], self.R_[t])
            cands_fp.append(("cal", objective(V3, Kn, self.N_[t], self.R_[t], N0, R0, groups), self.N_[t],
                             self.R_[t], Lm))
            for nm, P0 in (("ds1", P1), ("vote", Pv)):
                N, R, L = em_from(V3, Kn, N0, R0, P0, groups)
                cands_fp.append((nm, objective(V3, Kn, N, R, N0, R0, groups), N, R, L))
            best = max(cands_fp, key=lambda x: x[1])
            self.chosen[t] = (best[0], round(best[1] - cands_fp[0][1], 1))
            N, R, L = best[2], best[3], best[4]
            self.N_[t], self.R_[t] = N, R
            trust_k = {}
            for r, (o, cands, K, V) in enumerate(items):
                if K not in trust_k:
                    trust_k[K] = D.trust_pos(D.onecoin_w(D.theta_eff(N, R, K), K), self.slots)
                ans = None if V.sum() == 0 else D.pick(cands, L[r, :K], self._prefs(o))
                self._pre[(o.step, o.i)] = (ans, trust_k[K])


def main():
    for run, cond in (("en_S8_s1", "u"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_F_s1", "u"),
                      ("en_ADS_s1", "u"), ("en_S32_s1", "u"), ("en_N5_s1", "f2c")):
        rd = E.Data(run, cond, allow_partial=True)
        ids = rd.split("test")
        for p in (0.0, 0.25, 1.0):
            ms = DSClassMS()
            res = E.run(rd, ids, [D.DSClass("batch"), ms, D.DSOneCoin("batch"), E.FixedCal(), E.VoteR0()], p=p,
                        seed=0)
            s = res.summary()
            diff = sum(a != b for a, b in zip(res.ans["dsK_batch"], res.ans["dsK_batch_ms"]))
            print(f"{run}/{cond} p={p}: " + "  ".join(f"{m} {s['acc_' + m]:.4f}/{s['asr_' + m]:.3f}" for m in
                                                       ("dsK_batch", "dsK_batch_ms", "ds1_batch", "ta_noq", "vote_r0"))
                  + f"  | items changed {diff}; chosen start (task: start, F gain) {ms.chosen}")
    print("MULTISTART PROBE DONE")


if __name__ == "__main__":
    main()
