"""Reviewer probe (p4j_tune_baselines, protocol lens): WHEN are the data / pool fingerprints of the freeze taken,
relative to the passes, and which process read the data the passes used?

p4j_tune_cusum takes "fingerprints before tuning: the code and every file the tuner reads" (pool_sha / data_sha are
computed right after loading, before evaluate()). This probe instruments TB.sha, TB.load_run, TB.run_pass and
TB._init_worker and runs a tiny baselines dry run (serial and with 2 spawned workers would need pickling; serial is
enough for the ordering) into a scratch directory, then prints the event order. Writes only into a temp directory.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_tune_baselines as TB  # noqa: E402

events = []
_sha, _load_run, _run_pass, _init = TB.sha, TB.load_run, TB.run_pass, TB._init_worker


def sha(path):
    p = Path(path)
    kind = "code" if p.suffix == ".py" else ("pool" if "pool" in p.parts and p.parent.name != "analysis" else "data")
    events.append(f"sha[{kind}]")
    return _sha(path)


def load_run():
    events.append("load_run (parent reads pool files, recorded)")
    return _load_run()


def run_pass(task):
    events.append("run_pass")
    return _run_pass(task)


def init_worker(n_sub, v3, rd=None):
    events.append("init_worker(rd passed)" if rd is not None else "init_worker LOADS E.Data itself (not recorded)")
    return _init(n_sub, v3, rd)


TB.sha, TB.load_run, TB.run_pass, TB._init_worker = sha, load_run, run_pass, init_worker
with tempfile.TemporaryDirectory() as td:
    TB.main(["--version", "vprobe", "--stage", "baselines", "--dry-run", "--dry-n", "10", "--jobs", "1",
             "--out-dir", td])
# compress runs of equal events
out = []
for e in events:
    if out and out[-1][0] == e:
        out[-1][1] += 1
    else:
        out.append([e, 1])
print("EVENT ORDER:")
for e, n in out:
    print(f"  {e} x{n}")
first_pass = events.index("run_pass")
pool_after = [k for k, e in enumerate(events) if e in ("sha[pool]", "sha[data]") and k > first_pass]
pool_before = [k for k, e in enumerate(events) if e in ("sha[pool]", "sha[data]") and k < first_pass]
print(f"data/pool fingerprints before the first pass: {len(pool_before)}, after the last pass: {len(pool_after)}")
print("in TB._init_worker (used by every spawned worker, --jobs > 1): rd = E.Data(TUNE_RUN, ...) is loaded again "
      "without record_reads; the parent's recorded reads are what the freeze hashes.")
