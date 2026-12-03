"""Probe (review of analysis/p4_journal.py, information-rule lens): is a held-out run refused by EVERY subcommand in
dev mode? No held-out data is read: p4_journal.get_data is replaced by a stub that raises before loading anything,
so the probe only shows whether the driver would have loaded and streamed the run.

Run: python analysis/p4j_tests/verify_driver_completeness_heldout.py
"""
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402


class WouldLoad(Exception):
    pass


def stub(run, cond):
    raise WouldLoad(f"get_data({run!r}, {cond!r}) called")


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_probe_heldout_"))
    PJ.get_data = stub  # nothing can be loaded
    try:
        for cmd in ("matrix", "schedules", "adaptive", "timing"):
            argv = [cmd, "--dev", "--root", str(tmp), "--runs", "mp_S8_s1/u", "--jobs", "1", "--quiet"]
            if cmd == "timing":
                argv += ["--no-adaptive"]
            try:
                rc = PJ.main(argv)
                print(f"{cmd:9s} --dev --runs mp_S8_s1/u -> rc {rc}" + (" (refused)" if rc == 2 else ""))
            except WouldLoad as e:
                print(f"{cmd:9s} --dev --runs mp_S8_s1/u -> NOT refused: {e} (would stream the held-out test split "
                      f"with the full method set)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
