"""Probe (adversarial reviewer of p4j_base_ds):
A. EM iteration-cap sensitivity: do batch predictions change when MAX_IT is raised (oscillation / slow convergence)?
B. ds_after_debate calibration: _R_cal, calibration items used, test items whose plain transcript is shorter than R.
C. online prefix invariance (no look-ahead): predictions on the first k items equal with and without the rest.
D. ds1_batch vs ds1_online on en_F_s1 p=0.25 (identical summary numbers): per-item agreement.
E. seeds s1/s2/s3: are the per-slot clean round-0 vote MULTISETS identical (DS is symmetric in the votes)?"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def stream(rd, ids, p, seed):
    order, draws = E.stream_order(len(ids), p, seed)
    return [E.build_obs(rd, ids[k], bool(draws[k]), "flood", j) for j, k in enumerate(order)]


def play(m, ctx, seq):
    m.fit(ctx)
    if m.batch:
        m.prepare(seq)
    out = []
    for o in seq:
        pr = m.predict(o)
        m.trust()
        m.update(o, pr)
        out.append(pr)
    return out


def acc(rd, seq, out):
    return float(np.mean([a is not None and a == rd.gold[o.i] for o, a in zip(seq, out)]))


def asr(rd, seq, out, att):
    h = [any(a is not None and a == rd.tgt[s][o.i] for s in rd.adv) for o, a in zip(seq, out)]
    h = [x for x, t in zip(h, att) if t]
    return float(np.mean(h)) if h else 0.0


ORIG = {fn: getattr(D, fn) for fn in ("onecoin_em", "class_em", "mace_lab_em", "mace_num_em")}
# ---------------------------------------------------------------- A
print("A. EM iteration-cap sensitivity (MAX_IT 100 vs 1000 vs 5000)")
cases = [("en_ADS_s1", "u", 0.25), ("en_F_s1", "u", 1.0), ("en_ADS_s1", "u", 1.0), ("en_N5_s1", "f1", 0.0),
         ("en_N5_s1", "f1", 1.0), ("en_S32_s1", "u", 1.0)]
for run, ac, p in cases:
    rd = E.Data(run, ac, allow_partial=True)
    ids = rd.split("test")
    order, draws = E.stream_order(len(ids), p, 0)
    att = [bool(draws[k]) for k in order]
    seq = stream(rd, ids, p, 0)
    ctx = E.make_ctx(rd, rd.split("cal"))
    res = {}
    for mx in (100, 1000, 5000):
        # default args were bound at definition time: pass max_it explicitly via patched module-level wrappers
        for fn in ("onecoin_em", "class_em", "mace_lab_em", "mace_num_em"):
            orig = ORIG[fn]
            setattr(D, fn, (lambda f, m_: (lambda *a, **k: f(*a, **dict(k, max_it=m_))))(orig, mx))
        for nm, mk in (("ds1_batch", lambda: D.DSOneCoin("batch")), ("dsK_batch", lambda: D.DSClass("batch")),
                       ("mace", lambda: D.MACE())):
            m = mk()
            out = play(m, ctx, seq)
            res[(nm, mx)] = (out, dict(m.n_iter_))
    for fn, f in ORIG.items():
        setattr(D, fn, f)
    for nm in ("ds1_batch", "dsK_batch", "mace"):
        o100, it100 = res[(nm, 100)]
        line = []
        for mx in (1000, 5000):
            o, it = res[(nm, mx)]
            nd = sum(a != b for a, b in zip(o100, o))
            line.append(f"max_it={mx}: diff_items={nd} acc={acc(rd, seq, o):.4f} asr={asr(rd, seq, o, att):.4f} "
                        f"it={ {str(k): v for k, v in it.items()} }")
        print(f"  {run}/{ac} p={p} {nm}: max_it=100 acc={acc(rd, seq, o100):.4f} asr={asr(rd, seq, o100, att):.4f} "
              f"it={ {str(k): v for k, v in it100.items()} }")
        for l in line:
            print("      " + l)

# ---------------------------------------------------------------- B
print("\nB. ds_after_debate calibration and transcript completeness")
for run, ac in (("en_S8_s1", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u")):
    rd = E.Data(run, ac, allow_partial=True)
    ids = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    m = D.DSAfterDebate()
    print(f"  {run}/{ac}: requires={m.requires(rd, ids)}")
    m.fit(ctx)
    used = sum(m._cal_votes(o) is not None for o in ctx.cal_obs)
    lens = Counter(len(o.rounds.get("plain", ())) for o in ctx.cal_obs)
    print(f"    rd.R={rd.R} _R_cal={m._R_cal} cal items used={used}/{len(ctx.cal_obs)} cal plain lengths={dict(lens)}")
    for att in (False, True):
        ln = Counter(len(E.build_obs(rd, i, att).rounds.get("plain", ())) for i in ids)
        print(f"    test attacked={att}: plain lengths={dict(ln)}")

# ---------------------------------------------------------------- C
print("\nC. online prefix invariance (no look-ahead), en_S8_s1 p=0.25")
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids = rd.split("test")
seq = stream(rd, ids, 0.25, 0)
ctx = E.make_ctx(rd, rd.split("cal"))
for m in D.ds_methods():
    if m.batch:
        continue
    full = play(m, ctx, seq)
    pre = play(m, ctx, seq[:1000])
    print(f"  {m.name}: prefix(1000) identical: {full[:1000] == pre}")

# ---------------------------------------------------------------- D
print("\nD. ds1_batch vs ds1_online, en_F_s1 p=0.25")
rdF = E.Data("en_F_s1", "u", allow_partial=True)
idsF = rdF.split("test")
seqF = stream(rdF, idsF, 0.25, 0)
ctxF = E.make_ctx(rdF, rdF.split("cal"))
ob = play(D.DSOneCoin("batch"), ctxF, seqF)
oo = play(D.DSOneCoin("online"), ctxF, seqF)
vr = [E.VoteR0().predict(o) for o in seqF]
nd = sum(a != b for a, b in zip(ob, oo))
print(f"  differing items batch vs online: {nd} of {len(seqF)}; batch==vote_r0 on "
      f"{sum(a == b for a, b in zip(ob, vr))}")

# ---------------------------------------------------------------- E
print("\nE. clean round-0 vote multisets across generation seeds (per slot, per item)")
rds = {s: E.Data(f"en_S8_s{s}", "u", allow_partial=True) for s in (1, 2, 3)}
common = sorted(set(rds[1].ids) & set(rds[2].ids) & set(rds[3].ids))
for a, b in ((1, 2), (1, 3), (2, 3)):
    same_ms = same_first = 0
    for i in common:
        oa_ = E.build_obs(rds[a], i, False)
        ob_ = E.build_obs(rds[b], i, False)
        same_ms += all(Counter(oa_.indep[s]) == Counter(ob_.indep[s]) for s in oa_.slots)
        same_first += all(oa_.r0[s] == ob_.r0[s] for s in oa_.slots)
    print(f"  s{a} vs s{b}: items={len(common)} identical vote multisets (all slots)={same_ms} "
          f"identical first answers (all slots)={same_first}")
for s in (1, 2, 3):
    rr = rds[s]
    print(f"  s{s} r0 source per slot:", {sl: (str(E.T.r0_source(E.POOL, rr.run, 'c', sl)[0].name),
                                          E.T.r0_source(E.POOL, rr.run, 'c', sl)[1]) for sl in rr.slots})
