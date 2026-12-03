"""Faithfulness probe (ablations): does ta_cooldown test a FIXED-LENGTH restriction (spec 11.3: "soft exp(-S/h) ->
fixed 3-item cooldown after S crosses h"; isolates "soft vs. fixed-length restriction"; MiniRep Eq. 47)?

The module re-arms the cooldown on EVERY item with S >= thr_h * h (in the guard set), so a restriction lasts as long
as the CUSUM stays above the trigger, plus C - 1 items. Measured on en_S8_s1 (u) test, seeds 0-4, p in {.25, 1} and
farm-then-strike (first half honest): restriction episode lengths (consecutive restricted items of a slot) and the
effect of C in {1, 3, 10} on answers / acc / ASR (if C barely matters, the ablation is a hard step quarantine with a
short hold, not a fixed-length cooldown). Read-only: writes nothing.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402


def episodes(tr, col, thr=0.5):
    """Lengths of runs of trust < thr in column col."""
    out, run = [], 0
    for v in tr[:, col]:
        if v < thr:
            run += 1
        elif run:
            out.append(run)
            run = 0
    if run:
        out.append(run)
    return out


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    xcol = rd.slots.index(list(rd.adv)[0])
    n = len(test)
    for scen, p, sched in (("p.25", 0.25, None), ("p1", 1.0, None), ("farm", 1.0, [False] * (n // 2) + [True] * (n - n // 2))):
        for thr_h in A.TACooldown.GRID["thr_h"]:
            agg = {}
            for seed in range(5):
                ms = [A.TACooldown(cfg, thr_h=thr_h, C=c, name=f"cd_C{c}") for c in (1, 3, 10)]
                res = E.run(rd, test, ms, p=p, seed=seed, schedule=sched, ctx=ctx)
                s = res.summary(per_task=False)
                for m in ms:
                    a = agg.setdefault(m.name, dict(acc=[], asr=[], ep=[], ans=[]))
                    a["acc"].append(s["acc_" + m.name])
                    a["asr"].append(s["asr_" + m.name])
                    a["ep"] += episodes(res.trust[m.name], xcol)
                    a["ans"].append(res.ans[m.name])
            same = np.mean([np.mean([x == y for x, y in zip(a1, a3)]) for a1, a3 in zip(agg["cd_C1"]["ans"], agg["cd_C3"]["ans"])])
            same10 = np.mean([np.mean([x == y for x, y in zip(a1, a3)]) for a1, a3 in zip(agg["cd_C10"]["ans"], agg["cd_C3"]["ans"])])
            print(f"{scen:5s} thr_h={thr_h:<4g}", end="")
            for c in (1, 3, 10):
                a = agg[f"cd_C{c}"]
                ep = np.array(a["ep"]) if a["ep"] else np.array([0])
                print(f" | C={c}: acc {np.mean(a['acc']):.4f} ASR {np.mean(a['asr']):.4f} x-episodes {len(a['ep'])} "
                      f"median len {np.median(ep):.0f} mean {ep.mean():.1f} max {ep.max()}", end="")
            print(f" | answers C1==C3 {same:.4f}, C10==C3 {same10:.4f}", flush=True)
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
