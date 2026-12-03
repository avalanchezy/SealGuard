"""Reviewer probe (p4j_tune_baselines): sensitivity of the Krum / Multi-Krum W selection to the tie seed.
The tuner selects W with tie='random', tie_seed=0 only; the RUNLOG design decision reports Krum averaged over
tie_seed 0-4. For every tie_seed 0-4 this streams all W variants of both classes through the tuner's own protocol
(TB.folds / TB.scenario_list / ctx per fold, one E.run per (fold, scenario) with all 40 instances), aggregates with
TB.aggregate, applies TB.select per seed and on the tie-seed-averaged numbers. Read-only.
"""
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_vote as BV  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

SEEDS = (0, 1, 2, 3, 4)

if __name__ == "__main__":
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    fl = TB.folds(rd)
    classes = [("krum", BV.Krum), ("multi_krum", BV.MultiKrum)]
    names = []
    t = time.perf_counter()
    passes = []
    for fold, (ev, est) in enumerate(fl):
        ctx = E.make_ctx(rd, est, cfg_plus=v3)
        for name, p, sched, seed in TB.scenario_list(len(ev), False):
            ms = []
            for base, cls in classes:
                for pt in TB.grid_points(cls):
                    for ts in SEEDS:
                        nm = f"{TB.variant_name(base, pt)}@{ts}"
                        ms.append(cls(**pt, tie="random", tie_seed=ts, name=nm))
            names = [m.name for m in ms]
            res = E.run(rd, ev, ms, p=p, seed=seed, schedule=sched, cal_ids=est, ctx=ctx)
            s = res.summary(per_task=False)
            stats = {m: dict(acc=s[f"acc_{m}"], asr=s[f"asr_{m}"], clean_hit=s[f"clean_hit_{m}"], fq=None)
                     for m in res.ans}
            passes.append(dict(idx=len(passes), fold=fold, scenario=name, seed=seed, stats=stats))
    print(f"{len(passes)} passes in {time.perf_counter() - t:.0f}s")
    det = TB.aggregate(passes, names)
    for base, cls in classes:
        pts = TB.grid_points(cls)
        per_seed_winner = {}
        avg_rows = []
        for ts in SEEDS:
            rows = []
            for order, pt in enumerate(pts):
                nm = f"{TB.variant_name(base, pt)}@{ts}"
                p0, obj, acc = TB.score(det[nm])
                rows.append(dict(name=TB.variant_name(base, pt), order=order, p0_acc=p0, obj=obj, mean_acc=acc))
            win, _ = TB.select(rows)
            per_seed_winner[ts] = (win["name"], round(win["obj"], 4),
                                   {r["name"].split("[")[1][:-1]: (round(r["obj"], 4), round(r["p0_acc"], 4),
                                                                   r["feasible"]) for r in rows})
        for order, pt in enumerate(pts):
            sc = [TB.score(det[f"{TB.variant_name(base, pt)}@{ts}"]) for ts in SEEDS]
            avg_rows.append(dict(name=TB.variant_name(base, pt), order=order, p0_acc=float(np.mean([x[0] for x in sc])),
                                 obj=float(np.mean([x[1] for x in sc])), mean_acc=float(np.mean([x[2] for x in sc]))))
        win, _ = TB.select(avg_rows)
        for ts, (w, o, tab) in per_seed_winner.items():
            print(f"{base:10s} tie_seed {ts}: winner {w:22s} obj {o:.4f}   (obj, p0 acc, feasible) {tab}")
        print(f"{base:10s} averaged over tie_seed 0-4: winner {win['name']}  "
              + str({r['name']: (round(r['obj'], 4), round(r['p0_acc'], 4), r['feasible']) for r in avg_rows}))
