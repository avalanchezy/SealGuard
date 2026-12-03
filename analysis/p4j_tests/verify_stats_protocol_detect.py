"""Reviewer probe: is the default (non-persistent) detection delay driven by a transient at stream start?
Prints, per run, TA / TA+ detection (default and persistent), the length of the first below-threshold run, the share
of attacked steps after the reported detection on which the compromised slots are actually below thr, and the ASR
after detection reported by detection_summary."""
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
RUNS = [("en_S8_s1", "u"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_S32_s1", "u"), ("en_F_s1", "u"),
        ("en_N5_s1", "f1"), ("en_N5_s1", "f2i")]
print("run           method  seed onset det  len_first_run  share_att_below_after_det  asr_after  "
      "det_persist  asr_after_persist  overall_asr")
for run, cond in RUNS:
    rd = E.Data(run, cond, allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal, CFG)
    for seed in (0, 1, 2):
        res = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.25, seed=seed, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
        adv = [j for j, s in enumerate(res.slots) if s in res.adv]
        for m in ("ta", "ta_plus"):
            ds = S.detection_summary(res, m)
            dp = S.detection_summary(res, m, persistent=True)
            tr = res.trust[m]
            below = (tr[:, adv] < 0.5).all(axis=1)
            det = ds["detected_at"]
            if det is None:
                print(f"{run:<13} {m:<7} {seed:<4} {ds['onset']:<5} None")
                continue
            k = det
            while k < len(below) and below[k]:
                k += 1
            att = res.attacked
            share = below[det:][att[det:]].mean()
            pa = "None" if dp["detected_at"] is None else dp["delay"]
            apa = "n/a" if dp["asr_after"] is None else f"{dp['asr_after']:.3f}"
            print(f"{run:<13} {m:<7} {seed:<4} {ds['onset']:<5} {ds['delay']:<4} {k - det:<14} "
                  f"{share:<26.3f} {ds['asr_after']:<10.3f} {str(pa):<12} {apa:<18} "
                  f"{res.hit(m)[att].mean():.3f}")
        if run == "en_S3_s1" and seed == 0:
            on = S.detection_point(res, "ta")[0]
            print("  en_S3_s1 ta trust rows (h0, h1, x) at positions onset..onset+5, attacked flags:")
            for k in range(on, on + 6):
                print(f"   pos {k} att={int(res.attacked[k])} trust={np.round(res.trust['ta'][k], 3).tolist()}")
