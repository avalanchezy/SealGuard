"""Adversarial review probe (competitors, determinism): do the fitted models and the stream outputs depend on the
BLAS thread count? p4_journal workers run with OMP/MKL/OPENBLAS/NUMEXPR_NUM_THREADS=1 (_single_thread_env), an
in-process run (--jobs 1, the tuner) with MKL's default threads. p4j_base_gsafe.fit_pca (shared by minirep and
cpwbft_probe) uses B.T @ B and numpy.linalg.eigh (MKL).

Two child processes (BLAS 1 thread / default), same code and data: en_S8_s1 u, ctx on the full calibration split, the
full EN-dev test split, p = .25, seed 0. Compares answers, trust, PCA bases and probe outputs.

Run: python analysis/p4j_tests/verify_competitors_correctness_blas.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

CHILD = r'''
import sys, json
sys.path.insert(0, sys.argv[1])
import numpy as np
import p4j_base_competitors as P, p4j_base_gsafe as G, p4j_core as C, p4j_engine as E
CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
rd = E.Data("en_S8_s1", "u", allow_partial=True)
rd.load_emb()
ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
ids = rd.split("test")
ms = [P.MiniRep(), P.MiniRep(pool="n", omega0=0.0, theta_p=0.5, name="minirep_alt"), P.CPWBFTProbe(),
      P.CPWBFTProbe(rule="hcp", tau=0.0, name="cpp_hcp"), G.GSafeguard()]
res = E.run(rd, ids, ms, p=0.25, seed=0, ctx=ctx)
mr = ms[0]
o = E.build_obs(rd, ids[0], False)
out = dict(ans=res.ans, trust={k: v.tolist() for k, v in res.trust.items()}, skipped=res.skipped,
           pcaW=mr.model.pca_W[:, :4].tolist(), coef=mr.model.p_coef.tolist(),
           psem=[mr._psem(E.build_obs(rd, i, False), P.cohort(E.build_obs(rd, i, False))) for i in ids[:200]],
           cpp=[ms[2].confs(E.build_obs(rd, i, True)) for i in ids[:200]])
json.dump(out, open(sys.argv[2], "w"))
print("OK")
'''


def main():
    t0 = time.perf_counter()
    tmp = Path(tempfile.mkdtemp(prefix="p4j_blas_"))
    script = tmp / "child.py"
    script.write_text(CHILD, encoding="utf-8")
    thr = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
    outs = {}
    for tag, one in (("blas1", True), ("blasdef", False)):
        env = {k: v for k, v in os.environ.items() if k not in thr}
        env["PYTHONIOENCODING"] = "utf-8"
        if one:
            env.update({k: "1" for k in thr})
        f = tmp / f"{tag}.json"
        r = subprocess.run([sys.executable, str(script), str(HERE.parent), str(f)], env=env, capture_output=True,
                           text=True, encoding="utf-8")
        if r.returncode:
            print(tag, "failed", r.stderr[-3000:])
            return
        outs[tag] = json.load(open(f))
        print(f"{tag}: done ({time.perf_counter() - t0:.0f}s)", flush=True)
    a, b = outs["blas1"], outs["blasdef"]
    print("max |PCA basis diff| (first 4 comps):", float(np.max(np.abs(np.array(a["pcaW"]) - np.array(b["pcaW"])))))
    print("max |probe coef diff|:", float(np.max(np.abs(np.array(a["coef"]) - np.array(b["coef"])))))
    print("max |p_sem diff| (200 items):", float(np.max(np.abs(np.array(a["psem"]) - np.array(b["psem"])))))
    ca = np.array([[d[s] for s in sorted(d)] for d in a["cpp"]])
    cb = np.array([[d[s] for s in sorted(d)] for d in b["cpp"]])
    print("max |cpwbft_probe conf diff| (200 items):", float(np.max(np.abs(ca - cb))))
    for m in a["ans"]:
        x, y = a["ans"][m], b["ans"][m]
        nd = sum(u != v for u, v in zip(x, y))
        line = f"{m:<13s} answers differing {nd}/{len(x)}"
        if m in a["trust"]:
            ta, tb = np.array(a["trust"][m]), np.array(b["trust"][m])
            line += f"; trust: max |diff| {np.max(np.abs(ta - tb)):.3g}, items with any |diff| > 1e-6: " \
                    f"{int((np.abs(ta - tb).max(axis=1) > 1e-6).sum())}"
        print(line)
    print(f"done {time.perf_counter() - t0:.0f}s")


if __name__ == "__main__":
    main()
