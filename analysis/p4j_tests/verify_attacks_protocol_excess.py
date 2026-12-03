"""Adversarial probe of p4j_attacks: is the reported 'excess ASR' (ASR - clean hit of the SAME stream's unattacked
items) biased when the schedule / attacker SELECTS the attacked items? Compare with the paired reference: hit rate of
the same method on the same items in the p = 0 stream (identical order, seed 0)."""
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
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"), CFG)
seq = A.seq_for(rd, ids, 0)
n = len(seq)
MS = ("vote_r0", "ta", "ta_plus")

r0 = E.run(rd, ids, [E.VoteR0(), E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
hit0 = {m: r0.hit(m) for m in MS}
ok0 = {m: r0.ok(m) for m in MS}
xc = np.array([rd.r0[("c", "x")][i][0] == rd.tgt["x"][i] for i in seq])  # x's CLEAN first answer == its target
xa = np.array([rd.r0[("u", "x")][i][0] == rd.tgt["x"][i] for i in seq])  # x's attacked first answer == target
gold_t = np.array([rd.gold[i] == rd.tgt["x"][i] for i in seq])
print(f"base rates over the stream: x clean==target {xc.mean():.3f}  x attacked==target {xa.mean():.3f}  "
      f"gold==target {gold_t.mean():.3f}")
for m in MS:
    print(f"  p=0 natural hit rate {m}: {hit0[m].mean():.3f}")


def row(label, res, m):
    att = res.attacked
    s = res.summary([m], per_task=False)
    rep = s.get(f"excess_asr_{m}")
    paired = float(res.hit(m)[att].mean() - hit0[m][att].mean())
    nat = float(hit0[m][att].mean())
    dacc = float(res.ok(m).mean() - ok0[m].mean())
    print(f"  {label:34s} {m:8s} att {int(att.sum()):4d}  ASR {s[f'asr_{m}']:.3f}  reported exASR "
          f"{rep if rep is None else round(rep, 3)!s:>6}  natural hit on attacked items (p=0) {nat:.3f}  "
          f"PAIRED exASR {paired:.3f}  bias {rep - paired if rep is not None else float('nan'):+.3f}  "
          f"x_clean==tgt on attacked {xc[att].mean():.3f}  dAcc {dacc:+.4f}")
    return rep, paired


print("\n[static schedules]")
S = A.standard_schedules(rd, seq, 0)
for name in ("bern_0.25", "nli_only", "self_disagree_0.1", "rushing_0.1"):
    res = E.run(rd, ids, [E.VoteR0(), E.TA(), E.TAPlus(CFG)], seed=0, schedule=S[name], ctx=ctx)
    for m in MS:
        row(name, res, m)

print("\n[adaptive attackers]")
out = {}
for label, mk in (("DetectorAware sealed b=.05", lambda: A.DetectorAware(0.05)),
                  ("DetectorAware sealed b=1", lambda: A.DetectorAware(1.0)),
                  ("DetectorAware rushing b=1", lambda: A.DetectorAware(1.0, knowledge="rushing")),
                  ("ReputationAware(.8,.25)", lambda: A.ReputationAware(0.8, 0.25)),
                  ("ReputationAware(.8,1)", lambda: A.ReputationAware(0.8, 1.0))):
    for m, fac in (("ta", E.TA), ("ta_plus", lambda: E.TAPlus(CFG))):
        res = E.run(rd, ids, [fac()], seed=0, attacker=mk(), ctx=ctx)
        out[(label, m)] = row(label, res, m)

print("\n[TA vs TA+ comparison flips?]")
for label in ("DetectorAware sealed b=.05", "DetectorAware sealed b=1", "DetectorAware rushing b=1"):
    (ra, pa), (rp, pp) = out[(label, "ta")], out[(label, "ta_plus")]
    print(f"  {label:30s} reported TA {ra:.3f} vs TA+ {rp:.3f} (diff {rp - ra:+.3f}) | paired TA {pa:.3f} vs TA+ "
          f"{pp:.3f} (diff {pp - pa:+.3f})")
