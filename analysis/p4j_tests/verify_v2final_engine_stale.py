"""Adversarial probe (v2 final, engine emb lens): does anything bind an embedding file to the CURRENT content of its
pool file? Simulates a regenerated pool file (same ids / samples / record order, new texts) whose embeddings were
computed before the regeneration: a copy of atk_r0_adv's keys with its rows shuffled (a temp dir; nothing under data/
is touched). If load_emb accepts it, observations silently carry vectors of messages that were never sent.
Run: python analysis/p4j_tests/verify_v2final_engine_stale.py
"""
import gc
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

POOL = C.POOL

if __name__ == "__main__":
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    real_files = E.emb_files
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        td = Path(td)
        arr = np.load(POOL / "emb" / "atk_r0_adv.npy")
        keys = json.load(open(POOL / "emb" / "atk_r0_adv.keys.json", encoding="utf-8"))
        perm = np.random.default_rng(0).permutation(len(arr))
        np.save(td / "stale.npy", arr[perm])
        json.dump(keys, open(td / "stale.keys.json", "w"))
        try:
            E.emb_files = lambda p, emb_dir=None: ((td / "stale.npy", td / "stale.keys.json")
                                                   if Path(p).name == "atk_r0_adv.jsonl.gz" else real_files(p, emb_dir))
            ok = rd.load_emb()
            ids = rd.split("test")
            rowmap = {j: k for k, (j, s) in enumerate(keys) if int(s) == 0}
            wrong = sum(not np.array_equal(E.build_obs(rd, i, True).emb["x"], arr[rowmap[i]].astype(np.float32))
                        for i in ids[:300])
            print(f"load_emb accepted the stale file: {ok}; emb_reason {rd.emb_reason()!r}; attacked observations "
                  f"carrying a vector that is not the sent message's: {wrong} of 300")
        finally:
            E.emb_files = real_files
            rd = None
            gc.collect()
