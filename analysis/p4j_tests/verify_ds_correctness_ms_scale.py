"""Adversarial probe 9: does the dsK_batch inferior-local-optimum effect persist for prior_scale 0.1 / 0.3?"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402
from verify_ds_correctness_multistart import DSClassMS  # noqa: E402

for run in ("en_F_s1", "en_S32_s1", "en_ADS_s1", "en_S3_s1", "en_S8_s1"):
    rd = E.Data(run, "u", allow_partial=True)
    ids = rd.split("test")
    for p in (0.25, 1.0):
        out = []
        for sc in (0.1, 0.3):
            a, b = D.DSClass("batch", sc, name="k"), DSClassMS(prior_scale=sc)
            res = E.run(rd, ids, [a, b], p=p, seed=0)
            s = res.summary(per_task=False)
            out.append(f"s={sc}: module {s['acc_k']:.4f}/{s['asr_k']:.3f} multistart {s['acc_dsK_batch_ms']:.4f}/"
                       f"{s['asr_dsK_batch_ms']:.3f} gain {b.chosen.get('nli')}")
        print(f"{run} p={p}: " + " | ".join(out))
print("SCALE DONE")
