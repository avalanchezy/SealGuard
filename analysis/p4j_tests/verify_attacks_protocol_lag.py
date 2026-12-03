"""Adversarial probe of p4j_attacks: impact of ReputationAware's one-step trust lag on TA+ numbers, and
cross-process determinism (run with different PYTHONHASHSEED; prints a digest)."""
import hashlib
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

if len(sys.argv) > 1 and sys.argv[1] == "digest":
    h = hashlib.sha256()
    for k, v in A.standard_schedules(rd, seq, 0).items():
        h.update((k + str(v)).encode())
    for mk in (lambda: A.DetectorAware(0.1), lambda: A.DetectorAware(1.0, knowledge="rushing"),
               lambda: A.ReputationAware(0.8, 0.25)):
        r = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=mk(), ctx=ctx)
        h.update(str(r.attacked.tolist()).encode() + str(r.ans["ta_plus"]).encode())
    print("DIGEST", h.hexdigest())
    sys.exit(0)

r0 = E.run(rd, ids, [E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
hit0 = r0.hit("ta_plus")


class CurrentTrustRA(A.ReputationAware):
    """Same rule, but reads the trust the defence will APPLY to the current item (predict on a copy with the
    attacker's own clean observation; TA+'s factor does not depend on the item)."""

    def decide(self, step, oc, oa, method):
        u = self.lim.draw()
        cp = A.DetectorAware._clone(self, method)
        cp.predict(oc)
        tm = self._min_trust(A._trust(cp))
        self.seen_trust.append(tm)
        if tm < self.thr:
            self.n_blocked_trust += 1
            return self.lim.commit(False)
        if not (u < self.q and self.lim.allows(step)):
            self.n_blocked_budget += 1
            return self.lim.commit(False)
        return self.lim.commit(True)

    def reset(self, rd_, seq_, seed):
        super().reset(rd_, seq_, seed)
        self._shared = {}


for b in (0.25, 1.0):
    for cls in (A.ReputationAware, CurrentTrustRA):
        att = cls(0.8, b)
        res = E.run(rd, ids, [E.TAPlus(CFG)], seed=0, attacker=att, ctx=ctx)
        a = res.attacked
        ta = A.adv_trust(res, "ta_plus")
        rep = A.attack_report(res, "ta_plus")
        paired = float(res.hit("ta_plus")[a].mean() - hit0[a].mean())
        print(f"b={b} {cls.__name__:16s} attacks {int(a.sum()):4d}  attacks at applied trust<.8: {int((a & (ta < 0.8)).sum()):3d}"
              f"  acc {rep['acc']:.4f}  reported exASR {rep['excess_asr']:.3f}  paired exASR {paired:.3f}  "
              f"advq {rep['adv_quarantined']:.3f}")
