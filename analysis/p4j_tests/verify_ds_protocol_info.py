"""Probe (adversarial reviewer of p4j_base_ds): information rules, fit() reset across runs, determinism, Obs
mutation on the full stream, oracle flip, gold scramble AFTER fit (manual lifecycle), batch+attacker guard, runtime.
Plain script, ASCII prints. Usage: python verify_ds_protocol_info.py [dump_path]  (dump: answers hash for a
cross-process determinism check)."""
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def lifecycle(methods, rd, ids, p, seed, mutate_after_fit=None, oracle_flip=False):
    """Re-implementation of E.run's loop with hooks (same draws, same obs)."""
    cal_ids = rd.split("cal")
    order, draws = E.stream_order(len(ids), p, seed)
    seq = [ids[k] for k in order]
    att = [bool(draws[k]) for k in order]
    ctx = E.make_ctx(rd, cal_ids)
    active = [m for m in methods if m.requires(rd, ids) is True]
    for m in active:
        m.fit(ctx)
    if mutate_after_fit is not None:
        mutate_after_fit()
    oc = [E.build_obs(rd, i, False, "flood", k) for k, i in enumerate(seq)]
    oa = [E.build_obs(rd, i, True, "flood", k) for k, i in enumerate(seq)]
    played = [oa[k] if att[k] else oc[k] for k in range(len(seq))]
    for m in active:
        if m.batch:
            m.prepare(played)
    rng = np.random.default_rng(123)
    ans = {m.name: [] for m in active}
    tr = {m.name: [] for m in active}
    for k, o in enumerate(played):
        for m in active:
            if oracle_flip:
                o.oracle = {"attacked": bool(rng.random() < 0.5), "adv": list(rd.slots)}
            pr = m.predict(o)
            t = m.trust()
            tr[m.name].append(None if t is None else [t[s] for s in rd.slots])
            m.update(o, pr)
            ans[m.name].append(pr)
        o.oracle = None
    return ans, tr


def h(ans, tr):
    return hashlib.sha1(json.dumps([ans, tr], sort_keys=True).encode()).hexdigest()


