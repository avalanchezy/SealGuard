"""Reviewer probe (p4j_tune_baselines, protocol lens): does the ONE-pass-per-(fold, scenario) design with a ctx cached
per fold give every variant exactly the answers it would get alone, with a fresh ctx?

Channels checked: (a) cross-method contamination inside one pass (shared Obs objects, shared ctx tables);
(b) cross-pass contamination through the per-fold cached ctx (TB._ctx is built once and reused by 14 passes).
Method: run every fold-0 pass through TB.run_pass (the tuner's own code path, so the cached ctx has been used by all
earlier passes), then for two scenarios re-run the SAME combined pass with E.run on the cached ctx to obtain per-item
answers, and compare with each method run ALONE on a deep copy of a pristine ctx built before any pass.
Prints only equality counts (no selection results). Writes nothing.
"""
import copy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

t0 = time.perf_counter()
v3, _ = TB.load_v3()
rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
fl = TB.folds(rd)
ev, est = fl[0]
pristine = E.make_ctx(rd, est, cfg_plus=v3)  # built before any pass
TB._init_worker(0, v3, rd)
sc = TB.scenario_list(len(ev), False)
for k, s in enumerate(sc):  # all 14 fold-0 passes through the tuner's code path (uses and caches TB._ctx(0))
    TB.run_pass((k, 0, s))
cached = TB._ctx(0)
print(f"ran {len(sc)} fold-0 passes on the cached ctx ({time.perf_counter() - t0:.0f}s)")
bad = 0
for name, p, sched, seed in [s for s in sc if (s[0], s[3]) in (("p0.25", 3), ("farm", 2))]:
    ms = TB.pass_methods(v3)
    res = E.run(rd, ev, ms, p=p, seed=seed, schedule=sched, cal_ids=est, ctx=cached)
    n_same = 0
    for m in TB.pass_methods(v3):
        r1 = E.run(rd, ev, [m], p=p, seed=seed, schedule=sched, cal_ids=est, ctx=copy.deepcopy(pristine))
        same_ans = r1.ans[m.name] == res.ans[m.name]
        same_tr = (m.name in r1.trust) == (m.name in res.trust) and (
            m.name not in r1.trust or (r1.trust[m.name] == res.trust[m.name]).all())
        if same_ans and same_tr:
            n_same += 1
        else:
            bad += 1
            diff = sum(a != b for a, b in zip(r1.ans[m.name], res.ans[m.name]))
            print(f"  DIFF {name} seed {seed} {m.name}: {diff} answers differ, trust equal {same_tr}")
    print(f"{name} seed {seed}: {n_same}/{len(ms)} methods identical alone (fresh ctx) vs combined pass (cached ctx)"
          f"  ({time.perf_counter() - t0:.0f}s)")
print("RESULT:", "no contamination" if bad == 0 else f"{bad} method/scenario pairs differ")
