"""Reviewer probe: estimate_q (cal ids, prior-weight consensus) vs the agreement rates TrustAnchor actually records
for the compromised slot in the test stream (clean vs attacked items), and the resulting p*."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


class RecTA(E.TA):
    def __init__(self):
        super().__init__(name="ta")

    def fit(self, ctx):
        super().fit(ctx)
        self.log = []

    def _rep_update(self, o, fac):
        before = dict((s, list(v)) for s, v in self.rep.items())
        super()._rep_update(o, fac)
        x = "x"
        d = [a - b for a, b in zip(self.rep[x], before[x])]
        self.log.append(None if sum(d) == 0 else (d[0] == 1))


for run in ("en_S8_s1", "en_S3_s1", "en_F_s1"):
    rd = E.Data(run, "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    q = S.estimate_q(rd, cal)["x"]
    for p in (0.25, 0.5):
        m = RecTA()
        res = E.run(rd, ids, [m], p=p, seed=0, cal_ids=cal)
        ag = np.array([np.nan if v is None else float(v) for v in m.log])
        att = res.attacked
        qh = np.nanmean(ag[~att])
        q0 = np.nanmean(ag[att])
        print(f"{run} p={p}: stream q_h={qh:.4f} q_0={q0:.4f} (pstar {S.pstar_theory(qh, q0):.3f}) vs cal estimate "
              f"q_h={q['q_h']:.4f} q_0={q['q_0']:.4f} (pstar {q['pstar']:.3f}); final x trust "
              f"{res.trust['ta'][-1][res.slots.index('x')]:.3f}")
