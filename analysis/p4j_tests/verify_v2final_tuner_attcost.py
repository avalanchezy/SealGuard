"""Adversarial review probe (tuner v2 final): cost of the attackers stage at FULL size, per defence.

p4j_attacks.tune_detector_aware streams, per defence, 2 md5 folds x 3 seeds x (1 clean reference + |budgets| x
|margins| x |headrooms| = 6 x 4 x 4 = 96 DetectorAware streams) = 582 streams of ~880 items, plus the fits of the two
fold ctxs. This probe times, on fold 0 / seed 1 with the constructor-default instance of each defence (frozen params do
not change the cost class): the fit (fresh ctx, first fit = cache miss), the clean reference stream and ONE DetectorAware
stream per budget (margin .2, headroom 4); estimate = fits(2 folds) + 6 x (ref + 16 x sum over budgets). ta_plus is
included to calibrate against the v1 attackers stage (measured 490 s for ta_plus).
In-process, writes nothing. Run: PYTHONIOENCODING=utf-8 python analysis/p4j_tests/verify_v2final_tuner_attcost.py
"""
import json
import sys
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

NAMES = ["ta_plus", "ta", "gsafe", "minirep", "minirep_pub", "blindguard", "crs_sc", "ta_win", "ta_win_guard",
         "ta_asym", "ta_asym_guard", "ta_cooldown", "ta_plus_k0", "ta_plus_norep"]


def main(names):
    v3, _ = TB.load_v3()
    rd, _ = TB.load_run()
    specs = dict(TB.default_specs(), **TB.reference_specs(v3), **TB.ablation_specs(v3))
    v1 = json.load(open(TB.DATA / "p4j_attackers_config_v1.json", encoding="utf-8"))["seconds"]
    (ev, est), _ = A.cal_folds(rd)
    budgets = TB.BUDGETS
    out = {}
    for name in names:
        entry = specs[name]
        fac = lambda: TB.instantiate(entry)  # noqa: E731
        t0 = time.perf_counter()
        ca = A._prepare_defence(rd, fac())
        ctx = E.make_ctx(rd, est, v3, cal_attacks=ca)
        t_ctx = time.perf_counter() - t0
        t0 = time.perf_counter()
        m = fac()
        m.fit(ctx)
        t_fit = time.perf_counter() - t0
        t0 = time.perf_counter()
        E.run(rd, ev, [fac()], p=0.0, seed=1, cal_ids=est, ctx=ctx)
        t_ref = time.perf_counter() - t0  # includes a (cached) fit
        t_b = {}
        for b in budgets:
            t0 = time.perf_counter()
            E.run(rd, ev, [fac()], seed=1, attacker=A.DetectorAware(b, margin=0.2, headroom=4), cal_ids=est, ctx=ctx)
            t_b[b] = time.perf_counter() - t0
        est_s = 2 * (t_ctx + t_fit) + 6 * (t_ref + 16 * sum(t_b.values()))
        out[name] = dict(ctx=round(t_ctx, 1), fit=round(t_fit, 1), ref=round(t_ref, 2),
                         per_budget={b: round(t, 2) for b, t in t_b.items()}, estimate_s=round(est_s),
                         v1_s=round(v1[name]) if name in v1 else None)
        print(name, out[name], f"rss {psutil.Process().memory_info().rss / 2**30:.2f} GB", flush=True)
    tot = sum(r["estimate_s"] for r in out.values())
    print("sum of estimates (these defences):", tot, flush=True)
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1:] or NAMES)
