"""Adversarial probe of p4j_attacks: DetectorAware deep-copy cost against the suite's online methods that expose
trust (en_S8_s1 test, seed 0, budget 1 so every step simulates)."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_base_ds as DS  # noqa: E402
import p4j_base_vote as V  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"), CFG)
for fac in (lambda: E.TAPlus(CFG), V.Hedge, V.EigenTrust, V.Krum, V.TrimmedVote, V.BetaForget,
            lambda: DS.DSOneCoin("online")):
    m = fac()
    att = A.DetectorAware(1.0)
    t = time.perf_counter()
    try:
        res = E.run(rd, ids, [m], seed=0, attacker=att, ctx=ctx)
        dt = time.perf_counter() - t
        r = A.attack_report(res, m.name)
        print(f"  {m.name:14s} stream {dt:6.1f}s  sims {att.n_sims}  sim time {att.sim_seconds:6.1f}s  attacks {r['attacks']}"
              f"  fallback {att.n_fallback}  acc {r['acc']:.4f}")
    except Exception as e:  # noqa: BLE001
        print(f"  {m.name:14s} FAILED {type(e).__name__}: {e}")
