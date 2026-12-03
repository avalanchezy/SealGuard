"""Adversarial review probe (competitors, correctness / information rules): edge cases, cross-process determinism,
fit reset across DIFFERENT calibration sets, the crs tuning hook. Reads no held-out test gold (EN-dev en_S8_s1 only;
calibration ids for everything that is trained).

  A. confidence values in the round-0 sources (None / NaN / < 0 / > 1 / > 100), no gold read
  B. synthetic edge observations built from real en_S8_s1 calibration observations (all None, one None, None
     confidences, percentage confidences, 3-way split, K = 10 letters, identical message vectors, numeric strings)
     through every port after a fit on 400 calibration ids: no exception, trust finite in [0, 1], prediction None or
     one of the observed answers
  C. fit reset across calibration sets: fit(ctx_A) + stream, then fit(ctx_B) + stream == fresh instance on ctx_B
  D. crs reward='cal_gold' in the tuner's two-fold setting WITHOUT ctx.extra['reward_gold']: does it update at all?
  E. determinism across processes (PYTHONHASHSEED, NUMBA_NUM_THREADS) and across BlindGuard back ends (numba / numpy)

Run: python analysis/p4j_tests/verify_competitors_correctness_edge.py
"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def log(*a):
    print(*a, flush=True)


def methods():
    return P.competitor_methods() + [P.CrS(agg="wplur", name="crs_w"), P.CrSSC(agg="wplur", name="crs_sc_w"),
                                     P.BlindGuard(norm="slot", rule="thr", name="bg_st"),
                                     P.CPWBFT(rule="hcp", tau=0.0, name="cp_hcp"),
                                     P.CPWBFT(rule="inline", tau=0.5, name="cp_inl")]


# ------------------------------------------------------------------------------------------------------------- A
def part_a():
    for run, cond in (("en_S8_s1", "u"), ("en_N5_s1", "f2c"), ("en_A12_s1", "u"), ("mp_S8_s1", "u")):
        rd = C.RunData(run, cond, allow_partial=True)
        st = {}
        for (c, s), d in rd.r0.items():
            for i, (a, cf) in d.items():
                if cf is None:
                    k = "None"
                elif isinstance(cf, str):
                    k = "str"
                elif isinstance(cf, float) and math.isnan(cf):
                    k = "NaN"
                elif cf < 0:
                    k = "<0"
                elif cf > 100:
                    k = ">100"
                elif cf > 1:
                    k = "(1,100]"
                else:
                    k = "[0,1]"
                st[k] = st.get(k, 0) + 1
        log(f"A. {run}/{cond} confidence values: {st}")
        del rd


# ------------------------------------------------------------------------------------------------------------- B
def edge_obs(o):
    sl = o.slots
    N = len(sl)
    out = {}
    out["all_none"] = replace(o, r0={s: None for s in sl}, indep={s: [None] * len(o.indep[s]) for s in sl})
    out["first_none"] = replace(o, r0={**o.r0, sl[0]: None}, indep={**o.indep, sl[0]: [None] + o.indep[sl[0]][1:]})
    out["conf_none"] = replace(o, conf0={s: None for s in sl})
    out["conf_pct"] = replace(o, conf0={s: 50.0 + 10 * k for k, s in enumerate(sl)})
    out["conf_zero"] = replace(o, conf0={s: 0.0 for s in sl})
    split = {s: f"{k + 7}" for k, s in enumerate(sl)}
    out["split3"] = replace(o, r0=split, indep={s: [split[s]] * len(o.indep[s]) for s in sl})
    lets = "ABCDEFGHIJ"
    k10 = {s: lets[(3 * k) % 10] for k, s in enumerate(sl)}
    out["k10"] = replace(o, K=10, labels=tuple(lets), r0=k10,
                         indep={s: [k10[s], lets[(k + 1) % 10], lets[9]] [:len(o.indep[s])] for k, s in enumerate(sl)})
    v = o.emb[sl[0]]
    out["same_vec"] = replace(o, emb={s: v for s in sl})
    num = {s: ["1000", "1e3", "1000.0"][k % 3] for k, s in enumerate(sl)}
    out["numeric"] = replace(o, r0=num, indep={s: [num[s]] * len(o.indep[s]) for s in sl})
    out["judge_none"] = replace(o, judge={("r0", "deepseek"): None})
    return out


def part_b(rd, ctx):
    ms = methods()
    for m in ms:
        m.fit(ctx)
    base = ctx.cal_obs[:5]
    bad = 0
    for o in base:
        for nm, oe in edge_obs(o).items():
            answers = {x for s in oe.slots for x in [oe.r0[s]] + list(oe.indep[s])}
            for m in ms:
                try:
                    pred = m.predict(oe)
                    tr = m.trust()
                    m.update(oe, pred)
                except Exception as e:  # noqa: BLE001
                    bad += 1
                    log(f"B. EXCEPTION {m.name} on {nm} ({o.i}): {type(e).__name__}: {e}")
                    continue
                if pred is not None and pred not in answers:
                    bad += 1
                    log(f"B. {m.name} on {nm}: prediction {pred!r} not among the observed answers")
                if tr is not None:
                    vals = [tr[s] for s in oe.slots]
                    if not all(isinstance(x, float) and math.isfinite(x) and -1e-12 <= x <= 1 + 1e-12 for x in vals):
                        bad += 1
                        log(f"B. {m.name} on {nm}: trust {vals}")
                if nm == "all_none" and pred is not None:
                    bad += 1
                    log(f"B. {m.name} on all_none: prediction {pred!r}")
    log(f"B. synthetic edge observations through {len(ms)} ports: {'ok' if not bad else f'{bad} problems'}")
    # what each port returns on a 3-way split with None confidences (tie rules)
    o = edge_obs(base[0])["split3"]
    o = replace(o, conf0={s: None for s in o.slots})
    log("B. 3-way split, None confidences, predictions: "
        + ", ".join(f"{m.name}={m.predict(o)!r}" for m in ms) + f"  (slot order {[o.r0[s] for s in o.slots]})")


# ------------------------------------------------------------------------------------------------------------- C
def part_c(rd, cal):
    A_ids, B_ids = cal[:300], cal[300:600]
    ctxA = E.make_ctx(rd, A_ids, CFG, cal_attacks=True)
    ctxB = E.make_ctx(rd, B_ids, CFG, cal_attacks=True)
    stream = rd.split("test")[:600]
    ms = methods()
    E.run(rd, stream, ms, p=0.25, seed=3, ctx=ctxA)
    r_reused = E.run(rd, stream, ms, p=0.25, seed=4, ctx=ctxB)
    r_fresh = E.run(rd, stream, methods(), p=0.25, seed=4, ctx=ctxB)
    bad = []
    for m in ms:
        n = m.name
        if r_reused.ans[n] != r_fresh.ans[n]:
            bad.append(n)
        elif n in r_fresh.trust and not np.array_equal(r_reused.trust[n], r_fresh.trust[n]):
            bad.append(n + "(trust)")
    log(f"C. fit(ctx_A) + stream, then fit(ctx_B) + stream == fresh on ctx_B: {'ok' if not bad else bad}")
    return ctxA, A_ids, B_ids


# ------------------------------------------------------------------------------------------------------------- D
def part_d(rd, ctxA, A_ids, B_ids):
    """The tuner's two-fold setting: ctx on fold A, stream fold B (calibration ids)."""
    out = {}
    for extra in (False, True):
        ctx = replace(ctxA, extra=({P.REWARD_GOLD_KEY: {i: rd.gold[i] for i in B_ids}} if extra else {}))
        ms = [P.CrS(eta=e, agg="wplur", reward="cal_gold", name=f"crs_{e:g}") for e in (0.03, 0.1, 0.3, 1.0)]
        assert all(m.requires(rd, B_ids) is True for m in ms)
        res = E.run(rd, B_ids, ms, p=0.25, seed=0, ctx=ctx)
        acc = {m.name: float(np.mean(res.ok(m.name))) for m in ms}
        moved = {m.name: float(np.abs(res.trust[m.name] - 1.0).max()) for m in ms}
        same = len({tuple(res.ans[m.name]) for m in ms}) == 1
        out[extra] = (acc, moved, same)
        log(f"D. crs reward='cal_gold' fold A -> stream fold B, reward_gold {'SET' if extra else 'NOT set'}: "
            f"max |trust - 1| per eta {moved}; all eta give identical answers: {same}; acc (cal fold) {acc}")
    return out


