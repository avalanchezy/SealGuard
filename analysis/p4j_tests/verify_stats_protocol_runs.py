"""Adversarial probe of p4j_stats on every available run (reviewer script; does not modify the module)."""
import json
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
RUNS = [("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_S32_s1", "u"),
        ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"),
        ("en_SL_s1", "l")]
if len(sys.argv) > 1:
    RUNS = [tuple(a.split("/")) for a in sys.argv[1:]]

problems = []


def chk(cond, msg):
    if not cond:
        problems.append(msg)
        print("   PROBLEM:", msg)


for run, cond in RUNS:
    print(f"\n=== {run}/{cond}")
    t0 = time.time()
    try:
        rd = E.Data(run, cond, allow_partial=True)
    except Exception as e:  # noqa: BLE001
        print("   cannot load:", repr(e)[:200])
        continue
    ids, cal = rd.split("test"), rd.split("cal")
    print(f"   N={rd.N} adv={list(rd.adv)} test={len(ids)} cal={len(cal)} R={rd.R} dropped={rd.n_dropped} "
          f"load {time.time() - t0:.1f}s")
    try:
        ctx = E.make_ctx(rd, cal, CFG)
        meths = E.core_methods(CFG)
        res = {}
        for p in (0.0, 0.25, 0.5, 1.0):
            res[p] = E.run(rd, ids, meths, p=p, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
        active = list(res[0.25].ans)
        print("   active:", active, "skipped:", res[0.25].skipped)
        for m in active:
            row = []
            for p in (0.0, 0.25, 0.5, 1.0):
                tab = S.item_table([res[p]], [m])
                a = tab.value(m, "acc")
                s = tab.value(m, "asr")
                row.append(f"{a:.3f}/{'nan' if math.isnan(s) else f'{s:.3f}'}")
                chk(0 <= a <= 1, f"{run}/{cond} {m} p={p} acc {a}")
                chk(math.isnan(s) or 0 <= s <= 1, f"{run}/{cond} {m} p={p} asr {s}")
            print(f"   {m:<8} acc/asr p=0,.25,.5,1: " + "  ".join(row))
        rs = [res[0.25]] + [E.run(rd, ids, meths, p=0.25, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
                            for s in (1, 2)]
        tab = S.item_table(rs, active)
        for m2 in ("ta", "vote_r0"):
            for met in ("acc", "excess_asr", "asr"):
                t1 = time.time()
                r = S.paired_bootstrap(tab, "ta_plus", m2, met, B=10000, seed=0)
                chk(r["lo"] <= r["est"] <= r["hi"], f"{run}/{cond} CI does not contain est {r}")
                chk(r["n_valid"] == 10000, f"{run}/{cond} n_valid {r['n_valid']}")
                print(f"   {S.boot_str(r)}  [{time.time() - t1:.2f}s]")
        for m in ("ta", "ta_plus"):
            ds = S.detection_summary(res[0.25], m)
            ra = S.rep_auroc(res[0.25], m)
            fq = S.false_quarantine(res[0.25], m)
            ts = res[0.25].trust_stats(m)
            for k, v in ts.items():
                chk(abs(fq[k] - v) < 1e-12, f"{run}/{cond} {m} fq {k} {fq[k]} vs {v}")
            print(f"   {m:<8} det {ds['delay']} dmg {ds['damage']}/{ds['attacked_before']} "
                  f"repAUROC {ra['all']:.3f}/{ra['attacked']:.3f} FQ {fq['false_quarantine']:.4f}")
        q = S.estimate_q(rd, cal)
        for s, v in q.items():
            print(f"   q[{s}] q_h={v['q_h']:.4f} (n={v['n_h']}) q_0={v['q_0']:.4f} (n={v['n_0']}) pstar={v['pstar']}")
            chk(v["n_h"] > 0 and v["n_0"] > 0, f"{run}/{cond} estimate_q empty for {s}")
        qu = S.estimate_q(rd, cal, weights="uniform")
        for s, v in qu.items():
            print(f"   q_uniform[{s}] q_h={v['q_h']:.4f} q_0={v['q_0']:.4f} pstar={v['pstar']}")
        byp = {p: [res[p]] for p in (0.25, 0.5, 1.0)}
        ep = S.empirical_pstar(byp, "ta", q=list(q.values())[0])
        print(f"   empirical p* {ep['p_star']} rows " +
              ", ".join(f"{r['p']}:{r['frac_zero']:.2f}/{r['final_trust_mean']:.3f}" for r in ep["rows"]) +
              f"; theory {ep['p_star_theory']}, bound {ep['p_star_bound']}")
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        problems.append(f"{run}/{cond}: exception {e!r}")
    print(f"   ({time.time() - t0:.1f}s)")

print("\nPROBLEMS:", problems if problems else "none")
