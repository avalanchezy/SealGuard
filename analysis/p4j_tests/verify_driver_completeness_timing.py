"""Probe (review of analysis/p4_journal.py, timing / memory lens). Dev mode only, outputs under a temp root.

Phases (each in its own process so that peak memory is per phase):
  serial    one full-method stream of en_S8_s1/u (p = .25, seed 0) run in-process exactly as job_matrix does: data
            load, run, save; prints wall times, file size, the size of its index row (json) and the peak working set
  matrix    the driver's matrix subcommand on en_S8_s1/u: all P_GRID x seeds 0-4, then p in {0, .25} x seeds 5-19
  schedules the schedules subcommand on en_S8_s1/u, seeds 0-4 (job time vs the sum of stream walls)
  adaptive  the adaptive subcommand on en_S8_s1/u, seed 0, defences ta, ta_plus (with largest_undetected_budget)
  stats     the stats subcommand with B = 10000, --jobs 1 (peak working set of the process)
  tables    the tables subcommand
  report    summarise the index (per-stream walls), stats timings and the size of index.jsonl

Run: python analysis/p4j_tests/verify_driver_completeness_timing.py <root> <phase> [jobs]
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_engine as E  # noqa: E402

RUN, COND = "en_S8_s1", "u"


def peak_mb():
    mi = psutil.Process().memory_info()
    return getattr(mi, "peak_wset", getattr(mi, "rss", 0)) / 2 ** 20


def serial(root):
    v3, h = PJ.load_v3()
    spec = dict(mode="dev", v3=v3, v3_sha=h, vote={}, ds={}, extra=[], attackers=None, prov_id="probe")
    t0 = time.perf_counter()
    rd = E.Data(RUN, COND, allow_partial=True)
    t_load = time.perf_counter() - t0
    m_load = peak_mb()
    ids = PJ.test_ids(rd)
    ms = PJ.method_set(rd, ids, spec)
    t0 = time.perf_counter()
    res = E.run(rd, ids, ms, p=0.25, seed=0, cfg_plus=v3, adv_extras="flood", label="bernoulli_flood")
    wall = time.perf_counter() - t0
    out = Path(root) / "serial_p0.25_s0.json.gz"
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    E.save_result(res, out)
    save = time.perf_counter() - t0
    summ = res.summary()
    row = dict(kind="matrix", summary=summ, methods=[m.name for m in ms], skipped=res.skipped)
    line = json.dumps(row, default=PJ._jsonable)
    print(f"serial en_S8_s1 p=.25 s0: n={len(ids)} methods={len(ms)} ran={len(res.ans)} load {t_load:.1f}s "
          f"run {wall:.1f}s save {save:.1f}s size {out.stat().st_size / 1024:.0f} KB")
    print(f"  summary keys {len(summ)}; index row json {len(line) / 1024:.0f} KB; pickled row "
          f"{len(pickle.dumps(row)) / 1024:.0f} KB")
    print(f"  peak working set: after data load {m_load:.0f} MB, end {peak_mb():.0f} MB")


def drv(argv):
    t0 = time.perf_counter()
    rc = PJ.main(argv)
    el = time.perf_counter() - t0
    print(f"PHASE {argv[0]} rc={rc} elapsed {el:.1f}s peak working set of this process {peak_mb():.0f} MB")
    return rc


def report(root):
    res = Path(root) / "p4j_results_dev"
    rows = [json.loads(line) for line in open(res / "index.jsonl", encoding="utf-8")]
    for kind in ("matrix", "schedule", "adaptive", "lub"):
        rs = [r for r in rows if r["kind"] == kind]
        if not rs:
            continue
        w = np.array([r["wall_s"] for r in rs])
        extra = ""
        if kind == "matrix":
            s = np.array([r["save_s"] for r in rs])
            extra = f" save mean {s.mean():.2f}s"
        print(f"{kind}: {len(rs)} rows, wall per stream mean {w.mean():.2f}s median {np.median(w):.2f}s "
              f"max {w.max():.2f}s{extra}")
    print(f"index.jsonl {Path(res / 'index.jsonl').stat().st_size / 2 ** 20:.1f} MB for {len(rows)} rows "
          f"(matrix row mean {np.mean([len(json.dumps(r)) for r in rows if r['kind'] == 'matrix']) / 1024:.0f} KB)")
    for f in sorted((res / "stats").glob("*.json")):
        st = PJ.read_json(f)
        boots = {k: v.get("boot_seconds") for k, v in (st.get("per_p") or {}).items()}
        print(f"stats {f.name}: {f.stat().st_size / 2 ** 20:.1f} MB, seconds {st.get('seconds')}, boot per p {boots}")
    print(f"result files: {sum(p.stat().st_size for p in res.rglob('*.json.gz')) / 2 ** 20:.0f} MB in "
          f"{len(list(res.rglob('*.json.gz')))} files")


def main():
    root, phase = sys.argv[1], sys.argv[2]
    jobs = sys.argv[3] if len(sys.argv) > 3 else "6"
    base = ["--dev", "--root", root, "--runs", f"{RUN}/{COND}", "--jobs", jobs]
    if phase == "serial":
        serial(root)
    elif phase == "matrix":
        drv(["matrix"] + base + ["--seeds", "0-4"])
        drv(["matrix"] + base + ["--seeds", "5-19", "--ps", "0,0.25"])
    elif phase == "schedules":
        drv(["schedules"] + base + ["--seeds", "0-4"])
    elif phase == "adaptive":
        drv(["adaptive"] + base + ["--seeds", "0", "--defences", "ta,ta_plus"])
    elif phase == "stats":
        drv(["stats", "--dev", "--root", root, "--B", "10000", "--jobs", jobs])
    elif phase == "tables":
        drv(["tables", "--dev", "--root", root])
    elif phase == "report":
        report(root)
    else:
        raise SystemExit(f"unknown phase {phase}")


if __name__ == "__main__":
    main()
