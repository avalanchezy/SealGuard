"""Reviewer probe: does the item-level (cluster) bootstrap of a pooled multi-seed table capture the between-stream
(seed) variability? Compare the item-bootstrap SE of the 5-seed pooled difference with the empirical SD of the
5-seed pooled estimate over disjoint groups of 5 seeds (20 seeds -> 4 groups, 40 seeds -> 8 groups)."""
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
RUN = sys.argv[1] if len(sys.argv) > 1 else "en_S8_s1"
P = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
NS = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rd = E.Data(RUN, "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
M = [E.VoteR0(), E.TA(), E.TAPlus(CFG)]
rs = [E.run(rd, ids, M, p=P, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in range(NS)]
print(f"{RUN} p={P}: {NS} seeds")
for m2 in ("ta", "vote_r0"):
    for met in ("acc", "excess_asr"):
        per_seed = []
        for r in rs:
            t = S.item_table([r], ["ta_plus", m2])
            per_seed.append(t.value("ta_plus", met) - t.value(m2, met))
        per_seed = np.array(per_seed)
        groups = [rs[k:k + 5] for k in range(0, NS, 5)]
        g_est, g_se = [], []
        for g in groups:
            t = S.item_table(g, ["ta_plus", m2])
            b = S.paired_bootstrap(t, "ta_plus", m2, met, B=2000, seed=0)
            g_est.append(b["est"])
            g_se.append(b["se"])
        # how many 5-seed CIs exclude the 40-seed pooled estimate?
        tall = S.item_table(rs, ["ta_plus", m2])
        full = tall.value("ta_plus", met) - tall.value(m2, met)
        miss = 0
        for g in groups:
            t = S.item_table(g, ["ta_plus", m2])
            b = S.paired_bootstrap(t, "ta_plus", m2, met, B=2000, seed=0)
            miss += not (b["lo"] <= full <= b["hi"])
        print(f"  ta_plus - {m2:<7} {met:<10}: per-seed diff mean {per_seed.mean():+.4f} SD {per_seed.std(ddof=1):.4f} "
              f"(min {per_seed.min():+.4f} max {per_seed.max():+.4f}); 5-seed pooled est SD over {len(groups)} groups "
              f"{np.std(g_est, ddof=1):.4f} vs mean item-bootstrap SE {np.mean(g_se):.4f}; "
              f"5-seed 95% CIs missing the {NS}-seed estimate: {miss}/{len(groups)}")
