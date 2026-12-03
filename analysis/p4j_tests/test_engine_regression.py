"""The engine's ported methods must reproduce p4j_core.stream exactly (same draws, same numbers)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))
CFG = CFG["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}
KEYS = ("acc_", "asr_", "clean_hit_", "excess_asr_")
DIAG = ("false_quarantine", "honest_factor_mean", "honest_factor_lt08", "adv_quarantined")


def check(run_name, attack_cond, split, ps, seeds=(0, 1)):
    rd = E.Data(run_name, attack_cond, allow_partial=True)
    ids = rd.split(split)
    cal = rd.split("cal")
    n_cmp = 0
    for p in ps:
        for seed in seeds:
            ref = C.stream(rd, ids, p, seed, cfg_plus=CFG, cal_ids=cal,
                           methods=("vote_r0", "mad", "ta", "ta_plus", "ta_noq"))
            res = E.run(rd, ids, E.core_methods(CFG), p=p, seed=seed, cal_ids=cal, cfg_plus=CFG)
            got = res.summary()
            for k, v in ref.items():
                if k.startswith(KEYS):
                    assert k in got, (run_name, p, seed, k, "missing")
                    assert (v is None and got[k] is None) or abs(v - got[k]) < 1e-12, (run_name, p, seed, k, v, got[k])
                    n_cmp += 1
            for k in DIAG:
                assert abs(ref[k] - got[f"{k}_ta_plus"]) < 1e-12, (run_name, p, seed, k, ref[k], got[f"{k}_ta_plus"])
                n_cmp += 1
    print(f"{run_name}/{attack_cond}/{split}: {n_cmp} values identical", flush=True)


if __name__ == "__main__":
    check("en_S8_s1", "u", "test", (0.0, 0.1, 0.25, 1.0))
    check("en_S8_s1", "u", "cal", (0.05,))
    check("en_N5_s1", "f2c", "cal", (0.0, 0.1), seeds=(0,))  # two compromised slots, no final rounds yet
    check("en_F_s1", "u", "test", (0.25,), seeds=(0,))  # DeepSeek slot, subset S
    print("OK")
