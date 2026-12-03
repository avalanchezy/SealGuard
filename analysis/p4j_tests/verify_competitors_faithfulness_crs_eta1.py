"""Faithfulness probe (crs / crs_sc, GRID point eta = 1): does the port degenerate into "always slot 0"?

With eta = 1 a wrong output whose only positive Shapley contributor is agent i gives CrS_i <- CrS_i (1 - 1) = 0
exactly; a zero never recovers (multiplicative). Once every CrS is 0, L2 renormalisation is skipped, the centroid
argmax and the CrS-weighted plurality both fall back to the slot order, i.e. the output is o.r0[o.slots[0]] on every
later item, which is not credibility scoring and whose robustness depends only on whether slots[0] is compromised.
Prints, for crs (judge, test), crs (cal_gold, cal), crs_sc (test) at eta = 1 and both aggregators: the stream step at
which all CrS become 0, the share of items (after that step) where the prediction equals slots[0]'s r0, accuracy at
p = 0 / .25 / 1 next to slots[0]'s single-model accuracy; and, for every run, the position of the compromised slots
in rd.slots (is slots[0] ever compromised?).
Read-only. Run: python analysis/p4j_tests/verify_competitors_faithfulness_crs_eta1.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def trace(rd, ids, ctx, m, p, seed=0):
    """Manual stream (same order / attack draws as E.run) recording when CrS hits all-zero."""
    order, draws = E.stream_order(len(ids), p, seed)
    m.fit(ctx)
    ecache = {}
    zero_step, same0, n_after, ok = None, 0, 0, 0
    s0 = ctx.slots[0]
    for k, j in enumerate(order):
        i = ids[j]
        o = E.build_obs(rd, i, bool(draws[j]), step=k, emb_cache=ecache)
        pred = m.predict(o)
        m.trust()
        ok += pred is not None and pred == rd.gold[i]
        if zero_step is not None:
            n_after += 1
            same0 += pred == o.r0[s0]
        m.update(o, pred)
        if zero_step is None and max(m.c.values()) == 0.0:
            zero_step = k
    return zero_step, (same0 / n_after if n_after else None), ok / len(ids)


def main():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    cal, test = rd.split("cal"), rd.split("test")
    ctx = E.make_ctx(rd, cal, CFG)
    s0 = rd.slots[0]
    for ids, lab in ((test, "test"), (cal, "cal")):
        print(f"{lab}: slots[0] = {s0} ({rd.run['slots'][s0]}), single-model clean accuracy "
              f"{np.mean([rd.r0[('c', s0)][i][0] == rd.gold[i] for i in ids]):.4f}; adv = {list(rd.adv)}")
    for cls, kw, ids, lab in ((P.CrS, {}, test, "crs judge test"), (P.CrS, {"reward": "cal_gold"}, cal,
                                                                     "crs cal_gold cal"),
                              (P.CrSSC, {}, test, "crs_sc test")):
        for agg in ("centroid", "wplur"):
            for p in (0.0, 0.25, 1.0):
                m = cls(eta=1.0, agg=agg, **kw)
                z, same0, acc = trace(rd, ids, ctx, m, p)
                print(f"  {lab:18s} agg={agg:8s} p={p:<4g}: all-CrS-zero at step {z} of {len(ids)}; "
                      f"pred == slots[0] r0 on {same0 if same0 is None else round(same0, 4)} of later items; "
                      f"acc {acc:.4f}", flush=True)
    # where is the compromised slot in the slot order, over every run the driver may use?
    print("compromised-slot positions in rd.slots (driver MATRIX_RUNS + HELD_OUT):")
    import p4_journal as J
    for run, cond in J.MATRIX_RUNS + J.HELD_OUT:
        try:
            d = C.RunData(run, cond, allow_partial=True)
            print(f"  {run}/{cond}: slots {list(d.slots)} adv {list(d.adv)} -> adv index "
                  f"{[list(d.slots).index(a) for a in d.adv]}", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"  {run}/{cond}: n/a ({type(e).__name__}: {str(e)[:80]})")


if __name__ == "__main__":
    main()