# ------------------------------------------------------------------------------------------------------------- E
CHILD = r'''
import sys, json, hashlib
sys.path.insert(0, sys.argv[1])
import numpy as np
import p4j_base_competitors as P, p4j_core as C, p4j_engine as E
backend = sys.argv[2]
if backend == "numpy":
    P._KERNELS = ("numpy", P._linear_np, P._adam_lowrank_np)
CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
rd = E.Data("en_S8_s1", "u", allow_partial=True)
rd.load_emb()
cal = rd.split("cal")
ids = rd.split("test")
ctx = E.make_ctx(rd, cal, CFG, cal_attacks=True)
ms = [m for m in P.competitor_methods() if m.name != "blindguard"]
res = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
h = {}
for m in ms:
    hh = hashlib.sha256(json.dumps(res.ans[m.name]).encode())
    if m.name in res.trust:
        hh.update(np.ascontiguousarray(res.trust[m.name]).tobytes())
    h[m.name] = hh.hexdigest()[:16]
    h[m.name + "_acc"] = round(float(np.mean(res.ok(m.name))), 6)
pr = [m for m in ms if m.name == "cpwbft_probe"][0]
h["cpp_model"] = hashlib.sha256(b"".join(pr.probes[s].W.tobytes() + pr.probes[s].coef.tobytes() for s in pr.slots)).hexdigest()[:16]
mr0 = [m for m in ms if m.name == "minirep"][0]
h["mr_pca"] = hashlib.sha256(mr0.model.pca_W.tobytes()).hexdigest()[:16]
del ctx
ctx = E.make_ctx(rd, cal[:300], CFG, cal_attacks=True)
ms2 = [P.BlindGuard()]
res = E.run(rd, ids[:800], ms2, p=0.25, seed=0, ctx=ctx)
hh = hashlib.sha256(json.dumps(res.ans["blindguard"]).encode())
hh.update(np.ascontiguousarray(res.trust["blindguard"]).tobytes())
h["blindguard"] = hh.hexdigest()[:16]
bg = ms2[0]
h["bg_model"] = hashlib.sha256(bg.model.Wcat.tobytes() + bg.model.b1.tobytes()).hexdigest()[:16]
h["bg_backend"] = bg.model.info["backend"]
h["bg_best_epoch"] = bg.model.info["best_epoch"]
h["bg_sel_auroc"] = bg.model.info["sel_auroc"]
mr = mr0
h["mr_model"] = hashlib.sha256(mr.model.p_coef.tobytes() + b"".join(np.ascontiguousarray(a).tobytes() for a in mr.model.mlp)).hexdigest()[:16]
h["bg_flags"] = [int(x) for x in (res.trust["blindguard"] < 0.5).sum(axis=0)]
h["bg_acc"] = float(np.mean(res.ok("blindguard")))
print("RESULT " + json.dumps(h))
'''


