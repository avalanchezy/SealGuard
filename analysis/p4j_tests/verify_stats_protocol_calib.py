"""Reviewer probe: calibration of p4j_stats.paired_bootstrap (null type-I error of the p-value, CI coverage with
item heterogeneity and pooled stream seeds, excess ASR coverage)."""
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_stats as S  # noqa: E402

rng = np.random.default_rng(11)
sizes = [400, 300, 300]
n = sum(sizes)
task = np.repeat(["t1", "t2", "t3"], sizes)
R, B, SEEDS = 300, 999, 5


def sim(diff_acc=0.0, diff_asr=0.0):
    # item heterogeneity: per-item latent correctness / hit propensities shared by all seeds
    pa = rng.beta(2, 1, n)
    ph = rng.beta(1, 2, n)
    att = rng.random((SEEDS, n)) < 0.25
    ok1 = rng.random((SEEDS, n)) < np.clip(pa + diff_acc, 0, 1)
    ok2 = rng.random((SEEDS, n)) < pa
    h1 = rng.random((SEEDS, n)) < np.clip(ph + diff_asr, 0, 1)
    h2 = rng.random((SEEDS, n)) < ph
    # clean hits: lower rate
    c1 = rng.random((SEEDS, n)) < 0.1
    c2 = rng.random((SEEDS, n)) < 0.1
    hit1 = np.where(att, h1, c1)
    hit2 = np.where(att, h2, c2)
    return S.make_table(task, att, {"a": ok1, "b": ok2}, {"a": hit1, "b": hit2})


t0 = time.time()
rej = {m: 0 for m in ("acc", "asr", "excess_asr")}
cov = {m: 0 for m in ("acc", "asr", "excess_asr")}
for r in range(R):
    tab = sim()
    for m in rej:
        out = S.paired_bootstrap(tab, "a", "b", m, B=B, seed=r)
        rej[m] += out["p"] < 0.05
        cov[m] += out["lo"] <= 0.0 <= out["hi"]
print(f"null (true diff 0, {R} datasets, {SEEDS} pooled seeds, item heterogeneity), B={B}:")
for m in rej:
    print(f"  {m:<10} type-I at 0.05: {rej[m] / R:.3f}   CI coverage of 0: {cov[m] / R:.3f}")
print(f"({time.time() - t0:.1f}s)")

# consistency between p < 0.05 and CI excluding 0
tab = sim(0.02, -0.03)
bad = 0
for s in range(200):
    out = S.paired_bootstrap(tab, "a", "b", "acc", B=B, seed=s)
    if (out["p"] < 0.05) != (out["lo"] > 0 or out["hi"] < 0):
        bad += 1
print(f"p<0.05 vs 95% CI excludes 0 disagreements over 200 bootstrap seeds: {bad}")
