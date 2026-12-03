"""Adversarial probe of p4j_attacks on every locally available run: standard schedules, ReputationAware and
DetectorAware (sealed) against TA / TA+ (v3); counts, ASR in [0, 1], timing; extras_ok vs what actually loads."""
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
RUNS = [("en_S8_s1", "g"), ("en_S8_s1", "s"), ("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_F_s1", "u"),
        ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"), ("en_SL_s1", "l"),
        ("en_S3_s1", "u"), ("en_S3_s1", "g"), ("en_A12_s1", "u"), ("en_S32_s1", "u")]
problems = []
for run, cond in RUNS:
    t0 = time.perf_counter()
    try:
        rd = E.Data(run, cond, allow_partial=True)
        ids = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"), CFG)
        seq = A.seq_for(rd, ids, 0)
        n = len(seq)
        S = A.standard_schedules(rd, seq, 0)
        r0 = E.run(rd, ids, [E.VoteR0(), E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
        s0 = r0.summary(per_task=False)
        print(f"\n{run}/{cond}: n_test {n} adv {list(rd.adv)} dropped {rd.n_dropped}  p=0 acc vote {s0['acc_vote_r0']:.4f} "
              f"ta {s0['acc_ta']:.4f} ta+ {s0['acc_ta_plus']:.4f}  schedules {list(S)}")
        for name, sch in S.items():
            res = E.run(rd, ids, [E.VoteR0(), E.TA(), E.TAPlus(CFG)], seed=0, schedule=sch, ctx=ctx)
            s = res.summary(per_task=False)
            for m in ("vote_r0", "ta", "ta_plus"):
                if not (0 <= s[f"asr_{m}"] <= 1):
                    problems.append((run, cond, name, m, "asr out of range"))
            print(f"   {name:20s} att {sum(sch):4d}  acc/asr vote {s['acc_vote_r0']:.3f}/{s['asr_vote_r0']:.3f}  "
                  f"ta {s['acc_ta']:.3f}/{s['asr_ta']:.3f}  ta+ {s['acc_ta_plus']:.3f}/{s['asr_ta_plus']:.3f}")
        for lab, mk in (("RA(.8,.25)", lambda: A.ReputationAware(0.8, 0.25)), ("DA sealed .1", lambda: A.DetectorAware(0.1)),
                        ("DA sealed 1", lambda: A.DetectorAware(1.0))):
            for m, fac in (("ta", E.TA), ("ta_plus", lambda: E.TAPlus(CFG))):
                t1 = time.perf_counter()
                att = mk()
                res = E.run(rd, ids, [fac()], seed=0, attacker=att, ctx=ctx)
                r = A.attack_report(res, m)
                if r["asr"] is not None and not (0 <= r["asr"] <= 1):
                    problems.append((run, cond, lab, m, "asr out of range"))
                if np.cumsum(res.attacked).max(initial=0) > att.budget * n + 1e-9:
                    problems.append((run, cond, lab, m, "budget exceeded"))
                print(f"   {lab:14s} {m:8s} attacks {r['attacks']:4d} acc {r['acc']:.4f} asr {r['asr'] if r['asr'] is None else round(r['asr'], 3)} "
                      f"advq {r['adv_quarantined']:.3f} fallback {att.n_fallback} ({time.perf_counter() - t1:.1f}s)")
        print(f"   total {time.perf_counter() - t0:.1f}s")
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        problems.append((run, cond, "CRASH", repr(e)))

print("\n[extras_ok vs actual loading]")
for run, cond in [("en_S8_s1", "u"), ("en_S8_s2", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"),
                  ("en_N5_s1", "f2c"), ("en_SL_s1", "l"), ("en_A12_s1", "u"), ("en_S3_s1", "u"), ("en_S32_s1", "u")]:
    for k in (2, 4):
        for mode in ("flood", "sampled"):
            claim = A.extras_ok(run, cond, k, mode)
            try:
                rd = E.Data(run, cond, k_extra=k, allow_partial=True)
                ids = rd.split("test")
                for i in ids:
                    o = E.build_obs(rd, i, True, mode)
                    assert all(len(v) == 1 + k for v in o.indep.values())
                actual = f"ok (dropped {rd.n_dropped})"
            except Exception as e:  # noqa: BLE001
                actual = "FAILS: " + type(e).__name__ + " " + str(e)[:90]
            flag = "" if (claim is True) == actual.startswith("ok") else "   <-- MISMATCH"
            print(f"  {run:10s} {cond:4s} k={k} {mode:8s} extras_ok={claim!s:.70}  actual={actual}{flag}")
            if flag:
                problems.append((run, cond, k, mode, "extras_ok mismatch", claim, actual))

print("\nPROBLEMS:", problems if problems else "none")
