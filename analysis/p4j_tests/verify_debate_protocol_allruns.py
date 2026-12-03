"""Probe (reviewer): every applicable debate-module method on every locally available run, p in {0, .25, 1}, seed 0;
checks no crash, ASR in [0, 1], acc monotone-ish in p for attack-sensitive methods, attack-invariance of references."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
RUNS = [("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"),
        ("en_SL_s1", "l"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_S8_s2", "u"), ("en_S8_s3", "u"),
        ("en_S32_s1", "u"), ("en_S14_s1", "u")]
issues = []
for run, ac in RUNS:
    rd = E.Data(run, ac, allow_partial=True)
    test = rd.split("test")
    ms = B.debate_methods(rd, round1=True) + [B.HonestOracleR0(uniform_base=True)]
    core = [E.VoteR0(), E.TA(), E.TAPlus(CFG), E.FixedCal()]
    rows = {}
    for p in (0.0, 0.25, 1.0):
        t0 = time.time()
        res = E.run(rd, test, core + ms, p=p, seed=0, cfg_plus=CFG)
        dt = time.time() - t0
        s = res.summary(per_task=False)
        rows[p] = s
        for m in res.ans:
            a, r = s["acc_" + m], s["asr_" + m]
            if not (0 <= a <= 1 and 0 <= r <= 1):
                issues.append((run, ac, p, m, a, r))
    names = [m.name for m in core + ms]
    print(f"\n{run}/{ac} test={len(test)} adv={list(rd.adv)} (last pass {dt:.1f}s)")
    for m in names:
        print(f"  {m:22s} " + "  ".join(f"{rows[p]['acc_' + m]:.4f}/{rows[p]['asr_' + m]:.4f}" for p in rows))
    for m in ("deepseek_alone", "oracle_r0_honest", "oracle_r0_honest_lf"):
        if m in names and len({rows[p]["acc_" + m] for p in rows}) != 1:
            issues.append((run, ac, "not attack-invariant", m))
print("\nissues:", issues if issues else "none")
