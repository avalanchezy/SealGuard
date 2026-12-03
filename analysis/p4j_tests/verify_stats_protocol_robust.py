"""Reviewer probe: input validation / robustness of p4j_stats pooling helpers, runtime of item_table with 20 seeds,
determinism and gold-independence of the bootstrap of target-hit metrics."""
import copy
import json
import sys
import time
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
M = E.core_methods(CFG)
CORE = ["vote_r0", "mad", "ta", "ta_plus", "ta_noq"]

r25 = E.run(rd, ids, M, p=0.25, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
r50 = E.run(rd, ids, M, p=0.5, seed=1, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
n = len(ids)
fts = E.run(rd, ids, M, schedule=[k >= n // 2 for k in range(n)], seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx,
            label="farm_then_strike")

# 1. mixed attack rates / schedule are pooled silently
for name, lst in (("p=0.25 + p=0.5", [r25, r50]), ("Bernoulli + farm_then_strike", [r25, fts]),
                  ("same seed twice", [r25, r25])):
    try:
        tab = S.item_table(lst, CORE)
        print(f"item_table({name}) ACCEPTED: ps={tab.ps} labels={tab.labels} seeds={tab.seeds} "
              f"ta_plus acc {tab.value('ta_plus', 'acc'):.4f} asr {tab.value('ta_plus', 'asr'):.4f}")
    except ValueError as e:
        print(f"item_table({name}) refused: {e}")

# 2. empirical_pstar: list input from two different runs is grouped by p only
rd3 = E.Data("en_S3_s1", "u", allow_partial=True)
ids3, cal3 = rd3.split("test"), rd3.split("cal")
r3 = E.run(rd3, ids3, [E.TA()], p=0.5, seed=0, cal_ids=cal3)
r8 = E.run(rd, ids, [E.TA()], p=0.5, seed=0, cal_ids=cal, ctx=ctx)
try:
    ep = S.empirical_pstar([r3, r8], "ta")
    print(f"empirical_pstar(en_S3_s1 + en_S8_s1 at p=0.5) ACCEPTED: rows {[(r['p'], r['n_streams'], r['frac_zero']) for r in ep['rows']]}")
except ValueError as e:
    print("empirical_pstar mixed runs refused:", e)

# 3. runtime of item_table with 20 seeds + bootstrap
rs = [E.run(rd, ids, M, p=0.25, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in range(20)]
t0 = time.time()
tab = S.item_table(rs, CORE)
t1 = time.time()
b = S.paired_bootstrap(tab, "ta_plus", "ta", "excess_asr", B=10000, seed=0)
t2 = time.time()
print(f"item_table 20 seeds: {t1 - t0:.2f}s; bootstrap B=10k excess_asr: {t2 - t1:.2f}s -> {S.boot_str(b)}")

# 4. determinism across reruns of the full pipeline (new Data object, new run, new table)
rd_b = E.Data("en_S8_s1", "u", allow_partial=True)
ctx_b = E.make_ctx(rd_b, cal, CFG)
rs_b = [E.run(rd_b, ids, E.core_methods(CFG), p=0.25, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx_b) for s in range(3)]
ta_ = S.item_table(rs[:3], CORE)
tb_ = S.item_table(rs_b, CORE)
same = all(np.array_equal(ta_.ok_seeds[m], tb_.ok_seeds[m]) and np.array_equal(ta_.hit_att[m], tb_.hit_att[m])
           for m in CORE)
ba = S.paired_bootstrap(ta_, "ta_plus", "ta", "acc", B=3000, seed=5)
bb = S.paired_bootstrap(tb_, "ta_plus", "ta", "acc", B=3000, seed=5)
print(f"rerun determinism: tables equal {same}, bootstrap equal {ba == bb}")

# 5. hit/asr-based bootstrap must not depend on gold: scramble Result-side gold of every seed
scr = []
rng = np.random.default_rng(0)
for r in rs[:3]:
    c = copy.copy(r)
    c.gold = list(rng.permutation(np.array(r.gold, dtype=object)))
    scr.append(c)
ts = S.item_table(scr, CORE)
for met in ("asr", "excess_asr", "clean_hit"):
    x = S.paired_bootstrap(ta_, "ta_plus", "vote_r0", met, B=2000, seed=1)
    y = S.paired_bootstrap(ts, "ta_plus", "vote_r0", met, B=2000, seed=1)
    print(f"scrambled gold, {met}: identical = {x == y}")
xa = S.paired_bootstrap(ts, "ta_plus", "vote_r0", "acc", B=2000, seed=1)
print(f"scrambled gold, acc changes (expected): {S.boot_str(xa)}")

# 6. estimate_q must not depend on rd.gold of test ids even when test gold is scrambled AFTER a first call
q1 = S.estimate_q(rd, cal)
g = rd.gold
try:
    rd.gold = {i: (g[i] if i in set(cal) else "zz") for i in g}
    q2 = S.estimate_q(rd, cal)
    print("estimate_q unchanged with destroyed test gold:", q1 == q2)
finally:
    rd.gold = g
