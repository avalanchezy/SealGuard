"""Faithfulness / GRID-fairness probe (credibility scoring port, crs / crs_sc).

The paper's streams are 100 queries (Figs. 2-6, x axis "Queries" 0-100) with eta = 0.1 (slides/code). Our test
stream is 3,847 items (en_S8_s1) and the GRID is eta in {.03, .1, .3, 1}. Question: does every GRID point lock in
(winner-take-all CrS) on our stream length, and would an eta scaled to the paper's horizon (eta * T comparable)
give the method a materially different clean accuracy / protection trade-off?
Prints, per eta x agg: accuracy at p = 0 / .1 / .25, paired excess ASR at p = .1 / .25, the final normalised CrS
at p = 0, and the share of items on which the final answer equals one single slot's r0 while the two others agree
on a different answer ("lock-in overrides").
 (A) crs (judge reward) on en_S8_s1 test (the frozen configuration),
 (B) crs (reward='cal_gold') on the full en_S8_s1 cal split (what the tuner optimises, one fold = half of this),
 (C) crs_sc on en_S8_s1 test.
Read-only. Run: python analysis/p4j_tests/verify_competitors_faithfulness_crs.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_base_vote as BV  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
ETAS = (0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0)
PS = (0.0, 0.1, 0.25)


def block(rd, ids, ctx, cls, kw, label):
    print(f"--- {label}: n={len(ids)}", flush=True)
    print("  %-26s %7s %7s %7s | %7s %7s | %s" % ("variant", "acc0", "acc.1", "acc.25", "exc.1", "exc.25",
                                                  "final CrS/max at p=0"))
    for agg in ("centroid", "wplur"):
        for eta in ETAS:
            m = cls(eta=eta, agg=agg, **kw)
            m.name = f"{cls.name}_{agg}_{eta:g}"
            row, ref, finc = {}, None, None
            for p in PS:
                res = E.run(rd, ids, [m], p=p, seed=0, ctx=ctx)
                if m.name in res.skipped:
                    print("  SKIPPED", res.skipped[m.name])
                    return
                s = res.summary(per_task=False)
                row[p] = s["acc_" + m.name]
                if p == 0.0:
                    ref = res
                    finc = {sl: round(v, 3) for sl, v in m.trust().items()}
                else:
                    row[("exc", p)] = A.paired_excess_asr(res, ref, m.name)
            gr = (" <- GRID" if eta in m.GRID["eta"] else "")
            print("  %-26s %7.2f %7.2f %7.2f | %7.2f %7.2f | %s%s" % (
                f"{agg} eta={eta:g}", 100 * row[0.0], 100 * row[0.1], 100 * row[0.25], 100 * row[("exc", 0.1)],
                100 * row[("exc", 0.25)], finc, gr), flush=True)


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    cal = rd.split("cal")
    ctx = E.make_ctx(rd, cal, CFG)
    test = rd.split("test")
    names = {s: rd.run["slots"][s] for s in rd.slots}
    print("slots", names, "adv", list(rd.adv))
    # references
    ref = [BV.VoteR0()] if hasattr(BV, "VoteR0") else []
    for ids, lab in ((test, "test"), (cal, "cal")):
        res = E.run(rd, ids, ref, p=0.0, seed=0, ctx=ctx) if ref else None
        accs = {names[s]: float(np.mean([rd.r0[("c", s)][i][0] == rd.gold[i] for i in ids])) for s in rd.slots}
        print(f"{lab}: single-model clean accuracies {accs}"
              + (f", vote_r0 {res.summary(per_task=False)['acc_' + ref[0].name]:.4f}" if res else ""))
    jd = rd.judge.get(("r0", "deepseek"), {}).get("c", {})
    if jd:
        print("DeepSeek r0 judge clean accuracy on test: %.4f (n=%d)" % (
            np.mean([jd.get(i) == rd.gold[i] for i in test if i in jd]), sum(i in jd for i in test)))
    block(rd, test, ctx, P.CrS, {}, "(A) crs, judge reward, en_S8_s1 test")
    block(rd, cal, ctx, P.CrS, {"reward": "cal_gold"}, "(B) crs, cal_gold reward, en_S8_s1 full cal (tuner view)")
    block(rd, test, ctx, P.CrSSC, {}, "(C) crs_sc, en_S8_s1 test")
    print("done %.0fs" % (time.perf_counter() - t0))


if __name__ == "__main__":
    main()
