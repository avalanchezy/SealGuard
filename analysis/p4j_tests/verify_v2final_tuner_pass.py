"""Adversarial review probe (tuner v2 final): cost and memory of ONE full-size baselines-stage pass with every streamed
instance (v1/v2 classes + competitors + ablations + references), and invariance of the v1 classes' per-pass numbers to
the added methods (same pass streamed with only the v1 classes + references must give bit-identical stats).

In-process (jobs 1 code path of p4j_tune_baselines.run_passes: _init_worker(0, v3, rd) + run_pass); writes nothing.
Run: PYTHONIOENCODING=utf-8 python analysis/p4j_tests/verify_v2final_tuner_pass.py [scenario ...]
  scenario names from p4j_tune_cusum.scenarios: p0 / p0.05 / p0.1 / p0.25 / farm (seed 1); default p0.25 farm
"""
import json
import os
import sys
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_tune_baselines as TB  # noqa: E402

PROC = psutil.Process()


def mem():
    mi = PROC.memory_info()
    return dict(rss_gb=round(mi.rss / 2**30, 3), peak_gb=round(getattr(mi, "peak_wset", mi.rss) / 2**30, 3))


def main(scens):
    t0 = time.perf_counter()
    v3, _ = TB.load_v3()
    rd, read = TB.load_run()
    print(f"load_run {time.perf_counter() - t0:.1f}s, mem {mem()}, emb_ok {rd.emb_ok}", flush=True)
    TB._init_worker(0, v3, rd)
    fl = TB.folds(rd)
    sc_all = TB.scenario_list(len(fl[0][0]), False)
    v1 = json.load(open(TB.DATA / "p4j_baselines_config_v1.json", encoding="utf-8"))
    v1_classes = set(v1["tuning"])
    v1_names = set()
    for b, _, pt, nm, cls in TB.variants():
        if b in v1_classes:
            v1_names.add(nm)
            v1_names |= {i for i, _ in TB.stream_instances(b, pt, cls, v3)}
    v1_names |= set(TB.REFERENCES)
    n_all = len(TB.pass_methods(v3))
    print(f"{len(sc_all)} scenarios per fold; streamed instances per pass: all {n_all}, v1-only "
          f"{len(TB.pass_methods(v3, v1_names))}", flush=True)
    out = {}
    for name in scens:
        sc = next(s for s in sc_all if s[0] == name and s[3] == 1)
        for label, only in (("all", None), ("all_again", None), ("v1only", tuple(sorted(v1_names)))):
            task = (0, 0, sc) + (() if only is None else (only,))
            t1 = time.perf_counter()
            r = TB.run_pass(task)
            dt = time.perf_counter() - t1
            out[(name, label)] = r
            print(f"pass fold 0 {name} seed 1 [{label}]: {len(r['stats'])} methods, {r['n_attacked']} attacked, "
                  f"{dt:.1f}s, skipped {sorted(r['skipped'])}, mem {mem()}", flush=True)
        a, b, c = out[(name, "all")]["stats"], out[(name, "all_again")]["stats"], out[(name, "v1only")]["stats"]
        diff_v1 = sorted(m for m in c if a.get(m) != c[m])
        missing = sorted(m for m in c if m not in a)
        diff_rep = sorted(m for m in a if a[m] != b.get(m))
        print(f"  {name}: v1 names compared {len(c)}; differ all vs v1-only {diff_v1[:10]} ({len(diff_v1)}); "
              f"missing {missing[:5]}; all vs all_again differ {diff_rep[:10]} ({len(diff_rep)})", flush=True)
    print(f"total {time.perf_counter() - t0:.1f}s, final mem {mem()}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["p0.25", "farm"])
