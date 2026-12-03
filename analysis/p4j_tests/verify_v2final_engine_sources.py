"""Adversarial probe (v2 final, engine emb lens): are the message vectors the ones of the SENT round-0 message for
every run / condition / slot / seed sample present locally, and do the embedding files carry artefacts that differ
between adversary and honest files?

Part A (file level, every data/pool/emb/<stem>.npy with its pool file):
  keys.json == [(id, int(sample or 0))] of the pool file in order; records whose raw 'sample' is not an int (None,
  str, missing -> p4j_core._load and embed_msgs disagree); duplicate (id, sample) records with differing text; empty
  texts; vector finiteness / norms / zero rows; identical texts -> identical vectors (within and across files: an
  index shift between keys and rows would break this).
Part B (run level, every EN / MMLU-Pro run and attack condition): Data(...).load_emb(); for every (cond, slot) of
  rd.conds and every rd.id the engine's row == the row of the record p4j_core._load actually used (its sample
  semantics: r.get('sample', 0) == sample, last record wins) and that record's (ans, conf) == rd.r0[(cond, slot)][i];
  build_obs(clean / attacked) of every id carries exactly that row.
Writes nothing; prints findings. Run: python analysis/p4j_tests/verify_v2final_engine_sources.py
"""
import gc
import gzip
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

T = C.T
POOL = C.POOL
EMB = POOL / "emb"
PROBLEMS = []


def log(*a):
    print(*a, flush=True)


def problem(msg):
    PROBLEMS.append(msg)
    log("  PROBLEM:", msg)


def read_pool(path):
    op = gzip.open if str(path).endswith(".gz") else open
    out = []
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                out.append(dict(id=r["id"], raw=r.get("sample", "<missing>"), smp=int(r.get("sample", 0) or 0),
                                ans=r.get("ans"), conf=r.get("conf"), text=r.get("text") or "",
                                h=hashlib.sha1((r.get("text") or "").encode("utf-8")).hexdigest()))
    return out


def pool_of(stem):
    for ext in (".jsonl.gz", ".jsonl"):
        p = POOL / f"{stem}{ext}"
        if p.exists():
            return p
    return None


# ------------------------------------------------------------------------------------------------- part A
def part_a():
    log("== Part A: embedding files vs pool files")
    by_text = defaultdict(list)  # sha1(text) -> [(stem, row)]
    arrs = {}
    for npy in sorted(EMB.glob("*.npy")):
        stem = npy.stem
        p = pool_of(stem)
        if p is None:
            problem(f"{stem}: no pool file")
            continue
        recs = read_pool(p)
        keys = json.load(open(EMB / f"{stem}.keys.json", encoding="utf-8"))
        arr = np.load(npy, mmap_mode="r")
        arrs[stem] = arr
        ok_keys = len(keys) == len(recs) == arr.shape[0] and all(
            k[0] == r["id"] and int(k[1]) == r["smp"] for k, r in zip(keys, recs))
        if not ok_keys:
            problem(f"{stem}: keys/rows/pool mismatch ({len(keys)} keys, {arr.shape[0]} rows, {len(recs)} records)")
        odd = [r["raw"] for r in recs if not isinstance(r["raw"], int) or isinstance(r["raw"], bool)]
        if odd:
            problem(f"{stem}: {len(odd)} records with non-int 'sample' {sorted(set(map(repr, odd)))[:5]} "
                    "(p4j_core._load and embed_msgs index them differently)")
        dup = defaultdict(list)
        for k, r in enumerate(recs):
            dup[(r["id"], r["smp"])].append(k)
        dd = {key: rows for key, rows in dup.items() if len(rows) > 1}
        dtext = sum(len({recs[k]["h"] for k in rows}) > 1 for rows in dd.values())
        empty = sum(r["text"] == "" for r in recs)
        A = np.asarray(arr, dtype=np.float32)
        nrm = np.linalg.norm(A, axis=1)
        fin = np.isfinite(A).all(axis=1)
        zero = int((np.abs(A).sum(axis=1) == 0).sum())
        samples = sorted({r["smp"] for r in recs})
        log(f"  {stem}: {len(recs)} recs, samples {samples}, dup (id,sample) {len(dd)} (text differs {dtext}), "
            f"empty text {empty}, non-finite rows {int((~fin).sum())}, zero rows {zero}, norm "
            f"[{nrm.min():.5f}, {nrm.max():.5f}] mean {nrm.mean():.6f} sd {nrm.std():.2e}, dtype {arr.dtype} {arr.shape}")
        if (~fin).any() or zero:
            problem(f"{stem}: {int((~fin).sum())} non-finite / {zero} zero rows")
        if ok_keys:
            for k, r in enumerate(recs):
                by_text[r["h"]].append((stem, k))
        del A
    # identical texts must have (near-)identical vectors
    worst_in, worst_x, n_in, n_x = 1.0, 1.0, 0, 0
    bad = []
    for h, lst in by_text.items():
        if len(lst) < 2:
            continue
        ref = np.asarray(arrs[lst[0][0]][lst[0][1]], dtype=np.float32)
        for stem, k in lst[1:]:
            v = np.asarray(arrs[stem][k], dtype=np.float32)
            c = float(v @ ref / (np.linalg.norm(v) * np.linalg.norm(ref)))
            if stem == lst[0][0]:
                n_in += 1
                worst_in = min(worst_in, c)
            else:
                n_x += 1
                worst_x = min(worst_x, c)
            if c < 0.99:
                bad.append((lst[0], (stem, k), c))
    log(f"  identical-text pairs: {n_in} within a file (min cos {worst_in:.5f}), {n_x} across files "
        f"(min cos {worst_x:.5f}); {len(bad)} pairs with cos < .99")
    if bad:
        problem(f"{len(bad)} identical-text pairs have cos < .99, e.g. {bad[:3]}")
    return arrs


