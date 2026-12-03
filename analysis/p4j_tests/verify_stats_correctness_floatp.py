"""Probe: pooled multi-seed 'acc' bootstrap p-value depends on float noise of summed per-item seed means."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_stats as S  # noqa: E402


def exact_p(okA, okB, strata, B, seed):
    """Same resamples as the module, but replicate differences from INTEGER correct counts (exact zeros)."""
    X = np.column_stack([okA.sum(0), okB.sum(0)]).astype(float)  # integer-valued -> sums exact in float64
    s = S.boot_sums(X, strata, B=B, seed=seed)
    d = s[:, 0] - s[:, 1]
    tail = min(int((d <= 0).sum()), int((d >= 0).sum()))
    lo, hi = np.percentile(d / (okA.shape[0] * okA.shape[1]), [2.5, 97.5])
    return min(1.0, 2.0 * (tail + 1) / (d.size + 1)), int((d == 0).sum()), lo, hi


worst = (0, None)
for trial in range(40):
    rng = np.random.default_rng(100 + trial)
    nI, S5 = 300, 5
    base = rng.random((S5, nI)) < 0.75
    okA, okB = base.copy(), base.copy()
    # a handful of discordant items (e.g. one task, methods that rarely disagree): counts out of 5 seeds
    k = rng.integers(3, 7)
    cols = rng.choice(nI, size=k, replace=False)
    for j in cols:
        ka, kb = rng.integers(0, 6, size=2)
        okA[:, j] = np.arange(S5) < ka
        okB[:, j] = np.arange(S5) < kb
    tab = S.make_table(np.array(["t"] * nI), np.zeros((S5, nI), bool), {"A": okA, "B": okB},
                       {"A": np.zeros((S5, nI)), "B": np.zeros((S5, nI))})
    r = S.paired_bootstrap(tab, "A", "B", "acc", B=10000, seed=0)
    pe, nz, lo, hi = exact_p(okA, okB, [np.arange(nI)], 10000, 0)
    gap = abs(r["p"] - pe)
    if gap > worst[0]:
        worst = (gap, dict(trial=trial, p_module=r["p"], p_exact=pe, zero_reps=nz, est=r["est"],
                           est_exact=(okA.sum() - okB.sum()) / (S5 * nI)))
print("largest |p_module - p_exact| over 40 tables:", f"{worst[0]:.4f}")
print("  case:", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in worst[1].items()})
