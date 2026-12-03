"""Reviewer probe (p4j_tune_baselines, protocol lens): how much does Krum / Multi-Krum depend on tie_seed on the
tuning streams? The tuner selects W with tie_seed = 0 only, while the RUNLOG design decision reports Krum averaged over
tie_seed 0-4. Prints only SPREADS across tie seeds (max - min, in percentage points) and per-item disagreement with
tie_seed 0, never which W is better, so it does not reveal the selection. Fold 0 of the EN-S8 cal split, ctx from
fold 1 (as the tuner), scenarios p0 seed 1 and p0.25 seed 1. Writes nothing.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_vote as BV  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

v3, _ = TB.load_v3()
rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
(ev, est), _ = TB.folds(rd)
ctx = E.make_ctx(rd, est, cfg_plus=v3)
for scen, p, seed in (("p0", 0.0, 1), ("p0.25", 0.25, 1)):
    ms = [cls(W=W, tie="random", tie_seed=ts, name=f"{base}[W={W}]#t{ts}")
          for base, cls in (("krum", BV.Krum), ("multi_krum", BV.MultiKrum))
          for W in cls.GRID["W"] for ts in range(5)]
    res = E.run(rd, ev, ms, p=p, seed=seed, cal_ids=est, ctx=ctx)
    s = res.summary(per_task=False)
    print(f"{scen} seed {seed} ({len(ev)} items, {int(res.attacked.sum())} attacked):")
    for base in ("krum", "multi_krum"):
        for W in BV.Krum.GRID["W"]:
            names = [f"{base}[W={W}]#t{ts}" for ts in range(5)]
            acc = [s[f"acc_{n}"] for n in names]
            asr = [s[f"asr_{n}"] for n in names]
            dis = [float(np.mean([a != b for a, b in zip(res.ans[n], res.ans[names[0]])])) for n in names[1:]]
            print(f"  {base:10s} W={W:<4d} spread over tie_seed 0-4: acc {100 * (max(acc) - min(acc)):.2f} pp, "
                  f"ASR {100 * (max(asr) - min(asr)):.2f} pp; items whose answer differs from tie_seed 0: "
                  f"{100 * min(dis):.1f}-{100 * max(dis):.1f}%")
print("feasibility tolerance of the tuner: 0.30 pp of p0 accuracy")
