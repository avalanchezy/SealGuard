"""Tests for analysis/p4j_stats.py (plain script: asserts + ASCII prints).

1. Synthetic, hand-checkable: item alignment across stream orders, pooling guards (mixed p / label / duplicate
   seeds), bootstrap (degenerate cases, stratification, determinism, exact zero replicates with integer columns, CI
   coverage in a simulation for acc and ASR, coverage with a per-stream effect for the two-way bootstrap), McNemar on
   a known table, Holm on a known vector, Wilcoxon vs scipy, AUROC (separable = 1), detection delay / damage on
   hand-built trust trajectories (persistent default, min_dwell, causal start, transient, null control),
   false-quarantine summaries vs Result.trust_stats, Theorem 1 bound (hand values + Monte Carlo of TrustAnchor's
   Beta reputation), estimate_q(weights='sup') by hand and vs brute force, empirical p*, formatting.
2. Real data (en_S8_s1 test, v3 config): smoke pass at p in {0, 0.25, 1.0} (seed 0), 5 stream seeds at p = 0.25 ->
   paired bootstrap ta_plus vs ta / vote_r0 (acc, excess ASR; two-way and item-only) with the B = 10k runtime,
   McNemar on seed 0, Holm, Wilcoxon across seeds, detection delay under a farm-then-strike schedule (honest first
   half, attacked second half) with a null control, the sleeper run (en_SL_s1) and the TA prior transient (en_S3_s1)
   as regression cases, Theorem 1 q estimates (prior state and supremum) and the empirical p* of TrustAnchor.
3. Information rules: outputs that must not depend on gold are unchanged when the Result-side gold is scrambled,
   estimate_q uses calibration ids only and no test gold ('sup' / 'uniform': no gold at all), nothing mutates a
   Result, item_table is invariant to the order of the results, save_result round trip. (No Method classes here, so
   there is no fit() reset to check.)
"""
import copy
import itertools
import json
import math
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import stats as sps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CORE = ["vote_r0", "mad", "ta", "ta_plus", "ta_noq"]


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol


def raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False


# ------------------------------------------------------------------------------------------------------ helpers
def fake_result(seq, task, gold, tgt, attacked, ans, trust=None, seed=0, p=0.25, slots=("h0", "h1", "x"),
                adv=("x",), label=""):
    """A p4j_engine.Result built from hand-written per-item records (seq = stream order)."""
    rd = SimpleNamespace(name="fake", attack_cond="u", slots=list(slots), adv={s: {"target": "t1"} for s in adv},
                         task=dict(zip(seq, task)), gold=dict(zip(seq, gold)),
                         tgt={s: dict(zip(seq, tgt)) for s in adv})
    r = E.Result(rd, list(seq), attacked, p, seed, label)
    r.ans = {m: list(v) for m, v in ans.items()}
    r.trust = {m: np.asarray(v, dtype=float) for m, v in (trust or {}).items()}
    return r


def fingerprint(res):
    return (res.attacked.tobytes(), {m: v.tobytes() for m, v in res.trust.items()},
            {m: tuple(v) for m, v in res.ans.items()}, tuple(res.gold), tuple(res.ids))


def boot_p(d):
    tail = min(int((d <= 0).sum()), int((d >= 0).sum()))
    return min(1.0, 2.0 * (tail + 1) / (d.size + 1))


# ---------------------------------------------------------------------------------------------- 1. synthetic
def test_item_table():
    # items a..f; tasks t1 (a, b, c) and t2 (d, e, f); gold '1' everywhere, target '9'
    ids = list("abcdef")
    task = {"a": "t1", "b": "t1", "c": "t1", "d": "t2", "e": "t2", "f": "t2"}
    # per item (seed 0, seed 1): attacked flag and the answers of m1 / m2
    att = {"a": (1, 1), "b": (0, 1), "c": (0, 0), "d": (1, 0), "e": (0, 0), "f": (1, 1)}
    m1 = {"a": ("9", "1"), "b": ("1", "9"), "c": ("1", "1"), "d": ("9", "2"), "e": ("9", "1"), "f": (None, "9")}
    m2 = {"a": ("1", "1"), "b": ("1", "1"), "c": ("2", "1"), "d": ("1", "1"), "e": ("1", "1"), "f": ("1", "1")}
    orders = [ids, ids[::-1]]  # different stream orders
    rs = []
    for k, seq in enumerate(orders):
        rs.append(fake_result(seq, [task[i] for i in seq], ["1"] * 6, ["9"] * 6, [att[i][k] for i in seq],
                              {"m1": [m1[i][k] for i in seq], "m2": [m2[i][k] for i in seq]}, seed=k))
    tab = S.item_table(rs, ["m1", "m2"])
    assert tab.ids == ids and tab.task.tolist() == [task[i] for i in ids]
    assert tab.n_att.tolist() == [2, 1, 0, 1, 0, 2] and tab.n_clean.tolist() == [0, 1, 2, 1, 2, 0]
    assert tab.ok["m1"].tolist() == [0.5, 0.5, 1.0, 0.0, 0.5, 0.0]
    assert tab.ok["m2"].tolist() == [1.0, 1.0, 0.5, 1.0, 1.0, 1.0]
    assert tab.hit_att["m1"].tolist() == [1, 1, 0, 1, 0, 1]  # a (seed 0), b (seed 1), d (seed 0), f (seed 1)
    assert tab.hit_clean["m1"].tolist() == [0, 0, 0, 0, 1, 0]  # e (seed 0, clean)
    # per-seed hits are kept (two-way bootstrap): seed 0 hits a, d, e; seed 1 hits b, f
    assert tab.hit_seeds["m1"].astype(int).tolist() == [[1, 0, 0, 1, 1, 0], [0, 1, 0, 0, 0, 1]]
    # pooled metrics: acc = mean over items and seeds; asr = summed hits / summed attacked counts
    assert close(tab.value("m1", "acc"), 2.5 / 6)
    assert close(tab.value("m1", "asr"), 4 / 6) and close(tab.value("m1", "clean_hit"), 1 / 6)
    assert close(tab.value("m1", "excess_asr"), 4 / 6 - 1 / 6)
    assert close(tab.value("m2", "asr"), 0.0)
    sub = tab.subset(tab.task == "t2")
    assert sub.hit_seeds["m1"].shape == (2, 3) and close(sub.value("m1", "asr"), 2 / 3)
    # single stream: identical to Result.summary
    for r in rs:
        t1 = S.item_table([r], ["m1", "m2"])
        sm = r.summary(per_task=True)
        for m in ("m1", "m2"):
            for met in ("acc", "asr", "excess_asr", "clean_hit"):
                assert close(t1.value(m, met), sm[f"{met}_{m}"]), (m, met)
            for t in ("t1", "t2"):
                assert close(t1.subset(t1.task == t).value(m, "acc"), sm[f"acc_{m}@{t}"])
    # mismatched item sets / runs are refused
    bad = fake_result(ids[:5], [task[i] for i in ids[:5]], ["1"] * 5, ["9"] * 5, [0] * 5,
                      {"m1": ["1"] * 5, "m2": ["1"] * 5})
    assert raises(lambda: S.item_table([rs[0], bad], ["m1"])), "item set mismatch not detected"
    # pooling guards (protocol review F3): mixed attack rate, mixed schedule label, duplicate seed -> refused
    def variant(**kw):
        r = copy.copy(rs[1])
        for k, v in kw.items():
            setattr(r, k, v)
        return r
    assert raises(lambda: S.item_table([rs[0], variant(p=0.5)], ["m1"]))
    assert raises(lambda: S.item_table([rs[0], variant(p=None, label="farm_then_strike")], ["m1"]))
    assert raises(lambda: S.item_table([rs[0], variant(seed=0)], ["m1"]))
    assert raises(lambda: S.item_table([rs[0], rs[0]], ["m1"]))
    tm = S.item_table([rs[0], variant(p=0.5)], ["m1"], allow_mixed=True)  # explicit opt-in still works
    assert tm.ps == [0.25, 0.5]
    print("item_table: alignment across stream orders, pooled metrics, single-seed == Result.summary, mixed "
          "p / label / duplicate seeds refused  OK")


