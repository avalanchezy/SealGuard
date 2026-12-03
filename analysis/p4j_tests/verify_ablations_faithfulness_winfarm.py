"""Faithfulness probe (ablations): ta_win under farm-then-strike / p = 1 at N = 3.

A-Trust's violation flag is a per-message content score (Sec. 3, 4.3); the port's flag is v_s = 1[r0_s != cons_{-s}]
with cons_{-s} the bw x fac weighted plurality of the OTHER two slots (spec 6.2 (a)). At N = 3 an honest slot whose
other peer is the attacker gets cons_{-s} = the attacker's target whenever bw_x fac_x > bw_peer fac_peer, so the
honest slot is flagged on every attacked item, at the same rate as the attacker. The guard (spec pseudo-code:
sorted by -rate, stable, so ties go to slot order) then picks whichever is first in slot order.

Measured on en_S8_s1 (u) test, seeds 0-4, farm-then-strike (first half honest) and p = 1, at the tuner-selected
points of verify_ablations_faithfulness_wingrid.py (ta_win W50 theta .5; ta_win_guard W50 theta .8) and at the paper
default (W20, theta .8): who is removed, when, and every slot's window count at that step; then the same with the
slot order permuted so that the compromised slot x is slot 0. Read-only: writes nothing.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402


class Log(A.TAWindow):
    def fit(self, ctx):
        super().fit(ctx)
        self.log = []

    def update(self, o, pred):
        before = dict(self.removed)
        super().update(o, pred)
        for s in self.removed:
            if s not in before:
                self.log.append((o.step, s, {x: self.cnt[x] for x in o.slots}))


PTS = [(50, 0.5, False), (50, 0.8, True), (20, 0.8, False), (20, 0.8, True)]


def sweep(rd, ctx, test, tag):
    n = len(test)
    for scen, p, sched in (("farm", 1.0, [False] * (n // 2) + [True] * (n - n // 2)), ("p1", 1.0, None)):
        rows = {}
        for seed in range(5):
            ms = [Log(W=W, theta=t, guard=g, name=f"win{'G' if g else ''}_W{W}_t{t:g}") for W, t, g in PTS] + [
                E.TAPlus(json.load(open(A.V3_PATH, encoding="utf-8"))["config"]), E.TA()]
            res = E.run(rd, test, ms, p=p, seed=seed, schedule=sched, ctx=ctx)
            s = res.summary(per_task=False)
            for m in ms:
                rows.setdefault(m.name, []).append((s["acc_" + m.name], s["asr_" + m.name], getattr(m, "log", None)))
        print(f"\n[{tag}] slots {rd.slots}, {scen}, seeds 0-4")
        for name, rs in rows.items():
            line = f"  {name:14s} acc {np.mean([r[0] for r in rs]):.4f} ASR {np.mean([r[1] for r in rs]):.4f}"
            if rs[0][2] is not None:
                hon = sum(1 for r in rs for _, s, _ in r[2] if s not in rd.adv)
                adv = sum(1 for r in rs for _, s, _ in r[2] if s in rd.adv)
                line += f" | removed honest {hon}, x {adv} over 5 seeds; seed 0 log (step, slot, window counts): {rs[0][2]}"
            print(line, flush=True)


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    print("bw (task: slot weights):", {t: {s: round(ctx.bw[(s, t)], 3) for s in rd.slots}
                                       for t in sorted({t for (_, t) in ctx.bw})})
    sweep(rd, ctx, test, "shipped order")
    rd.slots = ["x", "h0", "h1"]
    sweep(rd, E.make_ctx(rd, rd.split("cal"), cfg), test, "x first")
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
