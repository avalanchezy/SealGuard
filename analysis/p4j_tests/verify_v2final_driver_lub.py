"""Adversarial review probe (driver, v2 final): job_adaptive skips a defence whose trust() is None (cpwbft*: 'nothing
for an adaptive attacker to read'), but does job_lub (largest_undetected_budget, same defence list) skip it too?

Dev mode, temp root, en_S8_s1 / u, 60 test items, seed 0, defence cpwbft; in-process (as --jobs 1). Then
stats_adaptive on that tag: does the skipped defence show up as an adaptive unit (with a 'largest undetected budget')?

Run: python analysis/p4j_tests/verify_v2final_driver_lub.py
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402


def main():
    root = Path(tempfile.mkdtemp(prefix="p4j_v2final_lub_"))
    v3, h = PJ.load_v3()
    spec = dict(mode="dev", v3=v3, v3_sha=h, vote={}, ds={}, gsafe={}, competitors={}, ablations={}, extra=[],
                attackers=None, prov_id="probe", root=str(root))
    PJ._init_worker(spec)
    print("cpwbft in dev defences:", "cpwbft" in PJ.defences(spec))
    job = dict(kind="lub", run="en_S8_s1", cond="u", seed=0, max_items=60, defence="cpwbft")
    out = PJ._run_job(job)
    print("job_lub ok:", out["ok"], "| out:", (out.get("out") or out.get("error"))
          if not out["ok"] or out["out"] is None else {k: out["out"][0][k] for k in
                                                         ("best_budget_strict", "best_budget_baseline", "file")})
    tag = PJ.run_tag("en_S8_s1", "u", 60)
    st = PJ.stats_adaptive(PJ.Paths(str(root), True).results / "adaptive" / tag)
    u = (st or {}).get("units", {}).get("cpwbft")
    print("stats_adaptive unit 'cpwbft':", None if u is None else dict(settings=len(u["settings"]), lub=u["lub"]))
    print("root:", root)


if __name__ == "__main__":
    main()
