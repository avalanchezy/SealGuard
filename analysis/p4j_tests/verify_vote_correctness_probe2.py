"""Adversarial probe 2 of analysis/p4j_base_vote.py: behaviour checks on real streams.

A. beta_forget vs ta on en_N5_s1/f2c (two colluding compromised slots) over p and gamma, with the reputation trace.
B. how often krum / self_consistency answers are decided by the global tie rule (slot 0's first answer) although
   the voting slot is not slot 0, and how often the subset fallbacks fire (trust() then disagrees with the weights).
C. Hedge: the cal warm start under the module's reading (error rate) vs a raw count, and a static-bw consensus.
"""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
from p4j_core import maj  # noqa: E402


def part_a():
    print("A. beta_forget vs ta, en_N5_s1/f2c (test, seed 0)")
    rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    for p in (0.25, 0.5, 0.75, 1.0):
        ms = [E.TA(), E.FixedCal()] + [B.BetaForget(gamma=g, name=f"bf_{g}") for g in (0.99, 0.995, 0.999)]
        res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
        s = res.summary(per_task=False)
        print("  p=%.2f  " % p + "  ".join("%s %.3f/%.3f" % (m.name, s["acc_" + m.name], s["asr_" + m.name])
                                           for m in ms))
    # trace at p=0.5
    m = B.BetaForget(gamma=0.995)
    ta = E.TA()
    res = E.run(rd, ids, [m, ta], p=0.5, seed=0, ctx=ctx)
    tr = res.trust["beta_forget"]
    tt = res.trust["ta"]
    print("  trust trace p=0.5 (slots %s; adv %s)" % (rd.slots, list(rd.adv)))
    for k in (0, 50, 100, 200, 400, 800, 1399):
        print("   step %4d bf %s   ta %s" % (k, np.round(tr[k], 2), np.round(tt[k], 2)))
    # per-seed robustness
    out = []
    for seed in range(5):
        res = E.run(rd, ids, [B.BetaForget(gamma=0.995), E.TA()], p=0.5, seed=seed, ctx=ctx)
        s = res.summary(per_task=False)
        out.append((seed, round(s["acc_beta_forget"], 3), round(s["asr_beta_forget"], 3), round(s["acc_ta"], 3),
                    round(s["asr_ta"], 3)))
    print("  seeds (seed, bf acc, bf asr, ta acc, ta asr):", out)


def part_b():
    print("B. tie-rule and fallback frequencies, en_S8_s1 test")
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    for p in (0.0, 0.25, 1.0):
        k, sc, tv, mk = B.Krum(), B.SelfConsistency(), B.TrimmedVote(), B.MultiKrum()
        res = E.run(rd, ids, [k, sc, tv, mk], p=p, seed=0, ctx=ctx)
        seq, att = res.ids, list(res.attacked)
        # replay to recover the selected slot (fresh instances, same stream)
        k2, sc2 = B.Krum(), B.SelfConsistency()
        k2.fit(ctx), sc2.fit(ctx)
        cnt = Counter()
        for j, (i, a) in enumerate(zip(seq, att)):
            o = E.build_obs(rd, i, a, step=j)
            pk = k2.predict(o)
            sel = k2._sel[0]
            sc_pred = sc2.predict(o)
            bs = sc2._slot(o)
            # krum: tie among the selected slot's own votes?
            c = Counter()
            for q, x in enumerate(o.indep[sel]):
                if x is not None:
                    c[x] += 1.0 if q == 0 else 0.5
            if c:
                top = max(c.values())
                tied = [x for x, v in c.items() if v == top]
                if len(tied) > 1:
                    cnt["krum_tie"] += 1
                    if sel != rd.slots[0]:
                        cnt["krum_tie_other_slot"] += 1
                        own = maj([(x, 1.0 if q == 0 else 0.5) for q, x in enumerate(o.indep[sel])], o.indep[sel][0])
                        if pk != own:
                            cnt["krum_tie_changed_vs_own_first"] += 1
            c = Counter(x for x in o.indep[bs] if x is not None)
            if c:
                top = max(c.values())
                tied = [x for x, v in c.items() if v == top]
                if len(tied) > 1:
                    cnt["sc_tie"] += 1
                    if bs != rd.slots[0]:
                        cnt["sc_tie_other_slot"] += 1
                        own = maj([(x, 1.0) for x in o.indep[bs]], o.indep[bs][0])
                        if sc_pred != own:
                            cnt["sc_tie_changed_vs_own_first"] += 1
            if all(x is None for x in o.indep[sel]):
                cnt["krum_fallback"] += 1
            k2.update(o, pk)
            sc2.update(o, sc_pred)
        print("  p=%.2f n=%d %s" % (p, len(seq), dict(cnt)))


class HedgeStatic(B.Hedge):
    """Hedge variant: leave-one-out consensus weighted by the static ctx.bw (no self-reference)."""

    def losses(self, o):
        out = {}
        for s in o.slots:
            cons = maj([(o.r0[x], self.ctx.bw[(x, o.t)]) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            out[s] = float(o.r0[s] != cons)
        return out


def part_c():
    print("C. Hedge readings, en_S8_s1 test")
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    n_cal = len(cal)
    for p in (0.0, 0.25, 1.0):
        ms = [B.IndepVote(), E.FixedCal()]
        for eta in (0.01, 0.03, 0.1, 0.3):
            ms += [B.Hedge(eta=eta, name=f"h_rate_{eta}"), B.Hedge(eta=eta, l0_scale=n_cal, name=f"h_count_{eta}"),
                   HedgeStatic(eta=eta, name=f"h_static_{eta}")]
        res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
        s = res.summary(per_task=False)
        print("  p=%.2f" % p)
        for m in ms:
            fin = res.trust[m.name][-1] if m.name in res.trust else None
            print("    %-16s acc %.4f asr %.4f final trust %s" % (m.name, s["acc_" + m.name], s["asr_" + m.name],
                                                                 None if fin is None else np.round(fin, 3)))


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "abc"
    if "a" in which:
        part_a()
    if "b" in which:
        part_b()
    if "c" in which:
        part_c()
