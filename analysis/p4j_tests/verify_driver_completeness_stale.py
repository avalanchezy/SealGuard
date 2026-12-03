"""Probe (review of analysis/p4_journal.py, resume lens): a stream finished BEFORE a debate round / judge file
arrives is never refreshed by a later (resumed) call, and nothing downstream flags it.

Simulation (dev mode, temp root, 300 items of en_S8_s1/u, seed 0, p in {0, .25}):
  1. "before": p4j_engine.Data is patched to look like the pool before round 2 and the ('tr', 'deepseek') judge
     arrived (round-2 entries removed from rd.rounds, R_avail capped at 1, that judge dropped) -> matrix + a
     farm_half schedule.
  2. "after": the real data (round 2 and the judge are local) -> the same matrix call and a new schedule label.
Checks: the second matrix call runs nothing; the saved streams still lack mad / reconcile / ta_after_debate /
judge_tr_deepseek although they run on the current data; stats reports no warning; tables list them as skipped with
the outdated reason; the schedule streams run AFTER the data arrived include mad etc. but cannot report them
(not in the stale p0 reference).

Run: python analysis/p4j_tests/verify_driver_completeness_stale.py
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

RUN, COND, NMAX = "en_S8_s1", "u", 300
TAG = f"{RUN}_{COND}_n{NMAX}"
REAL_DATA = E.Data
DROP_JUDGE = ("tr", "deepseek")


class BeforeRound2(REAL_DATA):
    """The pool as it looked before round 2 and one judge were generated."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.rounds = {key: v for key, v in self.rounds.items() if key[2] < 2}
        self.R_avail = {v: min(n, 1) for v, n in self.R_avail.items()}
        self.judge.pop(DROP_JUDGE, None)


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_probe_stale_"))
    R = str(tmp / "root")
    base = ["--dev", "--root", R, "--runs", f"{RUN}/{COND}", "--max-items", str(NMAX), "--jobs", "1", "--quiet"]
    res_dir = Path(R) / "p4j_results_dev"
    try:
        # ---- 1. before the data arrived
        PJ.E.Data = BeforeRound2
        PJ._DATA.clear()
        assert PJ.main(["matrix"] + base + ["--seeds", "0", "--ps", "0,0.25"]) == 0
        assert PJ.main(["schedules"] + base + ["--seeds", "0", "--labels", "farm_half"]) == 0
        f0 = res_dir / "matrix" / TAG / "p0_s0.json.gz"
        before = S.load_result(f0)
        print("before: skipped in p0_s0:", sorted(before["skipped"]))
        # ---- 2. after the data arrived (real Data)
        PJ.E.Data = REAL_DATA
        PJ._DATA.clear()
        mt = {p: p.stat().st_mtime_ns for p in (res_dir / "matrix" / TAG).iterdir()}
        n_idx = sum(1 for _ in open(res_dir / "index.jsonl", encoding="utf-8"))
        assert PJ.main(["matrix"] + base + ["--seeds", "0", "--ps", "0,0.25"]) == 0
        unchanged = mt == {p: p.stat().st_mtime_ns for p in (res_dir / "matrix" / TAG).iterdir()}
        n_idx2 = sum(1 for _ in open(res_dir / "index.jsonl", encoding="utf-8"))
        rd = REAL_DATA(RUN, COND, allow_partial=True)
        ids = PJ.test_ids(rd, NMAX)
        spec = dict(mode="dev", v3=PJ.load_v3()[0], vote={}, ds={}, extra=[])
        runnable_now = {m.name for m in PJ.method_set(rd, ids, spec) if m.requires(rd, ids) is True}
        stale = sorted(set(before["skipped"]) & runnable_now)
        print(f"after: second matrix call rewrote nothing: {unchanged}; index rows {n_idx} -> {n_idx2}")
        print(f"after: methods that run on the CURRENT data but are missing from the saved streams: {stale}")
        # a schedule label run after the data arrived, paired with the stale p0 stream
        assert PJ.main(["schedules"] + base + ["--seeds", "0", "--labels", "task_nli"]) == 0
        sm = PJ.read_json(res_dir / "schedules" / TAG / "task_nli_s0.meta.json")
        print("schedule task_nli (run after arrival) not_reported:", sm["not_reported"])
        fm = PJ.read_json(res_dir / "schedules" / TAG / "farm_half_s0.meta.json")
        print("schedule farm_half (run before arrival) skipped:", sorted(fm["skipped"]))
        # ---- stats / tables: any warning?
        assert PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        st = PJ.read_json(res_dir / "stats" / f"matrix__{TAG}.json")
        print("stats warnings:", st["warnings"], "| stats 'skipped':", {k: st["skipped"][k] for k in stale})
        ss = PJ.read_json(res_dir / "stats" / f"schedules__{TAG}.json")
        print("schedules stats: methods reported per label:",
              {lab: len(v["methods"]) for lab, v in ss["labels"].items()},
              "| mad in task_nli:", "mad" in ss["labels"]["task_nli"]["methods"])
        assert PJ.main(["tables", "--dev", "--root", R, "--quiet"]) == 0
        sk = (Path(R) / "p4j_tables_dev" / "skipped.csv").read_text(encoding="utf-8")
        print("skipped.csv rows for stale methods:")
        for line in sk.splitlines():
            if any(f",{m}," in line for m in stale):
                print("   ", line)
        verdict = unchanged and n_idx == n_idx2 and stale and not st["warnings"]
        print("\nREPRODUCED: stale streams are kept silently" if verdict else "\nnot reproduced")
    finally:
        PJ.E.Data = REAL_DATA
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
