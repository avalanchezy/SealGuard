"""Probe (review of analysis/p4_journal.py, completeness lens): does the driver's worst-case accuracy (PLAN section 2
primary metric: "worst-case accuracy over p and over all adaptive attacks") cover the attacks the driver itself
evaluates? Reads the stats files of a dev root produced by verify_driver_completeness_timing.py (matrix, schedules,
adaptive and stats phases on en_S8_s1/u) and compares, per method, worst_overall of _cross.json (over p and the
ReputationAware / DetectorAware streams) with the lowest mean accuracy over the schedule attacks of the same run
(self_disagree is an adaptive attacker in PLAN section 2; farm-then-strike / bursts / task_only are attacks too).
Rushing is excluded (upper bound).

Run: python analysis/p4j_tests/verify_driver_completeness_worstcase.py <root>
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402


def main():
    root = Path(sys.argv[1]) / "p4j_results_dev" / "stats"
    tag = "en_S8_s1_u"
    cross = PJ.read_json(root / "_cross.json")["worst_case"][tag]
    sch = PJ.read_json(root / f"schedules__{tag}.json")
    mat = PJ.read_json(root / f"matrix__{tag}.json")
    print("matrix p values / seeds:", {k: len(v) for k, v in mat["seeds"].items()})
    print("schedule labels / seeds:", {k: len(v["seeds"]) for k, v in sch["labels"].items()})
    rows = []
    for m, w in sorted(cross.items()):
        if w.get("worst_overall") is None:
            continue
        best = None
        for lab, v in sch["labels"].items():
            if v["upper_bound"]:
                continue
            r = v["methods"].get(m)
            if r and r["acc"] is not None and (best is None or r["acc"] < best[1]):
                best = (lab, r["acc"])
        if best and best[1] < w["worst_overall"] - 1e-12:
            rows.append((m, w["worst_overall"], w["over"], w.get("worst_p_at"), best[0], best[1]))
    print(f"\nmethods whose reported worst case is ABOVE their accuracy under a (non-rushing) schedule attack of the "
          f"same run: {len(rows)} of {len(cross)}")
    print(f"{'method':22s} {'reported worst':>14s} {'over':>12s} {'at p':>6s}   {'schedule':>20s} {'acc':>6s}  gap")
    for m, wv, over, at, lab, acc in sorted(rows, key=lambda r: r[5] - r[1]):
        print(f"{m:22s} {100 * wv:14.1f} {over:>12s} {str(at):>6s}   {lab:>20s} {100 * acc:6.1f}  "
              f"{100 * (acc - wv):+.1f} pp")


if __name__ == "__main__":
    main()
