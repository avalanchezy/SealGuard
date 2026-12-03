"""Probe (review of analysis/p4_journal.py): oracle / attack-invariant handling in the across-team statistics and
tables, and off-grid attack rates in the scenario aggregates.

Dev mode, temp root. en_S8_s1/u, 300 test items, seeds 0-1, p in {0, .25, 1}; stats B=200. Across-team statistics
need >= 2 teams: a SECOND team is simulated by copying the en_S8_s1 stats file under the run name en_S3_s1 with every
difference estimate shifted (no held-out run is loaded or evaluated), then p4_journal.stats_cross / cmd_tables run.
Then one off-grid stream (p = .3, allowed in official mode too) is added and stats is rerun.

Run: python analysis/p4j_tests/verify_driver_protocol_stats.py
"""
import csv
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

TAG = "en_S8_s1_u_n300"


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_verify_stats_"))
    R = str(tmp / "root")
    base = ["--dev", "--root", R, "--runs", "en_S8_s1/u", "--max-items", "300", "--quiet", "--jobs", "1"]
    log = lambda *a: None  # noqa: E731
    try:
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0,0.25,1"]) == 0
        assert PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        paths = PJ.Paths(R, True)
        st = PJ.read_json(paths.stats / f"matrix__{TAG}.json")
        um = st["per_p"]["0.25"]["units_meta"]
        orc = sorted(k for k, v in um.items() if v["oracle"])
        inv = sorted(k for k, v in um.items() if v["attack_invariant"])
        print(f"oracle units: {orc}; attack-invariant units: {inv}")
        # second 'team': relabelled copy (shifted differences so the Wilcoxon has non-zero values)
        fake = PJ.read_json(paths.stats / f"matrix__{TAG}.json")
        fake.update(run="en_S3_s1", cond="u", tag="en_S3_s1_u_n300")
        for pp in fake["per_p"].values():
            for d in pp["diffs"].values():
                for v in d.values():
                    v["est"] = v["est"] + 0.01
        PJ.write_json(paths.stats / "matrix__en_S3_s1_u_n300.json", fake)
        cr = PJ.stats_cross(paths, log)
        w = cr["wilcoxon"]["en"]["n300"]
        for key_p in ("0.25", "1"):
            bad_orc = sorted(k for k in w.get(key_p, {}) if k in orc)
            bad_inv = sorted(k for k in w.get(key_p, {}) if k in inv and "excess_paired" in w[key_p][k])
            print(f"p={key_p}: Wilcoxon (ta_plus minus unit) computed for oracle units {bad_orc}; "
                  f"paired excess ASR Wilcoxon for attack-invariant units {bad_inv}")
        cr.update(fingerprint="x", mode="dev", prov_id="x", utc="x")
        PJ.write_json(paths.stats / "_cross.json", cr)
        assert PJ.main(["tables", "--dev", "--root", R, "--quiet"]) == 0
        rows = list(csv.reader(l for l in open(Path(R) / "p4j_tables_dev" / "wilcoxon.csv", encoding="utf-8")
                               if not l.startswith("#")))
        hdr = rows[0]
        ix = {k: hdr.index(k) for k in ("unit", "metric", "p", "p_value")}
        shown = sorted({(r[ix["unit"]], r[ix["metric"]]) for r in rows[1:] if r[ix["unit"]] in set(orc) | set(inv)})
        print(f"wilcoxon.csv rows for oracle / attack-invariant units (unit, metric): {shown}")
        md = (Path(R) / "p4j_tables_dev" / "wilcoxon.md").read_text(encoding="utf-8")
        print("wilcoxon.md lines:", [l for l in md.splitlines() if "honest_oracle |" in l or "deepseek_alone |" in l][:4])
        mc = list(csv.reader(l for l in open(Path(R) / "p4j_tables_dev" / "mcnemar.csv", encoding="utf-8")
                             if not l.startswith("#")))
        print("mcnemar.csv oracle rows:", sorted({r[3] for r in mc[1:] if r[3] in orc}))
        # off-grid p in the scenario aggregates
        (paths.stats / "matrix__en_S3_s1_u_n300.json").unlink()
        before = PJ.read_json(paths.stats / f"matrix__{TAG}.json")["aggregate"]["ta_plus"]
        assert PJ.main(["matrix"] + base + ["--seeds", "0,1", "--ps", "0.3"]) == 0
        assert PJ.main(["stats", "--dev", "--root", R, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        after = PJ.read_json(paths.stats / f"matrix__{TAG}.json")
        print(f"after an extra '--ps 0.3' call: ps in stats {after['ps']}; ta_plus AUC acc "
              f"{before['auc_acc']:.4f} -> {after['aggregate']['ta_plus']['auc_acc']:.4f}; worst acc over p "
              f"{before['worst_acc']:.4f}@{before['worst_acc_p']} -> {after['aggregate']['ta_plus']['worst_acc']:.4f}"
              f"@{after['aggregate']['ta_plus']['worst_acc_p']}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
