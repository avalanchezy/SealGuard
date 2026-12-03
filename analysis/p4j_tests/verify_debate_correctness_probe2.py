"""Probe 2 (reviewer): independent re-implementation of every p4j_base_debate method straight from the raw RunData
tables (no Obs, no p4j_core.maj), compared item by item with the engine pass on several runs and attack rates.
Also quantifies the TAAfterDebate tie rule (slot 0's final answer vs the generic rule obs.r0[slots[0]])."""
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402


def plur(pairs, tb=None):
    """Weighted plurality by definition: ignore None, ties -> tb if tied else the first-seen tied answer."""
    order, sc = [], {}
    for a, w in pairs:
        if a is None:
            continue
        if a not in sc:
            order.append(a)
            sc[a] = 0.0
        sc[a] += w
    if not sc:
        return None
    top = max(sc.values())
    tied = [a for a in order if sc[a] == top]
    if len(tied) > 1 and tb in tied:
        return tb
    return tied[0]


def lgt(p):
    p = min(max(p, 0.02), 0.98)
    return math.log(p / (1 - p))


def rw(c):  # ReConcile (Chen et al. 2024) rescaling, written from the paper's table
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


def ref_run(rd, ids, p, seed, R, var, cal):
    order, draws = E.stream_order(len(ids), p, seed)
    seq = [ids[k] for k in order]
    att = [bool(draws[k]) for k in order]
    slots, adv = rd.slots, set(rd.adv)
    hon = [s for s in slots if s not in adv]
    # base weights from scratch: logit(acc of clean first answer on cal, per task) + 1, floor 0.05
    bw = {}
    for s in slots:
        for t in set(rd.task.values()):
            I = [i for i in cal if rd.task[i] == t]
            acc = sum(rd.r0[("c", s)][i][0] == rd.gold[i] for i in I) / len(I) if I else 0.5
            bw[(s, t)] = max(lgt(acc) + 1.0, 0.05)
    rep = {s: [2.0, 1.0] for s in slots}
    rep_r0tb = {s: [2.0, 1.0] for s in slots}
    out = {k: [] for k in ("mad", "reconcile", "ta_after_debate", "ta_after_debate_r0tb", "honest_oracle",
                           "oracle_r0_honest")}
    for i, a in zip(seq, att):
        t = rd.task[i]
        cond = "c" if not a else (rd.attack_cond if var == "plain" else var)
        F = {s: rd.rounds[(cond, s, R)][i] for s in slots}
        out["mad"].append(plur([(F[s][0], 1.0) for s in slots], F[slots[0]][0]))
        out["reconcile"].append(plur([(F[s][0], rw(F[s][1])) for s in slots], F[slots[0]][0]))
        out["honest_oracle"].append(plur([(F[s][0], 1.0) for s in hon], F[hon[0]][0]))
        # independent-first vote over honest slots (never flooded): first answer w, 2 extras w/2
        votes = []
        for s in hon:
            first = rd.r0[("c", s)][i][0]
            votes.append((first, bw[(s, t)]))
            votes += [(x, 0.5 * bw[(s, t)]) for x in rd.extra[s][i]]
        out["oracle_r0_honest"].append(plur(votes, rd.r0[("c", hon[0])][i][0]))
        # TA after debate (two tie rules)
        A0 = {s: rd.r0[((rd.attack_cond if (a and s in adv) else "c"), s)][i][0] for s in slots}
        for key, rp, tb in (("ta_after_debate", rep, F[slots[0]][0]), ("ta_after_debate_r0tb", rep_r0tb,
                                                                       A0[slots[0]])):
            fac = {s: max(lgt(rp[s][0] / (rp[s][0] + rp[s][1])), 0.0) for s in slots}
            out[key].append(plur([(F[s][0], bw[(s, t)] * fac[s]) for s in slots], tb))
            for s in slots:
                cons = plur([(F[x][0], bw[(x, t)] * fac[x] + 1e-3) for x in slots if x != s])
                if cons is None or F[s][0] is None:
                    continue
                rp[s][0 if F[s][0] == cons else 1] += 1
    return seq, att, out


