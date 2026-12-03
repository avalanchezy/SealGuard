"""Probe (review of analysis/p4_journal.py, resume lens): interrupt a matrix run, then resume.

1. `matrix --dev` (300 items of en_S8_s1/u, seed 0, all P_GRID, --jobs 2) is started as a subprocess and killed
   (whole process tree) as soon as two sidecars exist.
2. A crash in the middle of an index append is simulated by cutting the last line of index.jsonl in half.
3. The same call is resumed; then stats runs.
Reports: leftover temporary / orphan files after the kill, streams and index rows after the resume (duplicates,
unparseable lines), and whether stats runs.

Run: python analysis/p4j_tests/verify_driver_completeness_resume.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

RUN, COND, NMAX = "en_S8_s1", "u", 300
TAG = f"{RUN}_{COND}_n{NMAX}"


def index_stats(p):
    good, bad, files = 0, 0, []
    for line in open(p, encoding="utf-8"):
        try:
            files.append(json.loads(line)["file"])
            good += 1
        except (json.JSONDecodeError, KeyError):
            bad += 1
    dup = sorted({f for f in files if files.count(f) > 1})
    return good, bad, dup


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_probe_resume_"))
    R = str(tmp / "root")
    argv = ["matrix", "--dev", "--root", R, "--runs", f"{RUN}/{COND}", "--max-items", str(NMAX), "--seeds", "0",
            "--quiet"]
    mdir = Path(R) / "p4j_results_dev" / "matrix" / TAG
    try:
        proc = subprocess.Popen([sys.executable, str(HERE.parent / "p4_journal.py")] + argv + ["--jobs", "2"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t0 = time.time()
        while time.time() - t0 < 300:
            if mdir.exists() and len(list(mdir.glob("*.meta.json"))) >= 2:
                break
            time.sleep(0.05)
        parent = psutil.Process(proc.pid)
        kids = parent.children(recursive=True)
        for p in kids + [parent]:
            try:
                p.kill()
            except psutil.NoSuchProcess:
                pass
        psutil.wait_procs(kids + [parent], timeout=30)
        files = sorted(x.name for x in mdir.iterdir())
        metas = [f for f in files if f.endswith(".meta.json")]
        tmps = [f for f in files if ".tmp" in f]
        orphans = [f for f in files if f.endswith(".json.gz") and f.replace(".json.gz", ".meta.json") not in files]
        print(f"after kill: {len(metas)} finished streams, temp files {tmps}, results without sidecar {orphans}")
        idx = Path(R) / "p4j_results_dev" / "index.jsonl"
        if idx.exists():
            print("after kill: index (good, bad, duplicated files):", index_stats(idx))
            lines = idx.read_text(encoding="utf-8").splitlines(True)
            if lines:  # crash in the middle of an append
                lines[-1] = lines[-1][: len(lines[-1]) // 2]
                idx.write_text("".join(lines), encoding="utf-8")
                print("simulated a torn append: last index line cut in half (no newline)")
        rc = PJ.main(argv + ["--jobs", "1"])
        files = sorted(x.name for x in mdir.iterdir())
        print(f"resume rc={rc}: {len([f for f in files if f.endswith('.meta.json')])} finished streams of "
              f"{len(PJ.P_GRID)}, temp files left {[f for f in files if '.tmp' in f]}")
        print("after resume: index (good, bad, duplicated files):", index_stats(idx))
        rc = PJ.main(argv + ["--jobs", "1"])
        print("second resume: index (good, bad, duplicated files):", index_stats(idx))
        rc = PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"])
        print(f"stats rc={rc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
