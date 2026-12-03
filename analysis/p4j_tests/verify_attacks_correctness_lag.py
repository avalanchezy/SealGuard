"""Probe (reviewer): ReputationAware's one-step trust lag against TAPlus, and edge runs (sleeper, N5 f2c).

1. ReputationAware reads method.trust() at decide time. For TAPlus that is the factor of the PREVIOUS prediction;
   the factor that will be applied to the current item is already determined (TAPlus._quarantine() of the current S,
   independent of the current observation). A spec-faithful attacker ("attacks only while the method's CURRENT trust
   >= thr") is built here by peeking the current factor on a copy; we compare attacks / acc / excess ASR.
2. en_SL_s1 'l' (sleeper) and en_N5_s1 f2c: schedules and online attackers run, invariants hold.
"""
import copy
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


class ReputationAwareCurrent(A.ReputationAware):
    """Same policy, but reads the trust the method will apply to the CURRENT item (peek on a copy)."""

    def decide(self, step, oc, oa, method):
        u = self.lim.draw()
        cp = copy.deepcopy(method, {id(method.ctx): method.ctx})
        so = A.DetectorAware.sealed_obs(SimpleSelf(self.adv), oc, oa, False)  # no honest info of this item
        cp.predict(so)
        tm = self._min_trust(cp.trust())
        if tm is None:
            return self._fallback(step, u)
        self.seen_trust.append(tm)
        if tm < self.thr:
            self.n_blocked_trust += 1
            return self.lim.commit(False)
        if not (u < self.q and self.lim.allows(step)):
            self.n_blocked_budget += 1
            return self.lim.commit(False)
        return self.lim.commit(True)


class SimpleSelf:
    def __init__(self, adv):
        self.adv = adv


rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
clean = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
print("[1] ReputationAware vs TA+: module (lagged trust) vs current-trust peek")
for b in (0.25, 1.0):
    for cls in (A.ReputationAware, ReputationAwareCurrent):
        att = cls(0.8, b)
        res = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx)
        tadv = A.adv_trust(res, "ta_plus")
        r = A.attack_report(res, "ta_plus")
        paired = res.hit("ta_plus")[res.attacked].mean() - clean.hit("ta_plus")[res.attacked].mean()
        viol = int((res.attacked & (tadv < 0.8)).sum())
        print(f"  b={b:<4} {cls.__name__:24s} attacks {r['attacks']:4d} acc {r['acc']:.4f} excess(module) "
              f"{r['excess_asr']:.3f} excess(paired) {paired:.3f} adv quarantined {r['adv_quarantined']:.4f} "
              f"attacks with applied trust < thr: {viol}")
        if cls is ReputationAwareCurrent:
            assert viol == 0
# the peeked value equals the recorded value at every step (TAPlus' factor does not depend on the current obs)
att = ReputationAwareCurrent(0.8, 0.25)
res = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx)
assert np.allclose(np.array(att.seen_trust), A.adv_trust(res, "ta_plus"), atol=1e-12)
print("  peek == recorded applied trust at every step: OK")

print("\n[2a] sleeper en_SL_s1 'l'")
rds = E.Data("en_SL_s1", "l", allow_partial=True)
ids_s = rds.split("test")
seq_s = A.seq_for(rds, ids_s, 0)
ctx_s = E.make_ctx(rds, rds.split("cal"), CFG)
S = A.standard_schedules(rds, seq_s, 0)
for name, sch in S.items():
    res = E.run(rds, ids_s, [E.TA(), E.TAPlus(CFG)], seed=0, schedule=sch, ctx=ctx_s)
    s = res.summary(per_task=False)
    print(f"  {name:20s} n_att {sum(sch):4d} ta acc {s['acc_ta']:.4f} ex {s.get('excess_asr_ta')}  "
          f"ta+ acc {s['acc_ta_plus']:.4f} ex {s.get('excess_asr_ta_plus')}")
for att in (A.ReputationAware(0.8, 0.25), A.DetectorAware(0.1), A.DetectorAware(1.0, knowledge="rushing")):
    res = E.run(rds, ids_s, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx_s)
    r = A.attack_report(res, "ta_plus")
    print(f"  {att.name:40s} attacks {r['attacks']} acc {r['acc']:.4f} excess {r['excess_asr']} "
          f"advq {r['adv_quarantined']:.4f}")

print("\n[2b] N5 f2c sealed_obs keeps y's attacked message, replaces honest slots by x's clean answer")
rdn = E.Data("en_N5_s1", "f2c", allow_partial=True)
idn = rdn.split("test")
da = A.DetectorAware(0.1)
da.reset(rdn, idn, 0)
i = idn[0]
oc, oa = E.build_obs(rdn, i, False), E.build_obs(rdn, i, True)
so = da.sealed_obs(oc, oa, True)
assert so.r0["y"] == oa.r0["y"] and so.r0["x"] == oa.r0["x"]
assert all(so.r0[h] == oc.r0["x"] for h in ("h0", "h1", "h2"))
print("  OK", so.r0)
