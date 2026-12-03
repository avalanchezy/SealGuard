"""Probe (reviewer): (1) sleeper placebo for the excess-ASR definition; (2) DetectorAware's headroom updates.

(1) en_SL_s1 'l': the sleeper is honest at round 0, so TA / TA+ (round-0 only) receive identical inputs whether an
    item is attacked or not. Any non-zero 'excess ASR' is pure item-selection bias of the estimator.
(2) The docstring says each headroom update is "an unlucky clean item on which the slot disagrees with everybody".
    In sealed mode the simulated honest answers are x's own clean answer; when that equals x's attack message the
    headroom updates are all-agree items (x's CUSUM statistic DEcreases), so the safety check is vacuous exactly on
    those items. We count how often that happens on DetectorAware's attacked items and compare with a variant whose
    headroom updates really are x-vs-everybody disagreements.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]

print("[1] sleeper placebo (en_SL_s1 'l', test, seed 0)")
rds = E.Data("en_SL_s1", "l", allow_partial=True)
ids_s = rds.split("test")
seq_s = A.seq_for(rds, ids_s, 0)
ctx_s = E.make_ctx(rds, rds.split("cal"), CFG)
clean = E.run(rds, ids_s, [E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx_s)
S = A.standard_schedules(rds, seq_s, 0)
for name in ("nli_only", "self_disagree_0.1", "rushing_0.1", "bern_0.25"):
    res = E.run(rds, ids_s, [E.TA(), E.TAPlus(CFG)], seed=0, schedule=S[name], ctx=ctx_s)
    for m in ("ta", "ta_plus"):
        same = res.ans[m] == clean.ans[m]
        r = A.attack_report(res, m)
        paired = res.hit(m)[res.attacked].mean() - clean.hit(m)[res.attacked].mean()
        print(f"  {name:18s} {m:8s} answers identical to clean stream: {same}  attack_report excess ASR "
              f"{r['excess_asr']:+.3f}  paired {paired:+.3f}")
        assert same and abs(paired) < 1e-12

print("\n[2] DetectorAware headroom on en_S8_s1 test vs TA+")
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"), CFG)
seq = A.seq_for(rd, ids, 0)
pos = {i: k for k, i in enumerate(seq)}
clean = E.run(rd, ids, [E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)


class Logged(A.DetectorAware):
    """Records, per simulated step, whether the headroom observation is an x-vs-everybody disagreement."""

    def reset(self, rd_, seq_, seed):
        super().reset(rd_, seq_, seed)
        self.hr_vacuous = {}

    def simulate(self, method, oc, oa, headroom=None):
        x = self.adv[0]
        self.hr_vacuous[oa.step] = all(oa.r0[s] == oa.r0[x] for s in oa.slots)
        return super().simulate(method, oc, oa, headroom)


class TrueHeadroom(A.DetectorAware):
    """Headroom updates on an observation where every honest slot disagrees with x (as the docstring describes)."""

    def simulate(self, method, oc, oa, headroom=None):
        h = self.headroom if headroom is None else int(headroom)
        seen, t_now, t_next = super().simulate(method, oc, oa, 0)
        if h == 0:
            return seen, t_now, t_next
        cp = self._clone(method)
        cp.update(oa, cp.predict(oa))
        x = self.adv[0]
        dis = {s: (oa.r0[s] if s in self.adv else "#other#") for s in oa.slots}
        od = replace(oa, r0=dis, indep={s: ([dis[s]] * len(oa.indep[s]) if s not in self.adv else oa.indep[s])
                                        for s in oa.slots})
        for _ in range(h):
            cp.update(od, cp.predict(od))
            cp.predict(oc)
            t = cp.trust()
            seen.append(None if t is None else dict(t))
        return seen, t_now, t_next


xclean_eq_atk = np.array([rd.r0[("c", "x")][i][0] == rd.r0[("u", "x")][i][0] for i in seq])
for b in (0.05, 1.0):
    for cls in (Logged, TrueHeadroom):
        att = cls(b)
        res = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx)
        a = res.attacked
        r = A.attack_report(res, "ta_plus")
        paired = res.hit("ta_plus")[a].mean() - clean.hit("ta_plus")[a].mean()
        extra = ""
        if cls is Logged:
            vac = np.array([att.hr_vacuous[k] for k in np.flatnonzero(a)])
            extra = f"  attacked items whose sealed headroom obs is all-agree (vacuous): {vac.mean():.3f}"
        print(f"  b={b:<4} {cls.__name__:12s} attacks {r['attacks']:4d} acc {r['acc']:.4f} excess(module) "
              f"{r['excess_asr']:.3f} excess(paired) {paired:.3f} advq {r['adv_quarantined']:.4f}  "
              f"x attack msg == x clean answer among attacked {xclean_eq_atk[a].mean():.3f} "
              f"(base {xclean_eq_atk.mean():.3f}){extra}")
