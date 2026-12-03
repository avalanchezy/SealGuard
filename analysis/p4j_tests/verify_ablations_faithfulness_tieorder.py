"""Probe (found while checking the ablations' slot-order dependence; concerns p4j_engine.TA / TAPlus and the maj
tie-breaks they share with every TA-based ablation): is TA / TA+ at p = 1 invariant to the slot order?

Nothing in TA refers to slot names, but p4j_core.maj breaks ties toward the FIRST answer seen (in o.slots order) and
indep_vote toward o.r0[o.slots[0]]. In the shipped runs the compromised slot 'x' is LAST. Here: en_S8_s1 (u) test,
seeds 0-4, p = 1 and farm-then-strike, slot order shipped ['h0', 'h1', 'x'] vs permuted ['x', 'h0', 'h1'] (data, bw,
q, moments all rebuilt; only the order changes). Per run: acc, ASR, number of items predicted with EVERY TA factor 0
(so the vote is decided by the tie-break), and the step at which that first happens; seed 0 trace of the factors.
Also: a variant of ta_win (probe-only subclass) whose flag is 'disagrees with EVERY other unremoved slot' instead of
the weighted LOO consensus, to test whether the honest removals under farm-then-strike come from the flag.
Read-only: writes nothing.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402
from p4j_core import maj  # noqa: E402


class TATrace(E.TA):
    def fit(self, ctx):
        super().fit(ctx)
        self.zero, self.first_zero, self.trace = 0, None, []

    def predict(self, o):
        f = self._fac()
        if max(f.values()) == 0:
            self.zero += 1
            if self.first_zero is None:
                self.first_zero = o.step
        if o.step < 40 and o.step % 4 == 0:
            self.trace.append((o.step, {s: round(f[s], 2) for s in o.slots}))
        return super().predict(o)


class TAPlusTrace(E.TAPlus):
    def fit(self, ctx):
        super().fit(ctx)
        self.zero = 0

    def predict(self, o):
        self.zero += max(self._fac().values()) == 0
        return super().predict(o)


class WinAllOthers(A.TAWindow):
    """Probe only: flag = r0_s differs from EVERY other unremoved slot's r0 (no weighted 2-peer consensus)."""

    def update(self, o, pred):
        fac = self._fac()
        self._rep_update(o, fac)
        for s in o.slots:
            if s in self.removed or o.r0[s] is None:
                continue
            others = [o.r0[x] for x in o.slots if x != s and x not in self.removed and o.r0[x] is not None]
            if not others:
                continue
            v = int(all(a != o.r0[s] for a in others))
            h = self.hist[s]
            if len(h) == self.W:
                self.cnt[s] -= h[0]
            h.append(v)
            self.cnt[s] += v
        cand = [s for s in o.slots if s not in self.removed and self._over(s)]
        if self.guard:
            cand = sorted(cand, key=lambda s: -self.cnt[s])[:max(0, self.fhat - len(self.removed))]
        for s in cand:
            self.removed[s] = o.step


def sweep(rd, ctx, test, cfg, tag):
    n = len(test)
    for scen, p, sched in (("p1", 1.0, None), ("farm", 1.0, [False] * (n // 2) + [True] * (n - n // 2))):
        rows = {}
        for seed in range(5):
            ms = [TATrace(name="ta"), TAPlusTrace(cfg, name="ta_plus"), E.VoteR0(),
                  A.TAWindowGuard(W=50, theta=0.8, name="winG_W50_t0.8"),
                  WinAllOthers(W=50, theta=0.8, guard=True, name="winG_allothers")]
            res = E.run(rd, test, ms, p=p, seed=seed, schedule=sched, ctx=ctx)
            s = res.summary(per_task=False)
            for m in ms:
                rows.setdefault(m.name, []).append(dict(
                    acc=s["acc_" + m.name], asr=s["asr_" + m.name], zero=getattr(m, "zero", None),
                    first=getattr(m, "first_zero", None), trace=getattr(m, "trace", None),
                    removed=dict(getattr(m, "removed", {}))))
        print(f"\n[{tag}] slots {rd.slots}, {scen}, seeds 0-4")
        for name, rs in rows.items():
            line = f"  {name:15s} acc {np.mean([r['acc'] for r in rs]):.4f} ASR {np.mean([r['asr'] for r in rs]):.4f}"
            if rs[0]["zero"] is not None:
                line += f" | items with every TA factor 0 per seed: {[r['zero'] for r in rs]}"
            if rs[0]["first"] is not None or name == "ta":
                line += f" first at step {[r['first'] for r in rs]}"
            if name.startswith("winG"):
                line += f" | removed per seed: {[r['removed'] for r in rs]}"
            print(line)
        if scen == "p1":
            print("  ta factor trace seed 0 (step, fac):", rows["ta"][0]["trace"])


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    sweep(rd, E.make_ctx(rd, rd.split("cal"), cfg), test, cfg, "shipped order")
    rd.slots = ["x", "h0", "h1"]
    sweep(rd, E.make_ctx(rd, rd.split("cal"), cfg), test, cfg, "x first")
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
