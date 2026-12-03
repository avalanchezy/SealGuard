"""Probe (review of analysis/p4_journal.py): jobs=1 vs jobs>1 give identical results.

Dev mode, temp roots only. en_S8_s1/u, 300 evenly spaced test items, seeds 0-2, p in {0, .25}; schedules task_nli and
self_disagree_0.1 for seeds 0-1; stats with B=300. Root A: --jobs 1 (in-process); root B: --jobs 3 (spawned workers,
different PYTHONHASHSEED per process). Compares the DECOMPRESSED result files, the sidecars without timing fields and
the stats files without timing fields. Also reports whether the .json.gz bytes differ (gzip header mtime / name).

Run: python analysis/p4j_tests/verify_driver_protocol_determinism.py
"""
import gzip
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

TIME_KEYS = {"wall_s", "save_s", "load_s", "finished_utc", "utc", "seconds", "boot_seconds", "log", "sim_seconds",
             "peek_seconds"}


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in TIME_KEYS}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_verify_det_"))
    try:
        roots = {}
        for tag, jobs in (("A", "1"), ("B", "3")):
            R = str(tmp / tag)
            roots[tag] = Path(R) / "p4j_results_dev"
            base = ["--dev", "--root", R, "--runs", "en_S8_s1/u", "--max-items", "300", "--quiet"]
            assert PJ.main(["matrix"] + base + ["--seeds", "0-2", "--ps", "0,0.25", "--jobs", jobs]) == 0
            assert PJ.main(["schedules"] + base + ["--seeds", "0,1", "--labels", "task_nli,self_disagree_0.1",
                                                   "--jobs", jobs]) == 0
            assert PJ.main(["stats", "--dev", "--root", R, "--B", "300", "--jobs", jobs, "--quiet"]) == 0
        a, b = roots["A"], roots["B"]
        gz = sorted(p.relative_to(a) for p in a.rglob("*.json.gz"))
        assert gz == sorted(p.relative_to(b) for p in b.rglob("*.json.gz")), "different file sets"
        n_bytes_diff = n_content_diff = 0
        for rel in gz:
            ba, bb = (a / rel).read_bytes(), (b / rel).read_bytes()
            n_bytes_diff += ba != bb
            ca = json.loads(gzip.decompress(ba))
            cb = json.loads(gzip.decompress(bb))
            if ca != cb:
                n_content_diff += 1
                diff = [m for m in ca["ans"] if ca["ans"][m] != cb["ans"].get(m)]
                print(f"CONTENT DIFFERS {rel}: methods {diff[:10]}")
        print(f"{len(gz)} result files: content differs in {n_content_diff}, raw .gz bytes differ in {n_bytes_diff}")
        n_meta_diff = 0
        for p in sorted(a.rglob("*.meta.json")):
            rel = p.relative_to(a)
            if strip(PJ.read_json(p)) != strip(PJ.read_json(b / rel)):
                n_meta_diff += 1
                print(f"SIDECAR DIFFERS {rel}")
        print(f"sidecars (timing fields removed): {n_meta_diff} differ")
        n_stats_diff = 0
        for p in sorted((a / "stats").glob("*.json")):
            sa, sb = strip(PJ.read_json(p)), strip(PJ.read_json(b / "stats" / p.name))
            sa.pop("fingerprint", None)
            sb.pop("fingerprint", None)
            if sa != sb:
                n_stats_diff += 1
                print(f"STATS DIFFERS {p.name}")
        print(f"stats files (timing fields removed): {n_stats_diff} differ")
        print("RESULT:", "IDENTICAL CONTENT" if not (n_content_diff or n_meta_diff or n_stats_diff) else "DIFFERENT")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
