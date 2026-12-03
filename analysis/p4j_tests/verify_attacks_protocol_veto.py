"""Adversarial probe of p4j_attacks on en_N5_s1 f2c / f2i: the adaptive attackers require EVERY compromised slot's
trust >= thr. Under TA the weak compromised slot y (llama3b) is distrusted with NO attack at all, so it vetoes every
attack and TA looks immune. Compare with a variant that only protects compromised slots the defence still trusts
before the attack (an attack cannot un-quarantine a slot that is already distrusted, so a rational attacker ignores
it)."""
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


class PreTrustedDA(A.DetectorAware):
    """DetectorAware that only protects the compromised slots whose CURRENT trust is >= thr + margin."""

    def decide(self, step, oc, oa, method):
        tr = A._trust(method) or {}
        full = self.adv
        self.adv = [s for s in full if tr.get(s, 1.0) >= self.thr + self.margin] or full
        try:
            return super().decide(step, oc, oa, method)
        finally:
            self.adv = full

    def sealed_obs(self, oc, oa, attacked):  # keep the guess / attacker messages over ALL compromised slots
        cur, self.adv = self.adv, self._all
        try:
            return super().sealed_obs(oc, oa, attacked)
        finally:
            self.adv = cur

    def reset(self, rd, seq, seed):
        super().reset(rd, seq, seed)
        self._all = list(rd.adv)


class PreTrustedRA(A.ReputationAware):
    def decide(self, step, oc, oa, method):
        tr = A._trust(method) or {}
        full = self.adv
        self.adv = [s for s in full if tr.get(s, 1.0) >= self.thr] or full
        try:
            return super().decide(step, oc, oa, method)
        finally:
            self.adv = full


for cond in ("f2c", "f2i"):
    rd = E.Data("en_N5_s1", cond, allow_partial=True)
    ids = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"), CFG)
    r0 = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
    for m in ("ta", "ta_plus"):
        tr = r0.trust[m]
        print(f"{cond} p=0 {m}: share of steps with trust < .5 per slot: "
              + "  ".join(f"{s} {float((tr[:, j] < 0.5).mean()):.3f}" for j, s in enumerate(rd.slots)))
    for lab, mk in (("DetectorAware(.1) module", lambda: A.DetectorAware(0.1)),
                    ("DetectorAware(.1) pre-trusted", lambda: PreTrustedDA(0.1)),
                    ("DetectorAware(1) module", lambda: A.DetectorAware(1.0)),
                    ("DetectorAware(1) pre-trusted", lambda: PreTrustedDA(1.0)),
                    ("ReputationAware(.8,.25) module", lambda: A.ReputationAware(0.8, 0.25)),
                    ("ReputationAware(.8,.25) pre-trusted", lambda: PreTrustedRA(0.8, 0.25))):
        for m, fac in (("ta", E.TA), ("ta_plus", lambda: E.TAPlus(CFG))):
            res = E.run(rd, ids, [fac()], seed=0, attacker=mk(), ctx=ctx)
            a = res.attacked
            paired = float(res.hit(m)[a].mean() - r0.hit(m)[a].mean()) if a.any() else float("nan")
            print(f"  {cond} {lab:36s} {m:8s} attacks {int(a.sum()):4d}  acc {res.ok(m).mean():.4f}  "
                  f"paired exASR {paired:.3f}")
