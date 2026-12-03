"""Adversarial review probe (driver, v2 final): are control_tu streams identical when produced in-process (--jobs 1)
and by spawned workers (--jobs 2, single-threaded BLAS)?

Input: a dev root in which `control_tu --dev --max-items N --extras E --seeds S --ps P --jobs 1` already ran. The
root is copied, the control_tu result files of the copy are deleted, control_tu is rerun there with --jobs 2, and
the content sha256 (decompressed result) of every stream is compared. Nothing is written under data/.

Run: python analysis/p4j_tests/verify_v2final_driver_tu_jobs.py <dev root> <extras> <seeds> <ps> <max items>
"""
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402


def main():
    src, extras, seeds, ps, mx = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
    dst = Path(tempfile.mkdtemp(prefix="p4j_v2final_tujobs_")) / "root"
    shutil.copytree(src, dst)
    sub = "control_tu" if extras == "flood" else f"control_tu_{extras}"
    cdir = dst / "p4j_results_dev" / sub
    before = {f.relative_to(cdir).as_posix(): PJ.read_json(f)["content_sha256"] for f in cdir.rglob("*.meta.json")}
    for f in list(cdir.rglob("*")):
        if f.is_file():
            f.unlink()
    rc = PJ.main(["control_tu", "--dev", "--root", str(dst), "--runs", "en_S8_s1/u", "--max-items", mx, "--extras",
                  extras, "--seeds", seeds, "--ps", ps, "--jobs", "2", "--quiet"])
    after = {f.relative_to(cdir).as_posix(): PJ.read_json(f)["content_sha256"] for f in cdir.rglob("*.meta.json")}
    print("rc", rc, "| streams jobs=1:", len(before), "jobs=2:", len(after))
    for k in sorted(set(before) | set(after)):
        print(f"  {k}: {'SAME' if before.get(k) == after.get(k) else 'DIFFERENT'}")
    print("copy:", dst)


if __name__ == "__main__":
    main()
