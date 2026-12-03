"""Probe (review of analysis/p4_journal.py): is the flood-vs-sampled ablation table paired on the stream seeds?
The official design runs flood on seeds 0-19 and sampled on seeds 0-4 (SHORT_SEEDS). Slice: 300 items of
en_S8_s1/u, flood seeds 0-1, sampled seed 0, p in {0, .25}; then stats / tables, and the flood estimate restricted to
the sampled seed is recomputed from the saved files.

Run: python analysis/p4j_tests/verify_driver_completeness_extras.py
"""
import csv
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_stats as S  # noqa: E402

RUN, COND, NMAX = "en_S8_s1", "u", 300
TAG = f"{RUN}_{COND}_n{NMAX}"


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_probe_extras_"))
    R = str(tmp / "root")
    base = ["--dev", "--root", R, "--runs", f"{RUN}/{COND}", "--max-items", str(NMAX), "--jobs", "1", "--quiet",
            "--ps", "0,0.25"]
    try:
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1"]) == 0
        assert PJ.main(["matrix"] + base + ["--seeds", "0", "--extras", "sampled"]) == 0
        assert PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        assert PJ.main(["tables", "--dev", "--root", R, "--quiet"]) == 0
        rows = list(csv.reader(open(Path(R) / "p4j_tables_dev" / "extras_ablation.csv", encoding="utf-8")))
        hdr = rows[1]
        get = {r[hdr.index("unit")]: r for r in rows[2:] if r[hdr.index("p")] == "0.25"}
        r = get["ta_plus"]
        print("extras_ablation.csv ta_plus @ p=.25:", {k: r[hdr.index(k)] for k in
                                                       ("acc_sampled", "acc_flood", "n_seeds_sampled",
                                                        "n_seeds_flood")})
        mdir = Path(R) / "p4j_results_dev" / "matrix" / TAG
        d0 = S.load_result(mdir / "p0.25_s0.json.gz")
        print(f"flood ta_plus acc on the SAME seed (0) as the sampled stream: "
              f"{np.mean(d0['ok']['ta_plus']):.6f}; the table's acc_flood pools seeds 0-1: "
              f"{r[hdr.index('acc_flood')]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
