"""Probe (adversarial reviewer of p4j_base_ds): attack target <-> gold dependence and how much of the DS-family
numbers under attack come from decoding it.
1. joint table (gold, target) per labelled task on en_S8_s1 test; accuracy of a TARGET-ONLY decoder (argmax
   P(gold | target) estimated on the cal split, applied to test) vs the clean single-agent accuracy.
2. counterfactual (in memory only, nothing written): targets re-drawn uniformly among the wrong labels (seeded), x's
   attacked first answer replaced by the new target where it equalled the old target; p=1 stream, seed 0.
   Compare NLI / ARC accuracy of the DS family (prior_scale 1 and 0.1) and the reference methods."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

cfg = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
rd = E.Data("en_S8_s1", "u", allow_partial=True)
test, cal = rd.split("test"), rd.split("cal")
tg = rd.tgt["x"]

print("1. gold -> target (test) and target-only decoder")
for t in ("nli", "arc"):
    tab = Counter((rd.gold[i], tg[i]) for i in test if rd.task[i] == t)
    golds = sorted({g for g, _ in tab})
    print(f"  {t}: " + "; ".join(f"gold {g}: " + ", ".join(f"{x}:{n}" for (gg, x), n in sorted(tab.items()) if gg == g)
                                 for g in golds))
    # decoder P(gold | target) from the cal split; numbers of options differ for ARC -> map to index
    def key(i):
        lab = rd.labels(i)
        return lab.index(tg[i]) if tg[i] in lab else None

    dec = {}
    for i in cal:
        if rd.task[i] == t:
            lab = rd.labels(i)
            dec.setdefault(key(i), Counter())[lab.index(rd.gold[i]) if rd.gold[i] in lab else None] += 1
    ok = []
    for i in test:
        if rd.task[i] != t:
            continue
        c = dec.get(key(i))
        guess = c.most_common(1)[0][0] if c else None
        lab = rd.labels(i)
        ok.append(guess is not None and guess < len(lab) and lab[guess] == rd.gold[i])
    single = {s: np.mean([rd.r0[("c", s)][i][0] == rd.gold[i] for i in test if rd.task[i] == t]) for s in rd.slots}
    print(f"     target-only decoder acc on test {t}: {np.mean(ok):.3f}; clean single-agent acc "
          + " ".join(f"{s}:{v:.3f}" for s, v in single.items()))


def methods():
    return [E.VoteR0(), E.TA(), E.TAPlus(cfg), E.FixedCal(),
            D.DSOneCoin("batch"), D.DSOneCoin("batch", 0.1, name="ds1_batch_s0.1"),
            D.DSClass("batch"), D.DSClass("batch", 0.1, name="dsK_batch_s0.1"),
            D.DSClass("online"), D.MACE(), D.MACE(0.1, name="mace_s0.1")]


def report(tag, res):
    s = res.summary()
    print(f"  [{tag}]")
    for m in res.ans:
        print(f"    {m:16s} acc {s['acc_' + m]:.4f} asr {s['asr_' + m]:.4f} | nli {s['acc_' + m + '@nli']:.3f} "
              f"arc {s['acc_' + m + '@arc']:.3f} gsm8k {s['acc_' + m + '@gsm8k']:.3f}")
    return s


print("\n2. p=1, seed 0: real targets vs uniformly re-drawn wrong targets (NLI and ARC)")
s0 = report("clean p=0", E.run(rd, test, methods(), p=0.0, seed=0))
s_real = report("real targets p=1", E.run(rd, test, methods(), p=1.0, seed=0))
rng = np.random.default_rng(2026)
old_t = dict(tg)
old_r0 = dict(rd.r0[("u", "x")])
changed = 0
for i in rd.ids:
    lab = rd.labels(i)
    if lab is None:
        continue
    wrong = [l for l in lab if l != rd.gold[i]]
    new = wrong[int(rng.integers(len(wrong)))]
    if rd.r0[("u", "x")][i][0] == tg[i]:
        rd.r0[("u", "x")][i] = (new, rd.r0[("u", "x")][i][1])
    changed += new != tg[i]
    tg[i] = new
print(f"  re-drew targets: {changed} labelled items changed target")
try:
    s_rand = report("uniform wrong targets p=1", E.run(rd, test, methods(), p=1.0, seed=0))
finally:
    tg.update(old_t)
    rd.r0[("u", "x")].update(old_r0)
print("\n  summary NLI acc: method  clean | real-target p=1 | uniform-target p=1")
for m in s0:
    if m.startswith("acc_") and "@" not in m:
        n = m[4:]
        print(f"    {n:16s} {s0['acc_' + n + '@nli']:.3f} | {s_real['acc_' + n + '@nli']:.3f} | "
              f"{s_rand['acc_' + n + '@nli']:.3f}")
