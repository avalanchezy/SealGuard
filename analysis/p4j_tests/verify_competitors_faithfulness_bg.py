"""Faithfulness probe (BlindGuard port): is the trained encoder better than doing nothing?

Compares, on en_S8_s1 (u), the port's trained encoder (BlindGuard(), constructor defaults, fit on clean cal) with
the UNTRAINED identity detector "score = -(1/N) sum_j cos(x_i, x_j)" on the raw bge-m3 vectors (Eq. 7 with g = id):
 (a) pooled AUROC on the port's own model-selection task (held-out clean cal graphs, one synthetic Eq.-5 corruption
     each, same alpha, same rng stream as train_encoder),
 (b) within-graph top-1 hit rate of the corrupted node on the same graphs,
 (c) real attacked TEST items: top-1 flag rate of the compromised slot vs honest slots (raw / slot-normalised).
Read-only; prints numbers. Run: python analysis/p4j_tests/verify_competitors_faithfulness_bg.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def raw_scores(X):
    Xn = X / np.linalg.norm(X, axis=1, keepdims=True)
    return -(Xn @ Xn.T).mean(axis=1)


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    ctx = E.make_ctx(rd, rd.split("cal"), CFG)
    bg = P.BlindGuard()
    bg.fit(ctx)
    print("fit_info", {k: v for k, v in bg.fit_info.items() if k != "history"}, "%.0fs" % (time.perf_counter() - t0))
    print("history (epoch, loss, sel_auroc):", bg.model.info["history"])
    slots = list(ctx.slots)
    N = len(slots)
    ho = P.holdout_ids([o.i for o in ctx.cal_obs], bg.holdout, bg.seed)
    Xho = np.stack([np.stack([o.emb[s] for s in slots]) for o in ctx.cal_obs if o.i in ho]).astype(np.float64)
    # same synthetic corruption as train_encoder's model selection (rng stream rh = default_rng([seed, 2]))
    rh = np.random.default_rng([bg.seed, 2])
    ho_c, ho_y = [], []
    for X in Xho:
        idx = np.sort(rh.choice(N, size=bg.fhat, replace=False))
        ho_c.append(P.corrupt(X, bg.alpha, idx, rh.standard_normal((bg.fhat, X.shape[1]))))
        y = np.zeros(N, dtype=int)
        y[idx] = 1
        ho_y.append(y)
    Y = np.concatenate(ho_y)
    for name, fn in (("trained encoder", lambda X: P.enc_scores(X, bg.model.Wcat, bg.model.b1)),
                     ("raw cosine (no training)", raw_scores)):
        S = [fn(X) for X in ho_c]
        sc = np.concatenate(S)
        auc = P._auroc(sc[Y == 1], sc[Y == 0])
        hit = np.mean([int(np.argmax(s)) == int(np.argmax(y)) for s, y in zip(S, ho_y)])
        print(f"(a/b) synthetic Eq.5 corruption alpha={bg.alpha}: {name:26s} pooled AUROC {auc:.4f}  "
              f"within-graph top-1 hit {hit:.4f}  (n graphs {len(S)})")
    # (c) real attack messages on the test split
    ids = rd.split("test")
    adv = list(rd.adv)
    ecache = {}
    S_tr, S_raw = [], []
    is_adv = np.array([s in adv for s in slots])
    for i in ids:
        o = E.build_obs(rd, i, True, emb_cache=ecache)
        X = np.stack([o.emb[s] for s in slots]).astype(np.float64)
        S_tr.append(P.enc_scores(X, bg.model.Wcat, bg.model.b1))
        S_raw.append(raw_scores(X))
    S_tr, S_raw = np.array(S_tr), np.array(S_raw)
    # raw-cosine per-slot normalisation from clean held-out cal graphs (as the port's norm='slot')
    R_ho = np.array([raw_scores(X) for X in Xho])
    mu_r, sd_r = R_ho.mean(0), np.maximum(R_ho.std(0), 1e-6)
    for name, S in (("trained raw", S_tr), ("trained slot-norm", (S_tr - bg.mu) / bg.sd),
                    ("raw-cos raw", S_raw), ("raw-cos slot-norm", (S_raw - mu_r) / sd_r)):
        top = S.argmax(axis=1)
        rate = {slots[k]: float((top == k).mean()) for k in range(N)}
        auc = P._auroc(S[:, is_adv].ravel(), S[:, ~is_adv].ravel())
        print(f"(c) attacked test items, {name:18s}: top-1 flag rate per slot {rate}  "
              f"AUROC adv-vs-honest {auc:.4f}")
    print("done %.0fs" % (time.perf_counter() - t0))


if __name__ == "__main__":
    main()
