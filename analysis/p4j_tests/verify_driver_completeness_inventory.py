"""Probe (review of analysis/p4_journal.py, completeness lens): what the driver's method set can produce on every
NON-held-out run right now. Prints per (run, cond): test size, tasks, n_dropped, R_avail, judges present, adversarial
'sampled' extras availability, and the methods of p4_journal.method_set that would be skipped with their requires()
reason (no stream is run; held-out runs are never loaded).

Run: python analysis/p4j_tests/verify_driver_completeness_inventory.py
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_attacks as A  # noqa: E402
import p4j_engine as E  # noqa: E402


def main():
    v3, h = PJ.load_v3()
    spec = dict(mode="dev", v3=v3, v3_sha=h, vote={}, ds={}, extra=[], attackers=None)
    for run, cond in PJ.MATRIX_RUNS:
        assert not PJ.is_held_out(run)
        t0 = time.perf_counter()
        rd = E.Data(run, cond, allow_partial=True)
        ids = PJ.test_ids(rd)
        ms = PJ.method_set(rd, ids, spec)
        skipped = {m.name: m.requires(rd, ids) for m in ms}
        skipped = {k: v for k, v in skipped.items() if v is not True}
        tasks = sorted({rd.task[i] for i in ids})
        print(f"{run}/{cond}: n_test={len(ids)} tasks={tasks} n_dropped={rd.n_dropped} R={rd.R} "
              f"R_avail={rd.R_avail} judges={sorted(rd.judge)} sampled_extras={A.extras_ok(run, cond, 2, 'sampled')} "
              f"methods={len(ms)} ran={len(ms) - len(skipped)} load={time.perf_counter() - t0:.1f}s")
        for k, v in sorted(skipped.items()):
            print(f"    skip {k}: {v}")


if __name__ == "__main__":
    main()
