"""Probe (adversarial reviewer of p4j_base_ds): after requires()+fit()+a stream, does any method instance hold a
reference to rd / rd.gold / rd.items / rd.tgt / test-gold-derived data (excluding the engine's own ctx)?"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids = rd.split("test")
ms = D.ds_methods()
E.run(rd, ids, ms, p=0.25, seed=0)
bad = {id(rd), id(rd.gold), id(rd.items), id(rd.tgt), id(rd.r0), id(rd.rounds), id(rd.extra)}
test_ids = set(ids)


def walk(x, path, seen, hits):
    if id(x) in seen:
        return
    seen.add(id(x))
    if id(x) in bad:
        hits.append(path)
        return
    if isinstance(x, E.Ctx):
        return  # engine-provided context (holds a closure over rd by engine design)
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, f"{path}[{k!r}]", seen, hits)
    elif isinstance(x, (list, tuple)):
        for k, v in enumerate(x[:50]):
            walk(v, f"{path}[{k}]", seen, hits)
    elif hasattr(x, "__dict__") and not isinstance(x, (np.ndarray, type)):
        for k, v in vars(x).items():
            walk(v, f"{path}.{k}", seen, hits)


for m in ms:
    hits = []
    walk(m, m.name, set(), hits)
    keys = [k for k in vars(m)]
    print(f"{m.name:16s} refs to rd-side objects: {hits if hits else 'none'}; attributes: {keys}")
