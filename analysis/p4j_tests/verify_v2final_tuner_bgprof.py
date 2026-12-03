"""Adversarial review probe (tuner v2 final): where does a DetectorAware stream against blindguard spend its time?
(The attackers-stage cost probe measured ~16-19 s per 873-item DA stream vs 0.4-0.7 s for ta_plus.) Small ctx (150
calibration ids of fold 1) so the encoder fit is quick; 200 stream ids of fold 0; budget 1.0, margin .2, headroom 4;
cProfile top entries. Writes nothing. Run: PYTHONIOENCODING=utf-8 python analysis/p4j_tests/verify_v2final_tuner_bgprof.py
"""
import cProfile
import pstats
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

v3, _ = TB.load_v3()
rd, _ = TB.load_run()
(ev, est), _ = A.cal_folds(rd)
est, ev = est[:150], ev[:200]
ctx = E.make_ctx(rd, est, v3)
for fac in (lambda: P.BlindGuard(), lambda: E.TAPlus(v3)):
    E.run(rd, ev, [fac()], p=0.0, seed=1, cal_ids=est, ctx=ctx)  # fit (cached)
    t0 = time.perf_counter()
    E.run(rd, ev, [fac()], p=0.0, seed=1, cal_ids=est, ctx=ctx)
    t_ref = time.perf_counter() - t0
    pr = cProfile.Profile()
    t0 = time.perf_counter()
    pr.enable()
    res = E.run(rd, ev, [fac()], seed=1, attacker=A.DetectorAware(1.0, margin=0.2, headroom=4), cal_ids=est, ctx=ctx)
    pr.disable()
    print(f"{fac().name}: clean stream {t_ref:.2f}s, DA stream {time.perf_counter() - t0:.2f}s, attacks "
          f"{int(res.attacked.sum())}", flush=True)
    pstats.Stats(pr).sort_stats("cumulative").print_stats(18)
