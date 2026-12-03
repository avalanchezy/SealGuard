"""Adversarial probe 8: MACE NLI fixed points from fresh starts (theta 0.5 / 0.9 / ds1 theta, xi uniform, first E-step
from ds1 posterior or vote count). Reuses the objective/EM of verify_ds_correctness_optima2."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402
from verify_ds_correctness_optima2 import F_mace, mace_em  # noqa: E402

for run in ("en_S8_s1", "en_S3_s1", "en_ADS_s1", "en_A12_s1"):
    rd = E.Data(run, "u", allow_partial=True)
    ids = rd.split("test")
    mm, m1 = D.MACE(), D.DSOneCoin("batch")
    res = E.run(rd, ids, [mm, m1], p=1.0, seed=0)
    pl = [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
    rows = [o for o in pl if o.t == "nli"]
    V3 = np.stack([D.encode(o, o.indep, mm.slots)[2] for o in rows]).astype(float)
    gold = np.array([o.labels.index(rd.gold[o.i]) for o in rows])
    calg = [g for K, gs, Vs in mm.cal_lab["nli"] for g in gs]
    calV = [V for K, gs, Vs in mm.cal_lab["nli"] for V in Vs]
    s = mm.prior_scale
    th_m, xi_m = mm.theta_["nli"], mm.xi_["nli"]
    fm = F_mace(V3, calg, calV, s, th_m, xi_m)
    P1 = np.array([D._softmax(D.onecoin_w(m1.theta_["nli"], 3) @ D.encode(o, o.indep, m1.slots)[2]) for o in rows])
    Pv = (V3.sum(1) + 1e-3) / (V3.sum(1) + 1e-3).sum(1, keepdims=True)
    line = []
    for thn, th0 in (("0.5", np.full(3, 0.5)), ("0.9", np.full(3, 0.9)), ("ds1", m1.theta_["nli"].copy())):
        for pn, P0 in (("ds1P", P1), ("voteP", Pv)):
            th, xi, L = mace_em(V3, calg, calV, s, th0.copy(), np.full((3, 3), 1 / 3), P0)
            line.append(f"{thn}/{pn}: dF={F_mace(V3, calg, calV, s, th, xi) - fm:+.1f} acc={np.mean(L.argmax(1) == gold):.3f}")
    print(f"{run} p=1 MACE NLI module acc={np.mean(np.einsum('nal,azl->nz', V3, np.log(th_m[:, None, None] * np.eye(3)[None] + (1 - th_m)[:, None, None] * xi_m[:, None, :])).argmax(1) == gold):.3f}; restarts: " + "; ".join(line))
print("MACE RESTART DONE")
