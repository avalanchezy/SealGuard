"""Reviewer probe (p4j_tune_baselines, stage attackers): wall time of single DetectorAware streams on a FULL EN-S8 cal
fold (fold 0, seed 1) against the heavier defences, at a few (budget, margin, headroom) points of the tuning grid,
plus the number of simulations per stream. Used to check the runtime estimate of the attackers stage (13 defences x
576 streams). Read-only: writes nothing.
argv: optional defence names (default: a fixed list).
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

POINTS = [(1.0, 0.0, 8), (1.0, 0.3, 0), (0.1, 0.0, 4), (0.02, 0.3, 8)]

if __name__ == "__main__":
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    specs = TB.default_specs()
    specs.update(TB.reference_specs(v3))
    names = sys.argv[1:] or ["eigentrust", "krum", "dsK_online", "ta_plus", "hedge", "ds_after_debate",
                             "ta_after_debate"]
    (ev, est), _ = A.cal_folds(rd)
    ctx = E.make_ctx(rd, est, v3)
    entries = dict(specs)
    entries["eigentrust[alpha=0.1]"] = dict(module="p4j_base_vote", **{"class": "EigenTrust"}, params=dict(alpha=0.1))
    entries["krum[W=500]"] = dict(module="p4j_base_vote", **{"class": "Krum"},
                                  params=dict(W=500, warm_start=True, tie="random", tie_seed=0))
    for nm in names:
        entry = entries[nm]
        tot = 0.0
        out = []
        for b, mg, h in POINTS:
            m = TB.instantiate(entry)
            att = A.DetectorAware(b, thr=0.5, margin=mg, headroom=h)
            t = time.perf_counter()
            res = E.run(rd, ev, [m], seed=1, attacker=att, cal_ids=est, ctx=ctx)
            dt = time.perf_counter() - t
            tot += dt
            out.append(f"b{b:g} m{mg:g} h{h}: {dt:5.2f}s sims {att.n_sims} attacks {int(res.attacked.sum())}")
        print(f"{nm:24s} " + " | ".join(out), flush=True)
