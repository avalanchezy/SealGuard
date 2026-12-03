"""Reviewer probe (p4j_tune_baselines, stage attackers): wall time of p4j_attacks.tune_detector_aware against ONE
defence on the full EN-S8 cal folds with the tuner's budgets, restricted to stream seed 1 (1/3 of the full tune's
streams: 2 folds x 6 budgets x 16 settings = 192 streams). Multiply by 3 for the full per-defence cost.
argv[1]: defence name (default-config entry or ta / ta_plus). Read-only.
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

if __name__ == "__main__":
    name = sys.argv[1]
    v3, _ = TB.load_v3()
    rd = E.Data(TB.TUNE_RUN, TB.TUNE_COND, allow_partial=True)
    specs = TB.default_specs()
    specs.update(TB.reference_specs(v3))
    entry = specs[name]
    t = time.perf_counter()
    out = A.tune_detector_aware(rd, lambda: TB.instantiate(entry), cfg_plus=v3, seeds=(1,), budgets=TB.BUDGETS)
    dt = time.perf_counter() - t
    print(f"{name}: {len(out['rows'])} streams in {dt:.0f}s -> full tune (3 seeds) ~{3 * dt / 60:.1f} min; "
          f"best_per_budget(seed 1 only) {out['best_per_budget']}")
