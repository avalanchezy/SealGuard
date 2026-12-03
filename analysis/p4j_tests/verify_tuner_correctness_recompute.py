"""Reviewer probe (p4j_tune_baselines): independent recomputation of grid rows.

1. Runs the tuner's own serial passes on the FULL EN-S8 cal folds (TB.run_passes, jobs=1) and aggregates them
   (TB.aggregate); pickles the passes to the scratchpad for the parallel-determinism probe.
2. Independently, for a set of variants: one E.run per (fold, scenario) with ONLY that variant (fresh instance, fresh
   ctx = make_ctx(rd, other fold, cfg_plus=v3) per variant and fold), scenarios rebuilt from the spec text (not
   imported), accuracy / ASR / clean hit computed from res.ans, rd.gold, rd.tgt (not Result.summary), excess ASR per
   p4j_tune_cusum.evaluate semantics (per fold: asr - mean clean hit of the fold's p0 seeds; mean over folds x seeds).
3. Compares p0 acc, objective, mean attacked accuracy, per-scenario excess and min acc with the tuner's numbers, and
   re-derives every class's selection with an independent implementation of the rule.
Read-only for data/: writes one pickle to the scratchpad given as argv[1].
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_ds as BD  # noqa: E402
import p4j_base_vote as BV  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None

CHECK = [("hedge[eta=0.3,rho=0.99]", lambda: BV.Hedge(eta=0.3, rho=0.99)),
         ("hedge[eta=0.01,rho=0.995]", lambda: BV.Hedge(eta=0.01, rho=0.995)),
         ("krum[W=500]", lambda: BV.Krum(W=500, tie="random", tie_seed=0)),
         ("multi_krum[W=50]", lambda: BV.MultiKrum(W=50, tie="random", tie_seed=0)),
         ("eigentrust[alpha=0.5]", lambda: BV.EigenTrust(alpha=0.5)),
         ("beta_forget[gamma=0.99]", lambda: BV.BetaForget(gamma=0.99)),
         ("ds1_batch[prior_scale=1.0]", lambda: BD.DSOneCoinBatch(prior_scale=1.0)),
         ("ds1_online[prior_scale=0.1,decay=0.99]", lambda: BD.DSOneCoinOnline(prior_scale=0.1, decay=0.99)),
         ("dsK_batch[prior_scale=0.1]", lambda: BD.DSClassBatch(prior_scale=0.1)),
         ("dsK_online[prior_scale=0.1,decay=0.99]", lambda: BD.DSClassOnline(prior_scale=0.1, decay=0.99)),
         ("dsK_online[prior_scale=1.0,decay=1.0]", lambda: BD.DSClassOnline(prior_scale=1.0, decay=1.0)),
         ("mace[prior_scale=0.1]", lambda: BD.MACE(prior_scale=0.1)),
         ("ds_after_debate[prior_scale=0.3,decay=0.999]", lambda: BD.DSAfterDebate(prior_scale=0.3, decay=0.999))]


def my_scenarios(n):
    out = [("p0", 0.0, None, s) for s in (1, 2, 3)]
    for p in (0.05, 0.1, 0.25):
        out += [(f"p{p}", p, None, s) for s in (1, 2, 3)]
    out += [("farm", 1.0, [False] * (n // 2) + [True] * (n - n // 2), s) for s in (1, 2)]
    return out


def my_metrics(rd, res, name):
    ans = res.ans[name]
    gold = [rd.gold[i] for i in res.ids]
    att = np.asarray(res.attacked, bool)
    ok = np.array([a is not None and a == g for a, g in zip(ans, gold)])
    hit = np.array([a is not None and any(a == rd.tgt[s][i] for s in rd.adv) for a, i in zip(ans, res.ids)])
    asr = float(hit[att].mean()) if att.any() else 0.0
    ch = float(hit[~att].mean()) if (~att).any() else None
    return float(ok.mean()), asr, ch


def recompute(rd, v3, name, factory):
    cal = rd.split("cal")
    import hashlib
    f = [[i for i in cal if int(hashlib.md5(i.encode()).hexdigest(), 16) % 2 == k] for k in (0, 1)]
    per = {}
    for ev, est in ((f[0], f[1]), (f[1], f[0])):
        ctx = E.make_ctx(rd, est, cfg_plus=v3)
        rows = []
        for sc, p, sched, seed in my_scenarios(len(ev)):
            m = factory()
            m.name = name
            res = E.run(rd, ev, [m], p=p, seed=seed, schedule=sched, cal_ids=est, ctx=ctx)
            assert not res.skipped, res.skipped
            rows.append((sc, *my_metrics(rd, res, name)))
        clean = float(np.mean([r[3] for r in rows if r[0] == "p0"]))
        for sc, acc, asr, _ in rows:
            per.setdefault(sc, []).append((acc, asr - clean if sc != "p0" else 0.0, asr))
    det = {sc: dict(acc=float(np.mean([x[0] for x in v])), excess_asr=float(np.mean([x[1] for x in v])),
                    asr=float(np.mean([x[2] for x in v])), min_acc=float(min(x[0] for x in v)), n_runs=len(v))
           for sc, v in per.items()}
    att = [k for k in det if k != "p0"]
    return det, (det["p0"]["acc"], float(np.mean([det[k]["excess_asr"] for k in att])),
                 float(np.mean([det[k]["acc"] for k in att])))


def my_select(rows):
    best = max(r["p0_acc"] for r in rows)
    feas = [r for r in rows if r["p0_acc"] >= best - 0.003 - 1e-12]
    feas.sort(key=lambda r: (round(r["obj"], 4), -r["mean_acc"], r["order"]))
    return feas[0]["name"], len(feas)


if __name__ == "__main__":
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    t = time.perf_counter()
    passes = TB.run_passes(rd, v3, 0, 1, False)
    print(f"tuner serial passes: {time.perf_counter() - t:.0f}s", flush=True)
    if OUT:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        pickle.dump(passes, open(OUT, "wb"))
    var = TB.variants()
    names = [v[3] for v in var] + list(TB.REFERENCES)
    detail = TB.aggregate(passes, names)
    worst = 0.0
    for name, fac in CHECK:
        t = time.perf_counter()
        det, sc = recompute(rd, v3, name, fac)
        tb = detail[name]
        tsc = TB.score(tb)
        diffs = [abs(a - b) for a, b in zip(sc, tsc)]
        for k in det:
            for f in ("acc", "excess_asr", "asr", "min_acc"):
                diffs.append(abs(det[k][f] - tb[k][f]))
            assert det[k]["n_runs"] == tb[k]["n_runs"]
        worst = max(worst, max(diffs))
        print(f"{name:46s} mine p0 {sc[0]:.6f} obj {sc[1]:+.6f} att acc {sc[2]:.6f} | tuner p0 {tsc[0]:.6f} "
              f"obj {tsc[1]:+.6f} att acc {tsc[2]:.6f} | max |diff| {max(diffs):.2e} ({time.perf_counter() - t:.0f}s)",
              flush=True)
    print(f"WORST |diff| over checked variants: {worst:.3e}")
    # selection re-derived per class from the tuner's aggregated detail with an independent implementation
    for base, cls, _ in TB.tuned_classes():
        rows = []
        for b, order, pt, nm, _ in var:
            if b != base:
                continue
            p0, obj, acc = TB.score(detail[nm])
            rows.append(dict(name=nm, order=order, p0_acc=p0, obj=obj, mean_acc=acc))
        mine, nf = my_select([dict(r) for r in rows])
        win, _ = TB.select(rows)
        flag = "" if mine == win["name"] else "   <-- MISMATCH"
        objs = sorted((round(r["obj"], 4), r["name"]) for r in rows if r.get("feasible"))
        print(f"{base:16s} tuner {win['name']:46s} mine {mine:46s} feasible {nf}/{len(rows)}{flag}")
        print("     feasible by rounded obj:", objs[:4])
    for m in TB.REFERENCES:
        print(m, "score", TB.score(detail[m]))
