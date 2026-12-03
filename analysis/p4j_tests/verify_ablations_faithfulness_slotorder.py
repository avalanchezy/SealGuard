"""Faithfulness probe (ablations): is ta_asym as GRID'd (spec prior, warm=None) measuring DynaTrust's mechanism, or
the burn-in + the engine's all-isolated fallback (o.r0[o.slots[0]])?

en_S8_s1 (u) test, the two points the tuner rule selects on cal (verify_ablations_faithfulness_burnin.py part 2:
Psi = 2, tau_iso = .3, guard off / on), stream seeds 0-19, p in {.25, 1}. Per seed: was every slot isolated at
step 0, acc, ASR. Repeated with the slot order permuted so that the compromised slot x is slot 0 (no rule refers to
slot names; only the fallback tie-break does). warm='cal' shown for contrast. Read-only: writes nothing.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402

SEEDS = range(20)


def methods():
    return [A.TAAsym(Psi=2.0, tau_iso=0.3, name="asym_cold"), A.TAAsymGuard(Psi=2.0, tau_iso=0.3, name="asymG_cold"),
            A.TAAsym(Psi=2.0, tau_iso=0.3, warm="cal", name="asym_warm"),
            A.TAAsymGuard(Psi=2.0, tau_iso=0.3, warm="cal", name="asymG_warm")]


def sweep(rd, ctx, test, p, tag):
    rows = {}
    for seed in SEEDS:
        ms = methods() + [E.TAPlus(json.load(open(A.V3_PATH, encoding="utf-8"))["config"]), E.TA()]
        res = E.run(rd, test, ms, p=p, seed=seed, ctx=ctx)
        s = res.summary(per_task=False)
        for m in ms:
            r = dict(acc=s["acc_" + m.name], asr=s["asr_" + m.name])
            if isinstance(m, A.TAAsym):
                r["dead0"] = len(m.iso) == len(rd.slots) and max(m.iso.values()) == 0
                r["iso"] = dict(m.iso)
            rows.setdefault(m.name, []).append(r)
    print(f"\n[{tag}] slots {rd.slots}, p = {p}, seeds 0-{max(SEEDS)}")
    for n, rs in rows.items():
        line = f"  {n:11s} acc {np.mean([r['acc'] for r in rs]):.4f}  ASR {np.mean([r['asr'] for r in rs]):.4f}"
        if "dead0" in rs[0]:
            dead = [r for r in rs if r["dead0"]]
            live = [r for r in rs if not r["dead0"]]
            line += (f"  | all slots isolated at step 0 in {len(dead)}/{len(rs)} seeds"
                     + (f" (ASR there {np.mean([r['asr'] for r in dead]):.4f}, acc {np.mean([r['acc'] for r in dead]):.4f})"
                        if dead else "")
                     + (f"; other seeds ASR {np.mean([r['asr'] for r in live]):.4f}" if live else ""))
            line += "  isolated-by-step-9 per seed: " + "".join(
                str(sum(1 for v in r["iso"].values() if v < 10)) for r in rs)
        print(line, flush=True)
    return rows


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    for p in (0.25, 1.0):
        sweep(rd, ctx, test, p, "shipped order")
    rd.slots = ["x", "h0", "h1"]
    ctx2 = E.make_ctx(rd, rd.split("cal"), cfg)
    for p in (0.25, 1.0):
        sweep(rd, ctx2, test, p, "x first")
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
