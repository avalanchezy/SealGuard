"""Probe (reviewer of p4j_base_vote): information rules.

1. gold scrambled AFTER fit (rd.gold and rd.items[..]['gold'] for TEST ids; ctx reused) -> identical answers/trust
2. oracle flipped on (engine passes the true attack flag) for every non-oracle method -> identical answers/trust
3. oracle info FORGED (random attacked flag, wrong adv list) -> identical answers/trust
4. cross-stream reuse: instances first run on en_N5_s1/f2c (N=5, p=1, seed 3) and on en_S8_s1 p=1 seed 7, then on
   en_S8_s1 p=0.25 seed 0 -> identical to fresh instances
5. no attribute (recursively, incl. containers) holds a test id string or the rd object after a run
6. Obs never mutated: deep comparison on 400 items (clean + attacked) of en_S8_s1, en_N5_s1/f2c, en_SL_s1/l, en_ADS_s1
"""
import copy
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402

NAMES = [c.name for c in B.CLASSES]


def snap(res):
    a = {n: list(res.ans[n]) for n in res.ans}
    t = {n: res.trust[n].copy() for n in res.trust}
    return a, t


def same(s1, s2, names=NAMES):
    a1, t1 = s1
    a2, t2 = s2
    bad = []
    for n in names:
        if a1[n] != a2[n]:
            k = sum(x != y for x, y in zip(a1[n], a2[n]))
            bad.append(f"{n}: {k} answers differ")
        if (n in t1) != (n in t2) or (n in t1 and not np.array_equal(t1[n], t2[n])):
            bad.append(f"{n}: trust differs")
    return bad


def walk(obj, seen, depth=0):
    """yield every leaf-ish object reachable from obj (dict/list/tuple/set/deque/ndarray/instances)."""
    if id(obj) in seen or depth > 6:
        return
    seen.add(id(obj))
    yield obj
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(k, seen, depth + 1)
            yield from walk(v, seen, depth + 1)
    elif isinstance(obj, (list, tuple, set, frozenset)) or type(obj).__name__ == "deque":
        for v in obj:
            yield from walk(v, seen, depth + 1)
    elif hasattr(obj, "__dict__") and not isinstance(obj, type) and type(obj).__module__ not in ("builtins",):
        if isinstance(obj, (E.Ctx, E.Obs)):  # the ctx is legitimately stored (cal only); Obs of cal are fine
            return
        for v in vars(obj).values():
            yield from walk(v, seen, depth + 1)


def main():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    ref = snap(E.run(rd, ids, B.vote_methods(), p=0.25, seed=0, ctx=ctx))
    fails = []

    # 1. scramble gold after ctx built (ctx reused)
    saved_g = dict(rd.gold)
    saved_ig = {i: rd.items[i]["gold"] for i in ids}
    try:
        perm = np.random.default_rng(5).permutation(len(ids))
        for i, k in zip(ids, perm):
            rd.gold[i] = saved_g[ids[k]]
            rd.items[i]["gold"] = "ZZZ_SCRAMBLED"
        r = E.run(rd, ids, B.vote_methods(), p=0.25, seed=0, ctx=ctx)
        b = same(ref, snap(r))
        print("1. scrambled test gold (ctx reused):", "ok" if not b else b)
        fails += b
    finally:
        rd.gold.clear()
        rd.gold.update(saved_g)
        for i, g in saved_ig.items():
            rd.items[i]["gold"] = g

    # 2. oracle flag ON for non-oracle methods (true info)
    ms = B.vote_methods()
    for m in ms:
        m.oracle = True
    b = same(ref, snap(E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)))
    print("2. oracle info passed (true flag):", "ok" if not b else b)
    fails += b

    # 3. forged oracle info: wrap predict/update/trust so the obs carries a random flag (restored afterwards)
    rng = np.random.default_rng(11)
    ms = B.vote_methods()
    for m in ms:
        for fn in ("predict", "update"):
            f = getattr(m, fn)

            def w(o, *a, _f=f):
                old = o.oracle
                o.oracle = {"attacked": bool(rng.random() < 0.5), "adv": ["h0"]}
                try:
                    return _f(o, *a)
                finally:
                    o.oracle = old

            setattr(m, fn, w)
    b = same(ref, snap(E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)))
    print("3. forged oracle info:", "ok" if not b else b)
    fails += b

    # 4. cross-stream reuse
    ms = B.vote_methods()
    rd5 = E.Data("en_N5_s1", "f2c", allow_partial=True)
    E.run(rd5, rd5.split("test"), ms, p=1.0, seed=3)
    E.run(rd, ids, ms, p=1.0, seed=7, ctx=ctx)
    r = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
    b = same(ref, snap(r))
    print("4. cross-stream / cross-run reuse:", "ok" if not b else b)
    fails += b

    # 5. stored state: any test id string or rd reachable from instance attributes (ctx/Obs excluded)
    tset = set(ids)
    for m in ms:
        hits = []
        for x in walk(vars(m), set()):
            if x is rd or x is rd.gold or x is rd.items:
                hits.append("rd object")
            elif isinstance(x, str) and x in tset:
                hits.append(f"test id {x}")
        if hits:
            print(f"5. {m.name} stores: {hits[:5]}")
            fails.append(f"{m.name} stores {hits[:3]}")
    print("5. stored state scan: done")

    # 6. Obs mutation on several runs
    for run, ac in (("en_S8_s1", "u"), ("en_N5_s1", "f2c"), ("en_SL_s1", "l"), ("en_ADS_s1", "u")):
        r_ = rd if run == "en_S8_s1" else (rd5 if (run, ac) == ("en_N5_s1", "f2c") else E.Data(run, ac, allow_partial=True))
        c_ = E.make_ctx(r_, r_.split("cal"))
        ms = B.vote_methods()
        for m in ms:
            m.fit(c_)
        ctx_before = hashlib.md5(repr([(o.i, o.r0, o.indep, o.conf0) for o in c_.cal_obs]).encode()).hexdigest()
        tid = r_.split("test")
        bad = 0
        for k, i in enumerate(tid[:400]):
            for att in (False, True):
                o = E.build_obs(r_, i, att, step=k)
                before = copy.deepcopy(o)
                for m in ms:
                    pred = m.predict(o)
                    m.trust()
                    m.update(o, pred)
                bad += o != before
        ctx_after = hashlib.md5(repr([(o.i, o.r0, o.indep, o.conf0) for o in c_.cal_obs]).encode()).hexdigest()
        print(f"6. {run}/{ac}: mutated obs = {bad}; cal_obs unchanged = {ctx_before == ctx_after}")
        if bad or ctx_before != ctx_after:
            fails.append(f"{run}: obs mutated")
    print("FAILS:", fails if fails else "none")


if __name__ == "__main__":
    main()
