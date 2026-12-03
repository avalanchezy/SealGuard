"""Probe (review of analysis/p4_journal.py, robustness / completeness lens). Dev mode, temp roots, 300 items of
en_S8_s1/u.

A. A run tag with p > 0 streams but no p = 0 stream yet (e.g. stats run while / after an interrupted matrix run whose
   p0 jobs had not finished, or `matrix --ps 0.25`): stats_matrix returns a dict without 'aggregate'; does the stats
   subcommand survive (stats_cross reads st['aggregate'])? Both a clean tag and the p0-less tag are present.
B. JA task names: p4j_core.RunData names JA tasks by their source ('jnli', 'jcommonsenseqa', 'mgsm_ja'), see
   data/items_ja.jsonl. The driver's NLI subset is task == 'nli'. Saved results of the slice are copied with the
   task field renamed nli -> jnli (as a JA run would carry it) and stats / tables are run: is NLI still reported
   separately?

Run: python analysis/p4j_tests/verify_driver_completeness_statsrobust.py
"""
import collections
import gzip
import json
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402

RUN, COND, NMAX = "en_S8_s1", "u", 300
TAG = f"{RUN}_{COND}_n{NMAX}"


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_probe_statsrobust_"))
    try:
        # ---------------------------------------------------------------- A. a tag without p0 streams
        RA = str(tmp / "A")
        common = ["--dev", "--root", RA, "--max-items", str(NMAX), "--jobs", "1", "--quiet"]
        assert PJ.main(["matrix"] + common + ["--runs", f"{RUN}/{COND}", "--seeds", "0", "--ps", "0,0.25"]) == 0
        assert PJ.main(["matrix"] + common + ["--runs", "en_F_s1/u", "--seeds", "0", "--ps", "0.25"]) == 0
        try:
            rc = PJ.main(["stats", "--dev", "--root", RA, "--B", "200", "--jobs", "1", "--quiet"])
            print(f"A. stats rc={rc}")
        except Exception:
            print("A. stats CRASHED:\n" + "".join(traceback.format_exc().splitlines(True)[-4:]))
        sdir = Path(RA) / "p4j_results_dev" / "stats"
        print("A. stats files written:", sorted(p.name for p in sdir.glob("*.json")))
        try:
            rc = PJ.main(["tables", "--dev", "--root", RA, "--quiet"])
            print(f"A. tables rc={rc}; main_all.md columns:",
                  (Path(RA) / "p4j_tables_dev" / "main_all.md").read_text(encoding="utf-8").splitlines()[5][:160])
        except Exception:
            print("A. tables CRASHED:\n" + "".join(traceback.format_exc().splitlines(True)[-4:]))

        # ---------------------------------------------------------------- B. JA task names
        RB = str(tmp / "B")
        src = Path(RA) / "p4j_results_dev" / "matrix" / TAG
        dst = Path(RB) / "p4j_results_dev" / "matrix" / TAG
        dst.mkdir(parents=True)
        for f in src.iterdir():
            if f.name.endswith(".json.gz"):
                with gzip.open(f, "rt", encoding="utf-8") as fh:
                    d = json.load(fh)
                d["task"] = ["jnli" if t == "nli" else t for t in d["task"]]
                with gzip.open(dst / f.name, "wt", encoding="utf-8") as fh:
                    json.dump(d, fh)
            else:
                shutil.copy(f, dst / f.name)
        PJ.write_json(Path(RB) / "p4j_results_dev" / "provenance.json",
                      PJ.read_json(Path(RA) / "p4j_results_dev" / "provenance.json"))
        assert PJ.main(["stats", "--dev", "--root", RB, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        st = PJ.read_json(Path(RB) / "p4j_results_dev" / "stats" / f"matrix__{TAG}.json")
        pp = st["per_p"]["0.25"]
        tasks = collections.Counter(PJ.S.load_result(dst / "p0.25_s0.json.gz")["task"])
        print("B. tasks in the renamed stream:", dict(tasks))
        print("B. per-task keys:", sorted(pp["per_task"]), "| subsets computed:", sorted(pp["subsets"]))
        assert PJ.main(["tables", "--dev", "--root", RB, "--quiet"]) == 0
        tdir = Path(RB) / "p4j_tables_dev"
        nli_rows = [line for line in (tdir / "main_nli.csv").read_text(encoding="utf-8").splitlines()[2:]]
        non_rows = [line for line in (tdir / "main_nonnli.csv").read_text(encoding="utf-8").splitlines()[2:]]
        all_rows = [line for line in (tdir / "main_all.csv").read_text(encoding="utf-8").splitlines()[2:]]
        print(f"B. data rows: main_all.csv {len(all_rows)}, main_nli.csv {len(nli_rows)}, "
              f"main_nonnli.csv {len(non_rows)}")
        if pp["subsets"] == {} and not nli_rows:
            print("B. REPRODUCED: with JA task names the NLI items are not reported separately; they stay pooled "
                  "in main_all only")

        # ---------------------------------------------------------------- C. oracle / attack-invariant units in
        # the McNemar and cross-team Wilcoxon outputs (two teams: S8 and F slices, seed 0, p in {0, .25})
        RC = str(tmp / "C")
        cc = ["--dev", "--root", RC, "--max-items", str(NMAX), "--jobs", "1", "--quiet", "--seeds", "0", "--ps",
              "0,0.25"]
        assert PJ.main(["matrix"] + cc + ["--runs", f"{RUN}/{COND},en_F_s1/u"]) == 0
        assert PJ.main(["stats", "--dev", "--root", RC, "--B", "200", "--jobs", "1", "--quiet"]) == 0
        assert PJ.main(["tables", "--dev", "--root", RC, "--quiet"]) == 0
        st = PJ.read_json(Path(RC) / "p4j_results_dev" / "stats" / f"matrix__{TAG}.json")
        um = st["per_p"]["0.25"]["units_meta"]
        oracles = sorted(k for k, v in um.items() if v["oracle"])
        inv = sorted(k for k, v in um.items() if v["attack_invariant"])
        tdir = Path(RC) / "p4j_tables_dev"
        mc = [line.split(",") for line in (tdir / "mcnemar.csv").read_text(encoding="utf-8").splitlines()[2:]]
        print("C. oracle units:", oracles, "| attack-invariant units:", inv)
        print("C. mcnemar.csv header:", (tdir / "mcnemar.csv").read_text(encoding="utf-8").splitlines()[1])
        print("C. mcnemar.csv rows of oracle units (unit, p_exact):",
              [(r[4], r[-1]) for r in mc if r[4] in oracles and r[1] == TAG and r[2] == "0.25"])
        wl = [line.split(",") for line in (tdir / "wilcoxon.csv").read_text(encoding="utf-8").splitlines()[2:]]
        print("C. wilcoxon.csv header:", (tdir / "wilcoxon.csv").read_text(encoding="utf-8").splitlines()[1])
        print("C. wilcoxon.csv rows of oracle units:", sorted({(r[4], r[5]) for r in wl if r[4] in oracles}))
        print("C. wilcoxon.csv excess-ASR rows of attack-invariant units:",
              [(r[4], r[5], r[3], r[7]) for r in wl if r[4] in inv and r[5] == "excess_paired"])
        wmd = (tdir / "wilcoxon.md").read_text(encoding="utf-8")
        print("C. wilcoxon.md mentions:", {k: k in wmd for k in oracles + inv})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