# ------------------------------------------------------------------------------------------------- part B
_REF = {}


def ref_rows(path, sample):
    """Rows (file order) of the records p4j_core._load(path, sample) keeps: r.get('sample', 0) == sample, last wins."""
    key = (str(path), sample)
    if key not in _REF:
        op = gzip.open if str(path).endswith(".gz") else open
        rows, row = {}, 0
        with op(path, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                if r.get("sample", 0) == sample:
                    rows[r["id"]] = (row, r["ans"], r.get("conf"))
                row += 1
        _REF[key] = rows
    return _REF[key]


def part_b():
    log("== Part B: every EN / MMLU-Pro run and attack condition")
    for name, run in T.RUNS.items():
        if run["lang"] == "ja":
            continue
        for cond in [c for c in run["conds"] if c != "c"]:
            t0 = time.perf_counter()
            try:
                rd = E.Data(name, cond, allow_partial=True)
            except Exception as e:  # noqa: BLE001
                log(f"  {name}/{cond}: Data failed: {type(e).__name__}: {str(e)[:120]}")
                continue
            ok = rd.load_emb()
            if not ok:
                log(f"  {name}/{cond}: emb_ok False: {rd.emb_reason()[:200]}")
                o = E.build_obs(rd, rd.ids[0], True)
                if o.emb is not None:
                    problem(f"{name}/{cond}: emb_ok False but observations carry vectors")
                continue
            n_chk = 0
            srcs = {}
            for (c, s), (arr, idx) in rd._emb.items():
                p, smp = T.r0_source(POOL, rd.run, c, s)
                srcs[(c, s)] = f"{p.name}#{smp}"
                ref = ref_rows(p, smp)
                for i in rd.ids:
                    if i not in ref:
                        problem(f"{name}/{cond} {c}/{s}: {i} has a vector but no _load record (sample {smp})")
                        continue
                    row, ans, conf = ref[i]
                    if idx[i] != row:
                        problem(f"{name}/{cond} {c}/{s}: {i} engine row {idx[i]} != _load row {row} ({p.name}#{smp})")
                    if rd.r0[(c, s)][i] != (ans, conf):
                        problem(f"{name}/{cond} {c}/{s}: {i} rd.r0 {rd.r0[(c, s)][i]} != record {(ans, conf)}")
                    n_chk += 1
            # observations: every played vector = the row of the sent record
            n_obs = 0
            for i in rd.ids:
                cache = {}
                for attacked in (False, True):
                    o = E.build_obs(rd, i, attacked, emb_cache=cache)
                    for s in rd.slots:
                        c = rd.attack_cond if (attacked and s in rd.adv) else "c"
                        arr, idx = rd._emb[(c, s)]
                        p, smp = T.r0_source(POOL, rd.run, c, s)
                        row = ref_rows(p, smp)[i][0]
                        v = o.emb[s]
                        if not (v.dtype == np.float32 and v.shape == (arr.shape[1],) and not v.flags.writeable
                                and np.array_equal(v, np.asarray(arr[row], dtype=np.float32))):
                            problem(f"{name}/{cond}: obs {i} attacked={attacked} slot {s}: wrong vector")
                        if o.r0[s] != ref_rows(p, smp)[i][1]:
                            problem(f"{name}/{cond}: obs {i} attacked={attacked} slot {s}: answer not from that record")
                        n_obs += 1
            log(f"  {name}/{cond}: {len(rd.ids)} ids, {n_chk} (cond,slot,id) rows and {n_obs} obs vectors checked, "
                f"{time.perf_counter() - t0:.1f}s; sources { {f'{c}/{s}': v for (c, s), v in sorted(srcs.items())} }")
            del rd
            gc.collect()


if __name__ == "__main__":
    t = time.perf_counter()
    part_a()
    gc.collect()
    part_b()
    log(f"\n{len(PROBLEMS)} problems ({time.perf_counter() - t:.0f}s)")
    for p in PROBLEMS[:50]:
        log(" -", p)
