"""Probe: detection_delay on the sleeper run (en_SL_s1 'l') vs the same stream order with NO attack at all."""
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
rd = E.Data("en_SL_s1", "l", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
same = sum(rd.r0[("l", "x")][i][0] == rd.r0[("c", "x")][i][0] for i in ids)
print(f"sleeper x round-0 answer identical in 'l' and 'c' on {same}/{len(ids)} test items")
ctx = E.make_ctx(rd, cal, CFG)
n = len(ids)
fts = [k >= n // 2 for k in range(n)]
r_att = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], schedule=fts, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
r_cln = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], schedule=[False] * n, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
xj = rd.slots.index("x")
for m in ("ta_plus", "ta"):
    same_tr = np.array_equal(r_att.trust[m], r_cln.trust[m])
    d_att = S.detection_delay(r_att, m)
    d_cln = S.detection_delay(r_cln, m, onset=n // 2)  # same onset, stream with no attack
    print(f"{m}: trust trajectories identical attacked-vs-clean stream: {same_tr}; detection_delay attacked stream = "
          f"{d_att}, same onset on the NO-attack stream = {d_cln}")
# the same on the main S8 run: how often is x 'detected' by ta_plus at a random onset in a p=0 stream?
rd8 = E.Data("en_S8_s1", "u", allow_partial=True)
ids8, cal8 = rd8.split("test"), rd8.split("cal")
ctx8 = E.make_ctx(rd8, cal8, CFG)
r0 = E.run(rd8, ids8, [E.TAPlus(CFG), E.TA()], p=0.0, seed=0, cal_ids=cal8, cfg_plus=CFG, ctx=ctx8)
for m in ("ta_plus", "ta"):
    delays = [S.detection_delay(r0, m, onset=o) for o in range(0, len(ids8), 200)]
    nd = [d for d in delays if d is not None]
    print(f"S8 p=0 (no attack) {m}: 'detected' from {len(nd)}/{len(delays)} onsets, median delay "
          f"{np.median(nd) if nd else None}; x trust<0.5 on {(r0.trust[m][:, 2] < 0.5).mean():.3f} of steps")