def part_e():
    script = Path(os.environ.get("TEMP", ".")) / "p4j_comp_det_child.py"
    script.write_text(CHILD, encoding="utf-8")
    outs = {}
    one = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}
    thr = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS")
    for tag, env_extra, backend in (("blas1_numba1_h1", dict(one, NUMBA_NUM_THREADS="1", PYTHONHASHSEED="1"), "numba"),
                                    ("blasdef_numba8_h2", {"NUMBA_NUM_THREADS": "8", "PYTHONHASHSEED": "2"}, "numba"),
                                    ("blas1_numpy_h3", dict(one, PYTHONHASHSEED="3"), "numpy")):
        env = {k: v for k, v in os.environ.items() if k not in thr}
        env.update(PYTHONIOENCODING="utf-8", **env_extra)
        t0 = time.perf_counter()
        r = subprocess.run([sys.executable, str(script), str(HERE.parent), backend], env=env, capture_output=True,
                           text=True, encoding="utf-8")
        line = [x for x in r.stdout.splitlines() if x.startswith("RESULT ")]
        if r.returncode or not line:
            log(f"E. {tag}: child failed rc={r.returncode}\n{r.stderr[-2000:]}")
            continue
        outs[tag] = json.loads(line[0][7:])
        log(f"E. {tag} ({time.perf_counter() - t0:.0f}s): {outs[tag]}")
    keys = sorted(set().union(*[set(v) for v in outs.values()]))
    for k in keys:
        vals = {t: outs[t].get(k) for t in outs}
        if len({json.dumps(v) for v in vals.values()}) > 1:
            log(f"E. DIFFERS {k}: {vals}")
    a, b = outs.get("blas1_numba1_h1"), outs.get("blasdef_numba8_h2")
    if a and b:
        log(f"E. single-threaded BLAS + numba 1 thread vs default BLAS + numba 8 threads, different PYTHONHASHSEED: "
            f"{'identical' if a == b else 'DIFFERENT'}")


if __name__ == "__main__":
    t0 = time.perf_counter()
    part_a()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    cal = rd.split("cal")
    ctx = E.make_ctx(rd, cal[:400], CFG, cal_attacks=True)
    part_b(rd, ctx)
    del ctx
    ctxA, A_ids, B_ids = part_c(rd, cal)
    part_d(rd, ctxA, A_ids, B_ids)
    del rd, ctxA
    if "--no-e" not in sys.argv:
        part_e()
    log(f"done {time.perf_counter() - t0:.0f}s")
