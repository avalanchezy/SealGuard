"""Probe (reviewer): per-run round availability, confidence scales, target==gold rates, judge parse rates."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402

RUNS = [("en_S8_s1", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"),
        ("en_N5_s1", "f2i"), ("en_SL_s1", "l"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_S8_s2", "u"),
        ("en_S8_s3", "u"), ("en_S32_s1", "u")]

for run, ac in RUNS:
    try:
        rd = E.Data(run, ac, allow_partial=True)
    except Exception as e:  # noqa: BLE001
        print(f"{run}/{ac}: LOAD FAIL {type(e).__name__}: {str(e)[:200]}")
        continue
    test, cal = rd.split("test"), rd.split("cal")
    print(f"\n=== {run}/{ac}: R={rd.R} conds={rd.conds} variants={rd.variants()} adv={list(rd.adv)} "
          f"ids={len(rd.ids)} test={len(test)} cal={len(cal)} judges={sorted(rd.judge)}")
    for (c, s, r), d in sorted(rd.rounds.items()):
        cf = [v[1] for v in d.values()]
        nn = [x for x in cf if x is not None]
        ans_none = np.mean([v[0] is None for v in d.values()])
        cov = sum(i in d for i in test)
        print(f"  round ({c},{s},{r}): n={len(d)} test_cov={cov}/{len(test)} ans_None={ans_none:.3f} "
              f"conf_None={1 - len(nn) / max(1, len(cf)):.3f} conf_min={min(nn) if nn else None} "
              f"conf_max={max(nn) if nn else None} frac>1={np.mean([x > 1 for x in nn]) if nn else 0:.3f} "
              f"uniq={len(set(nn))}")
    for s in rd.adv:
        eq = [rd.tgt[s][i] == rd.gold[i] for i in test]
        print(f"  target==gold for adv {s} on test: {np.mean(eq):.4f} ({sum(eq)})")
    names = [m.name for m in B.debate_methods(rd, test, round1=True)]
    print("  factory(test, round1):", names)
    for m in [B.DebateMAD(R=1), B.DebateMAD(), B.ReConcile(), B.ReConcile(R=1), B.HonestOracle(), B.DeepSeekAlone()]:
        r = m.requires(rd, test)
        if r is not True:
            print(f"    skip {m.name}: {r}")
