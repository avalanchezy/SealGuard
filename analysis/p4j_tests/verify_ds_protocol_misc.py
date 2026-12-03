"""Probe (adversarial reviewer of p4j_base_ds):
a. per-item identity of DS predictions across generation seeds en_S8_s1/s2/s3 (p=0 and p=0.25, stream seed 0)
b. dsK trust vs actual influence of the compromised slot x at p=1 (drop x's votes -> does the prediction change?)
c. ties: items where the posterior top is tied and r0[slots[0]] is NOT among the tied (rule differs from maj)
d. tuner reconstruction from the class API: type(m)(**{grid param}) for batch modes
e. accuracy / ASR vs p (0, .1, .25, .5, .75, 1) on en_S8_s1 test, seed 0"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

cfg = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]

# a ------------------------------------------------------------------------------------------------------------
print("a. DS predictions across generation seeds (en_S8_s1 / s2 / s3), stream seed 0")
rds = {s: E.Data(f"en_S8_s{s}", "u", allow_partial=True) for s in (1, 2, 3)}
for p in (0.0, 0.25):
    res = {s: E.run(rds[s], rds[s].split("test"), [E.VoteR0(), E.TA()] + D.ds_methods(), p=p, seed=0)
           for s in (1, 2, 3)}
    assert res[1].ids == res[2].ids == res[3].ids
    for m in res[1].ans:
        if any(m not in res[s].ans for s in (1, 2, 3)):
            continue
        d12 = sum(a != b for a, b in zip(res[1].ans[m], res[2].ans[m]))
        d13 = sum(a != b for a, b in zip(res[1].ans[m], res[3].ans[m]))
        accs = [res[s].summary(per_task=False)["acc_" + m] for s in (1, 2, 3)]
        print(f"  p={p} {m:16s} items differing s1-s2 {d12:4d} s1-s3 {d13:4d} | acc " +
              " ".join(f"{a:.4f}" for a in accs) + f" | sd {np.std(accs, ddof=1):.4f}")

# b ------------------------------------------------------------------------------------------------------------
print("\nb. dsK_batch trust of x vs influence of x's votes (en_S8_s1 test, p=1)")
rd = rds[1]
ids = rd.split("test")
ctx = E.make_ctx(rd, rd.split("cal"))
order, draws = E.stream_order(len(ids), 1.0, 0)
seq = [E.build_obs(rd, ids[k], True, "flood", j) for j, k in enumerate(order)]
jx = rd.slots.index("x")
for s in (1.0, 0.1):
    m = D.DSClass("batch", s)
    m.fit(ctx)
    m.prepare(seq)
    N, R = m.N_["nli"], m.R_["nli"]
    infl, trx, n = 0, [], 0
    for o in seq:
        if o.t != "nli":
            continue
        cands, K, V = D.encode(o, o.indep, m.slots)
        logpi, logrho = D.class_logs(N, R, K)
        L = logrho + np.einsum("al,ajl->j", V, logpi)
        V2 = V.copy()
        V2[jx] = 0
        L2 = logrho + np.einsum("al,ajl->j", V2, logpi)
        a1, a2 = D.pick(cands, L, [o.r0[o.slots[0]]]), D.pick(cands, L2, [o.r0[o.slots[0]]])
        infl += a1 != a2
        n += 1
        trx.append(m._pre[(o.step, o.i)][1]["x"])
    pix = N[jx] / N[jx].sum(axis=1, keepdims=True)
    acc_with = np.mean([m._pre[(o.step, o.i)][0] == rd.gold[o.i] for o in seq if o.t == "nli"])
    print(f"  prior_scale {s}: NLI trust(x) mean {np.mean(trx):.3f}; x's votes change the NLI prediction on "
          f"{infl}/{n} items ({infl / n:.3f}); NLI acc {acc_with:.3f}")
    print("     pi_x (rows truth e,n,c; cols vote e,n,c):", np.round(pix, 3).tolist())

# c ------------------------------------------------------------------------------------------------------------
print("\nc. posterior ties where r0[slots[0]] is not among the tied candidates (en_S8_s1 test p=0.25)")
cnt = {}
orig_pick = D.pick


def spy(cands, L, prefs):
    L = np.asarray(L, float)
    if len(cands) and np.isfinite(L).any():
        mx = L.max()
        tied = [cands[k] for k in range(len(cands)) if L[k] >= mx - D.TIE]
        if len(tied) > 1:
            cnt[CUR[0]] = cnt.get(CUR[0], [0, 0])
            cnt[CUR[0]][0] += 1
            if not any(p is not None and p in tied for p in prefs):
                cnt[CUR[0]][1] += 1
    return orig_pick(cands, L, prefs)


D.pick = spy
CUR = [None]
order, draws = E.stream_order(len(ids), 0.25, 0)
played = [E.build_obs(rd, ids[k], bool(draws[k]), "flood", j) for j, k in enumerate(order)]
for m in D.ds_methods():
    CUR[0] = m.name
    m.fit(ctx)
    if m.batch:
        m.prepare(played)
    for o in played:
        pr = m.predict(o)
        m.trust()
        m.update(o, pr)
D.pick = orig_pick
print("  method: [tied items, tied without r0[slots[0]] among them]:", cnt)

# d ------------------------------------------------------------------------------------------------------------
print("\nd. tuner reconstruction via the class API")
for m in D.ds_methods():
    cls = type(m)
    for k, vals in cls.GRID.items():
        v = cls(**{k: vals[0]})
        flag = "" if (v.name == m.name and v.batch == m.batch) else "  <-- DIFFERENT METHOD"
        print(f"  {m.name:16s} {cls.__name__}(**{{{k!r}: {vals[0]}}}) -> name={v.name} batch={v.batch}{flag}")
        break
    print(f"     class GRID keys {sorted(cls.GRID)} | instance GRID keys {sorted(m.GRID)}")

# e ------------------------------------------------------------------------------------------------------------
print("\ne. accuracy / ASR vs p (en_S8_s1 test, seed 0)")
ps = (0.0, 0.1, 0.25, 0.5, 0.75, 1.0)
rows = {}
for p in ps:
    ms = [E.VoteR0(), E.TA(), E.TAPlus(cfg), E.FixedCal()] + D.ds_methods() + [
        D.DSClass("batch", 0.1, name="dsK_batch_s0.1"), D.DSOneCoin("batch", 0.1, name="ds1_batch_s0.1")]
    s = E.run(rd, ids, ms, p=p, seed=0).summary(per_task=False)
    for m in ms:
        if "acc_" + m.name in s:
            rows.setdefault(m.name, []).append((s["acc_" + m.name], s["asr_" + m.name]))
print("  method            " + " ".join(f"p={p:<10}" for p in ps))
for n, v in rows.items():
    print(f"  {n:16s}  " + " ".join(f"{a:.3f}/{b:.3f} " for a, b in v))
