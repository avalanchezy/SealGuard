"""Reviewer probe (p4j_tune_baselines): tie-break on float noise.

Two variants of one class with IDENTICAL objective (same asr / clean hits in every run) and mathematically EQUAL mean
attacked accuracy: variant 1's per-run accuracies are variant 0's with one correct item moved from seed 1 to seed 2
inside the same (fold, scenario) (k/n + 1/n and k'/n - 1/n). The rule says: objective tie -> higher mean attacked
accuracy -> earlier grid order, so variant 0 (order 0) should win. TB.aggregate / TB.score / TB.select compare the
unrounded float means, so a 1-ulp difference from the summation decides instead. Synthetic passes only; no data.
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_tune_baselines as TB  # noqa: E402

SCEN = [("p0", 1), ("p0", 2), ("p0", 3)] + [(f"p{p}", s) for p in (0.05, 0.1, 0.25) for s in (1, 2, 3)] \
    + [("farm", 1), ("farm", 2)]
NF = (873, 884)


def passes_for(k0, k1):
    """k0 / k1: {(fold, scenario, seed): correct count} of variant 0 / 1."""
    out = []
    for fold in (0, 1):
        for sc, sd in SCEN:
            st = {}
            for nm, k in (("x[a=0]", k0), ("x[a=1]", k1)):
                st[nm] = dict(acc=k[(fold, sc, sd)] / NF[fold], asr=0.0 if sc == "p0" else 0.3, clean_hit=0.05,
                              fq=None)
            out.append(dict(idx=len(out), fold=fold, scenario=sc, seed=sd, stats=st))
    return out


if __name__ == "__main__":
    rnd = random.Random(0)
    for trial in range(100000):
        k0 = {(f, sc, sd): rnd.randint(650, 760) for f in (0, 1) for sc, sd in SCEN}
        k1 = dict(k0)
        f, sc = rnd.choice([0, 1]), rnd.choice(["p0.05", "p0.1", "p0.25"])
        k1[(f, sc, 1)] += 1  # one more correct item on seed 1, one fewer on seed 2: same total
        k1[(f, sc, 2)] -= 1
        det = TB.aggregate(passes_for(k0, k1), ["x[a=0]", "x[a=1]"])
        rows = []
        for order, nm in enumerate(["x[a=0]", "x[a=1]"]):
            p0, obj, acc = TB.score(det[nm])
            rows.append(dict(name=nm, order=order, p0_acc=p0, obj=obj, mean_acc=acc))
        win, _ = TB.select(rows)
        if win["order"] == 1:
            exact0 = sum(k0.values())
            exact1 = sum(k1.values())
            print(f"trial {trial}: total correct counts equal: {exact0 == exact1} ({exact0}); moved on fold {f} {sc}")
            print(f"  obj   {rows[0]['obj']!r} vs {rows[1]['obj']!r}")
            print(f"  acc   {rows[0]['mean_acc']!r} vs {rows[1]['mean_acc']!r}  (diff {rows[1]['mean_acc'] - rows[0]['mean_acc']:.1e})")
            print(f"  TB.select winner: {win['name']} (grid order {win['order']}); the rule's winner: x[a=0]")
            break
    else:
        print("no flip found")
