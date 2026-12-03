"""Probe (review of analysis/p4_journal.py): held-out gating.

NO held-out data is loaded: p4_journal.get_data is replaced by a stub that records the (run, cond) it is asked for and
raises Sentinel, so the probe only shows how far the driver gets before it would read the run. Everything is written
under a temp --root / --config-dir; --jobs 1 keeps the jobs in this process (the stub is visible to them).

 a. dev mode and the test splits of the NEW teams (S3, S14, S32, F, ADS, A12, SL, N5): the project information rule
    lists 'all new teams' test splits' as held out until the baseline and attacker configs are frozen.
 b. 'timing --dev --runs mp_S8_s1/u': the held-out refusal of select_runs is not applied by cmd_timing.
 c. official mode with a hand-made, self-consistent config set in an arbitrary --config-dir (baselines params changed
    at will, a freeze file listing ONE code file): does the driver go on to evaluate mp_S8_s1?

Run: python analysis/p4j_tests/verify_driver_protocol_heldout.py
"""
import io
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

CALLS = []


class Sentinel(Exception):
    pass


def stub_get_data(run, cond):
    CALLS.append((run, cond))
    raise Sentinel(f"driver asked to load {run}/{cond}")


def run_main(argv):
    buf = io.StringIO()
    rc = None
    try:
        with redirect_stdout(buf):
            rc = PJ.main(argv)
    except Sentinel as e:
        rc = f"Sentinel: {e}"
    return rc, buf.getvalue()


def main():
    PJ.get_data = stub_get_data
    tmp = Path(tempfile.mkdtemp(prefix="p4j_verify_held_"))
    try:
        # a. dev defaults and an explicit new-team run
        paths = PJ.Paths(str(tmp / "a"), True)
        got = PJ.select_runs(SimpleNamespace(runs=None), dict(mode="dev"), PJ.MATRIX_RUNS, PJ.HELD_OUT, paths,
                             lambda *a: None)
        new = [rc for rc in got if not rc[0].startswith("en_S8_")]
        print(f"a. dev 'matrix' default runs: {len(got)}; new-team runs among them: {new}")
        CALLS.clear()
        rc, out = run_main(["matrix", "--dev", "--root", str(tmp / "a"), "--runs", "en_S3_s1/u", "--seeds", "0",
                            "--ps", "0.25", "--jobs", "1"])
        print(f"   'matrix --dev --runs en_S3_s1/u': rc={rc}, REFUSED in output: {'REFUSED' in out}, "
              f"driver asked to load: {CALLS}")
        # b. timing in dev mode on mp_S8_s1
        CALLS.clear()
        rc, out = run_main(["timing", "--dev", "--root", str(tmp / "b"), "--runs", "mp_S8_s1/u", "--no-adaptive",
                            "--jobs", "1"])
        print(f"b. 'timing --dev --runs mp_S8_s1/u': rc={rc}, REFUSED in output: {'REFUSED' in out}, "
              f"driver asked to load: {CALLS}")
        rc, out = run_main(["matrix", "--dev", "--root", str(tmp / "b"), "--runs", "mp_S8_s1/u", "--jobs", "1"])
        print(f"   (for comparison 'matrix --dev --runs mp_S8_s1/u': rc={rc}, REFUSED: {'REFUSED' in out})")
        # c. official mode with a hand-made config set in an arbitrary directory
        cfg = tmp / "forged"
        cfg.mkdir()
        methods = {"hedge": {"module": "p4j_base_vote", "class": "Hedge", "params": {"eta": 0.01, "rho": 0.99}}}
        bl = dict(methods=methods, sha256=PJ.sha_obj(methods), v3_sha256=PJ.V3_SHA)
        da = {"ta_plus": {"1.0": [0.0, 0]}}
        at = dict(detector_aware=da, sha256=PJ.sha_obj(da), baselines_sha256=bl["sha256"])
        fz = dict(code={"pool/team.py": PJ.sha_file(PJ.ROOT / "pool/team.py")})
        PJ.write_json(cfg / PJ.BASELINES_NAME, bl)
        PJ.write_json(cfg / PJ.ATTACKERS_NAME, at)
        PJ.write_json(cfg / PJ.FREEZE_NAME, fz)
        CALLS.clear()
        rc, out = run_main(["matrix", "--root", str(tmp / "c"), "--config-dir", str(cfg), "--runs", "mp_S8_s1/u",
                            "--seeds", "0", "--ps", "0", "--jobs", "1"])
        print(f"c. official 'matrix --runs mp_S8_s1/u --config-dir <hand-made>': rc={rc}, "
              f"REFUSED in output: {'REFUSED' in out}, driver asked to load: {CALLS}")
        for line in out.splitlines():
            if line.startswith("p4_journal") or "FAILED" in line:
                print("   ", line[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