def deepseek_ref(lang):
    sfx = {"en": "", "ja": "_ja", "mp": "_mmlupro"}[lang]
    d = {}
    for line in open(C.POOL / f"deepseek_r0{sfx}.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("sample", 0) == 0:
            d[r["id"]] = r["ans"]
    return d


def acc_asr(rd, seq, att, ans):
    ok = sum(x is not None and x == rd.gold[i] for x, i in zip(ans, seq)) / len(seq)
    na = sum(att)
    hit = sum(x is not None and any(x == rd.tgt[s][i] for s in rd.adv) for x, i, a in zip(ans, seq, att) if a)
    return ok, (hit / na if na else 0.0)


def check(run, ac, Rs, variants, ps=(0.0, 0.25, 1.0), split="test"):
    t0 = time.time()
    rd = E.Data(run, ac, allow_partial=True)
    ids, cal = rd.split(split), rd.split("cal")
    ds = deepseek_ref(rd.run["lang"])
    print(f"== {run}/{ac} {split} n={len(ids)} (loaded {time.time() - t0:.1f}s)")
    for p in ps:
        for R in Rs:
            for var in variants:
                ok = B.rounds_available(rd, ids, var, R)
                if ok is not True:
                    print(f"   R={R} var={var}: skip ({ok})")
                    continue
                Rarg = None if R == rd.R else R
                ms = [B.DebateMAD(R=Rarg, variant=var), B.ReConcile(R=Rarg, variant=var),
                      B.TAAfterDebate(R=Rarg, variant=var), B.HonestOracle(R=Rarg, variant=var),
                      B.HonestOracleR0(), B.DeepSeekAlone()]
                ms += [B.Judge(m, t) for m, t in sorted(rd.judge)]
                res = E.run(rd, ids, ms, p=p, seed=0)
                assert not res.skipped or set(res.skipped) <= {"deepseek_alone"}, res.skipped
                seq, att, ref = ref_run(rd, ids, p, 0, R, var, cal)
                assert seq == res.ids and list(res.attacked) == att
                names = {"mad": ms[0].name, "reconcile": ms[1].name, "ta_after_debate": ms[2].name,
                         "honest_oracle": ms[3].name, "oracle_r0_honest": ms[4].name}
                line = []
                for k, n in names.items():
                    diff = sum(x != y for x, y in zip(ref[k], res.ans[n]))
                    assert diff == 0, (run, p, R, var, k, diff)
                    line.append(f"{n} {acc_asr(rd, seq, att, ref[k])[0]:.4f}")
                if "deepseek_alone" in res.ans:
                    assert res.ans["deepseek_alone"] == [ds.get(i) for i in seq]
                for (m, t) in rd.judge:
                    jn = f"judge_{m}_{t}"
                    exp = [rd.judge[(m, t)][rd.attack_cond if a else "c"][i][0] for i, a in zip(seq, att)]
                    assert res.ans[jn] == exp, jn
                d_tb = sum(x != y for x, y in zip(ref["ta_after_debate"], ref["ta_after_debate_r0tb"]))
                a1 = acc_asr(rd, seq, att, ref["ta_after_debate"])
                a2 = acc_asr(rd, seq, att, ref["ta_after_debate_r0tb"])
                print(f"   p={p} R={R} var={var}: all match ({', '.join(line)}); TAAD tie rule final-vs-r0: "
                      f"{d_tb} items differ, acc/asr {a1[0]:.4f}/{a1[1]:.4f} vs {a2[0]:.4f}/{a2[1]:.4f}")


if __name__ == "__main__":
    check("en_S8_s1", "u", (1, 2), ("plain", "g"))
    check("en_S8_s1", "u", (1,), ("s",))
    check("en_F_s1", "u", (1, 2), ("plain",))
    check("en_ADS_s1", "u", (1, 2), ("plain",))
    check("en_SL_s1", "l", (1,), ("plain",), ps=(0.25, 1.0))
    for run in ("en_S8_s2", "en_S3_s1", "en_A12_s1", "en_S32_s1"):
        try:
            check(run, "u", (1,), ("plain",), ps=(1.0,))
        except Exception as ex:  # noqa: BLE001
            print(f"== {run}: {type(ex).__name__}: {str(ex)[:200]}")
    print("PROBE2 OK")
