"""Reviewer probe: bootstrap SE vs true sampling SD of the estimator under the null (pooled seeds, heterogeneity)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_stats as S  # noqa: E402

rng = np.random.default_rng(12)
sizes = [400, 300, 300]
n = sum(sizes)
task = np.repeat(["t1", "t2", "t3"], sizes)
R, B = 600, 499
for SEEDS in (1, 5):
    est = {m: [] for m in ("acc", "asr")}
    se = {m: [] for m in ("acc", "asr")}
    rej = {m: 0 for m in ("acc", "asr")}
    for r in range(R):
        pa = rng.beta(2, 1, n)
        ph = rng.beta(1, 2, n)
        att = rng.random((SEEDS, n)) < 0.25
        ok1 = rng.random((SEEDS, n)) < pa
        ok2 = rng.random((SEEDS, n)) < pa
        hit1 = rng.random((SEEDS, n)) < np.where(att, ph, 0.1)
        hit2 = rng.random((SEEDS, n)) < np.where(att, ph, 0.1)
        tab = S.make_table(task, att, {"a": ok1, "b": ok2}, {"a": hit1, "b": hit2})
        for m in est:
            o = S.paired_bootstrap(tab, "a", "b", m, B=B, seed=r)
            est[m].append(o["est"])
            se[m].append(o["se"])
            rej[m] += o["p"] < 0.05
    for m in est:
        print(f"seeds={SEEDS} {m:<4} true SD of est {np.std(est[m]):.5f}  mean bootstrap SE {np.mean(se[m]):.5f}  "
              f"ratio {np.mean(se[m]) / np.std(est[m]):.3f}  type-I {rej[m] / R:.3f}")
