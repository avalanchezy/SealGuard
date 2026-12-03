"""Probe (reviewer): en_N5_s1 f2c (two compromised slots) -- attack_report's adv_quarantined vs the engine's
Result.summary() adv_quarantined (same name, different definition), and paired vs module excess ASR."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"), CFG)
seq = A.seq_for(rd, ids, 0)
clean = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], p=0.0, seed=0, ctx=ctx)
S = A.standard_schedules(rd, seq, 0)
for name in ("bern_0.25", "farm_half", "nli_only", "rushing_0.1", "self_disagree_0.1"):
    res = E.run(rd, ids, [E.TA(), E.TAPlus(CFG)], seed=0, schedule=S[name], ctx=ctx)
    s = res.summary(per_task=False)
    for m in ("ta", "ta_plus"):
        r = A.attack_report(res, m)
        paired = res.hit(m)[res.attacked].mean() - clean.hit(m)[res.attacked].mean()
        print(f"  {name:18s} {m:8s} attack_report adv_quarantined {r['adv_quarantined']:.4f}  summary "
              f"adv_quarantined {s['adv_quarantined_' + m]:.4f}   excess module {r['excess_asr']:.3f} paired "
              f"{paired:.3f}")