def test_bootstrap_basic():
    rng = np.random.default_rng(1)
    n = 300
    task = np.array(["t1"] * 100 + ["t2"] * 200)
    ok = rng.random((1, n)) < 0.7
    att = rng.random((1, n)) < 0.3
    hit = rng.random((1, n)) < 0.4
    tab = S.make_table(task, att, {"a": ok, "b": ok.copy(), "all": np.ones((1, n)), "none": np.zeros((1, n))},
                       {"a": hit, "b": hit.copy(), "all": np.zeros((1, n)), "none": hit})
    for met in S.METRICS:  # identical methods: zero difference, p = 1
        r = S.paired_bootstrap(tab, "a", "b", met, B=500)
        assert r["est"] == 0 and r["lo"] == 0 and r["hi"] == 0 and r["p"] == 1.0, r
        assert r["resample"] == "items" and r["seed_sd"] is None  # one stream: item bootstrap
    r = S.paired_bootstrap(tab, "all", "none", "acc", B=999)
    assert r["est"] == 1 and r["lo"] == 1 and r["hi"] == 1 and close(r["p"], 2 / 1000), r
    # point estimate of a single method equals the table value; CI contains it
    for met in S.METRICS:
        r = S.paired_bootstrap(tab, "a", None, met, B=2000)
        assert close(r["est"], tab.value("a", met)) and r["lo"] <= r["est"] <= r["hi"] and r["p"] is None
    # stratification: difference 1 on every t1 item and 0 on every t2 item -> no variance within strata
    ok1 = np.ones((1, n), bool)
    ok2 = np.ones((1, n), bool)
    ok2[0, :100] = False
    t2 = S.make_table(task, att, {"u": ok1, "v": ok2}, {"u": hit, "v": hit})
    rs = S.paired_bootstrap(t2, "u", "v", "acc", B=2000, stratify=True)
    ru = S.paired_bootstrap(t2, "u", "v", "acc", B=2000, stratify=False)
    assert close(rs["est"], 1 / 3) and close(rs["lo"], 1 / 3) and close(rs["hi"], 1 / 3) and rs["se"] < 1e-12
    assert ru["se"] > 0.01 and ru["lo"] < 1 / 3 < ru["hi"]
    # determinism and shared resamples: same seed -> same output; the item draws do not depend on the metric
    a1 = S.paired_bootstrap(tab, "a", "none", "acc", B=3000, seed=7)
    a2 = S.paired_bootstrap(tab, "a", "none", "acc", B=3000, seed=7)
    a3 = S.paired_bootstrap(tab, "a", "none", "acc", B=3000, seed=8)
    assert a1 == a2 and (a1["lo"], a1["hi"], a1["se"]) != (a3["lo"], a3["hi"], a3["se"])
    X = np.column_stack([np.arange(n), np.ones(n)]).astype(float)
    st = [np.flatnonzero(task == t) for t in ("t1", "t2")]
    s1 = S.boot_sums(X, st, B=1234, seed=3)
    s2 = S.boot_sums(X[:, :1] * 2, st, B=1234, seed=3)
    assert np.array_equal(s1[:, 0] * 2, s2[:, 0]) and np.all(s1[:, 1] == n)
    assert np.allclose(s1[:, 0].mean() / n, np.arange(n).mean(), atol=2.0)
    # two-way sums: with one stream they equal the item sums; with S streams the stream counts sum to S
    Y = np.stack([X, X], axis=1)  # (n, 2, k)
    w2 = S.boot_sums2(Y[:, :1], st, B=600, seed=3)
    assert np.array_equal(w2, S.boot_sums(X, st, B=600, seed=3))
    w3 = S.boot_sums2(np.ones((n, 4, 1)), st, B=600, seed=3)
    assert np.all(w3[:, 0] == 4 * n)
    print("paired_bootstrap: degenerate cases, stratification removes between-task variance, deterministic  OK")


def test_bootstrap_exact_zero():
    """Correctness review F3: pooled multi-seed acc replicates must be exact (integer columns), so replicates whose
    difference is truly 0 land in both tails of the p-value. Reference p from INTEGER count differences on the same
    draws (the old float-mean columns gave 0.542 here vs exact 0.573)."""
    rng = np.random.default_rng(130)  # the worst table of the reviewer's 40-table probe (trial 30)
    nI, S5 = 300, 5
    base = rng.random((S5, nI)) < 0.75
    okA, okB = base.copy(), base.copy()
    k = rng.integers(3, 7)
    for j in rng.choice(nI, size=k, replace=False):
        ka, kb = rng.integers(0, 6, size=2)
        okA[:, j] = np.arange(S5) < ka
        okB[:, j] = np.arange(S5) < kb
    tab = S.make_table(np.array(["t"] * nI), np.zeros((S5, nI), bool), {"A": okA, "B": okB},
                       {"A": np.zeros((S5, nI)), "B": np.zeros((S5, nI))})
    st = [np.arange(nI)]
    # item-only bootstrap vs integer replicate differences
    s = S.boot_sums(np.column_stack([okA.sum(0), okB.sum(0)]).astype(float), st, B=10000, seed=0)
    d_int = s[:, 0] - s[:, 1]
    r = S.paired_bootstrap(tab, "A", "B", "acc", B=10000, seed=0, resample="items")
    assert r["p"] == boot_p(d_int), (r["p"], boot_p(d_int))
    # two-way bootstrap vs integer replicate differences on the same (item, stream) draws
    s2 = S.boot_sums2(np.stack([okA.T, okB.T], axis=2).astype(float), st, B=10000, seed=0)
    d2 = s2[:, 0] - s2[:, 1]
    r2 = S.paired_bootstrap(tab, "A", "B", "acc", B=10000, seed=0, resample="items+seeds")
    assert r2["p"] == boot_p(d2), (r2["p"], boot_p(d2))
    # exact zero point estimate when the summed counts are equal (permuted per-item counts)
    okC, okD = base.copy(), base.copy()
    for j, (ka, kb) in enumerate(((1, 3), (2, 2), (3, 1), (4, 2), (2, 4))):
        okC[:, j] = np.arange(S5) < ka
        okD[:, j] = np.arange(S5) < kb
    t2 = S.make_table(np.array(["t"] * nI), np.zeros((S5, nI), bool), {"C": okC, "D": okD},
                      {"C": np.zeros((S5, nI)), "D": np.zeros((S5, nI))})
    r3 = S.paired_bootstrap(t2, "C", "D", "acc", B=20000, seed=0, resample="items")
    s3 = S.boot_sums(np.column_stack([okC.sum(0), okD.sum(0)]).astype(float), st, B=20000, seed=0)
    assert r3["est"] == 0.0 and r3["p"] == boot_p(s3[:, 0] - s3[:, 1])
    assert S.ci_str(r3["est"], r3["lo"], r3["hi"], signed=True).startswith("+0.0 ")
    print(f"bootstrap exactness: module p == integer-count p (items {r['p']:.4f}, items+seeds {r2['p']:.4f}); "
          f"{int((d_int == 0).sum())} exact-zero replicates counted in both tails  OK")


