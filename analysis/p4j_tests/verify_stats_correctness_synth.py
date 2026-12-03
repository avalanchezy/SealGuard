"""Adversarial probes of analysis/p4j_stats.py (synthetic, hand-computed). Plain script, ASCII output."""
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import stats as sps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

FAIL = []


def check(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  :: " + str(info)))
    if not cond:
        FAIL.append(name)


def fake_result(seq, task, gold, tgt, attacked, ans, trust=None, seed=0, p=0.25, slots=("h0", "h1", "x"),
                adv=("x",)):
    rd = SimpleNamespace(name="fake", attack_cond="u", slots=list(slots), adv={s: {"target": "t1"} for s in adv},
                         task=dict(zip(seq, task)), gold=dict(zip(seq, gold)),
                         tgt={s: dict(zip(seq, tgt[s] if isinstance(tgt, dict) else tgt)) for s in adv})
    r = E.Result(rd, list(seq), attacked, p, seed, "")
    r.ans = {m: list(v) for m, v in ans.items()}
    r.trust = {m: np.asarray(v, dtype=float) for m, v in (trust or {}).items()}
    return r


# ------------------------------------------------------------------ 1. Theorem 1 bound vs exact binomial tail
# TrustAnchor: Beta(2,1) prior, factor max(logit(a/(a+b)),0) > 0 iff 2+A > 1+D, A ~ Bin(t, qbar)
def exact_pos(t, qbar):
    # P(A > (t-1)/2) = P(A >= floor((t-1)/2)+1)
    k = math.floor((t - 1) / 2) + 1
    return float(sps.binom.sf(k - 1, t, qbar))


worst = 0.0
for t in (1, 2, 3, 5, 10, 50, 200, 1000, 3846):
    for p in np.linspace(0, 1, 41):
        for qh, q0 in ((0.8, 0.2), (0.7955, 0.214), (0.6, 0.4), (0.9, 0.05), (0.55, 0.3)):
            qbar = (1 - p) * qh + p * q0
            ex = exact_pos(t, qbar)
            b = S.thm1_bound(t, p, qh, q0)
            worst = max(worst, ex - b)
check("thm1_bound >= exact P(TA factor > 0) on a 9x41x5 grid", worst <= 1e-12, worst)

# direct simulation of the engine's TA reputation update rule (logit with clipping) on i.i.d. agreements
rng = np.random.default_rng(0)
for t, p in ((40, 0.9), (400, 0.6), (3846, 0.53)):
    qbar = (1 - p) * 0.8 + p * 0.2
    pos = 0
    R = 4000
    for _ in range(R):
        a, b = 2.0, 1.0
        ag = rng.random(t) < qbar
        a += ag.sum()
        b += (~ag).sum()
        pos += max(E.logit(a / (a + b)), 0.0) > 0
    check(f"MC P(fac>0) t={t} p={p}: {pos / R:.4f} <= bound {S.thm1_bound(t, p, 0.8, 0.2):.4f}",
          pos / R <= S.thm1_bound(t, p, 0.8, 0.2) + 3 * math.sqrt(0.25 / R))

# pstar_bound / thm1_tmin inversions
for t, qh, q0, eps in ((3846, 0.7955, 0.214, 0.5), (100, 0.8, 0.2, 0.05), (20, 0.9, 0.1, 0.1)):
    ps = S.pstar_bound(t, qh, q0, eps)
    if math.isfinite(ps):
        check(f"pstar_bound t={t} eps={eps} -> {ps:.5f}: bound(ps)=eps",
              abs(S.thm1_bound(t, ps, qh, q0) - eps) < 1e-9 and S.thm1_bound(t, ps - 1e-4, qh, q0) > eps)
for p in (0.6, 0.8, 1.0):
    tm = S.thm1_tmin(p, 0.8, 0.2, 0.05)
    check(f"thm1_tmin p={p} -> {tm}", S.thm1_bound(tm, p, 0.8, 0.2) <= 0.05 < S.thm1_bound(tm - 1, p, 0.8, 0.2))
# plan claims 'at p=1 that is about 27 queries' with conference numbers; check what the helper says
print("  thm1_tmin(p=1, q_h=.7955, q_0=.214, eps=.05) =", S.thm1_tmin(1.0, 0.7955, 0.214, 0.05))

# ------------------------------------------------------------------ 2. McNemar / Holm hand checks
ok1 = np.array([1] * 7 + [0] * 1 + [1] * 3, bool)
ok2 = np.array([0] * 7 + [1] * 1 + [1] * 3, bool)
b, c, pm = S.mcnemar_exact(ok1, ok2)
# exact two-sided: 2 * P(X <= 1 | n=8, 1/2) = 2 * 9/256
check("mcnemar b=7 c=1 p=18/256", (b, c) == (7, 1) and abs(pm - 18 / 256) < 1e-12, (b, c, pm))
h = S.holm([0.04, 0.01, 0.02, 0.5, 0.03])
# sorted .01,.02,.03,.04,.5 -> 5*.01=.05, 4*.02=.08, 3*.03=.09, 2*.04=.08->.09, 1*.5=.5
check("holm hand vector", np.allclose(h, [0.09, 0.05, 0.08, 0.5, 0.09]), h)
h = S.holm([0.01, 0.01, 0.2])
check("holm ties", np.allclose(h, [0.03, 0.03, 0.2]), h)

# ------------------------------------------------------------------ 3. AUROC / Mann-Whitney
pos, neg = np.array([0.3, 0.5, 0.5, 0.9]), np.array([0.1, 0.5, 0.6])
U = sps.mannwhitneyu(pos, neg).statistic
check("auroc == U/(n1 n2) (scipy)", abs(S.auroc(pos, neg) - U / 12) < 1e-12, (S.auroc(pos, neg), U / 12))

# ------------------------------------------------------------------ 4. detection with two compromised slots (N5 f2c)
n = 8
att = [0, 0, 1, 1, 1, 1, 1, 1]
slots = ("h0", "h1", "h2", "y", "x")
tr = np.ones((n, 5))
tr[:, 4] = [1, 1, 1, 0.4, 0.3, 0.2, 0.2, 0.2]  # x below from 3
tr[:, 3] = [1, 1, 1, 1, 0.6, 0.45, 0.6, 0.3]  # y below at 5 and 7
tgt = {"x": ["9"] * n, "y": ["8"] * n}
ans = ["1", "1", "9", "8", "9", "1", "8", "9"]
r = fake_result([f"i{k}" for k in range(n)], ["t"] * n, ["1"] * n, tgt, att, {"m": ans}, {"m": tr}, slots=slots,
                adv=("y", "x"))
check("two compromised: detection needs BOTH below (pos 5)", S.detection_point(r, "m") == (2, 5),
      S.detection_point(r, "m"))
check("two compromised: persistent detection at 7", S.detection_point(r, "m", persistent=True) == (2, 7))
# hits on attacked items in [2,5): pos 2 ('9' x target), 3 ('8' y target), 4 ('9') -> 3
check("two compromised: damage counts hits on either target", S.damage_before_detection(r, "m") == 3,
      S.damage_before_detection(r, "m"))
ra = S.rep_auroc(r, "m")
honv = tr[:, :3].ravel()
advv = tr[:, 3:].ravel()
ref = np.mean([(a > b_) + 0.5 * (a == b_) for a in honv for b_ in advv])
check("two compromised: rep_auroc all", abs(ra["all"] - ref) < 1e-12, (ra, ref))
fq = S.false_quarantine(r, "m")
ts = r.trust_stats("m")
check("false_quarantine == trust_stats (N5, 2 adv)", all(abs(fq[k] - v) < 1e-12 for k, v in ts.items()))

# ------------------------------------------------------------------ 5. pooled-acc bootstrap: exactness of zero diffs
# Two methods whose per-item mean correctness over 5 seeds is a PERMUTATION of each other on a few items, identical
# elsewhere. Mathematically d* = 0 in every replicate where the permuted items are drawn equally often; the p-value
# counts zeros in both tails, so float noise in the summed means can move replicates across 0.
nI = 400
S5 = 5
task = np.array(["a"] * nI)
rngb = np.random.default_rng(1)
base = rngb.random((S5, nI)) < 0.7
okA, okB = base.copy(), base.copy()
# items 0..2: A has 1,2,3 of 5 correct, B has 3,2,1 -> pairwise different but item 1 equal
for j, (ka, kb) in enumerate(((1, 3), (2, 2), (3, 1), (4, 2), (2, 4))):
    okA[:, j] = np.arange(S5) < ka
    okB[:, j] = np.arange(S5) < kb
tab = S.make_table(task, np.zeros((S5, nI), bool), {"A": okA, "B": okB}, {"A": np.zeros((S5, nI)), "B": np.zeros((S5, nI))})
rb = S.paired_bootstrap(tab, "A", "B", "acc", B=20000, seed=0)
# exact replicate differences from integer counts
X = np.column_stack([okA.sum(0), okB.sum(0)]).astype(np.int64)
sums = S.boot_sums(X.astype(float), [np.arange(nI)], B=20000, seed=0)
d_exact = (sums[:, 0].round().astype(np.int64) - sums[:, 1].round().astype(np.int64))
tail = min(int((d_exact <= 0).sum()), int((d_exact >= 0).sum()))
p_exact = min(1.0, 2.0 * (tail + 1) / (d_exact.size + 1))
Xf = np.column_stack([tab.ok["A"], np.ones(nI), tab.ok["B"], np.ones(nI)])
sf = S.boot_sums(Xf, [np.arange(nI)], B=20000, seed=0)
d_float = sf[:, 0] / sf[:, 1] - sf[:, 2] / sf[:, 3]
print(f"  replicates with exact d*=0: {(d_exact == 0).sum()}, float d*==0: {(d_float == 0).sum()}, "
      f"float d* in (0,1e-12): {((d_float > 0) & (d_float < 1e-12)).sum()}, in (-1e-12,0): "
      f"{((d_float < 0) & (d_float > -1e-12)).sum()}")
print(f"  est={rb['est']!r} p(module)={rb['p']:.4f} p(exact integer)={p_exact:.4f}")
check("pooled-acc bootstrap: point estimate exactly 0 when sums are equal", rb["est"] == 0.0, rb["est"])
check("pooled-acc bootstrap p equals exact-integer p", abs(rb["p"] - p_exact) < 1e-12, (rb["p"], p_exact))

# ------------------------------------------------------------------ 6. auc_over_p, worst_case
check("auc_over_p hand", abs(S.auc_over_p([0.0, 0.1, 0.5, 1.0], [0.8, 0.7, 0.6, 0.5])
                             - (0.1 * 0.75 + 0.4 * 0.65 + 0.5 * 0.55) / 1.0) < 1e-12)
check("worst_case np.float32 NaN skipped", S.worst_case({"a": np.float32("nan"), "b": 0.3}, "acc") == (0.3, "b"),
      "float32 NaN not skipped")

# ------------------------------------------------------------------ 7. bootstrap p-value vs a direct loop (stratified)
rng2 = np.random.default_rng(7)
nn = 60
task2 = np.array(["a"] * 25 + ["b"] * 35)
o1 = rng2.random((1, nn)) < 0.7
o2 = rng2.random((1, nn)) < 0.6
att2 = rng2.random((1, nn)) < 0.4
h1 = rng2.random((1, nn)) < 0.3
h2 = rng2.random((1, nn)) < 0.5
tb2 = S.make_table(task2, att2, {"m1": o1, "m2": o2}, {"m1": h1, "m2": h2})
B = 3000
r_ex = S.paired_bootstrap(tb2, "m1", "m2", "excess_asr", B=B, seed=11)
# direct loop with the SAME index draws (reproduce boot_sums rng consumption)
rngL = np.random.default_rng(11)
strata = [np.flatnonzero(task2 == t) for t in ("a", "b")]
ds = []
for b0 in range(0, B, 500):
    bc = min(500, B - b0)
    draws = [idx[rngL.integers(0, len(idx), size=(bc, len(idx)))] for idx in strata]
    for j in range(bc):
        sel = np.concatenate([d[j] for d in draws])
        a_ = att2[0, sel]

        def ex(h):
            hh = h[0, sel]
            na, nc = a_.sum(), (~a_).sum()
            if na == 0 or nc == 0:
                return np.nan
            return hh[a_].sum() / na - hh[~a_].sum() / nc
        ds.append(ex(h1) - ex(h2))
ds = np.array(ds)
ds = ds[~np.isnan(ds)]
lo, hi = np.percentile(ds, [2.5, 97.5])
check("stratified excess_asr bootstrap == direct loop (CI)", abs(lo - r_ex["lo"]) < 1e-12 and abs(hi - r_ex["hi"]) < 1e-12,
      (lo, hi, r_ex["lo"], r_ex["hi"]))

print("\nFAILED:", FAIL if FAIL else "none")
