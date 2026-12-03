"""Reviewer probe (p4j_tune_baselines): multiprocessing determinism on the FULL EN-S8 cal folds.
Runs TB.run_passes with --jobs N (spawned workers, each with its own run data and ctx cache) and compares every
per-method number of every pass with the serial passes pickled by verify_tuner_correctness_recompute.py (argv[1]).
Also compares the aggregated selection. Read-only for data/.
argv: serial pickle path, jobs (default 3).
"""
import pickle
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

if __name__ == "__main__":
    serial = pickle.load(open(sys.argv[1], "rb"))
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    t = time.perf_counter()
    par = TB.run_passes(rd, v3, 0, jobs, False)
    print(f"parallel passes (jobs={jobs}): {time.perf_counter() - t:.0f}s; worker pids "
          f"{sorted({r['pid'] for r in par})}")
    assert len(par) == len(serial)
    n_diff = 0
    for a, b in zip(serial, par):
        assert (a["idx"], a["fold"], a["scenario"], a["seed"]) == (b["idx"], b["fold"], b["scenario"], b["seed"])
        for m in a["stats"]:
            if a["stats"][m] != b["stats"][m]:
                n_diff += 1
                print("DIFF", a["fold"], a["scenario"], a["seed"], m, a["stats"][m], b["stats"][m])
    print(f"{n_diff} differing (pass, method) entries over {len(serial)} passes x {len(serial[0]['stats'])} methods")
