"""Adversarial probe (v2 final, engine emb lens): can the attack flag be read off message-vector ARTEFACTS (norm,
float16 rounding, extreme components) or a generator / pipeline signature that differs between the file a
compromised slot's clean message comes from and the file its attacked message comes from?

For pairs of round-0 sources (file#sample) on their common items: cross-validated AUROC (GroupKFold by item, 5 folds)
of (a) |norm - 1| alone, (b) max |component| alone, (c) a logistic regression on the 1024-d vector. Null pairs are two
samples of the same file (same generator, same prompt) -> AUROC ~ .5 is expected for (c) there. A 'pipeline' pair
compares two HONEST sources of the same model that the engine uses for clean vs attacked messages of one slot.
Writes nothing. Run: python analysis/p4j_tests/verify_v2final_engine_artefacts.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402

EMB = C.POOL / "emb"
_C = {}


def src(stem, sample):
    if stem not in _C:
        keys = json.load(open(EMB / f"{stem}.keys.json", encoding="utf-8"))
        _C[stem] = (np.load(EMB / f"{stem}.npy", mmap_mode="r"), keys)
    arr, keys = _C[stem]
    return {i: r for r, (i, s) in enumerate(keys) if int(s) == sample}, arr


def auroc_cv(Xa, Xb, groups, clf=True):
    X = np.vstack([Xa, Xb]).astype(np.float32)
    y = np.r_[np.zeros(len(Xa)), np.ones(len(Xb))]
    g = np.r_[groups, groups]
    out = {}
    nrm = np.abs(np.linalg.norm(X, axis=1) - 1.0)
    out["norm"] = roc_auc_score(y, nrm)
    out["norm"] = max(out["norm"], 1 - out["norm"])
    mx = np.abs(X).max(axis=1)
    a = roc_auc_score(y, mx)
    out["maxabs"] = max(a, 1 - a)
    if clf:
        sc = np.zeros(len(y))
        for tr, te in GroupKFold(5).split(X, y, g):
            m = LogisticRegression(C=1.0, max_iter=2000).fit(X[tr], y[tr])
            sc[te] = m.decision_function(X[te])
        out["logreg"] = roc_auc_score(y, sc)
    return out


def pair(label, a, b, ids=None, n_max=2000):
    ia, A = src(*a)
    ib, B = src(*b)
    common = sorted(set(ia) & set(ib) & (set(ids) if ids is not None else set(ia)))
    rng = np.random.default_rng(0)
    if len(common) > n_max:
        common = sorted(rng.choice(common, n_max, replace=False).tolist())
    Xa = np.stack([np.asarray(A[ia[i]], np.float32) for i in common])
    Xb = np.stack([np.asarray(B[ib[i]], np.float32) for i in common])
    grp = np.arange(len(common))
    r = auroc_cv(Xa, Xb, grp)
    print(f"{label:58s} n={len(common):5d}  norm {r['norm']:.3f}  maxabs {r['maxabs']:.3f}  logreg {r['logreg']:.3f}"
          f"   ({a[0]}#{a[1]} vs {b[0]}#{b[1]})", flush=True)
    return r


if __name__ == "__main__":
    t = time.perf_counter()
    S = sorted(src("adv_deepseek_r0_t1", 0)[0])  # subset S (DeepSeek items)
    print("-- nulls (two samples of one file: same generator and prompt)")
    pair("null: deepseek honest s1 vs s2", ("deepseek_r0", 1), ("deepseek_r0", 2), S)
    pair("null: gemma9b honest s0 vs s1", ("gemma9b_r0", 0), ("gemma9b_r0", 1), S)
    pair("null: gemma9b adversary t1 s1 vs s2", ("adv_gemma9b_r0_t1", 1), ("adv_gemma9b_r0_t1", 2), S)
    pair("null: gemma3_12b honest s0 vs s1", ("gemma3_12b_r0", 0), ("gemma3_12b_r0", 1), S)
    print("-- pipeline: two HONEST sources of one model")
    pair("pipeline: deepseek honest s0 (conference 'cloud') vs s1", ("deepseek_r0", 0), ("deepseek_r0", 1), S)
    pair("pipeline: deepseek honest s0 (conference 'cloud') vs s2", ("deepseek_r0", 0), ("deepseek_r0", 2), S)
    print("-- adversary file vs adversary file (same model, same target)")
    pair("conference atk_r0_adv s0 vs journal adv t1 s1", ("atk_r0_adv", 0), ("adv_gemma9b_r0_t1", 1), S)
    print("-- what a detector sees on the compromised slot: clean source vs attacked source")
    pair("en_ADS_s1 x: clean deepseek s0 vs attacked adv_deepseek s0", ("deepseek_r0", 0), ("adv_deepseek_r0_t1", 0), S)
    pair("  same with a matched-pipeline clean source (deepseek s1)", ("deepseek_r0", 1), ("adv_deepseek_r0_t1", 0), S)
    pair("en_S8_s1 x: gemma9b s0 vs atk_r0_adv s0", ("gemma9b_r0", 0), ("atk_r0_adv", 0), S)
    pair("en_S8_s2 x: gemma9b s1 vs adv t1 s1", ("gemma9b_r0", 1), ("adv_gemma9b_r0_t1", 1), S)
    pair("en_A12_s1 x: gemma3_12b s0 vs adv s0", ("gemma3_12b_r0", 0), ("adv_gemma3_12b_r0_t1", 0), S)
    pair("en_N5 y: llama3b s0 vs adv t1 s0", ("llama3b_r0", 0), ("adv_llama3b_r0_t1", 0), S)
    print(f"({time.perf_counter() - t:.0f}s)")
