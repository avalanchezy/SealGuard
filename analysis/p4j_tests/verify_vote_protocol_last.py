"""Probe (reviewer of p4j_base_vote), part 3.
T. trimmed_vote: how often the drop boundary is a distance tie, and acc/ASR with the module rule (drop smaller bw first)
   vs slot order (drop later slot first) vs larger bw first.
G1. beta_forget(gamma=1) == ta on en_N5_s1/f2c, en_ADS_s1, en_S3_s1 at p in {.25, .5, 1} (answers and trust).
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402


class TrimRule(B.TrimmedVote):
    def __init__(self, rule, name):
        super().__init__(name)
        self.rule = rule

    def fit(self, ctx):
        super().fit(ctx)
        self.ties = 0

    def predict(self, o):
        N = len(o.slots)
        f = B.f_bound(N)
        bw = self.ctx.bw
        d = [round(x, 12) for x in self.distances(o)]
        srt = sorted(d, reverse=True)
        self.ties += f < N and srt[f - 1] == srt[f]
        if self.rule == "slot":
            key = lambda j: (-d[j], -j)  # noqa: E731
        elif self.rule == "bigbw":
            key = lambda j: (-d[j], -bw[(o.slots[j], o.t)], -j)  # noqa: E731
        else:
            key = lambda j: (-d[j], bw[(o.slots[j], o.t)], -j)  # noqa: E731
        drop = {o.slots[j] for j in sorted(range(N), key=key)[:f]}
        self._keep = {s: 0.0 if s in drop else 1.0 for s in o.slots}
        return B.subset_vote(o, bw, [s for s in o.slots if s not in drop])


def part_t():
    print("T. trimmed_vote tie rules (seed 0): module(drop smaller bw) | slot order | drop larger bw")
    for run, ac in (("en_S8_s1", "u"), ("en_A12_s1", "u"), ("en_S3_s1", "u"), ("en_N5_s1", "f2i")):
        rd = E.Data(run, ac, allow_partial=True)
        test = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"))
        for p in (0.25, 1.0):
            ms = [B.TrimmedVote(), TrimRule("small", "t_small"), TrimRule("slot", "t_slot"), TrimRule("bigbw", "t_big")]
            r = E.run(rd, test, ms, p=p, seed=0, ctx=ctx)
            s = r.summary(per_task=False)
            same = r.ans["trimmed_vote"] == r.ans["t_small"]
            f = lambda n: f"{s['acc_' + n]:.4f}/{s['asr_' + n]:.4f}"  # noqa: E731
            print(f"  {run}/{ac} p={p}: boundary ties {ms[1].ties}/{len(test)} (module==replica {same})  "
                  f"{f('trimmed_vote')} | {f('t_slot')} | {f('t_big')}", flush=True)


def part_g1():
    print("G1. beta_forget(gamma=1) vs ta")
    for run, ac in (("en_N5_s1", "f2c"), ("en_ADS_s1", "u"), ("en_S3_s1", "u")):
        rd = E.Data(run, ac, allow_partial=True)
        test = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"))
        for p in (0.25, 0.5, 1.0):
            r = E.run(rd, test, [E.TA(), B.BetaForget(gamma=1.0, name="bf1")], p=p, seed=0, ctx=ctx)
            ok = r.ans["ta"] == r.ans["bf1"] and np.array_equal(r.trust["ta"], r.trust["bf1"])
            print(f"  {run}/{ac} p={p}: identical={ok}", flush=True)


if __name__ == "__main__":
    part_t()
    part_g1()
