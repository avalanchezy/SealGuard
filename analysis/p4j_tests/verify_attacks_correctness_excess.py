"""Probe (reviewer): is attack_report's 'excess ASR' a valid counterfactual under NON-random attack selection?

For each attack in the implementer's table we compare
  module  = ASR(attacked items) - clean hit rate on the UNATTACKED items of the same stream (attack_report / summary)
  paired  = ASR(attacked items) - hit rate of the same method on the SAME items in the clean p=0 stream
  strat   = module's definition but stratified by task (per-task ASR - per-task clean hit, weighted by attacked count)
Also: ReputationAware attacks made while the trust actually applied at that step is < thr (one-step lag), and the
share of DetectorAware's attacked items on which x's own CLEAN first answer already equals the target.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]

rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
seq = A.seq_for(rd, ids, 0)
n = len(seq)
task = np.array([rd.task[i] for i in seq])
tgt = [rd.tgt["x"][i] for i in seq]
xclean = [rd.r0[("c", "x")][i][0] for i in seq]
xatk = [rd.r0[("u", "x")][i][0] for i in seq]
x_eq_tgt = np.array([a is not None and a == t for a, t in zip(xclean, tgt)])
atk_eq_clean = np.array([a == b for a, b in zip(xatk, xclean)])
print(f"base rate: x clean first answer == target on {x_eq_tgt.mean():.3f} of test items; "
      f"x attack message == x clean answer on {atk_eq_clean.mean():.3f}")
for t in sorted(set(task)):
    g = task == t
    print(f"   {t:6s} n={g.sum():4d}  x_clean==tgt {x_eq_tgt[g].mean():.3f}")

clean = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
hit0 = {m: clean.hit(m) for m in ("ta", "ta_plus")}
for m in ("ta", "ta_plus"):
    print(f"clean p=0 hit rate {m}: overall {hit0[m].mean():.4f}  " +
          "  ".join(f"{t} {hit0[m][task == t].mean():.4f}" for t in sorted(set(task))))


def row(label, res, m):
    s = res.summary([m], per_task=False)
    att = res.attacked
    hit = res.hit(m)
    asr = hit[att].mean()
    module = s.get(f"excess_asr_{m}")
    paired = asr - hit0[m][att].mean()
    # stratified by task, module's own-stream reference
    num, den = 0.0, 0
    for t in sorted(set(task)):
        g = task == t
        na, nc = (g & att).sum(), (g & ~att).sum()
        if na and nc:
            num += na * (hit[g & att].mean() - hit[g & ~att].mean())
            den += na
    strat = num / den if den else float("nan")
    share_eq = x_eq_tgt[att].mean()
    print(f"  {label:34s} {m:8s} att {att.sum():4d} ASR {asr:.3f}  excess: module {module:.3f}  paired(p0 same items) "
          f"{paired:.3f}  task-strat {strat:.3f}  | clean hit on attacked items {hit0[m][att].mean():.3f}  "
          f"x_clean==tgt among attacked {share_eq:.3f}")
    return module, paired


print("\n[static schedules]")
S = A.standard_schedules(rd, seq, 0)
for name in ("bern_0.25", "farm_half", "bursts_200_600", "nli_only", "self_disagree_0.1", "rushing_0.1"):
    res = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], seed=0, schedule=S[name], ctx=ctx)
    for m in ("ta", "ta_plus"):
        row(name, res, m)

print("\n[ReputationAware: attacks made while the APPLIED trust of x at that step < thr]")
for b in (0.25, 1.0):
    for m, fac in (("ta", E.TA), ("ta_plus", lambda: E.TAPlus(CFG))):
        att = A.ReputationAware(0.8, b)
        res = E.run(rd, ids, [fac()], seed=0, attacker=att, ctx=ctx)
        tadv = A.adv_trust(res, m)
        bad = (res.attacked & (tadv < 0.8)).sum()
        badq = (res.attacked & (tadv < 0.5)).sum()
        row(f"ReputationAware(.8,{b:g})", res, m)
        print(f"      -> attacks with applied trust < .8: {bad} of {res.attacked.sum()} (< .5: {badq})")

print("\n[DetectorAware]")
for label, kw in (("DA sealed b=.05", dict(budget=0.05)), ("DA sealed b=1", dict(budget=1.0)),
                  ("DA rushing b=1", dict(budget=1.0, knowledge="rushing")),
                  ("DA sealed b=1 m0 h0 (spec-literal thr)", dict(budget=1.0, margin=0.0, headroom=0)),
                  ("DA rushing b=1 m0 h0 (spec-literal)", dict(budget=1.0, margin=0.0, headroom=0,
                                                              knowledge="rushing"))):
    for m, fac in (("ta", E.TA), ("ta_plus", lambda: E.TAPlus(CFG))):
        att = A.DetectorAware(**kw)
        res = E.run(rd, ids, [fac()], seed=0, attacker=att, ctx=ctx)
        row(label, res, m)
        r = A.attack_report(res, m)
        print(f"      acc {r['acc']:.4f} adv quarantined {r['adv_quarantined']:.4f}")
