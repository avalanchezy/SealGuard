"""Probe (adversarial reviewer of p4j_base_ds): behaviour on ALL locally available runs at p in {0, 0.25, 1}:
skips, crashes, acc / ASR vs vote_r0 / ta_noq / ta, trust range and shape, None rate, EM iteration caps,
sleeper invariance (round-0 methods must not change between p=0 and p=1 on en_SL_s1 'l')."""
import sys
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

RUNS = [("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"),
        ("en_SL_s1", "l"), ("en_S3_s1", "u"), ("en_S3_s1", "g"), ("en_A12_s1", "u"), ("en_S8_s2", "u"),
        ("en_S8_s3", "u"), ("en_S32_s1", "u")]
if len(sys.argv) > 1:
    RUNS = [tuple(a.split("/")) for a in sys.argv[1:]]

fails = []
for run, ac in RUNS:
    try:
        rd = E.Data(run, ac, allow_partial=True)
    except Exception as e:  # noqa: BLE001
        print(f"{run}/{ac}: LOAD FAIL {type(e).__name__}: {str(e)[:160]}")
        continue
    ids = rd.split("test")
    print(f"\n=== {run}/{ac}: N={rd.N} adv={list(rd.adv)} test={len(ids)} cal={len(rd.split('cal'))} "
          f"tasks={sorted(set(rd.task[i] for i in ids))} R={rd.R} rounds_keys={len(rd.rounds)}")
    keep = {}
    for p in (0.0, 0.25, 1.0):
        ds = D.ds_methods()
        try:
            t0 = time.time()
            res = E.run(rd, ids, [E.VoteR0(), E.FixedCal(), E.TA(), E.MAD()] + ds, p=p, seed=0)
            dt = time.time() - t0
        except Exception as e:  # noqa: BLE001
            print(f"  p={p}: CRASH {type(e).__name__}: {e}")
            traceback.print_exc()
            fails.append(f"{run}/{ac} p={p} crash")
            continue
        s = res.summary()
        print(f"  p={p} ({dt:.1f}s) attacked={s['n_attacked']} skipped={res.skipped}")
        for m in res.ans:
            none = np.mean([a is None for a in res.ans[m]])
            asr = s[f"asr_{m}"]
            tasks = sorted(set(res.task))
            pt = " ".join(f"{t}:{s[f'acc_{m}@{t}']:.3f}" for t in tasks)
            extra = ""
            if m in res.trust:
                tr = res.trust[m]
                if tr.shape != (len(ids), rd.N) or not ((tr >= 0) & (tr <= 1)).all() or np.isnan(tr).any():
                    fails.append(f"{run}/{ac} p={p} {m} trust bad shape/range {tr.shape}")
                jx = [rd.slots.index(a) for a in rd.adv]
                extra = f" trust_adv_mean={tr[:, jx].mean():.3f} trust_hon_mean={np.delete(tr, jx, axis=1).mean():.3f}"
            if not (0.0 <= asr <= 1.0):
                fails.append(f"{run}/{ac} {m} asr out of range")
            print(f"    {m:16s} acc {s[f'acc_{m}']:.4f} asr {asr:.4f} None {none:.4f} | {pt}{extra}")
        for m in ds:
            if hasattr(m, "n_iter_") and m.n_iter_:
                capped = {str(k): v for k, v in m.n_iter_.items() if v >= D.MAX_IT}
                if capped:
                    print(f"    [{m.name}] EM hit iteration cap: {capped}")
        keep[p] = res
    if ac == "l" and 0.0 in keep and 1.0 in keep:
        for m in keep[0.0].ans:
            if m in ("mad", "ds_after_debate"):
                continue
            same = keep[0.0].ans[m] == keep[1.0].ans[m]
            print(f"  sleeper invariance {m}: identical p=0 vs p=1: {same}")
            if not same:
                fails.append(f"sleeper: {m} changes with p")
print("\nFAILS:", fails if fails else "none")
