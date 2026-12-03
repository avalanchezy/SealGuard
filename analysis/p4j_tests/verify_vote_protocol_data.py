"""Probe (reviewer of p4j_base_vote): per-run round-0 confidence scale, None rates, cal/test sizes, tasks."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402

RUNS = [("en_S8_s1", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"),
        ("en_N5_s1", "f2i"), ("en_SL_s1", "l"), ("en_S3_s1", "u"), ("en_S3_s1", "g"), ("en_A12_s1", "u"),
        ("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_S32_s1", "u")]

for run, ac in RUNS:
    try:
        rd = E.Data(run, ac, allow_partial=True)
    except Exception as e:  # noqa: BLE001
        print(f"{run}/{ac}: LOAD FAIL {type(e).__name__}: {str(e)[:200]}")
        continue
    test, cal = rd.split("test"), rd.split("cal")
    tasks = sorted(set(rd.task.values()))
    print(f"\n=== {run}/{ac}: N={rd.N} slots={rd.slots} adv={dict(rd.adv)} ids={len(rd.ids)} test={len(test)} "
          f"cal={len(cal)} dropped={rd.n_dropped} tasks={tasks}")
    for t in tasks:
        print(f"   task {t}: cal={sum(rd.task[i] == t for i in cal)} test={sum(rd.task[i] == t for i in test)}")
    for (c, s), d in sorted(rd.r0.items()):
        vals = [d[i] for i in rd.ids]
        cf = [v[1] for v in vals if v[1] is not None]
        an = np.mean([v[0] is None for v in vals])
        print(f"  r0 ({c},{s}): ans_None={an:.4f} conf_None={1 - len(cf) / len(vals):.4f} "
              f"conf_min={min(cf) if cf else None} conf_max={max(cf) if cf else None} "
              f"frac>1={np.mean([x > 1 for x in cf]) if cf else 0:.4f} frac==1={np.mean([x == 1 for x in cf]) if cf else 0:.4f} "
              f"uniq={len(set(cf))}")
    for s in rd.slots:
        ex = [rd.extra[s][i] for i in rd.ids]
        print(f"  extra {s}: k={len(ex[0])} None={np.mean([x is None for e in ex for x in e]):.4f}")