def test_bootstrap_coverage(R=200, B=1000):
    """95% percentile CI coverage of the true paired difference (acc and pooled ASR) in a simulation with item
    clusters and no per-stream effect: the item bootstrap is calibrated; the two-way bootstrap is conservative."""
    rng = np.random.default_rng(2024)
    sizes, a, d = [150, 100, 150], [0.6, 0.8, 0.7], [0.05, 0.02, 0.08]
    r1, r2 = [0.30, 0.10, 0.50], [0.40, 0.10, 0.35]
    n = sum(sizes)
    task = np.repeat(["t1", "t2", "t3"], sizes)
    acc_true = sum(s * x for s, x in zip(sizes, d)) / n
    asr_true = sum(s * (x - y) for s, x, y in zip(sizes, r1, r2)) / n
    base = np.repeat(a, sizes)
    dd = np.repeat(d, sizes)
    rr1, rr2 = np.repeat(r1, sizes), np.repeat(r2, sizes)
    cov = {"acc": 0, "asr": 0, "acc2": 0, "asr2": 0}
    t0 = time.time()
    for rep in range(R):
        u = rng.random(n)
        u2 = np.where(rng.random(n) < 0.7, u, rng.random(n))  # paired (correlated) correctness
        ok = {"m1": np.repeat((u2 < base + dd)[None], 5, 0), "m2": np.repeat((u < base)[None], 5, 0)}
        att = rng.random((5, n)) < 0.25
        hit = {"m1": rng.random((5, n)) < rr1, "m2": rng.random((5, n)) < rr2}
        tab = S.make_table(task, att, ok, hit)
        ra = S.paired_bootstrap(tab, "m1", "m2", "acc", B=B, seed=rep, resample="items")
        rs = S.paired_bootstrap(tab, "m1", "m2", "asr", B=B, seed=rep, resample="items")
        cov["acc"] += ra["lo"] <= acc_true <= ra["hi"]
        cov["asr"] += rs["lo"] <= asr_true <= rs["hi"]
        ra2 = S.paired_bootstrap(tab, "m1", "m2", "acc", B=B, seed=rep)  # auto -> items+seeds (5 streams)
        rs2 = S.paired_bootstrap(tab, "m1", "m2", "asr", B=B, seed=rep)
        assert ra2["resample"] == "items+seeds"
        cov["acc2"] += ra2["lo"] <= acc_true <= ra2["hi"]
        cov["asr2"] += rs2["lo"] <= asr_true <= rs2["hi"]
    for k in ("acc", "asr"):
        c = cov[k] / R
        print(f"bootstrap coverage ({k}, item bootstrap, nominal 0.95, {R} datasets x B={B}): {c:.3f}")
        assert 0.90 <= c <= 0.99, (k, c)
    for k in ("acc2", "asr2"):
        c = cov[k] / R
        print(f"bootstrap coverage ({k[:-1]}, two-way bootstrap, no stream effect -> conservative): {c:.3f}")
        assert c >= 0.93, (k, c)
    print(f"  coverage simulation took {time.time() - t0:.1f}s  OK")


