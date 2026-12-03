"""Reviewer probe: with 20 pooled seeds (the paper setting), item-bootstrap SE vs seed-level SE (SD over seeds /
sqrt(20)) on en_S3_s1 at p = 0.25, plus a two-stage (seeds, then items within task) bootstrap SE for comparison."""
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
RUN = sys.argv[1] if len(sys.argv) > 1 else "en_S3_s1"
rd = E.Data(RUN, "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
NS = 20
MS = ("ta", "ta_plus")
rs = [E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.25, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in range(NS)]
tab = S.item_table(rs, list(MS))
# aligned per-seed hit arrays (ItemTable keeps only summed hits)
HITS = {}
for m in MS:
    H = np.zeros((NS, tab.n), dtype=bool)
    for k, r in enumerate(rs):
        pos = {i: j for j, i in enumerate(r.ids)}
        perm = np.array([pos[i] for i in tab.ids])
        H[k] = r.hit(m)[perm]
    HITS[m] = H
chk = S.make_table(tab.task, tab.attacked, {m: tab.ok_seeds[m] for m in MS}, HITS)
assert all(np.array_equal(chk.hit_att[m], tab.hit_att[m]) for m in MS)

rng = np.random.default_rng(0)
strata = [np.flatnonzero(tab.task == t) for t in tab.tasks]
print(f"{RUN} p=0.25, {NS} pooled seeds")
for met in ("acc", "excess_asr"):
    b = S.paired_bootstrap(tab, "ta_plus", "ta", met, B=5000, seed=0)
    per = []
    for r in rs:
        t1 = S.item_table([r], list(MS))
        per.append(t1.value("ta_plus", met) - t1.value("ta", met))
    per = np.array(per)
    est = []
    for _ in range(1000):
        sidx = rng.integers(0, NS, NS)
        iidx = np.concatenate([st[rng.integers(0, len(st), len(st))] for st in strata])
        sub = S.make_table(tab.task[iidx], tab.attacked[sidx][:, iidx],
                           {m: tab.ok_seeds[m][sidx][:, iidx] for m in MS},
                           {m: HITS[m][sidx][:, iidx] for m in MS})
        est.append(sub.value("ta_plus", met) - sub.value("ta", met))
    est = np.array(est)
    lo, hi = np.percentile(est, [2.5, 97.5])
    print(f"  {met:<10}: est {b['est']:+.4f}; item-bootstrap (module) SE {b['se']:.4f} CI [{b['lo']:+.4f}, "
          f"{b['hi']:+.4f}]; per-seed SD {per.std(ddof=1):.4f} -> seed-level SE {per.std(ddof=1) / np.sqrt(NS):.4f}; "
          f"two-stage (seeds+items) SE {est.std(ddof=1):.4f} CI [{lo:+.4f}, {hi:+.4f}]")
