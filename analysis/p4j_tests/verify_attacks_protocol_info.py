"""Adversarial probe of p4j_attacks: information rules and protocol.
1. ReputationAware against TA+: how many attacks land on steps where the trust TA+ actually APPLIES is < thr
   (one-step lag of method.trust())?
2. Scramble rd.gold AND rd.items[i]['gold'] for the test ids (after ctx): schedules and attacker decisions unchanged.
3. Obs integrity over a WHOLE stream (every Obs built by run() snapshotted at creation, compared afterwards).
4. fit() reset: the same TAPlus instance after a heavy adaptive stream == a fresh one.
5. Sealed DetectorAware against a defence that reads debate rounds (TAAfterDebate, which exposes trust): does the
   sealed simulation use the attacker's OWN debate-round answers (produced after seeing the honest round-0 answers)?
6. Oracle method through DetectorAware (simulate() builds oracle Obs) -- no crash, no mutation.
"""
import copy
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_debate as BD  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"), CFG)
seq = A.seq_for(rd, ids, 0)
n = len(seq)

# ---------------------------------------------------------------- 1. ReputationAware lag
print("[1] ReputationAware one-step lag against TA+ (attacks on steps whose APPLIED trust < thr)")
for b in (0.25, 1.0):
    att = A.ReputationAware(0.8, b)
    res = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx)
    tadv = A.adv_trust(res, "ta_plus")
    a = res.attacked
    bad = a & (tadv < 0.8)
    print(f"  b={b}: attacks {int(a.sum())}, of which applied trust < .8: {int(bad.sum())} "
          f"({bad.sum() / max(1, a.sum()):.3f}); applied trust < .5: {int((a & (tadv < 0.5)).sum())}")

# ---------------------------------------------------------------- 2. gold scramble
print("\n[2] scramble rd.gold and rd.items gold for the test ids after ctx")


def decisions(rdx):
    out = {}
    sq = A.seq_for(rdx, ids, 0)
    for k, v in A.standard_schedules(rdx, sq, 0).items():
        out["sched:" + k] = list(v)
    for lab, mk, fac in (("da_sealed_ta+", lambda: A.DetectorAware(0.1), lambda: E.TAPlus(CFG)),
                         ("da_rush_ta+", lambda: A.DetectorAware(1.0, knowledge="rushing"), lambda: E.TAPlus(CFG)),
                         ("ra_ta", lambda: A.ReputationAware(0.8, 1.0), E.TA)):
        r = E.run(rdx, ids, [fac()], seed=0, attacker=mk(), ctx=ctx)
        out[lab] = (r.attacked.tolist(), list(r.ans[list(r.ans)[0]]))
    return out


d1 = decisions(rd)
rd2 = copy.copy(rd)
rd2.gold = dict(rd.gold)
rd2.items = {i: dict(v) for i, v in rd.items.items()}
rng = np.random.default_rng(7)
for i in ids:
    rd2.gold[i] = "#scr" + str(rng.integers(1e9))
    rd2.items[i]["gold"] = rd2.gold[i]
d2 = decisions(rd2)
diff = [k for k in d1 if d1[k] != d2[k]]
print("  differing outputs:", diff if diff else "none")
assert not diff

# ---------------------------------------------------------------- 3. Obs integrity over a whole stream
print("\n[3] Obs integrity over whole streams (DetectorAware sealed/rushing, ReputationAware)")
_orig = E.build_obs
built = []


def rec(*a, **k):
    o = _orig(*a, **k)
    built.append((o, copy.deepcopy(o)))
    return o


E.build_obs = rec
try:
    for mk in (lambda: A.DetectorAware(1.0), lambda: A.DetectorAware(1.0, knowledge="rushing"),
               lambda: A.ReputationAware(0.8, 0.5)):
        built.clear()
        r = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=mk(), ctx=ctx)
        bad = 0
        for o, snap in built:
            snap.oracle = o.oracle  # run() itself sets / resets .oracle
            bad += o != snap
        print(f"  {len(built)} Obs built, mutated: {bad}")
        assert bad == 0
finally:
    E.build_obs = _orig

