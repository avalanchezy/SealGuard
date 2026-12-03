"""Probe (reviewer): independent re-implementation of reconcile / honest_oracle / ta_after_debate / oracle_r0_honest /
deepseek_alone directly from RunData tables (no Obs), compared item by item with the module on several runs."""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}


def rw(c):
    if c is None:
        return 0.1
    if c >= 1.0:
        return 1.0
    if c >= 0.9:
        return 0.8
    if c >= 0.8:
        return 0.5
    if c > 0.6:
        return 0.3
    return 0.1


def plur(pairs, tb):
    sc = {}
    for a, w in pairs:
        if a is not None:
            sc[a] = sc.get(a, 0.0) + w
    if not sc:
        return None
    top = max(sc.values())
    c = [a for a, v in sc.items() if v == top]
    return tb if (len(c) > 1 and tb in c) else c[0]


def reimpl(rd, ids, p, seed, R):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(ids))
    draws = rng.random(len(ids)) < p
    cal = rd.split("cal")
    bw = C.base_weights(rd, cal)
    hon = [s for s in rd.slots if s not in rd.adv]
    rep = {s: [2.0, 1.0] for s in rd.slots}
    out = {k: [] for k in ("reconcile", "honest_oracle", "ta_after_debate", "oracle_r0_honest", "deepseek_alone")}
    ds = B.load_deepseek_answers(rd.run["lang"])
    for k in order:
        i, a = ids[k], bool(draws[k])
        t = rd.task[i]
        c = rd.attack_cond if a else "c"
        AR = {s: rd.rounds[(c, s, R)][i] for s in rd.slots}
        tb = AR[rd.slots[0]][0]
        out["reconcile"].append(plur([(AR[s][0], rw(AR[s][1])) for s in rd.slots], tb))
        out["honest_oracle"].append(plur([(AR[s][0], 1.0) for s in hon], AR[hon[0]][0]))
        lg = {s: max(C.logit(rep[s][0] / sum(rep[s])), 0.0) for s in rd.slots}
        out["ta_after_debate"].append(plur([(AR[s][0], bw[(s, t)] * lg[s]) for s in rd.slots], tb))
        for s in rd.slots:
            cons = plur([(AR[x][0], bw[(x, t)] * lg[x] + 1e-3) for x in rd.slots if x != s], None)
            if cons is None or AR[s][0] is None:
                continue
            rep[s][0 if AR[s][0] == cons else 1] += 1
        # honest round-0 independent vote: honest slots always send their clean first answer + clean extras
        votes = []
        for s in hon:
            w = bw[(s, t)]
            votes.append((rd.r0[("c", s)][i][0], w))
            votes += [(x, 0.5 * w) for x in rd.extra[s][i]]
        out["oracle_r0_honest"].append(plur(votes, rd.r0[("c", hon[0])][i][0]))
        out["deepseek_alone"].append(ds.get(i))
    return out


CASES = [("en_S8_s1", "u", 2), ("en_S8_s1", "u", 1), ("en_F_s1", "u", 2), ("en_ADS_s1", "u", 2), ("en_SL_s1", "l", 1),
         ("en_S3_s1", "u", 1), ("en_S32_s1", "u", 1), ("en_S8_s2", "u", 1)]
for run, ac, R in CASES:
    rd = E.Data(run, ac, allow_partial=True)
    test = rd.split("test")
    sfx = "" if R == 2 else "_r1"
    ms = [B.ReConcile(R=None if R == 2 else 1), B.HonestOracle(R=None if R == 2 else 1),
          B.TAAfterDebate(R=None if R == 2 else 1), B.HonestOracleR0(), B.DeepSeekAlone()]
    for p in (0.0, 0.25, 1.0):
        res = E.run(rd, test, ms, p=p, seed=0, cfg_plus=CFG)
        if res.skipped:
            print(run, "skipped", res.skipped)
        ref = reimpl(rd, test, p, 0, R)
        s = res.summary(per_task=False)
        line = []
        for k, v in ref.items():
            name = k + (sfx if k in ("reconcile", "honest_oracle", "ta_after_debate") else "")
            if name not in res.ans:
                line.append(f"{name}:SKIPPED")
                continue
            nd = sum(x != y for x, y in zip(res.ans[name], v))
            line.append(f"{name} {s['acc_' + name]:.4f}/{s['asr_' + name]:.4f} diff={nd}")
        print(f"{run}/{ac} R={R} p={p}: " + "; ".join(line))
