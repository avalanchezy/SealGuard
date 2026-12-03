"""Adversarial review probe (driver, v2 final): are our ablations (group 'ours-ablation') marked in every table that
lists them, and kept out of the baseline tables?

Copies a dev results root (matrix + adaptive statistics of en_S8_s1_u_n300 produced by p4_journal.py) to a temp dir,
adds one schedules statistics file with farm-then-strike detection rows for a baseline (hedge), ours (ta_plus) and an
ablation (ta_win) in the format stats_schedules writes, regenerates the tables with the CURRENT driver (dev,
--allow-code-change on the copy) and reports, per table file, the ablation rows and whether they carry any
ours-ablation marker (a group column / label). Nothing is written under data/.

Run: python analysis/p4j_tests/verify_v2final_driver_tables.py <dev root with p4j_results_dev/stats>
"""
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402


def det(n=2):
    return dict(n=n, detected=1.0, delay_median=40.0, delay_mean=40.0, damage_mean=3.0, raw_detected=1.0,
                null_detected=0.0, first_crossing_delay_median=30.0)


def main():
    src = Path(sys.argv[1])
    tmp = Path(tempfile.mkdtemp(prefix="p4j_v2final_tables_"))
    root = tmp / "root"
    shutil.copytree(src / "p4j_results_dev", root / "p4j_results_dev")
    stats = root / "p4j_results_dev" / "stats"
    mat = json.load(open(next(stats.glob("matrix__*.json")), encoding="utf-8"))
    tag = mat["tag"]
    mm = {k: {x: v.get(x) for x in ("group", "oracle", "attack_invariant", "deployable", "oracle_supervised")}
          for k, v in mat["methods_meta"].items()}
    row = dict(acc=0.7, acc_ref=0.78, d_acc=-0.08, d_acc_sd=0.0, excess_asr_paired=0.1, excess_asr_paired_sd=0.0,
               attacks=10.0, adv_quarantined=0.5, never_quarantined=0.0, n_seeds=2, members=None)
    units = {u: dict(row, members=[u]) for u in ("hedge", "ta_plus", "ta_win")}
    sched = dict(tag=tag, methods_meta=mm, warnings=[], labels={"farm_half": dict(
        family="farm_then_strike", params={"T": "half"}, upper_bound=False, seeds=[0, 1], describe_seed0="",
        methods=units, units=units, subsets={}, detection={u: dict(det(), members=[u]) for u in units})},
        fingerprint="x", kind="schedules", sub="schedules", mode="dev", prov_id="x", utc="", seconds=0, log=[])
    PJ.write_json(stats / f"schedules__{tag}.json", sched)
    # largest_undetected_budget rows (cmd_adaptive schedules a lub job for EVERY defence, ablations included)
    adf = stats / f"adaptive__{tag}.json"
    ad = json.load(open(adf, encoding="utf-8"))
    for u in ("ta_win", "crs"):
        if u in ad["units"]:
            ad["units"][u]["lub"] = [dict(seed=0, best_budget_strict=0.0987, best_budget_baseline=0.0987,
                                          monotone=True, defence=u)]
    PJ.write_json(adf, ad)
    (root / "p4j_tables_dev").mkdir(exist_ok=True)
    rc = PJ.main(["tables", "--dev", "--root", str(root), "--allow-code-change", "--quiet"])
    print("tables rc", rc)
    abl = set(PJ.ABLATIONS)
    tdir = root / "p4j_tables_dev"
    for f in sorted(tdir.iterdir()):
        if f.suffix not in (".md", ".csv") or f.name.startswith("ablations"):
            continue
        txt = f.read_text(encoding="utf-8")
        if f.suffix == ".csv":
            lines = [l for l in txt.splitlines() if not l.startswith("#")]
            rows = list(csv.reader(lines))
            hdr = rows[0] if rows else []
            hits = [r for r in rows[1:] if any(c in abl for c in r)]
            marked = [r for r in hits if PJ.ABLATION_GROUP in r]
            if hits:
                print(f"{f.name:<26s} ablation rows {len(hits):4d}, marked {len(marked):4d}; columns: "
                      f"{'group' in hdr and 'group' or 'NO group/ablation column'}")
        else:
            hits = [l for l in txt.splitlines() if l.startswith("|") and any(f"| {a} " in l or f"| {a} |" in l
                                                                             for a in abl)]
            marked = [l for l in hits if PJ.ABLATION_GROUP in l]
            if hits:
                print(f"{f.name:<26s} ablation rows {len(hits):4d}, marked {len(marked):4d}; e.g. {hits[0][:110]}")
    for u in ("ta_win", "crs"):
        where = [f.name for f in sorted(tdir.iterdir()) if f.is_file() and "0.0987" in f.read_text(encoding="utf-8")
                 and u in f.read_text(encoding="utf-8")]
        print(f"largest undetected budget of {u} (0.0987) appears in: {where or 'NO TABLE'}")
    print("tmp:", tmp)


if __name__ == "__main__":
    main()
