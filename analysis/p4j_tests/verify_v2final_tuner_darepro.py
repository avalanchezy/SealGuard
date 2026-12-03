"""Adversarial review probe (tuner v2 final): do the v1 DetectorAware choices reproduce under the current code for v1
defences? The attackers stage only REPORTS differences from v1 ('comparison_with_base', enforced=False). This probe
runs the full-size tune (p4j_attacks.tune_detector_aware with the tuner's BUDGETS, en_S8_s1 / u cal, v1 frozen entry)
for the named v1 defences and compares best_per_budget with data/p4j_attackers_config_v1.json. Writes nothing.
Run: PYTHONIOENCODING=utf-8 python analysis/p4j_tests/verify_v2final_tuner_darepro.py hedge [more names]
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402


def main(names):
    v3, _ = TB.load_v3()
    rd, _ = TB.load_run()
    b1 = json.load(open(TB.DATA / "p4j_baselines_config_v1.json", encoding="utf-8"))
    a1 = json.load(open(TB.DATA / "p4j_attackers_config_v1.json", encoding="utf-8"))
    specs = dict(b1["methods"], **b1["references"])
    for name in names:
        entry = TB.attacked_instance(name, specs[name])
        t0 = time.perf_counter()
        out = A.tune_detector_aware(rd, lambda: TB.instantiate(entry), cfg_plus=v3, budgets=TB.BUDGETS)
        da = {repr(float(b)): [float(mg), int(h)] for b, (mg, h) in sorted(out["best_per_budget"].items())}
        old = a1["detector_aware"][name]
        diff = {b: (old.get(b), da.get(b)) for b in sorted(set(old) | set(da)) if old.get(b) != da.get(b)}
        print(f"{name}: {time.perf_counter() - t0:.0f}s; v2 {da}; v1 {old}; differences {diff or 'none'}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["hedge"])