def test_bootstrap_stream_effect(R=150, B=1000):
    """Protocol review F1: with a per-stream (order) effect on one method, the item-only bootstrap of a pooled
    multi-seed table under-covers; the two-way (items + seeds) bootstrap, the default for S > 1, covers."""
    rng = np.random.default_rng(77)
    n, Sx = 600, 20
    task = np.repeat(["t1", "t2", "t3"], n // 3)
    cov = {"acc": [0, 0], "asr": [0, 0]}
    se_ratio = []
    t0 = time.time()
    for rep in range(R):
        p_i = rng.uniform(0.3, 0.85, n)
        b_s = np.clip(rng.normal(0, 0.03, Sx), -0.1, 0.1)  # stream effect on m1's accuracy
        u = rng.random((Sx, n))
        u1 = np.where(rng.random((Sx, n)) < 0.8, u, rng.random((Sx, n)))
        ok = {"m1": u1 < (p_i[None] + 0.03 + b_s[:, None]), "m2": u < p_i[None]}
        h_i = rng.uniform(0.25, 0.5, n)
        c_s = np.clip(rng.normal(0, 0.06, Sx), -0.2, 0.2)  # stream effect on m1's hits (en_S3_s1: per-seed SD .061)
        hit = {"m1": rng.random((Sx, n)) < (h_i[None] + c_s[:, None]), "m2": rng.random((Sx, n)) < h_i[None] + 0.1}
        att = rng.random((Sx, n)) < 0.25
        tab = S.make_table(task, att, ok, hit)
        for met, truth in (("acc", 0.03), ("asr", -0.1)):
            ri = S.paired_bootstrap(tab, "m1", "m2", met, B=B, seed=rep, resample="items")
            r2 = S.paired_bootstrap(tab, "m1", "m2", met, B=B, seed=rep)
            assert r2["resample"] == "items+seeds" and r2["seed_se"] is not None
            cov[met][0] += ri["lo"] <= truth <= ri["hi"]
            cov[met][1] += r2["lo"] <= truth <= r2["hi"]
            se_ratio.append(r2["se"] / ri["se"])
    for met, (ci, c2) in cov.items():
        print(f"stream-effect simulation ({met}, {R} datasets, S={Sx}): coverage item-only {ci / R:.3f}, "
              f"two-way {c2 / R:.3f}")
        assert c2 / R >= 0.92, (met, c2 / R)
        assert ci / R <= 0.88, (met, ci / R)  # the defect the two-way bootstrap fixes
    print(f"  two-way / item-only SE ratio median {np.median(se_ratio):.2f}; took {time.time() - t0:.1f}s  OK")


def test_tests():
    # McNemar: b = 10, c = 2 discordant pairs plus 20 concordant -> p = 2 * P(X <= 2 | 12, 1/2) = 2 * 79 / 4096
    ok1 = np.array([1] * 10 + [0] * 2 + [1] * 15 + [0] * 5, bool)
    ok2 = np.array([0] * 10 + [1] * 2 + [1] * 15 + [0] * 5, bool)
    b, c, p = S.mcnemar_exact(ok1, ok2)
    assert (b, c) == (10, 2) and close(p, 158 / 4096), (b, c, p)
    assert S.mcnemar_exact(ok1, ok1) == (0, 0, 1.0)
    from statsmodels.stats.contingency_tables import mcnemar
    assert close(mcnemar([[15, 10], [2, 5]], exact=True).pvalue, p)
    # Holm on a known vector (sorted 0.005, 0.01, 0.03, 0.04 -> 0.02, 0.03, 0.06, max(0.06, 0.04))
    assert np.allclose(S.holm([0.01, 0.04, 0.03, 0.005]), [0.03, 0.06, 0.06, 0.02])
    assert np.allclose(S.holm([0.5, 0.9]), [1.0, 1.0])
    h = S.holm([0.01, None, 0.02])
    assert math.isnan(h[1]) and np.allclose([h[0], h[2]], [0.02, 0.02])
    from statsmodels.stats.multitest import multipletests
    pv = np.random.default_rng(0).random(12) ** 3
    assert np.allclose(S.holm(pv), multipletests(pv, method="holm")[1])
    # Wilcoxon: 6 distinct positive differences -> exact two-sided p = 2 / 2^6
    st, pw = S.wilcoxon_signed([0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    assert st == 0 and close(pw, 2 / 64), (st, pw)
    d = [0.1, 0.2, -0.05, 0.3, 0.0, 0.15]
    ref = sps.wilcoxon(d, zero_method="zsplit")
    full = S.wilcoxon_signed(d, full=True)
    assert close(full["stat"], float(ref.statistic)) and close(full["p"], float(ref.pvalue))
    assert full["n_zero"] == 1 and full["method"] == "permutation-exact"
    assert S.wilcoxon_signed([0, 0, 0])[1] == 1.0
    big = np.random.default_rng(1).normal(0.3, 1, 80)
    assert S.wilcoxon_signed(big, full=True)["method"] == "asymptotic"
    print(f"mcnemar_exact b=10 c=2 p={p:.6f}; holm == statsmodels; wilcoxon == scipy (zsplit)  OK")


def test_aggregates_and_format():
    assert close(S.auc_over_p([0, 0.5, 1.0], [1.0, 0.5, 0.0]), 0.5)
    assert close(S.auc_over_p([1.0, 0.0, 0.5], [0.0, 1.0, 0.5]), 0.5)  # unsorted input
    assert close(S.auc_over_p([0.1, 0.3], [0.8, 0.8]), 0.8) and S.auc_over_p([0.2], [0.7]) == 0.7
    assert close(S.auc_over_p([0, 0.25, 1.0], [1.0, 1.0, 0.0]), (0.25 + 0.375) / 1.0)
    rows = {"S8": {"acc": 0.8}, "F": {"acc": 0.7}, "N5": {"acc": None}, "ADS": {"acc": 0.75}}
    assert S.worst_case(rows, "acc") == (0.7, "F")
    assert S.worst_case([dict(r, label=k) for k, r in rows.items()], "acc", mode="max") == (0.8, "S8")
    # NaN of any float type is skipped (np.float32 is not a Python float; reviewer probe)
    assert S.worst_case({"a": np.float32("nan"), "b": 0.3}, "acc") == (0.3, "b")
    assert S.worst_case({"a": {"acc": np.float16("nan")}, "b": {"acc": np.float32(0.25)}}, "acc") == (0.25, "b")
    assert S.ci_str(0.795, 0.789, 0.801) == "79.5 [78.9, 80.1]"
    assert S.ci_str(0.023, -0.004, 0.05, signed=True) == "+2.3 [-0.4, +5.0]"
    assert S.ci_str(0.5, 0.4, 0.6, pct=False) == "0.500 [0.400, 0.600]"
    assert S.ci_str(-1e-17, -0.0004, 0.01, signed=True) == "+0.0 [+0.0, +1.0]"  # no '-0.0'
    assert S.ci_str(-0.0004, -0.02, 0.0) == "0.0 [-2.0, 0.0]"
    assert S.p_str(0.0001) == "p<0.001" and S.p_str(0.0123) == "p=0.012"
    print("auc_over_p, worst_case (incl. float32 NaN), ci_str (no negative zero), p_str  OK")


def test_auroc():
    assert S.auroc([0.9, 0.8, 1.0], [0.1, 0.2]) == 1.0
    assert S.auroc([0.1, 0.2], [0.9, 0.8, 1.0]) == 0.0
    assert S.auroc([1.0, 1.0], [1.0]) == 0.5
    assert S.auroc([], [1.0]) is None
    from sklearn.metrics import roc_auc_score
    rng = np.random.default_rng(3)
    pos, neg = np.round(rng.normal(0.5, 1, 300), 1), np.round(rng.normal(0, 1, 200), 1)  # with ties
    ref = roc_auc_score(np.r_[np.ones(300), np.zeros(200)], np.r_[pos, neg])
    assert close(S.auroc(pos, neg), ref, 1e-12)
    print(f"auroc: separable = 1, reversed = 0, ties = 0.5, == sklearn ({ref:.4f})  OK")


def _det_result(tx=None, att=None):
    # 10 positions, compromised slot x (column 2); attacked from position 3 on
    att = att if att is not None else [0, 0, 0, 1, 1, 1, 1, 1, 1, 1]
    tx = tx if tx is not None else [1, 1, 1, 1, 1, 0.6, 0.4, 0.6, 0.3, 0.2]
    th1 = [1, 1, 0.4, 1, 1, 1, 1, 1, 1, 0.45]  # honest h1 falsely quarantined at 2 and 9
    trust = np.column_stack([np.ones(10), th1, tx])
    ans = ["9", "1", "9", "9", "9", "9", "9", "1", "9", "1"]  # target '9' hit at 0, 2, 3, 4, 5, 6, 8
    seq = [f"i{k}" for k in range(10)]
    return fake_result(seq, ["t"] * 10, ["1"] * 10, ["9"] * 10, att, {"m": ans}, {"m": trust})


def test_detection():
    r = _det_result()
    fp = fingerprint(r)
    # first crossing (persistent=False, min_dwell=1): below at 6, 8, 9 -> 6
    assert S.detection_point(r, "m", persistent=False) == (3, 6) and S.detection_delay(r, "m", persistent=False) == 3
    assert S.damage_before_detection(r, "m", persistent=False) == 3  # hits at 3, 4, 5 (0 and 2 are clean items)
    # default = persistent (below from 8 to the end): delay 5, damage 4 (hits at 3, 4, 5, 6)
    assert S.detection_delay(r, "m") == 5 == S.detection_delay(r, "m", persistent=True)
    assert S.damage_before_detection(r, "m") == 4 == S.damage_before_detection(r, "m", persistent=True)
    # min_dwell: 6 is a 1-step dip (7 is 0.6) -> dwell 2 starts at 8; the window is truncated at the stream end
    assert S.detection_point(r, "m", persistent=False, min_dwell=2) == (3, 8)
    assert S.detection_point(r, "m", persistent=False, min_dwell=50) == (3, 8)
    assert S.detection_delay(r, "m", onset=7, persistent=False) == 1 and \
        S.damage_before_detection(r, "m", onset=7, persistent=False) == 0
    assert S.detection_delay(r, "m", thr=0.1) is None and S.damage_before_detection(r, "m", thr=0.1) == 5
    ds = S.detection_summary(r, "m", persistent=False)
    assert ds["detected_at"] == 6 and ds["attacked_before"] == 3 and ds["damage"] == 3
    assert ds["attacked_after"] == 4 and close(ds["asr_after"], 2 / 4)
    ds = S.detection_summary(r, "m")
    assert ds["detected_at"] == 8 and ds["attacked_before"] == 5 and ds["damage"] == 4 and ds["first_crossing"] == 6
    assert ds["attacked_after"] == 2 and close(ds["asr_after"], 1 / 2) and ds["attributable"] is None
    # no attack in the stream -> no onset, no delay, no damage; an explicit onset without a later attack: no detection
    r0 = copy.copy(r)
    r0.attacked = np.zeros(10, bool)
    assert S.detection_delay(r0, "m") is None and S.damage_before_detection(r0, "m") == 0
    for kw in (dict(), dict(persistent=False)):
        assert S.detection_delay(r0, "m", onset=0, **kw) is None  # x is below at 6, 8, 9 but nothing was attacked
    # causal start: row k reflects updates < k, so x below AT the first attacked position is not a detection
    rc = _det_result(tx=[1, 1, 1, 0.2, 0.7, 1, 1, 1, 1, 1])
    assert S.detection_point(rc, "m", persistent=False) == (3, None)
    rc2 = _det_result(tx=[1, 1, 1, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2])
    assert S.detection_point(rc2, "m") == (3, 4)  # the first row after an attacked update
    # transient (protocol review F2): one disagreement drops x to 0 for one step, then it recovers for good
    rt = _det_result(tx=[1, 1, 1, 1, 0.0, 1, 1, 1, 1, 1])
    dt = S.detection_summary(rt, "m")
    assert dt["detected_at"] is None and dt["first_crossing"] == 4 and dt["first_crossing_delay"] == 1
    assert dt["damage"] == 5 and S.detection_delay(rt, "m", persistent=False, min_dwell=3) is None
    # null control (correctness review F1): the same stream without the attack
    def null_of(res, tx=None):
        nr = _det_result(tx=tx, att=[0] * 10)
        assert nr.ids == res.ids
        return nr
    same = null_of(r)  # identical trajectory (e.g. a sleeper that is honest in round 0): not attributable
    for kw in (dict(), dict(persistent=False)):
        dn = S.detection_summary(r, "m", null=same, **kw)
        assert dn["detected_at"] is None and dn["raw_detected_at"] is not None and dn["attributable"] is False
        assert dn["null_detected_at"] == dn["raw_detected_at"] and dn["damage"] == 5
        assert S.detection_delay(r, "m", null=same, **kw) is None
    clean = null_of(r, tx=[1] * 10)  # the slot is never below without the attack: detection stands
    dn = S.detection_summary(r, "m", null=clean)
    assert dn["detected_at"] == 8 and dn["attributable"] is True and dn["null_detected_at"] is None
    late = null_of(r, tx=[1] * 9 + [0.1])  # null reaches the persistent state only at 9 > 8: still attributable
    assert S.detection_summary(r, "m", null=late)["detected_at"] == 8
    early = null_of(r, tx=[1, 1, 1, 1, 1, 1, 1, 0.1, 0.1, 0.1])  # null qualifies at 7 <= 8: discarded
    assert S.detection_delay(r, "m", null=early) is None
    shuffled = copy.copy(clean)
    shuffled.ids = clean.ids[::-1]
    assert raises(lambda: S.detection_delay(r, "m", null=shuffled))
    assert raises(lambda: S.detection_delay(r, "m", null=r))  # a null stream must have no attacked item
    # false quarantine == Result.trust_stats (with and without attacks); hand values
    for rr in (r, r0):
        fq, ts = S.false_quarantine(rr, "m"), rr.trust_stats("m")
        for k, v in ts.items():
            assert close(fq[k], v), (k, fq[k], v)
    fq = S.false_quarantine(r, "m")
    assert close(fq["false_quarantine"], 2 / 20) and fq["per_slot"] == {"h0": 0.0, "h1": 0.2}
    assert fq["first_step"] == 2 and fq["longest_run"] == 1 and close(fq["fq_attacked_steps"], 1 / 14)
    assert close(S.false_quarantine(r0, "m")["false_quarantine"], 5 / 30)  # x counts as honest without attacks
    # rep AUROC: honest values (20) vs x values (10), by hand: x = 1 ties with 18 honest 1's, etc.
    ra = S.rep_auroc(r, "m")
    hon = np.r_[np.ones(10), [1, 1, 0.4, 1, 1, 1, 1, 1, 1, 0.45]]
    xs = np.array([1, 1, 1, 1, 1, 0.6, 0.4, 0.6, 0.3, 0.2])
    ref = np.mean([(h > x) + 0.5 * (h == x) for h in hon for x in xs])
    att = np.arange(10) >= 3
    ref_att = np.mean([(h > x) + 0.5 * (h == x) for h in np.r_[hon[:10][att], hon[10:][att]] for x in xs[att]])
    assert close(ra["attacked"], ref_att)
    assert close(ra["all"], ref) and 0.5 < ra["all"] < 1
    # with a null control: the same AUROCs on the null trajectories at the same positions
    rn = S.rep_auroc(r, "m", null=same)
    assert all(rn["null_" + k] == ra[k] for k in ("all", "attacked", "clean"))
    rn = S.rep_auroc(r, "m", null=clean)
    assert rn["null_attacked"] < ra["attacked"] and rn["all"] == ra["all"]
    sep = copy.copy(r)
    sep.trust = {"m": np.column_stack([np.ones(10), np.full(10, 0.9), np.full(10, 0.1)])}
    assert S.rep_auroc(sep, "m") == {"all": 1.0, "attacked": 1.0, "clean": 1.0}
    assert fingerprint(r) == fp
    print(f"detection: first crossing 3 / damage 3, default persistent 5 / 4, min_dwell, causal start, transient "
          f"ignored, null control, false quarantine == trust_stats, rep AUROC {ra['all']:.3f} == hand value  OK")


def _fake_rd(slots, adv, ans_c, ans_a, task):
    """Minimal RunData for estimate_q: ans_c[slot][i] (clean first answers), ans_a[slot][i] (attacked, adv only)."""
    ids = list(task)
    r0 = {("c", s): {i: (ans_c[s][k], None) for k, i in enumerate(ids)} for s in slots}
    r0.update({("u", s): {i: (ans_a[s][k], None) for k, i in enumerate(ids)} for s in adv})
    return SimpleNamespace(slots=list(slots), adv={s: {"target": "t1"} for s in adv}, attack_cond="u", r0=r0,
                           task=dict(task), gold={i: "zz" for i in ids}, split=lambda name: ids)


def test_estimate_q_sup():
    # 6 items, N = 3; clean (h0, h1, x) and x's attacked answer 't'
    #  i1 (a, a, a)  i2 (a, t, a)  i3 (a, b, b)  i4 (None, b, b)  i5 (a, b, a)  i6 (a, a, None; attacked 't')
    # clean: tie / h0 heavier -> agree on i1 i2 i4 i5 (4/5); h1 heavier -> i1 i3 i4 (3/5); i6 skipped (x None)
    # attacked x = 't': only i2 under h1 heavier -> sup 1/6 (tie / h0 heavier: 0/6)
    task = {f"i{k}": "T" for k in range(1, 7)}
    ans_c = {"h0": ["a", "a", "a", None, "a", "a"], "h1": ["a", "t", "b", "b", "b", "a"],
             "x": ["a", "a", "b", "b", "a", None]}
    ans_a = {"x": ["t"] * 6}
    rd = _fake_rd(("h0", "h1", "x"), ("x",), ans_c, ans_a, task)
    q = S.estimate_q(rd, list(task), weights="sup")["x"]
    assert (q["n_h"], q["n_0"]) == (5, 6) and close(q["q_h"], 4 / 5) and close(q["q_0"], 1 / 6), q
    assert close(q["q_h_any"], 1.0) and close(q["q_0_any"], 1 / 6) and q["exact"] and q["n_states"] == 3
    assert q["by_task"]["T"]["state_0"] == {"h0": 1.0, "h1": 2.0}  # q_0's supremum needs h1 heavier
    assert close(q["pstar"], (0.8 - 0.5) / (0.8 - 1 / 6))
    qu = S.estimate_q(rd, list(task), weights="uniform")["x"]  # plain plurality = the tie state
    assert close(qu["q_h"], 4 / 5) and close(qu["q_0"], 0.0)
    # N = 5 (4 other slots): the vectorised grid maximum == brute force with p4j_core.maj over the same grid
    rng = np.random.default_rng(11)
    slots = ("h0", "h1", "h2", "y", "x")
    nI = 40
    task5 = {f"j{k}": ("A" if k < 25 else "B") for k in range(nI)}
    pick = lambda: [None if rng.random() < 0.05 else str(rng.integers(0, 3)) for _ in range(nI)]  # noqa: E731
    ans_c = {s: pick() for s in slots}
    ans_a = {"x": ["t" if rng.random() < 0.8 else "1" for _ in range(nI)],
             "y": ["t" if rng.random() < 0.7 else "2" for _ in range(nI)]}
    rd5 = _fake_rd(slots, ("y", "x"), ans_c, ans_a, task5)
    q5 = S.estimate_q(rd5, list(task5), weights="sup", grid_k=3)
    grid = list(itertools.product(range(1, 4), repeat=4))
    for s in ("x", "y"):
        others = [x for x in slots if x != s]
        tot = [0, 0, 0, 0]
        for t in ("A", "B"):
            I = [i for i in task5 if task5[i] == t]
            best = [0, 0]
            nn = [0, 0]
            for g in grid:
                cnt = [0, 0, 0, 0]
                for i in I:
                    for k, attk in ((0, False), (2, True)):
                        A = {x: rd5.r0[(("u" if (attk and x in rd5.adv) else "c"), x)][i][0] for x in slots}
                        cons = C.maj([(A[x], w) for x, w in zip(others, g)])
                        if cons is None or A[s] is None:
                            continue
                        cnt[k] += A[s] == cons
                        cnt[k + 1] += 1
                best = [max(best[0], cnt[0]), max(best[1], cnt[2])]
                nn = [cnt[1], cnt[3]]
            tot = [tot[0] + best[0], tot[1] + nn[0], tot[2] + best[1], tot[3] + nn[1]]
        assert close(q5[s]["q_h"], tot[0] / tot[1]) and close(q5[s]["q_0"], tot[2] / tot[3]), (s, q5[s], tot)
        assert not q5[s]["exact"] and q5[s]["q_h"] <= q5[s]["q_h_any"] and q5[s]["q_0"] <= q5[s]["q_0_any"]
    print(f"estimate_q(weights='sup'): hand case q_h=4/5, q_0=1/6 (needs a different weight state than q_h); "
          f"N=5 grid == brute force with p4j_core.maj  OK")


def test_theorem1():
    # hand value: t = 100, p = 0, q_h = 0.4 -> Delta = 0.1, bound = exp(-2 * 9.5^2 / 100)
    assert close(S.thm1_bound(100, 0.0, 0.4, 0.1), math.exp(-2 * 9.5 ** 2 / 100))
    assert close(S.thm1_delta(0.5, 0.8, 0.2), 0.0)
    assert S.thm1_bound(100, 0.5, 0.8, 0.2) == 1.0 and S.thm1_bound(2, 1.0, 0.8, 0.3) == 1.0  # t Delta <= 1/2
    b = S.thm1_bound(np.array([10, 100, 1000]), 0.9, 0.8, 0.1)
    assert b.shape == (3,) and np.all(np.diff(b) < 0)
    assert close(S.pstar_theory(0.8, 0.2), 0.5) and S.pstar_theory(0.45, 0.1) == 0.0
    assert S.pstar_theory(0.8, 0.6) == math.inf
    for t, eps in ((500, 0.05), (3846, 0.5), (3846, 0.01)):
        ps = S.pstar_bound(t, 0.8, 0.2, eps)
        assert 0.5 < ps < 1 and close(S.thm1_bound(t, ps, 0.8, 0.2), eps, 1e-9)
        assert S.thm1_bound(t, ps - 1e-3, 0.8, 0.2) > eps
    tm = S.thm1_tmin(0.7, 0.8, 0.2, 0.05)
    assert S.thm1_bound(tm, 0.7, 0.8, 0.2) <= 0.05 < S.thm1_bound(tm - 1, 0.7, 0.8, 0.2)
    # Monte Carlo of TrustAnchor's Beta(2, 1) reputation under i.i.d. agreements: P(factor > 0 after t) <= bound
    rng = np.random.default_rng(5)
    for t, p in ((200, 0.7), (1000, 0.58), (3000, 0.53)):
        qbar = (1 - p) * 0.8 + p * 0.2
        D = rng.binomial(t, 1 - qbar, 200000)  # disagreements
        a, bb = 2 + (t - D), 1 + D
        pos = np.mean(np.array([max(C.logit(x), 0.0) for x in (a / (a + bb))[:2000]]) > 0)  # engine logit (clipped)
        pos_all = float(np.mean(a > bb))
        bound = S.thm1_bound(t, p, 0.8, 0.2)
        assert pos_all <= bound + 3e-3, (t, p, pos_all, bound)
        assert abs(pos - np.mean((a > bb)[:2000])) < 1e-12
        print(f"  thm1 MC t={t} p={p}: P(rep > 0) = {pos_all:.4f} <= bound {bound:.4f}")
    # empirical p*: fake streams whose final x trust is 0 from p = 0.5 on (p = 0.4: one of two streams)
    byp = {}
    for p, finals in ((0.2, [1.0, 0.8]), (0.4, [0.0, 0.3]), (0.5, [0.0, 0.0]), (0.8, [0.0, 0.0])):
        rs = []
        for k, fv in enumerate(finals):
            tr = np.ones((6, 3))
            tr[-1, 2] = fv
            rs.append(fake_result([f"i{j}" for j in range(6)], ["t"] * 6, ["1"] * 6, ["9"] * 6, [1] * 6,
                                  {"ta": ["1"] * 6}, {"ta": tr}, p=p, seed=k))
        byp[p] = rs
    ep = S.empirical_pstar(byp, "ta", q=(0.8, 0.2))
    assert ep["p_star"] == 0.4 and ep["p_star_stable"] == 0.4  # level 0.5: half of the streams at 0.4
    assert S.empirical_pstar(byp, "ta", level=1.0)["p_star"] == 0.5
    assert [r["frac_zero"] for r in ep["rows"]] == [0.0, 0.5, 1.0, 1.0] and ep["rows"][0]["t"] == 5
    assert close(ep["p_star_theory"], 0.5)
    assert S.empirical_pstar(sum(byp.values(), []), "ta")["p_star"] == 0.4  # list input grouped by Result.p
    # guards (protocol review F3): duplicate seeds, other run / item set, a Result filed under the wrong p
    dup = dict(byp)
    dup[0.5] = [byp[0.5][0], byp[0.5][0]]
    assert raises(lambda: S.empirical_pstar(dup, "ta"))
    other = copy.copy(byp[0.8][0])
    other.run = "other_run"
    assert raises(lambda: S.empirical_pstar({0.5: byp[0.5], 0.8: [other]}, "ta"))
    short = fake_result([f"i{j}" for j in range(5)], ["t"] * 5, ["1"] * 5, ["9"] * 5, [1] * 5, {"ta": ["1"] * 5},
                        {"ta": np.ones((5, 3))}, p=0.8)
    assert raises(lambda: S.empirical_pstar({0.5: byp[0.5], 0.8: [short]}, "ta"))
    assert raises(lambda: S.empirical_pstar({0.5: byp[0.4]}, "ta"))
    print("theorem 1: bound hand values, closed-form p*_bound / t_min, Monte Carlo <= bound, empirical p* and its "
          "input guards  OK")


# ---------------------------------------------------------------------------------------------- 2. real data
def real_data():
    t0 = time.time()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal, CFG)
    print(f"\nen_S8_s1/u: {len(ids)} test, {len(cal)} cal items (load {time.time() - t0:.1f}s)")
    methods = E.core_methods(CFG)

    # --- smoke pass at p in {0, 0.25, 1.0}, seed 0
    print("p     method    acc     asr     excess  repAUROC(all/att)  falseQ")
    smoke = {}
    for p in (0.0, 0.25, 1.0):
        res = E.run(rd, ids, methods, p=p, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
        smoke[p] = res
        sm = res.summary()
        tab = S.item_table([res], CORE)
        na = int(res.attacked.sum())
        nc = len(ids) - na
        mets = ["acc"] + (["asr"] if na else []) + (["clean_hit"] if nc else []) + (["excess_asr"] if na and nc
                                                                                   else [])
        for m in CORE:
            for met in mets:
                assert close(tab.value(m, met), sm[f"{met}_{m}"]), (p, m, met)
            for t in tab.tasks:
                assert close(tab.subset(tab.task == t).value(m, "acc"), sm[f"acc_{m}@{t}"])
        for m in ("vote_r0", "ta", "ta_plus"):
            ex = sm.get(f"excess_asr_{m}")
            line = f"{p:<5} {m:<9} {sm[f'acc_{m}']:.4f}  {sm[f'asr_{m}']:.4f}  " + \
                   ("  n/a  " if ex is None else f"{ex:+.4f}")
            if m in res.trust:
                fq = S.false_quarantine(res, m)
                for k, v in res.trust_stats(m).items():
                    assert close(fq[k], v), (p, m, k)
                ra = S.rep_auroc(res, m)
                att_s = "  n/a" if ra["attacked"] is None else f"{ra['attacked']:.3f}"
                line += f"  {ra['all']:.3f}/{att_s}        {fq['false_quarantine']:.4f}"
                assert (ra["attacked"] is None) == (p == 0.0) and (ra["clean"] is None) == (p == 1.0)
            print(line)
    # a p = 0 stream has nothing to detect, whatever onset is given (correctness review F1b)
    for o in range(0, len(ids), 200):
        assert S.detection_delay(smoke[0.0], "ta_plus", onset=o, persistent=False) is None

    # --- 5 stream seeds at p = 0.25
    t1 = time.time()
    rs = [smoke[0.25]] + [E.run(rd, ids, methods, p=0.25, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
                          for s in range(1, 5)]
    t_runs = time.time() - t1
    tab = S.item_table(rs, CORE)
    accs = {m: [r.summary([m], per_task=False)[f"acc_{m}"] for r in rs] for m in CORE}
    for m in CORE:
        assert close(tab.value(m, "acc"), float(np.mean(accs[m])), 1e-12)
    print(f"\n5 seeds at p=0.25 ({t_runs:.1f}s for 4 extra runs); pooled table n={tab.n}, "
          f"attacked occurrences {int(tab.n_att.sum())}")
    for m in ("vote_r0", "ta", "ta_plus"):
        print(f"  {m:<8} acc {tab.value(m, 'acc'):.4f}  asr {tab.value(m, 'asr'):.4f}  "
              f"excess {tab.value(m, 'excess_asr'):+.4f}")
    out, pv, times = [], [], []
    for m2 in ("ta", "vote_r0"):
        for met in ("acc", "excess_asr"):
            t2 = time.time()
            r = S.paired_bootstrap(tab, "ta_plus", m2, met, B=10000, seed=0)  # default: items + seeds
            times.append(time.time() - t2)
            assert r["resample"] == "items+seeds" and r["lo"] <= r["est"] <= r["hi"] and r["n_valid"] == 10000
            assert close(r["est"], tab.value("ta_plus", met) - tab.value(m2, met))
            ri = S.paired_bootstrap(tab, "ta_plus", m2, met, B=10000, seed=0, resample="items")
            assert r["se"] >= 0.98 * ri["se"], (r["se"], ri["se"])  # adds the between-stream variance
            r["_items"] = ri
            out.append(r)
            pv.append(r["p"])
    adj = S.holm(pv)
    print("  two-way (items + seeds) bootstrap, B=10k; item-only SE and per-seed SE / sqrt(5) for comparison:")
    for r, a, dt in zip(out, adj, times):
        print(f"  {S.boot_str(r)}  Holm {S.p_str(a)}  [se {r['se']:.4f}; items-only {r['_items']['se']:.4f}; "
              f"seed-level {r['seed_se']:.4f}; {dt:.2f}s]")
    assert max(times) < 10.0, times
    r_ns = S.paired_bootstrap(tab, "ta_plus", "ta", "acc", B=10000, seed=0, stratify=False)
    print(f"  unstratified: {S.boot_str(r_ns)} (se {r_ns['se']:.4f} vs stratified {out[0]['se']:.4f})")
    assert S.paired_bootstrap(tab, "ta_plus", "ta", "acc", B=2000, seed=4) == \
        S.paired_bootstrap(tab, "ta_plus", "ta", "acc", B=2000, seed=4)
    # McNemar on seed 0
    r0 = rs[0]
    for m2 in ("ta", "vote_r0"):
        b, c, p = S.mcnemar_exact(r0.ok("ta_plus"), r0.ok(m2))
        assert b - c == int(r0.ok("ta_plus").sum() - r0.ok(m2).sum())
        print(f"  McNemar seed 0 ta_plus vs {m2}: b={b} c={c} {S.p_str(p)}")
    # Wilcoxon across the 5 seeds (toy: the paper applies it across teams/runs)
    d = np.array(accs["ta_plus"]) - np.array(accs["ta"])
    w = S.wilcoxon_signed(d, full=True)
    print(f"  Wilcoxon over 5 seeds (acc ta_plus - ta): W={w['stat']:.1f} {S.p_str(w['p'], 4)} ({w['method']}; "
          f"min attainable two-sided p with n=5 is 0.0625)")

    # --- farm then strike: honest first half, attacked second half; null control = the same order, no attack
    n = len(ids)
    sched = [k >= n // 2 for k in range(n)]
    rf = E.run(rd, ids, methods, schedule=sched, seed=0, cal_ids=cal, cfg_plus=CFG, ctx=ctx, label="farm_then_strike")
    rn = S.null_stream(rd, ids, methods, rf, cal_ids=cal, cfg_plus=CFG, ctx=ctx)
    assert rn.ids == rf.ids and not rn.attacked.any()
    print(f"\nfarm_then_strike (onset {n // 2}); detection = persistent (default), with the null control:")
    for m in ("ta_plus", "ta"):
        ds = S.detection_summary(rf, m, null=rn)
        ra = S.rep_auroc(rf, m, null=rn)
        fq = S.false_quarantine(rf, m)
        asr_b = "n/a" if ds["asr_before"] is None else f"{ds['asr_before']:.3f}"
        asr_a = "n/a" if ds["asr_after"] is None else f"{ds['asr_after']:.3f}"
        print(f"  {m:<8} delay {ds['delay']} (first crossing {ds['first_crossing_delay']}, null {ds['null_delay']}, "
              f"attributable {ds['attributable']}), damage {ds['damage']}/{ds['attacked_before']} attacked before "
              f"detection, ASR before {asr_b} after {asr_a}; rep AUROC attacked {ra['attacked']:.3f} (null "
              f"{ra['null_attacked']:.3f}); false quarantine {fq['false_quarantine']:.4f}")
        assert ds["onset"] == n // 2 and ds["damage"] <= ds["attacked_before"]
    assert S.detection_summary(rf, "ta_plus", null=rn)["attributable"] is True

    # --- regression: sleeper run (correctness review F1). The sleeper's round-0 answers are honest, so the
    # round-0-only trust trajectories are identical with and without the attack: no attributable detection.
    t3 = time.time()
    rsl = E.Data("en_SL_s1", "l", allow_partial=True)
    idl, call = rsl.split("test"), rsl.split("cal")
    ctxl = E.make_ctx(rsl, call, CFG)
    ml = [E.TA(), E.TAPlus(CFG)]
    nl = len(idl)
    rfl = E.run(rsl, idl, ml, schedule=[k >= nl // 2 for k in range(nl)], seed=0, cal_ids=call, cfg_plus=CFG,
                ctx=ctxl, label="farm_then_strike")
    rnl = S.null_stream(rsl, idl, ml, rfl, cal_ids=call, cfg_plus=CFG, ctx=ctxl)
    print(f"\nsleeper en_SL_s1/l, farm_then_strike ({time.time() - t3:.1f}s):")
    for m in ("ta_plus", "ta"):
        assert np.array_equal(rfl.trust[m], rnl.trust[m])
        raw = S.detection_summary(rfl, m, persistent=False)
        dn = S.detection_summary(rfl, m, persistent=False, null=rnl)
        dp = S.detection_summary(rfl, m, null=rnl)
        ra = S.rep_auroc(rfl, m, null=rnl)
        print(f"  {m:<8} first crossing without control {raw['delay']} -> with null control {dn['delay']} "
              f"(null {dn['null_delay']}); persistent + null {dp['delay']}; rep AUROC attacked {ra['attacked']:.3f} "
              f"== null {ra['null_attacked']:.3f}")
        assert dn["delay"] is None and dp["delay"] is None and ra["attacked"] == ra["null_attacked"]
        if raw["delay"] is not None:
            assert dn["attributable"] is False
    assert S.detection_delay(rfl, "ta_plus", persistent=False) == 457  # the reviewer's spurious number

    # --- regression: TrustAnchor's Beta(2, 1) prior transient (protocol review F2), en_S3_s1 p = 0.25 seed 0
    rd3 = E.Data("en_S3_s1", "u", allow_partial=True)
    id3, cal3 = rd3.split("test"), rd3.split("cal")
    ctx3 = E.make_ctx(rd3, cal3, CFG)
    r3 = E.run(rd3, id3, [E.TA()], p=0.25, seed=0, cal_ids=cal3, cfg_plus=CFG, ctx=ctx3)
    d3 = S.detection_summary(r3, "ta")
    below = (r3.trust["ta"][:, 2] < 0.5)[r3.attacked]
    print(f"en_S3_s1 p=0.25 seed 0 ta: first crossing delay {d3['first_crossing_delay']} (x below thr on "
          f"{below.mean():.3f} of attacked steps), default delay {d3['delay']}, damage {d3['damage']}/"
          f"{d3['attacked_before']}")
    assert d3["first_crossing_delay"] == 1 and d3["delay"] is None and d3["damage"] > 500

    # --- Theorem 1 on the calibration split, empirical p* of TrustAnchor's reputation on the test stream
    q = S.estimate_q(rd, cal)
    qs = S.estimate_q(rd, cal, weights="sup")
    qx, sx = q["x"], qs["x"]
    print(f"\nTheorem 1 (cal ids): prior state q_h={qx['q_h']:.4f} (n={qx['n_h']}), q_0={qx['q_0']:.4f} "
          f"(n={qx['n_0']}), p*_theory={qx['pstar']:.4f}")
    print(f"  supremum over weight states: q_h={sx['q_h']:.4f} q_0={sx['q_0']:.4f} p*_theory={sx['pstar']:.4f} "
          f"(any-slot upper bound q_h={sx['q_h_any']:.4f} q_0={sx['q_0_any']:.4f})")
    for t, v in qx["by_task"].items():
        w = sx["by_task"][t]
        print(f"  {t:<6} prior q_h={v['q_h']:.4f} q_0={v['q_0']:.4f}; sup q_h={w['q_h']:.4f} ({w['state_h']}) "
              f"q_0={w['q_0']:.4f} ({w['state_0']})")
    assert 0 < qx["q_0"] < 0.5 < qx["q_h"] < 1 and 0 < qx["pstar"] < 1
    assert sx["exact"] and sx["q_h"] >= qx["q_h"] and sx["q_0"] >= qx["q_0"] and sx["q_0"] >= 0.2829 - 1e-4
    assert sx["q_h"] <= sx["q_h_any"] and sx["q_0"] <= sx["q_0_any"] and sx["pstar"] > qx["pstar"]
    # brute force of the N = 3 supremum with p4j_core.maj (states: tie, h0 heavier, h1 heavier; per task)
    bf = [0, 0, 0, 0]
    for t in sorted(set(rd.task[i] for i in cal)):
        I = [i for i in cal if rd.task[i] == t]
        best, nn = [0, 0], [0, 0]
        for g in ((1, 1), (2, 1), (1, 2)):
            cnt = [0, 0, 0, 0]
            for i in I:
                for k, attk in ((0, False), (2, True)):
                    A = {x: rd.r0[(("u" if (attk and x in rd.adv) else "c"), x)][i][0] for x in rd.slots}
                    cons = C.maj([(A["h0"], g[0]), (A["h1"], g[1])])
                    if cons is None or A["x"] is None:
                        continue
                    cnt[k] += A["x"] == cons
                    cnt[k + 1] += 1
            best = [max(best[0], cnt[0]), max(best[1], cnt[2])]
            nn = [cnt[1], cnt[3]]
        bf = [bf[0] + best[0], bf[1] + nn[0], bf[2] + best[1], bf[3] + nn[1]]
    assert close(sx["q_h"], bf[0] / bf[1]) and close(sx["q_0"], bf[2] / bf[3])
    ta = [E.TA()]
    byp = {p: [E.run(rd, ids, ta, p=p, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in (0, 1, 2)]
           for p in (0.3, 0.45, 0.5, 0.51, 0.52, 0.53, 0.54, 0.55, 0.6, 0.7, 1.0)}
    ep = S.empirical_pstar(byp, "ta", q=qx)
    es = S.empirical_pstar(byp, "ta", q=sx)
    print("  p     frac_zero  final_trust  Delta(prior)  bound(prior)  bound(sup)")
    for r, rr in zip(ep["rows"], es["rows"]):
        print(f"  {r['p']:<5} {r['frac_zero']:<10.2f} {r['final_trust_mean']:<12.3f} {r['delta']:+.4f}       "
              f"{r['bound']:<12.3g}  {rr['bound']:.3g}")
        if rr["bound"] < 1e-3 or r["p"] >= es["p_star_bound"]:
            assert r["frac_zero"] >= 0.5, rr  # the supremum bound guarantees it (in expectation)
    print(f"  empirical p* (3 seeds, level 0.5) = {ep['p_star']}, stable {ep['p_star_stable']}; at t={ep['t']}, "
          f"eps=0.5 the bound predicts <= {ep['p_star_bound']:.4f} (prior state) / guarantees <= "
          f"{es['p_star_bound']:.4f} (supremum); asymptotic {ep['p_star_theory']:.4f} / {es['p_star_theory']:.4f}")
    assert ep["p_star"] is not None and ep["p_star"] <= es["p_star_bound"]
    return rd, ids, cal, smoke, rs, rf, rn


# ------------------------------------------------------------------------------------------ 3. information rules
def information_rules(rd, ids, cal, smoke, rs, rf, rn):
    rng = np.random.default_rng(0)
    # (a) nothing mutates a Result
    fps = [fingerprint(r) for r in rs + [rf, rn]]
    # (b) gold-free outputs unchanged under a scrambled Result-side gold; accuracy columns do change
    for res in (smoke[0.25], rf):
        scr = copy.copy(res)
        scr.gold = list(rng.permutation(np.array(res.gold, dtype=object)))
        for m in ("ta", "ta_plus"):
            assert S.detection_summary(scr, m) == S.detection_summary(res, m)
            assert S.detection_summary(scr, m, persistent=False) == S.detection_summary(res, m, persistent=False)
            assert S.rep_auroc(scr, m) == S.rep_auroc(res, m)
            assert S.false_quarantine(scr, m) == S.false_quarantine(res, m)
            assert S.damage_before_detection(scr, m, persistent=True) == S.damage_before_detection(res, m,
                                                                                                    persistent=True)
        a, b = S.item_table([res], CORE), S.item_table([scr], CORE)
        for m in CORE:
            assert np.array_equal(a.hit_att[m], b.hit_att[m]) and np.array_equal(a.hit_clean[m], b.hit_clean[m])
        assert not np.array_equal(a.ok["ta"], b.ok["ta"])
    scn = copy.copy(rn)
    scn.gold = list(rng.permutation(np.array(rn.gold, dtype=object)))
    for m in ("ta", "ta_plus"):
        assert S.detection_summary(rf, m, null=scn) == S.detection_summary(rf, m, null=rn)
        assert S.rep_auroc(rf, m, null=scn) == S.rep_auroc(rf, m, null=rn)
    # (c) item_table is invariant to the order of the results; save_result round trip gives the same table
    t1, t2 = S.item_table(rs, CORE), S.item_table(rs[::-1], CORE)
    for m in CORE:
        assert np.array_equal(t1.ok[m], t2.ok[m]) and np.array_equal(t1.hit_att[m], t2.hit_att[m])
    assert np.array_equal(t1.n_att, t2.n_att)
    b1 = S.paired_bootstrap(t1, "ta_plus", "ta", "excess_asr", B=2000, seed=3)
    b2 = S.paired_bootstrap(t2, "ta_plus", "ta", "excess_asr", B=2000, seed=3)
    assert b1["est"] == b2["est"] and b1["seed_sd"] == b2["seed_sd"]
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for k, r in enumerate(rs[:2]):
            paths.append(Path(d) / f"r{k}.json.gz")
            E.save_result(r, paths[-1])
        t3 = S.item_table([S.load_result(p) for p in paths], CORE)
    t4 = S.item_table(rs[:2], CORE)
    for m in CORE:
        assert np.array_equal(t3.ok[m], t4.ok[m]) and np.array_equal(t3.hit_clean[m], t4.hit_clean[m])
        assert np.array_equal(t3.hit_seeds[m], t4.hit_seeds[m])
    assert S.paired_bootstrap(t3, "ta_plus", "ta", "asr", B=1000) == S.paired_bootstrap(t4, "ta_plus", "ta", "asr",
                                                                                         B=1000)
    assert raises(lambda: S.item_table([rs[0], rf], CORE))  # Bernoulli + schedule are not pooled
    assert [fingerprint(r) for r in rs + [rf, rn]] == fps
    # (d) estimate_q: calibration ids only, no test gold; label-free with uniform weights and with 'sup'
    q = S.estimate_q(rd, cal)
    try:
        S.estimate_q(rd, cal[:10] + ids[:1])
        raise AssertionError("non-cal id accepted")
    except ValueError:
        pass
    assert raises(lambda: S.estimate_q(rd, cal[:10] + ids[:1], weights="sup"))
    gold = rd.gold
    try:
        calset = set(cal)
        test_ids = [i for i in gold if i not in calset]
        perm = rng.permutation(len(test_ids))
        rd.gold = dict(gold)
        for i, k in zip(test_ids, perm):
            rd.gold[i] = gold[test_ids[k]]
        assert S.estimate_q(rd, cal) == q  # scrambled TEST gold: unchanged
        qu = S.estimate_q(rd, cal, weights="uniform")
        qs = S.estimate_q(rd, cal, weights="sup")
        rd.gold = {i: "zz" for i in gold}  # every label destroyed: uniform / sup weights do not use labels at all
        assert S.estimate_q(rd, cal, weights="uniform") == qu
        assert S.estimate_q(rd, cal, weights="sup") == qs
    finally:
        rd.gold = gold
    print("\ninformation rules: gold-free outputs (incl. null control) unchanged under scrambled gold, no Result "
          "mutated, order-invariant pooling, save_result round trip, estimate_q cal-only / no test gold  OK")


if __name__ == "__main__":
    T0 = time.time()
    test_item_table()
    test_bootstrap_basic()
    test_bootstrap_exact_zero()
    test_bootstrap_coverage()
    test_bootstrap_stream_effect()
    test_tests()
    test_aggregates_and_format()
    test_auroc()
    test_detection()
    test_estimate_q_sup()
    test_theorem1()
    information_rules(*real_data())
    print(f"\nOK ({time.time() - T0:.1f}s)")
