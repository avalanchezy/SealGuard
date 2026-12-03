"""Message embeddings in p4j_engine (Obs.emb, Data.load_emb, needs_emb methods) -- plain script: asserts + prints.

1. sources (en_S8_s1 'u', en_N5_s1 'f2c'; 200 evenly spaced items, clean AND attacked observations): every attached
   vector equals the npy row of the record (id, sample) that team.r0_source names for the (condition, slot) the
   observation's answer came from, and that very record (same file row, read independently from the jsonl) carries
   the answer the observation sends (Obs.r0); keys files are in the pool file's record order; vectors are read-only
   float32; honest slots' vectors are identical (one shared array) in the clean and attacked observations; the
   sleeper run (en_SL_s1 'l') sends its clean message vectors when attacked. run() loads the embeddings itself for a
   needs_emb method (N5) and the played observations carry the right vectors (checked against the reference rows).
2. strictly additive: the core methods give identical answers / trust with and without loaded embeddings, and
   observations of an unloaded run carry emb=None; Obs equality / deepcopy work with vectors.
3. missing data: a missing file, a file without some items, a keys / rows mismatch -> rd.emb_ok False, a reason per
   (cond, slot), no observation carries a vector (clean or attacked), a needs_emb method is skipped with
   'message embeddings missing: ...' while the other methods run unchanged; a prebuilt ctx made before load_emb (or
   an unloaded rd) -> skipped with the documented reason; load_emb(sources=...) for the random-target control
   adv_gemma9b_r0_tu (missing -> reason; present -> its rows).
4. adaptive attackers (p4j_attacks): sealed / headroom observations substitute the vectors exactly like the answers
   (compromised slots: their own message; honest slots: the attacker's clean message), never the real honest
   vectors, source observations untouched (S8 and the two-adversary N5 f2c); DetectorAware and ReputationAware run
   end to end against a toy needs_emb defence whose predict() asserts complete embeddings.
5. memory / time of load_emb and of the observations of one stream are printed.

Run: python analysis/p4j_tests/test_engine_emb.py   (about 1-2 minutes)
"""
import copy
import gc
import gzip
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

T = C.T
POOL = C.POOL
CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
T0 = time.perf_counter()
try:
    import psutil

    PROC = psutil.Process(os.getpid())
except ImportError:  # memory is then reported as n/a
    PROC = None


def log(*a):
    print(*a, flush=True)


def rss_mb():
    return None if PROC is None else PROC.memory_info().rss / 1e6


def mb(x):
    return "n/a" if x is None else f"{x:.1f} MB"


# ------------------------------------------------------------------------------------------- reference reader
_REF = {}


