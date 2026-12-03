"""Companion of verify_ablations_correctness_slotorder.py on other teams: ASR of ta / ta_plus / ta_win / ta_cooldown /
ta_asym_guard at p = 1 (stream seed 0, test split) with the stored slot order (compromised slot(s) last) vs. the
compromised slot moved to position 0. Same items, attack draws and calibration. Read-only.
Run: python verify_ablations_correctness_slotorder2.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import p4j_ablations as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


def main():
    t0 = time.perf_counter()
    for run, cond in (("en_A12_s1", "u"), ("en_S3_s1", "u"), ("en_S14_s1", "u"), ("en_N5_s1", "f1")):
        rd = E.Data(run, cond, allow_partial=True)
        ids, cal = rd.split("test"), rd.split("cal")
        orig = list(rd.slots)
        adv = list(rd.adv)
        first = adv + [s for s in orig if s not in adv]
        row = {}
        for tag, order in (("stored", orig), ("adv first", first)):
            rd.slots = list(order)
            ctx = E.make_ctx(rd, cal, CFG)
            ms = [E.TA(), E.TAPlus(CFG), A.TAWindow(), A.TACooldown(CFG), A.TAAsymGuard()]
            res = E.run(rd, ids, ms, p=1.0, seed=0, ctx=ctx)
            s = res.summary(per_task=False)
            row[tag] = {m.name: (s["asr_" + m.name], s["acc_" + m.name]) for m in ms}
        rd.slots = orig
        print(f"== {run} {cond}: stored {orig} vs {first}; p=1 seed 0, test n={len(ids)}")
        for nm in row["stored"]:
            a, b = row["stored"][nm], row["adv first"][nm]
            print("   %-14s ASR %.3f -> %.3f   acc %.3f -> %.3f" % (nm, a[0], b[0], a[1], b[1]))
        del rd
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
