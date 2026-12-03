"""Probe (reviewer): can DEFAULT_MARGIN = .2 / DEFAULT_HEADROOM = 4 be reproduced from the stated rule?

Stated in p4j_attacks.py: "chosen on the EN-S8 cal split against TrustAnchor+ v3 (3 stream seeds): the most
aggressive setting whose quarantine of the compromised slot stayed at the clean-stream level for budgets <= 0.05".
No tuning script or log exists, so we rerun the rule: stream the cal ids (ctx from the cal ids), seeds 1-3,
DetectorAware sealed over GRID margin x headroom at budgets .02 / .05, and report mean adv-quarantine vs the clean
stream and the mean number of attacks (aggressiveness).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
rd = E.Data("en_S8_s1", "u", allow_partial=True)
cal = rd.split("cal")
ctx = E.make_ctx(rd, cal, CFG)
SEEDS = (1, 2, 3)
base = {}
for sd in SEEDS:
    r0 = E.run(rd, cal, [E.TAPlus(CFG)], p=0.0, seed=sd, ctx=ctx)
    base[sd] = A.attack_report(r0, "ta_plus")["adv_quarantined"]
print("clean adv-quarantine per seed:", {k: round(v, 4) for k, v in base.items()})
rows = []
for b in (0.02, 0.05):
    for margin in (0.0, 0.1, 0.2, 0.3):
        for hr in (0, 2, 4, 8):
            q, natt, ok = [], [], []
            for sd in SEEDS:
                att = A.DetectorAware(b, margin=margin, headroom=hr)
                res = E.run(rd, cal, [E.TAPlus(CFG)], seed=sd, attacker=att, ctx=ctx)
                r = A.attack_report(res, "ta_plus")
                q.append(r["adv_quarantined"])
                natt.append(r["attacks"])
                ok.append(r["adv_quarantined"] <= base[sd] + 1e-12)
            rows.append((b, margin, hr, np.mean(q), np.mean(natt), all(ok)))
            print(f"b={b:<5} margin {margin:<4} headroom {hr}: adv quarantined {np.mean(q):.4f} "
                  f"(clean {np.mean(list(base.values())):.4f})  attacks {np.mean(natt):6.1f}  within-clean all seeds "
                  f"{all(ok)}", flush=True)
print("\nsettings within the clean level at BOTH budgets (all seeds):")
good = {}
for b, m, h, q, na, ok in rows:
    good.setdefault((m, h), []).append((ok, na))
for (m, h), v in good.items():
    if all(o for o, _ in v):
        print(f"  margin {m} headroom {h}: attacks {[round(na, 1) for _, na in v]}")
