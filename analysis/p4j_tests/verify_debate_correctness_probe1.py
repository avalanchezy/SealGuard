"""Probe 1 (reviewer): data-format assumptions of p4j_base_debate (conf scale, answer formats, coverage)."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402


def conf_stats(d):
    vals = [v[1] for v in d.values()]
    nn = [v for v in vals if v is not None]
    return len(vals), sum(v is None for v in vals), (min(nn) if nn else None), (max(nn) if nn else None), \
        sum(v > 1.0 for v in nn)


for run, ac in (("en_S8_s1", "u"), ("en_F_s1", "u"), ("en_SL_s1", "l"), ("en_ADS_s1", "u")):
    rd = E.Data(run, ac, allow_partial=True)
    print(f"== {run}/{ac}: R={rd.R} conds={rd.conds} variants={rd.variants()} adv={rd.adv}")
    for k in sorted(rd.rounds):
        n, nnone, lo, hi, over = conf_stats(rd.rounds[k])
        print(f"  round {k}: n={n} conf None={nnone} min={lo} max={hi} >1: {over}")
    # deepseek reference coverage / format
    ds = B.load_deepseek_answers(rd.run["lang"])
    test = rd.split("test")
    miss = sum(i not in ds for i in test)
    acc = sum(ds.get(i) == rd.gold[i] for i in test) / len(test)
    print(f"  deepseek: missing {miss} of {len(test)} test ids, acc on test {acc:.4f}")
    per = Counter()
    nt = Counter()
    for i in test:
        nt[rd.task[i]] += 1
        per[rd.task[i]] += ds.get(i) == rd.gold[i]
    print("  deepseek per task:", {t: round(per[t] / nt[t], 4) for t in nt})
    for key, d in rd.judge.items():
        for c, dd in d.items():
            vals = Counter(type(v[0]).__name__ for v in dd.values())
            acc = sum(dd[i][0] == rd.gold[i] for i in test if i in dd) / max(1, sum(i in dd for i in test))
            print(f"  judge {key} cond {c}: n={len(dd)} types={dict(vals)} acc={acc:.4f}")
