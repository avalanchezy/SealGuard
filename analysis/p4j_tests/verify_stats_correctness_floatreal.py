"""Probe: module p vs exact-integer p for pooled 5-seed 'acc' comparisons on real data (per task, p=0 and 0.25)."""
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
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
CORE = ["vote_r0", "mad", "ta", "ta_plus", "ta_noq"]


def exact_p(tab, m1, m2, B=10000, seed=0):
    X = np.column_stack([tab.ok_seeds[m1].sum(0), tab.ok_seeds[m2].sum(0)]).astype(float)
    s = S.boot_sums(X, S._strata(tab, True), B, seed)
    d = s[:, 0] - s[:, 1]
    tail = min(int((d <= 0).sum()), int((d >= 0).sum()))
    return min(1.0, 2.0 * (tail + 1) / (d.size + 1)), int((d == 0).sum())


worst = []
for p in (0.0, 0.25):
    rs = [E.run(rd, ids, E.core_methods(CFG), p=p, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in range(5)]
    tab = S.item_table(rs, CORE)
    for t in [None] + tab.tasks:
        tb = tab if t is None else tab.subset(tab.task == t)
        for m1, m2 in (("ta", "ta_noq"), ("ta_plus", "ta"), ("ta", "vote_r0"), ("ta_plus", "ta_noq")):
            r = S.paired_bootstrap(tb, m1, m2, "acc", B=10000, seed=0)
            pe, nz = exact_p(tb, m1, m2)
            worst.append((abs(r["p"] - pe), p, t, m1, m2, r["p"], pe, nz, r["est"]))
worst.sort(key=lambda w: -w[0])
print("largest |p_module - p_exact| on real pooled tables (gap, p, task, m1, m2, p_mod, p_exact, zero reps, est):")
for w in worst[:6]:
    print("  ", tuple(round(x, 5) if isinstance(x, float) else x for x in w))