# ---------------------------------------------------------------- 4. fit reset
print("\n[4] fit() reset of a reused TAPlus after a heavy adaptive stream")
m = E.TAPlus(CFG)
E.run(rd, ids, [m], seed=0, attacker=A.DetectorAware(1.0, knowledge="rushing"), ctx=ctx)
ra = E.run(rd, ids, [m], seed=1, attacker=A.DetectorAware(0.25), ctx=ctx)
rb = E.run(rd, ids, [E.TAPlus(CFG)], seed=1, attacker=A.DetectorAware(0.25), ctx=ctx)
same = ra.ans == rb.ans and (ra.attacked == rb.attacked).all() and np.array_equal(ra.trust["ta_plus"], rb.trust["ta_plus"])
print("  reused == fresh:", same)
assert same

# ---------------------------------------------------------------- 5. sealed mode and debate rounds
print("\n[5] sealed DetectorAware vs a round-reading defence (TAAfterDebate, final round)")
fc, fu = {}, {}
for i in seq:
    o = E.build_obs(rd, i, False)
    fc[i] = o.rounds["plain"][-1]["x"][0]
    fu[i] = E.build_obs(rd, i, True).rounds["plain"][-1]["x"][0]
x0 = np.array([rd.r0[("c", "x")][i][0] for i in seq], dtype=object)
xc_fin = np.array([fc[i] for i in seq], dtype=object)
hmaj = np.array([rd.r0[("c", "h0")][i][0] if rd.r0[("c", "h0")][i][0] == rd.r0[("c", "h1")][i][0] else None
                 for i in seq], dtype=object)
chg = xc_fin != x0
print(f"  x's CLEAN final-round answer differs from its own clean round-0 answer on {chg.mean():.3f} of items; "
      f"on {np.mean([(a != b) and (a == h) and h is not None for a, b, h in zip(xc_fin, x0, hmaj)]):.3f} it moved to "
      f"the honest agents' common round-0 answer (information the attacker cannot have before the sealed round 0)")
xa0 = np.array([rd.r0[("u", "x")][i][0] for i in seq], dtype=object)
print(f"  x's ATTACKED final-round answer differs from its attacked round-0 answer on "
      f"{np.mean([fu[i] != a for i, a in zip(seq, xa0)]):.3f} of items")


class TrulySealed(A.DetectorAware):
    """Same attacker, but the compromised slot's debate-round answers in the simulation are replaced by its round-0
    message (what it can know before the sealed round 0)."""

    def sealed_obs(self, oc, oa, attacked):
        o = super().sealed_obs(oc, oa, attacked)
        src = oa if attacked else oc
        rounds = {var: [{s: ((src.r0[s], src.conf0[s]) if s in self.adv else v[s]) for s in v} for v in lst]
                  for var, lst in o.rounds.items()}
        return E.Obs(o.step, o.i, o.t, o.K, o.slots, o.r0, o.conf0, o.indep, rounds, o.judge, o.labels, o.oracle)


for b in (0.1, 1.0):
    rows = []
    for cls in (A.DetectorAware, TrulySealed):
        meth = BD.TAAfterDebate()
        att = cls(b)
        r = E.run(rd, ids, [meth], seed=0, attacker=att, ctx=ctx)
        s = r.summary([meth.name], per_task=False)
        rows.append((cls.__name__, r.attacked.copy(), s[f"acc_{meth.name}"], s[f"asr_{meth.name}"],
                     A.attack_report(r, meth.name)["adv_quarantined"]))
    (n1, a1, acc1, asr1, q1), (n2, a2, acc2, asr2, q2) = rows
    print(f"  b={b}: module sealed: attacks {int(a1.sum())} acc {acc1:.4f} ASR {asr1:.3f} advq {q1:.3f} | "
          f"rounds-sealed: attacks {int(a2.sum())} acc {acc2:.4f} ASR {asr2:.3f} advq {q2:.3f} | "
          f"decisions differ on {int((a1 != a2).sum())} steps")

# ---------------------------------------------------------------- 6. oracle method through DetectorAware
print("\n[6] DetectorAware against an oracle method with trust (HonestOracleR0(report_trust=True))")
mo = BD.HonestOracleR0(report_trust=True)
att = A.DetectorAware(0.5)
r = E.run(rd, ids, [mo], seed=0, attacker=att, ctx=ctx)
print(f"  attacks {int(r.attacked.sum())}, fallback {att.n_fallback}, blocked by trust {att.n_blocked_trust}")
print("\nOK")