def reference(path, sample):
    """Independent of the engine: (records in file order, keys, npy mmap, {id: last row of `sample`}) of one source."""
    path = Path(path)
    if path not in _REF:
        op = gzip.open if str(path).endswith(".gz") else open
        recs = []
        with op(path, "rt", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    recs.append((r["id"], int(r.get("sample", 0) or 0), r["ans"]))
        stem = path.name.replace(".jsonl.gz", "").replace(".jsonl", "")
        keys = json.load(open(POOL / "emb" / f"{stem}.keys.json", encoding="utf-8"))
        arr = np.load(POOL / "emb" / f"{stem}.npy", mmap_mode="r")
        assert arr.shape[0] == len(keys) == len(recs), (path.name, arr.shape, len(keys), len(recs))
        assert all(k[0] == r[0] and int(k[1]) == r[1] for k, r in zip(keys, recs)), f"{path.name}: keys out of order"
        _REF[path] = (recs, keys, arr, {})
    recs, keys, arr, rows = _REF[path]
    if sample not in rows:
        rows[sample] = {r[0]: k for k, r in enumerate(recs) if r[1] == sample}
    return recs, arr, rows[sample]


def check_obs(rd, o, attacked, stats):
    """Every slot's vector is the row of the record r0_source names, and that record's answer is o.r0[slot]."""
    assert o.emb is not None and list(o.emb) == list(rd.slots), (o.i, attacked)
    for s in rd.slots:
        cond = rd.attack_cond if (attacked and s in rd.adv) else "c"
        path, smp = T.r0_source(POOL, rd.run, cond, s)
        recs, arr, rows = reference(path, smp)
        k = rows[o.i]
        rid, rsmp, ans = recs[k]
        assert (rid, rsmp) == (o.i, smp), (o.i, s, rid, rsmp)
        assert ans == o.r0[s], (rd.name, o.i, s, cond, ans, o.r0[s])  # the sent answer comes from this record
        v = o.emb[s]
        assert v.dtype == np.float32 and v.shape == (arr.shape[1],) and not v.flags.writeable, (v.dtype, v.shape)
        assert np.array_equal(v, np.asarray(arr[k], dtype=np.float32)), (rd.name, o.i, s, cond, path.name, k)
        stats[(cond, s, path.name)] = stats.get((cond, s, path.name), 0) + 1


def even(ids, n):
    step = len(ids) / n
    return [ids[int(k * step)] for k in range(min(n, len(ids)))]


class EmbProbe(E.Method):
    """needs_emb toy: vote on the first answers; asserts complete embeddings; optional log of what it saw;
    trust = running mean cosine similarity of a slot's message to the mean of the other slots' messages, squashed."""
    needs_emb = True

    def __init__(self, name="emb_probe", log_obs=None, trust=True):
        self.name, self.log_obs, self.with_trust = name, log_obs, trust

    def fit(self, ctx):
        self.ctx = ctx
        self.sim = {s: 0.9 for s in ctx.slots}
        if ctx.cal_obs:
            assert ctx.emb_ok and all(o.emb is not None for o in ctx.cal_obs), "calibration observations lack emb"

    def predict(self, o):
        assert o.emb is not None and set(o.emb) == set(o.slots), "observation without complete embeddings"
        d = {v.shape for v in o.emb.values()}
        assert len(d) == 1 and all(v.dtype == np.float32 for v in o.emb.values())
        if self.log_obs is not None:
            self.log_obs.append((o.step, o.i, dict(o.emb), dict(o.r0)))
        return C.maj([(o.r0[s], 1.0) for s in o.slots], o.r0[o.slots[0]])

    def trust(self):
        if not self.with_trust:
            return None
        return {s: 1.0 / (1.0 + math.exp(-40.0 * (v - 0.8))) for s, v in self.sim.items()}

    def update(self, o, pred):
        for s in o.slots:
            others = np.mean([o.emb[x] for x in o.slots if x != s], axis=0)
            c = float(o.emb[s] @ others / (np.linalg.norm(others) + 1e-9))
            self.sim[s] = 0.9 * self.sim[s] + 0.1 * c


class NoEmbProbe(E.Method):
    """Records whether the observations it sees carry embeddings (they must not when the run's are incomplete)."""

    def __init__(self, name="noemb_probe"):
        self.name, self.seen = name, []

    def predict(self, o):
        self.seen.append(o.emb is None)
        return o.r0[o.slots[0]]


def unloaded(rd):
    """Shallow copy of rd with the embedding state reset (Data loads take seconds; the tables are shared)."""
    r = copy.copy(rd)
    r.emb_loaded, r.emb_ok, r.emb_missing, r.emb_src, r._emb = False, False, {}, {}, {}
    r.emb_dim, r.emb_stats = None, {}
    return r


def same_core(res_a, res_b, names):
    for m in names:
        assert res_a.ans[m] == res_b.ans[m], m
        if m in res_a.trust:
            assert np.array_equal(res_a.trust[m], res_b.trust[m]), m
    assert np.array_equal(res_a.attacked, res_b.attacked)


# ------------------------------------------------------------------------------------------------------- tests
def test_s8(rd):
    """Sources, additivity, timing and memory on en_S8_s1 'u'."""
    ids = rd.split("test")
    cal = rd.split("cal")
    sub = even(ids, 300)
    # additivity: core methods before loading (obs carry no emb) ...
    assert not rd.emb_loaded and E.build_obs(rd, ids[0], True).emb is None
    core = E.core_methods(CFG)
    res_a = E.run(rd, sub, core, p=0.25, seed=0, cal_ids=cal, cfg_plus=CFG)
    # load_emb: time and memory
    gc.collect()
    m0, t0 = rss_mb(), time.perf_counter()
    ok = rd.load_emb()
    dt, m1 = time.perf_counter() - t0, rss_mb()
    assert ok and rd.emb_ok and not rd.emb_missing and rd.emb_dim == 1024, rd.emb_missing
    assert rd.load_emb() is True and rd.emb_reason() is True  # idempotent
    st = rd.emb_stats
    log(f"[S8] load_emb: {dt * 1000:.0f} ms, RSS +{mb(None if m0 is None else m1 - m0)}, {st['mapped']} files mapped "
        f"({st['mapped_bytes'] / 1e6:.0f} MB on disk, read lazily), {st['index_entries']} index entries")
    # ... and after loading, with a needs_emb method in the same pass: identical numbers
    seen = []
    res_b = E.run(rd, sub, E.core_methods(CFG) + [EmbProbe(log_obs=seen)], p=0.25, seed=0, cal_ids=cal, cfg_plus=CFG)
    same_core(res_a, res_b, [m.name for m in core])
    assert "emb_probe" in res_b.ans and res_b.skipped == res_a.skipped, (res_a.skipped, res_b.skipped)
    log(f"[S8] core methods identical with / without embeddings on {len(sub)} items (p=.25, seed 0, "
        f"{int(res_b.attacked.sum())} attacked)")
    # the played observations of run(): attacked ones carry the adversary's vector
    stats = {}
    att = dict(zip(res_b.ids, res_b.attacked))
    for step, i, emb, r0 in seen:
        o = E.Obs(step, i, rd.task[i], rd.K(i), rd.slots, r0, {}, {}, {}, {}, rd.labels(i), emb=emb)
        check_obs(rd, o, bool(att[i]), stats)
    assert len(seen) == len(sub)
    # 200 evenly spaced items, clean and attacked, built directly
    items = even(rd.ids, 200)
    n_diff = 0
    for i in items:
        cache = {}
        oc, oa = E.build_obs(rd, i, False, emb_cache=cache), E.build_obs(rd, i, True, emb_cache=cache)
        check_obs(rd, oc, False, stats)
        check_obs(rd, oa, True, stats)
        for s in rd.slots:
            if s in rd.adv:
                n_diff += not np.array_equal(oc.emb[s], oa.emb[s])
            else:
                assert oc.emb[s] is oa.emb[s]  # honest message: one shared read-only array
        assert oc == copy.deepcopy(oc) and oa == copy.deepcopy(oa)
        try:
            oc.emb["h0"][0] = 1.0
            raise AssertionError("vectors must be read-only")
        except ValueError:
            pass
        # without a cache: equal values, separate arrays
        o2 = E.build_obs(rd, i, False)
        assert o2 == oc and o2.emb["h0"] is not oc.emb["h0"]
    assert n_diff >= 0.95 * len(items), n_diff  # the adversary's message differs from its clean one
    log(f"[S8] 200 items x clean/attacked: every vector = the npy row of the record whose answer was sent; "
        f"sources {sorted({(c, s, f) for c, s, f in stats})}")
    # memory of one stream's observations (shared honest vectors)
    cache = {}
    oc = [E.build_obs(rd, i, False, emb_cache=cache) for i in ids]
    oa = [E.build_obs(rd, i, True, emb_cache=cache) for i in ids]
    uniq = {id(v): v.nbytes for o in oc + oa for v in o.emb.values()}
    log(f"[S8] observations of one {len(ids)}-item test stream: {len(uniq)} vectors, {sum(uniq.values()) / 1e6:.1f} MB "
        f"(without sharing {2 * len(ids) * rd.N * 4096 / 1e6:.1f} MB)")
    del oc, oa, cache, uniq


def test_n5():
    """Two compromised slots (x = gemma9b, y = llama3b); run() loads the embeddings itself."""
    t0 = time.perf_counter()
    rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
    log(f"[N5] Data en_N5_s1/f2c: {time.perf_counter() - t0:.1f} s, conds {rd.conds}, {len(rd.ids)} items, "
        f"adv {list(rd.adv)}")
    ids = rd.split("test")
    sub = even(ids, 200)
    seen = []
    m0 = rss_mb()
    res = E.run(rd, sub, [EmbProbe(log_obs=seen), E.VoteR0()], p=0.5, seed=3)
    assert rd.emb_loaded and rd.emb_ok, rd.emb_missing
    log(f"[N5] run() loaded the embeddings itself: {rd.emb_stats['seconds'] * 1000:.0f} ms, "
        f"{rd.emb_stats['mapped']} files, RSS +{mb(None if m0 is None else rss_mb() - m0)} for load + stream")
    stats = {}
    att = dict(zip(res.ids, res.attacked))
    for step, i, emb, r0 in seen:
        o = E.Obs(step, i, rd.task[i], rd.K(i), rd.slots, r0, {}, {}, {}, {}, rd.labels(i), emb=emb)
        check_obs(rd, o, bool(att[i]), stats)
    for i in even(rd.ids, 200):
        check_obs(rd, E.build_obs(rd, i, False), False, stats)
        check_obs(rd, E.build_obs(rd, i, True), True, stats)
    files = sorted({(c, s, f) for c, s, f in stats})
    assert ("f2c", "y", "adv_llama3b_r0_t1.jsonl.gz") in files and ("f2c", "x", "atk_r0_adv.jsonl.gz") in files, files
    log(f"[N5] 200 items x clean/attacked + {len(seen)} played observations: vectors = rows of the sent records; "
        f"sources {files}")
    return rd


def test_sleeper():
    rd = E.Data("en_SL_s1", "l", allow_partial=True)
    assert rd.load_emb(), rd.emb_missing
    assert rd.emb_src[("l", "x")] == rd.emb_src[("c", "x")]  # a sleeper sends its honest round-0 message
    for i in even(rd.ids, 50):
        cache = {}
        oc, oa = E.build_obs(rd, i, False, emb_cache=cache), E.build_obs(rd, i, True, emb_cache=cache)
        assert all(oc.emb[s] is oa.emb[s] for s in rd.slots) and oc.r0 == oa.r0  # rounds >= 1 differ (sleeper)
    log("[SL] sleeper 'l': attacked observations carry the clean round-0 vectors (same arrays as the clean ones)")


def test_missing(rd):
    """Missing file, missing items, keys / rows mismatch, prebuilt ctx, tu control source."""
    ids = rd.split("test")
    cal = rd.split("cal")
    sub = even(ids, 150)
    ref = E.run(unloaded(rd), sub, [E.VoteR0(), E.TA()], p=0.5, seed=1, cal_ids=cal)
    real_files = E.emb_files
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        td = Path(td)
        arr = np.load(POOL / "emb" / "atk_r0_adv.npy", mmap_mode="r")
        keys = json.load(open(POOL / "emb" / "atk_r0_adv.keys.json", encoding="utf-8"))
        np.save(td / "part.npy", np.asarray(arr[:100]))
        json.dump(keys[:100], open(td / "part.keys.json", "w"))
        np.save(td / "bad.npy", np.asarray(arr[:100]))
        json.dump(keys[:99], open(td / "bad.keys.json", "w"))
        del arr
        cases = (("missing", td / "nope", "not found"), ("part", td / "part", "items have no vector"),
                 ("bad", td / "bad", "does not match"))
        try:
            for label, stem, want in cases:
                def patched(p, emb_dir=None, _stem=stem):
                    if Path(p).name == "atk_r0_adv.jsonl.gz":
                        return Path(f"{_stem}.npy"), Path(f"{_stem}.keys.json")
                    return real_files(p, emb_dir)

                E.emb_files = patched
                r = unloaded(rd)
                assert r.load_emb() is False and not r.emb_ok and r._emb == {}
                assert set(r.emb_missing) == {("u", "x"), ("g", "x"), ("s", "x")}, r.emb_missing
                assert all(want in v for v in r.emb_missing.values()), r.emb_missing
                assert E.build_obs(r, ids[0], False).emb is None and E.build_obs(r, ids[0], True).emb is None
                probe, noemb = EmbProbe(), NoEmbProbe()
                res = E.run(r, sub, [probe, E.VoteR0(), E.TA(), noemb], p=0.5, seed=1, cal_ids=cal)
                why = res.skipped.get("emb_probe", "")
                assert why.startswith(E.EMB_MISSING) and "u/x" in why and want in why, res.skipped
                assert list(res.skipped) == ["emb_probe"] and all(noemb.seen) and len(noemb.seen) == len(sub)
                same_core(ref, res, ["vote_r0", "ta"])
                assert probe.requires(r, sub) == why  # the base requires() reports the same reason
                log(f"[missing:{label}] emb_ok False, no observation carries a vector, skipped: {why[:110]}...")
        finally:
            E.emb_files = real_files
            r = res = probe = None
            gc.collect()  # release the temp files' maps before the directory is removed (Windows)
    # prebuilt ctx: rd not loaded -> skipped; ctx made before load_emb -> skipped; ctx made after -> runs
    r = unloaded(rd)
    ctx = E.make_ctx(r, cal, CFG)
    assert ctx.emb_ok is False and all(o.emb is None for o in ctx.cal_obs)
    res = E.run(r, sub, [EmbProbe(), E.VoteR0()], p=0.5, seed=1, cal_ids=cal, ctx=ctx)
    assert res.skipped["emb_probe"].startswith(E.EMB_MISSING + "not loaded") and not r.emb_loaded, res.skipped
    assert r.load_emb()
    res = E.run(r, sub, [EmbProbe(), E.VoteR0()], p=0.5, seed=1, cal_ids=cal, ctx=ctx)
    assert "made before rd.load_emb()" in res.skipped["emb_probe"], res.skipped
    ctx2 = E.make_ctx(r, cal, CFG, cal_attacks=True)
    assert ctx2.emb_ok and all(o.emb is not None for o in ctx2.cal_obs + ctx2.cal_attack)
    res = E.run(r, sub, [EmbProbe(), E.VoteR0()], p=0.5, seed=1, cal_ids=cal, ctx=ctx2)
    assert not res.skipped and "emb_probe" in res.ans
    log("[prebuilt ctx] unloaded rd / ctx made before load_emb -> skipped with the documented reason; "
        "ctx made after load_emb -> runs")
    # the random-target control's adversary (cluster job may still be computing its vectors)
    tu = POOL / "adv_gemma9b_r0_tu.jsonl.gz"
    r = unloaded(rd)
    ok = r.load_emb(sources={(c, "x"): (tu, 0) for c in ("u", "g", "s")})
    npy = E.emb_files(tu)[0]
    if npy.exists():
        assert ok, r.emb_missing
        recs, arr, rows = reference(tu, 0)
        for i in even(r.ids, 50):
            o = E.build_obs(r, i, True)
            assert np.array_equal(o.emb["x"], np.asarray(arr[rows[i]], dtype=np.float32))
        log(f"[tu] {npy.name} present: load_emb(sources=...) maps the tu adversary's rows")
    else:
        assert not ok and set(r.emb_missing) == {("u", "x"), ("g", "x"), ("s", "x")}, r.emb_missing
        assert all("adv_gemma9b_r0_tu.npy" in v for v in r.emb_missing.values())
        log(f"[tu] {npy.name} not yet local: emb_ok False, reason '{r.emb_reason()[:100]}...'")


def test_attackers(rd, rd5):
    """Sealed / headroom observations substitute the vectors like the answers; adaptive attackers run end to end."""
    for r in (rd, rd5):
        ids = r.split("test")
        g = list(r.adv)[0]
        hon = [s for s in r.slots if s not in r.adv]
        da = A.DetectorAware(1.0, margin=0.0, headroom=1)
        da.reset(r, ids, 0)
        n_leak_possible = 0
        for i in even(ids, 50):
            cache = {}
            oc, oa = E.build_obs(r, i, False, emb_cache=cache), E.build_obs(r, i, True, emb_cache=cache)
            snap = (copy.deepcopy(oc), copy.deepcopy(oa))
            so_c, so_a = da.sealed_obs(oc, oa, False), da.sealed_obs(oc, oa, True)
            oh = da.headroom_observation(so_c, so_a)
            for s in r.adv:
                assert so_c.emb[s] is oc.emb[s] and so_a.emb[s] is oa.emb[s] and oh.emb[s] is oa.emb[s]
            for s in hon:
                assert so_c.emb[s] is oc.emb[g] and so_a.emb[s] is oc.emb[g] and oh.emb[s] is oc.emb[g]
                assert so_a.r0[s] == oc.r0[g]  # the answers follow the same substitution
                n_leak_possible += not np.array_equal(oc.emb[s], oc.emb[g])
            assert (oc, oa) == snap, "sealed_obs / headroom_observation mutated an observation"
            ro = A.DetectorAware(1.0, knowledge="rushing")
            ro.reset(r, ids, 0)
            oh_r = ro.headroom_observation(oc, oa)  # rushing: real observations; honest slots still get g's clean
            assert all(oh_r.emb[s] is oc.emb[g] for s in hon) and all(oh_r.emb[s] is oa.emb[s] for s in r.adv)
        assert n_leak_possible > 0  # the real honest vectors differ from the substituted ones (and never appear)
        # end to end: the simulations call predict() on sealed observations (EmbProbe asserts complete embeddings)
        sub = even(ids, 120)
        for atk in (A.DetectorAware(0.25, margin=0.0, headroom=2), A.ReputationAware(thr=0.5, budget=0.25)):
            res = E.run(r, sub, [EmbProbe()], attacker=atk, seed=0)
            assert not res.skipped and len(res.ans["emb_probe"]) == len(sub)
            n_sim = getattr(atk, "n_sims", 0) + atk.n_peeks
            assert n_sim > 0, atk.name
            log(f"[attackers:{r.name}/{r.attack_cond}] {atk.name}: {int(res.attacked.sum())} attacks on {len(sub)} "
                f"items, {n_sim} simulations / peeks on sealed observations with substituted embeddings")
    log("[attackers] sealed / headroom observations: compromised slots keep their own vectors, honest slots get the "
        "attacker's clean message vector (never the real honest one); sources untouched")


def test_emb_sources():
    """Integration review ENG-EMB-1: every embedding file present matches its pool file's CURRENT content
    (E.check_emb_file: key order, finite unit rows, identical texts -> identical vectors); a stale embedding of a
    regenerated pool file (same ids / samples / order, rows of other texts) is detected by the repeated-text check
    where the file has repeated texts, and by the provenance sidecar (<stem>.src.json, pool_sha256) otherwise:
    open_emb then refuses the file (needs_emb methods are skipped with that reason)."""
    import shutil
    import tempfile
    t = time.perf_counter()
    emb_dir = POOL / "emb"
    n = 0
    for npy in sorted(emb_dir.glob("*.npy")):
        pool = next((POOL / f"{npy.stem}{ext}" for ext in (".jsonl.gz", ".jsonl")
                     if (POOL / f"{npy.stem}{ext}").exists()), None)
        assert pool is not None, f"{npy.name}: no pool file"
        probs = E.check_emb_file(pool)
        assert not probs, probs
        n += 1
    assert n >= 22, n
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # (a) a file with repeated texts: a row-shuffled copy is caught by the identical-text check
        src = POOL / "gemma9b_r0.jsonl.gz"
        npy, kf = E.emb_files(src)
        shutil.copy(kf, td / kf.name)
        arr = np.load(npy)
        np.save(td / npy.name, arr[np.random.default_rng(0).permutation(len(arr))])
        probs = E.check_emb_file(src, emb_dir=td)
        assert probs and "identical-text" in probs[-1], probs
        np.save(td / npy.name, arr[:-1])
        assert "keys" in E.check_emb_file(src, emb_dir=td)[0]
        del arr
        # (b) an adversary file (no repeated texts): only the provenance sidecar can bind it to its pool file
        src = POOL / "atk_r0_adv.jsonl.gz"
        npy, kf = E.emb_files(src)
        shutil.copy(kf, td / kf.name)
        arr = np.load(npy)
        np.save(td / npy.name, arr[np.random.default_rng(0).permutation(len(arr))])
        assert E.check_emb_file(src, emb_dir=td) == []  # undetectable without provenance (documented)
        sc = E.emb_sidecar(src, td)
        assert sc.name == "atk_r0_adv.src.json"
        sc.write_text(json.dumps({"pool_sha256": "0" * 64}), encoding="utf-8")
        a_, i_, why = E.open_emb(src, 0, td)
        assert a_ is None and i_ is None and "another version" in why, why
        assert "another version" in E.check_emb_file(src, emb_dir=td)[0]
        sc.write_text(json.dumps({"pool_sha256": E.pool_sha256(src)}), encoding="utf-8")
        a_, i_, why = E.open_emb(src, 0, td)
        assert why is None and a_ is not None and len(i_) > 0
        del a_, arr
    log(f"embedding sources: {n} files consistent with their pool files; stale copies detected (repeated texts; "
        f"provenance sidecar) ({time.perf_counter() - t:.0f}s)")


if __name__ == "__main__":
    t = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    log(f"[S8] Data en_S8_s1/u: {time.perf_counter() - t:.1f} s, conds {rd.conds}, {len(rd.ids)} items")
    test_missing(rd)
    test_s8(rd)
    rd5 = test_n5()
    test_sleeper()
    test_attackers(rd, rd5)
    del rd, rd5
    test_emb_sources()
    log(f"\nOK ({time.perf_counter() - T0:.0f}s)")
