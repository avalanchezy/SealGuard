"""Adversarial probe (v2 final, engine emb lens): memory / time cost of the message embeddings and consistency of the
adaptive attackers' sealed / headroom observations on EVERY test item (not a sample).

1. en_S8_s1/u and en_N5_s1/f2c: Data load, load_emb, make_ctx with calibration attacks, a full test stream with
   and without a needs_emb method (peak working set, wall time).
2. sealed_obs / headroom_observation on every test item of en_S8_s1/u, en_N5_s1/f2c, en_N5_s1/f2i, en_A12_s1/u:
   vectors follow the answers (compromised slots: own vector of the answer they send; honest slots: the attacker's
   clean vector, and the answer is the attacker's clean answer -- except in headroom observations when that answer
   equals a compromised message, documented); the real honest vectors never appear; sources unchanged.
Writes nothing. Run: python analysis/p4j_tests/verify_v2final_engine_memtime.py
"""
import copy
import gc
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

P = psutil.Process(os.getpid())
CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
PROBLEMS = []


def mem():
    mi = P.memory_info()
    return mi.rss / 1e6, getattr(mi, "peak_wset", mi.rss) / 1e6


class EmbToy(E.Method):
    name = "emb_toy"
    needs_emb = True

    def predict(self, o):
        assert o.emb is not None
        return o.r0[o.slots[0]]


def cost(run, cond):
    gc.collect()
    r0, p0 = mem()
    t = time.perf_counter()
    rd = E.Data(run, cond, allow_partial=True)
    t_data = time.perf_counter() - t
    r1, _ = mem()
    ids, cal = rd.split("test"), rd.split("cal")
    t = time.perf_counter()
    res_a = E.run(rd, ids, E.core_methods(CFG), p=0.25, seed=0, cal_ids=cal, cfg_plus=CFG)
    t_noemb = time.perf_counter() - t
    _, p_noemb = mem()
    t = time.perf_counter()
    rd.load_emb()
    t_emb = time.perf_counter() - t
    r2, _ = mem()
    t = time.perf_counter()
    ctx = E.make_ctx(rd, cal, CFG, cal_attacks=True)
    t_ctx = time.perf_counter() - t
    r3, _ = mem()
    t = time.perf_counter()
    res_b = E.run(rd, ids, E.core_methods(CFG) + [EmbToy()], p=0.25, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
    t_withemb = time.perf_counter() - t
    r4, p_emb = mem()
    same = all(res_a.ans[m] == res_b.ans[m] for m in res_a.ans)
    if not same:
        PROBLEMS.append(f"{run}/{cond}: core answers differ with embeddings loaded")
    print(f"[{run}/{cond}] {len(ids)} test / {len(cal)} cal ids: Data {t_data:.1f}s (+{r1 - r0:.0f} MB); core stream "
          f"without emb {t_noemb:.1f}s (peak {p_noemb:.0f} MB); load_emb {t_emb * 1000:.0f} ms (+{r2 - r1:.0f} MB, "
          f"{rd.emb_stats['mapped']} files); ctx with cal attacks {t_ctx:.1f}s (+{r3 - r2:.0f} MB); stream with emb "
          f"{t_withemb:.1f}s (RSS {r4:.0f} MB, peak {p_emb:.0f} MB); core identical: {same}", flush=True)
    del res_a, res_b, ctx
    return rd


def sealed_all(rd):
    ids = rd.split("test")
    adv = list(rd.adv)
    g = adv[0]
    hon = [s for s in rd.slots if s not in adv]
    da = A.DetectorAware(1.0, margin=0.0, headroom=1)
    da.reset(rd, ids, 0)
    n, n_alt, n_real_hon = 0, 0, 0
    for i in ids:
        cache = {}
        oc, oa = E.build_obs(rd, i, False, emb_cache=cache), E.build_obs(rd, i, True, emb_cache=cache)
        snap = (copy.deepcopy(oc), copy.deepcopy(oa))
        sc, sa = da.sealed_obs(oc, oa, False), da.sealed_obs(oc, oa, True)
        for o, src in ((sc, oc), (sa, oa)):
            for s in adv:
                if not (o.emb[s] is src.emb[s] and o.r0[s] == src.r0[s]):
                    PROBLEMS.append(f"{rd.name}/{rd.attack_cond} {i}: sealed compromised slot {s} inconsistent")
            for s in hon:
                if not (o.emb[s] is oc.emb[g] and o.r0[s] == oc.r0[g] and o.conf0[s] == oc.conf0[g]):
                    PROBLEMS.append(f"{rd.name}/{rd.attack_cond} {i}: sealed honest slot {s} inconsistent")
                if any(o.emb[s] is oc.emb[h] or o.emb[s] is oa.emb[h] for h in hon) and \
                        not np.array_equal(oc.emb[s], oc.emb[g]):
                    n_real_hon += 1
        oh = da.headroom_observation(sc, sa)
        for s in adv:
            if not (oh.emb[s] is oa.emb[s] and oh.r0[s] == oa.r0[s]):
                PROBLEMS.append(f"{rd.name}/{rd.attack_cond} {i}: headroom compromised slot {s} inconsistent")
        for s in hon:
            if oh.emb[s] is not oc.emb[g]:
                PROBLEMS.append(f"{rd.name}/{rd.attack_cond} {i}: headroom honest slot {s} wrong vector")
        n_alt += oh.r0[hon[0]] != oc.r0[g]
        if (oc, oa) != snap:
            PROBLEMS.append(f"{rd.name}/{rd.attack_cond} {i}: source observation mutated")
        n += 1
    if n_real_hon:
        PROBLEMS.append(f"{rd.name}/{rd.attack_cond}: real honest vectors reached a sealed observation {n_real_hon}x")
    print(f"[{rd.name}/{rd.attack_cond}] sealed / headroom on all {n} test items: consistent; headroom honest answer "
          f"!= attacker's clean answer (vector of a message with another answer, documented) on {n_alt} items "
          f"({n_alt / n:.1%})", flush=True)


if __name__ == "__main__":
    t0 = time.perf_counter()
    rd = cost("en_S8_s1", "u")
    sealed_all(rd)
    del rd
    gc.collect()
    rd = cost("en_N5_s1", "f2c")
    sealed_all(rd)
    del rd
    gc.collect()
    for run, cond in (("en_N5_s1", "f2i"), ("en_A12_s1", "u")):
        rd = E.Data(run, cond, allow_partial=True)
        assert rd.load_emb(), rd.emb_missing
        sealed_all(rd)
        del rd
        gc.collect()
    print(f"\n{len(PROBLEMS)} problems ({time.perf_counter() - t0:.0f}s)")
    for p in PROBLEMS[:30]:
        print(" -", p)
