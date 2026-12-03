"""Reviewer probe (p4j_tune_baselines): load cost, memory of one run-data copy, make_ctx cost, and the wall time of
one full-fold pass with every grid variant + references (serial, fold 0, scenario p0.25 seed 1 and farm seed 1).
Read-only: writes nothing.
"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402


def rss_mb():
    try:
        import psutil
        return psutil.Process(os.getpid()).memory_info().rss / 2 ** 20
    except ImportError:
        return float("nan")


if __name__ == "__main__":
    m0 = rss_mb()
    t = time.perf_counter()
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    print(f"E.Data load {time.perf_counter() - t:.1f}s, rss {m0:.0f} -> {rss_mb():.0f} MB, R={rd.R}, "
          f"R_avail={rd.R_avail}, n_dropped={rd.n_dropped}")
    fl = TB.folds(rd)
    t = time.perf_counter()
    ctx = E.make_ctx(rd, fl[0][1], cfg_plus=v3)
    print(f"make_ctx {time.perf_counter() - t:.1f}s, rss {rss_mb():.0f} MB")
    TB._init_worker(0, v3, rd)
    sc = TB.scenario_list(len(fl[0][0]), False)
    for k in (9, 12):
        t = time.perf_counter()
        r = TB.run_pass((k, 0, sc[k]))
        print(f"pass fold 0 {sc[k][0]} seed {sc[k][3]}: {len(r['stats'])} methods, {r['seconds']:.1f}s in E.run, "
              f"{time.perf_counter() - t:.1f}s total; skipped {r['skipped']}; rss {rss_mb():.0f} MB")