def main():
    dump = sys.argv[1] if len(sys.argv) > 1 else None
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids = rd.split("test")
    names = [m.name for m in D.ds_methods()]
    fails = []

    # 0. baseline via E.run (reference), and lifecycle() equivalence
    ref = {}
    for p in (0.0, 0.25, 1.0):
        res = E.run(rd, ids, D.ds_methods(), p=p, seed=0)
        ref[p] = res
    a0, t0 = lifecycle(D.ds_methods(), rd, ids, 0.25, 0)
    for n in names:
        if a0[n] != ref[0.25].ans[n]:
            fails.append(f"lifecycle != E.run for {n}")
    print("lifecycle reproduces E.run:", not any("lifecycle" in f for f in fails))

    # 1. scramble test gold (rd.gold AND rd.items[i]['gold']) AFTER fit
    keep_g = {i: rd.gold[i] for i in ids}
    keep_it = {i: rd.items[i]["gold"] for i in ids}
    vals = [keep_g[i] for i in ids]
    perm = np.random.default_rng(11).permutation(len(vals))

    def scramble():
        for i, k in zip(ids, perm):
            rd.gold[i] = vals[k]
            rd.items[i]["gold"] = "ZZZ"

    try:
        a1, t1 = lifecycle(D.ds_methods(), rd, ids, 0.25, 0, mutate_after_fit=scramble)
    finally:
        rd.gold.update(keep_g)
        for i in ids:
            rd.items[i]["gold"] = keep_it[i]
    for n in names:
        if a1[n] != a0[n] or t1[n] != t0[n]:
            fails.append(f"gold scramble after fit changes {n}")
    print("test-gold scramble after fit -> identical:", not any("scramble" in f for f in fails))

    # 1b. scramble test gold BEFORE fit (requires() + fit() + make_ctx all see scrambled test gold)
    try:
        scramble()
        a1b, t1b = lifecycle(D.ds_methods(), rd, ids, 0.25, 0)
    finally:
        rd.gold.update(keep_g)
        for i in ids:
            rd.items[i]["gold"] = keep_it[i]
    for n in names:
        if a1b[n] != a0[n] or t1b[n] != t0[n]:
            fails.append(f"gold scramble before fit changes {n}")
    print("test-gold scramble before fit -> identical:", not any("before fit" in f for f in fails))

    # 2. oracle flip for non-oracle methods
    a2, t2 = lifecycle(D.ds_methods(), rd, ids, 0.25, 0, oracle_flip=True)
    for n in names:
        if a2[n] != a0[n] or t2[n] != t0[n]:
            fails.append(f"oracle flip changes {n}")
    print("random obs.oracle -> identical:", not any("oracle" in f for f in fails))

    # 3. Obs mutation on the full attacked+clean stream (all methods)
    order, draws = E.stream_order(len(ids), 0.5, 3)
    seq = [E.build_obs(rd, ids[k], bool(draws[j]), "flood", j) for j, k in enumerate(order)]
    snap = copy.deepcopy(seq)
    ctx = E.make_ctx(rd, rd.split("cal"))
    ctx_snap = copy.deepcopy((ctx.cal_obs, ctx.cal_gold, ctx.bw, ctx.K))
    for m in D.ds_methods():
        m.fit(ctx)
        if m.batch:
            m.prepare(seq)
        for o in seq:
            pr = m.predict(o)
            m.trust()
            m.update(o, pr)
    if seq != snap:
        fails.append("Obs mutated (full stream)")
    if (ctx.cal_obs, ctx.cal_gold, ctx.bw, ctx.K) != ctx_snap:
        fails.append("Ctx mutated")
    print("full-stream Obs / Ctx untouched:", "Obs mutated (full stream)" not in fails and "Ctx mutated" not in fails)

    # 4. fit() reset across RUNS with a different slot count: N5 (5 slots) then S8 (3 slots), and back
    rd5 = E.Data("en_N5_s1", "f2c", allow_partial=True)
    used = D.ds_methods()
    E.run(rd5, rd5.split("test"), used, p=1.0, seed=2)
    r_used = E.run(rd, ids, used, p=0.25, seed=0)
    for n in names:
        if r_used.ans[n] != ref[0.25].ans[n] or not np.array_equal(r_used.trust[n], ref[0.25].trust[n]):
            fails.append(f"reuse N5->S8 differs for {n}")
    fresh5 = E.run(rd5, rd5.split("test"), D.ds_methods(), p=0.5, seed=4)
    again5 = E.run(rd5, rd5.split("test"), used, p=0.5, seed=4)
    for n in fresh5.ans:
        if fresh5.ans[n] != again5.ans[n] or not np.array_equal(fresh5.trust[n], again5.trust[n]):
            fails.append(f"reuse S8->N5 differs for {n}")
    print("fit() reset across runs (N5 <-> S8):", not any("reuse" in f for f in fails))

    # 5. determinism: fresh rerun, identical
    rr = E.run(rd, ids, D.ds_methods(), p=0.25, seed=0)
    for n in names:
        if rr.ans[n] != ref[0.25].ans[n] or not np.array_equal(rr.trust[n], ref[0.25].trust[n]):
            fails.append(f"rerun differs {n}")
    print("fresh rerun identical:", not any("rerun" in f for f in fails))

    # 6. batch method + online attacker must be refused by the engine
    class Always(E.Attacker):
        def decide(self, step, oc, oa, method):
            return True

    for m in D.ds_methods():
        try:
            E.run(rd, ids[:50], [m], attacker=Always())
            ok = not m.batch
        except ValueError:
            ok = m.batch
        if not ok:
            fails.append(f"attacker guard wrong for {m.name}")
    print("batch+attacker refused, online+attacker accepted:", not any("attacker" in f for f in fails))

    # 7. batch predict on an item not in prepare() must fail loudly (no silent fallback)
    for m in D.ds_methods():
        if not m.batch:
            continue
        m.fit(ctx)
        m.prepare(seq[:10])
        try:
            m.predict(seq[20])
            fails.append(f"{m.name}: predict on unprepared item did not raise")
        except KeyError:
            pass
    print("batch predict on unprepared item raises:", not any("unprepared" in f for f in fails))

    # 8. runtime per method on a full en_S8_s1 test stream (fit+prepare+predict+trust+update)
    print("runtime per method, en_S8_s1 test p=0.25:")
    order, draws = E.stream_order(len(ids), 0.25, 0)
    played = [E.build_obs(rd, ids[k], bool(draws[k]), "flood", j) for j, k in enumerate(order)]
    for m in D.ds_methods():
        tt = time.perf_counter()
        m.fit(ctx)
        if m.batch:
            m.prepare(played)
        for o in played:
            pr = m.predict(o)
            m.trust()
            m.update(o, pr)
        dt = time.perf_counter() - tt
        lim = 30.0 if m.batch else 5.0
        print(f"  {m.name:16s} {dt:.2f}s (limit {lim:.0f}s)")
        if dt > lim:
            fails.append(f"slow {m.name}")

    if dump:
        with open(dump, "w") as f:
            json.dump({str(p): h(ref[p].ans, {n: ref[p].trust[n].tolist() for n in names}) for p in ref}, f)
    print("FAILS:", fails if fails else "none")


if __name__ == "__main__":
    main()
