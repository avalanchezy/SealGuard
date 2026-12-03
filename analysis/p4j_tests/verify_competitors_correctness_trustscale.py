"""Adversarial review probe (competitors, correctness of the trust() exposure): minirep / minirep_pub expose
w_i / max_P w (0 outside the pool) and crs / crs_sc expose CrS / max CrS. Result.trust_stats and DetectorAware read
trust() on the TA+ scale (thr = .5: 'quarantined'). Question: is the compromised slot's trust < .5 on CLEAN items (p=0)
so often that DetectorAware cannot attack even at its most aggressive setting (margin 0, headroom 0), i.e. the
adaptive-attack cell would be vacuous whatever the O8 tuning picks?

EN-dev en_S8_s1 test only (seen data). Run: python analysis/p4j_tests/verify_competitors_correctness_trustscale.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def log(*a):
    print(*a, flush=True)


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    ctx = E.make_ctx(rd, rd.split("cal"), CFG, cal_attacks=True)
    ids = rd.split("test")[:600]
    adv_col = rd.slots.index(rd.adv and list(rd.adv)[0])
    mk = {"minirep": lambda: P.MiniRep(), "minirep_pub": lambda: P.MiniRepPub(),
          "minirep_pub_n": lambda: P.MiniRepPub(pool="n", name="minirep_pub_n"),
          "crs": lambda: P.CrS(), "crs_sc": lambda: P.CrSSC(), "crs_sc_w": lambda: P.CrSSC(agg="wplur", name="crs_sc_w"),
          "ta_plus": lambda: E.TAPlus(CFG)}
    for name, f in mk.items():
        ref = E.run(rd, ids, [f()], p=0.0, seed=0, ctx=ctx)
        tr = ref.trust[name][:, adv_col]
        hon = np.delete(ref.trust[name], adv_col, axis=1)
        row = f"{name:<14s} p=0: adv slot trust<.5 on {np.mean(tr < 0.5):6.1%} of clean items, honest {np.mean(hon < 0.5):6.1%}"
        for mg, hd in ((0.0, 0), (0.0, 2), (0.2, 4)):
            att = A.DetectorAware(0.25, margin=mg, headroom=hd)
            res = E.run(rd, ids, [f()], seed=0, attacker=att, ctx=ctx)
            r = A.attack_report(res, name, ref=ref, rd=rd)
            row += f" | DA(.25,m{mg:g},h{hd}) attacks {r['attacks']:3d}"
        log(row)
    log(f"done {time.perf_counter() - t0:.0f}s")


if __name__ == "__main__":
    main()
