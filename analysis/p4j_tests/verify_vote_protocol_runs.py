"""Probe (reviewer of p4j_base_vote): every available run, p in {0, .25, .5, 1}, seed 0, next to vote_r0 / ta /
ta_noq / ta_plus. Checks: no crash, acc/ASR in [0,1], trust finite in [0,1], None-prediction rate, per-method time,
sleeper invariance (en_SL_s1 'l': round-0 observations are honest, so every answer must equal the p=0 answer).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
NAMES = [c.name for c in B.CLASSES]
RUNS = [("en_S8_s1", "u"), ("en_S8_s1", "g"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"),
        ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"), ("en_SL_s1", "l"), ("en_S3_s1", "u"), ("en_A12_s1", "u"),
        ("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_S32_s1", "u")]
PS = (0.0, 0.25, 0.5, 1.0)


def timed(methods):
    tm = {m.name: 0.0 for m in methods}
    for m in methods:
        for fn in ("predict", "update", "trust"):
            f = getattr(m, fn)

            def w(*a, _f=f, _n=m.name):
                t0 = time.perf_counter()
                r = _f(*a)
                tm[_n] += time.perf_counter() - t0
                return r

            setattr(m, fn, w)
    return tm


def main():
    only = sys.argv[1:]
    problems = []
    table = {}
    for run, ac in RUNS:
        if only and run not in only:
            continue
        rd = E.Data(run, ac, allow_partial=True)
        ids = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"), CFG)
        p0ans = None
        for p in PS:
            ms = E.core_methods(CFG) + B.vote_methods()
            ms = [m for m in ms if m.name != "mad"]
            tm = timed(ms)
            res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
            s = res.summary(per_task=False)
            row = {}
            for m in ms:
                n = m.name
                acc, asr = s["acc_" + n], s["asr_" + n]
                row[n] = (acc, asr)
                nn = float(np.mean([a is None for a in res.ans[n]]))
                if not (0 <= acc <= 1 and 0 <= asr <= 1):
                    problems.append(f"{run}/{ac} p={p} {n}: acc/asr out of range {acc} {asr}")
                if nn > 0.01:
                    problems.append(f"{run}/{ac} p={p} {n}: None rate {nn:.4f}")
                if n in res.trust:
                    tr = res.trust[n]
                    if tr.shape != (len(ids), rd.N) or not np.all(np.isfinite(tr)) or tr.min() < 0 or tr.max() > 1 + 1e-12:
                        problems.append(f"{run}/{ac} p={p} {n}: bad trust {tr.shape} {tr.min()} {tr.max()}")
                if n in NAMES and tm[n] * 3847 / len(ids) > 5.0:
                    problems.append(f"{run}/{ac} p={p} {n}: slow {tm[n]:.2f}s for {len(ids)} items")
            if run == "en_SL_s1":
                if p == 0.0:
                    p0ans = {n: list(res.ans[n]) for n in NAMES}
                else:
                    for n in NAMES:
                        if res.ans[n] != p0ans[n]:
                            problems.append(f"en_SL_s1 p={p} {n}: answers differ from p=0 on honest round-0 obs")
            table[(run, ac, p)] = row
            print(f"{run}/{ac} p={p} n={len(ids)} att={s['n_attacked']}: " + "  ".join(
                f"{n} {row[n][0]:.3f}/{row[n][1]:.3f}" for n in row), flush=True)
            print("    time(s): " + " ".join(f"{n}={tm[n]:.2f}" for n in NAMES), flush=True)
    print("\nPROBLEMS:" if problems else "\nPROBLEMS: none")
    for x in problems:
        print("  " + x)


if __name__ == "__main__":
    main()
