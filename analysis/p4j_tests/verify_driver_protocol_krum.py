"""Probe (review of analysis/p4_journal.py): Krum / Multi-Krum tie seeds outside the matrix bootstrap.

RUNLOG 2026-12-01 design table: Krum random ties are reported as the MEAN over tie_seed 0-4 (and
p4j_tune_baselines tunes DetectorAware "against the tie-seed-averaged defence the driver reports"). This probe runs,
in dev mode under a temp root (en_S8_s1/u, 300 test items, seed 0): matrix p0 / p.25, the schedule task_nli, the
adaptive attackers against krum (no lub), stats (B=200) and tables, then reports which Krum estimator each table uses.

Run: python analysis/p4j_tests/verify_driver_protocol_krum.py
"""
import csv
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

TAG = "en_S8_s1_u_n300"


def read_csv(p):
    rows = list(csv.reader(l for l in open(p, encoding="utf-8") if not l.startswith("#")))
    return [dict(zip(rows[0], r)) for r in rows[1:]]


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_verify_krum_"))
    R = str(tmp / "root")
    base = ["--dev", "--root", R, "--runs", "en_S8_s1/u", "--max-items", "300", "--quiet", "--jobs", "1",
            "--seeds", "0"]
    try:
        assert PJ.main(["matrix"] + base + ["--ps", "0,0.25"]) == 0
        assert PJ.main(["schedules"] + base + ["--labels", "task_nli"]) == 0
        assert PJ.main(["adaptive"] + base + ["--defences", "krum", "--no-lub"]) == 0
        assert PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        assert PJ.main(["tables", "--dev", "--root", R, "--quiet"]) == 0
        paths = PJ.Paths(R, True)
        st = PJ.read_json(paths.stats / f"matrix__{TAG}.json")
        pt = st["per_p"]["0.25"]["point"]
        print("matrix p=.25 accuracy per Krum tie seed:",
              {m: round(pt[m]["acc"], 4) for m in ("krum", "krum_t1", "krum_t2", "krum_t3", "krum_t4")},
              "unit 'krum' (mean):", round(st["per_p"]["0.25"]["units"]["krum"]["acc"]["est"], 4))
        sch = read_csv(Path(R) / "p4j_tables_dev" / "schedules.csv")
        print("schedules.csv Krum rows (method: acc):",
              {r["method"]: round(float(r["acc"]), 4) for r in sch if r["method"].startswith(("krum", "multi_krum"))})
        ad = PJ.read_json(paths.stats / f"adaptive__{TAG}.json")
        metas = sorted((paths.results / "adaptive" / TAG / "krum").glob("*.meta.json"))
        d0 = PJ.load_saved(paths.results / PJ.read_json(metas[0])["file"])
        spec = dict(mode="dev", v3=PJ.load_v3()[0], vote={}, ds={}, extra=[])
        inst = PJ.make_method("krum", None, None, spec)  # what job_adaptive attacks (debate_all ignores rd / ids)
        print(f"adaptive streams against 'krum': {len(metas)}; methods in the stream: {sorted(d0._ok)}; "
              f"attacked instance {inst.name!r} tie={inst.tie!r} tie_seed={inst.tie_seed}")
        cr = PJ.read_json(paths.stats / "_cross.json")["worst_case"][TAG]["krum"]
        print(f"worst_case.csv 'krum (mean of 5 tie seeds)': worst over p {cr['worst_p']:.4f} (mean of tie seeds 0-4) "
              f"vs worst adaptive {cr['worst_adaptive']:.4f} ({cr['worst_adaptive_label']}, tie seed 0 only) "
              f"-> worst overall {cr['worst_overall']:.4f}")
        print("adaptive defences in stats:", sorted(ad["defences"]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
