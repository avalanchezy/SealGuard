"""Light tests of analysis/p4j_paper_coverage.py on a synthetic paper folder (no heavy data, no driver outputs).

python analysis/p4j_tests/test_p4j_paper_coverage.py   (or pytest)
"""
import csv
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_paper_coverage as COV  # noqa: E402

REGISTRY = (
    "% header\r\n"
    "% ---- A. Counts of the evaluation design ----------\r\n"
    "\\providecommand{\\NumThings}{47}% count | things | config\r\n"
    "\\providecommand{\\AccX}{\\Prov{79.9}}% % | accuracy | T2\r\n"
    "\\providecommand{\\AccJA}{\\textbf{??}}% % | JA accuracy | T2\r\n"
    "% ---- T. Theory constants (analysis/p4j_tests/check_theory_numbers.py) ------\r\n"
    "\\providecommand{\\ThmOneQh}{\\Prov{.7955}}% prob. | q_h | theory\r\n"
)


def make_paper(root, registry=REGISTRY):
    paper = root / "paper"
    data = root / "data"
    (paper / "sections").mkdir(parents=True)
    (paper / "tables").mkdir()
    (paper / "figures").mkdir()
    data.mkdir()
    (paper / "sections" / "numbers.tex").write_bytes(registry.encode("utf-8"))
    (paper / "sections" / "results.tex").write_text(
        "\\begin{table}[tp]\n\\caption{x}\\label{tab:main}\n\\inputtable{tables/T2_main.tex}{T2}\n\\end{table}\n"
        "\\begin{figure}[t]\n\\inputfigure[0.8\\linewidth]{figures/F3_heatmap.pdf}{F3}\n\\label{fig:heatmap}"
        "\n\\end{figure}\n", encoding="utf-8")
    (paper / "tables" / "T2_main.tex").write_text("% PROVISIONAL (seed-0 smoke)\n% driver tables fingerprint "
                                                  "abcdef0123456789abcd (mode official)\n", encoding="utf-8")
    (paper / "figures" / "F3_heatmap.pdf").write_bytes(b"%PDF-1.4\n")
    (paper / "main.log").write_text(
        "(./sections/results.tex\nOverfull \\hbox (12.5pt too wide) in paragraph at lines 1--2\n)\n"
        "LaTeX Warning: Reference `tab:nope' on page 3 undefined on input line 5.\n"
        "Output written on main.pdf (9 pages, 1000 bytes).\n", encoding="utf-8")
    (paper / "main.aux").write_text("\\newlabel{tab:main}{{8}{5}}\n\\newlabel{sec:conclusion}{{10}{6}}\n",
                                    encoding="utf-8")
    with open(data / "numbers_report.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["macro", "value", "status", "source", "reason"])
        w.writerow(["NumThings", "47", "pool", "pool_numbers.json (config)", "cross-check: config source agrees"])
        w.writerow(["AccX", "\\Prov{79.9}", "filled", "driver: main_all.csv[...]", ""])
        w.writerow(["ThmOneQh", "\\Prov{.7955}", "theory-owned", "check_theory_numbers.py", ""])
        w.writerow(["AccJA", "\\textbf{??}", "missing", "", "[needs JA] run ja_S8_s1_u not in the tables yet"])
    (data / "pool_numbers.json").write_text(json.dumps({"NumThings": {"value": "47", "status": "ok", "note": "",
                                                                      "source": "config", "unit": "count"}}),
                                            encoding="utf-8")
    with open(data / "tables_report.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["table", "row", "column", "value", "status", "source", "reason"])
        w.writerow(["T2", "ta_plus", "acc@1", "79.9", "ok", "main_all.csv", ""])
        w.writerow(["T2", "ta_plus", "ja:acc@1", "--", "missing", "", "run ja_S8_s1_u not in main_all.csv"])
    with open(data / "figs_log.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["figure", "level", "what", "reason"])
        w.writerow(["F3", "skip", "cell S3 x gemma9b: pending", ""])
        w.writerow(["F3", "wrote", "figures/F3_heatmap.pdf", ""])
    return paper, data


def run(paper, data, *extra):
    out = data / "coverage.md"
    assert COV.main(["--paper", str(paper), "--data", str(data), "--out", str(out), "--quiet", *extra]) == 0
    return out.read_text(encoding="utf-8")


def test_statuses_and_sections():
    with tempfile.TemporaryDirectory() as d:
        paper, data = make_paper(Path(d))
        txt = run(paper, data)
        assert "Registry macros: **4**. Filled 1, provisional 2, missing 1." in txt
        assert "| `\\AccJA` | missing | `\\textbf{??}` | NUMBERS | [needs JA] run ja_S8_s1_u" in txt
        assert "| `\\ThmOneQh` | provisional | `\\Prov{.7955}` | theory |" in txt
        assert "| T2_main.tex | provisional | 1 / 2 |" in txt
        assert "1 undefined references" in txt and "overfull box 12.5pt" in txt
        assert "| F3_heatmap.pdf | present | cell S3 x gemma9b: pending |" in txt
        assert "| T2_main | `tab:main` | results.tex | `[tp]` | 8 | 5 |" in txt
        assert run(paper, data) == txt  # deterministic


def test_before_and_theory_checks():
    with tempfile.TemporaryDirectory() as d:
        paper, data = make_paper(Path(d))
        before = Path(d) / "before.tex"
        before.write_bytes(REGISTRY.replace("{\\Prov{79.9}}", "{\\textbf{??}}").encode("utf-8"))
        theory = Path(d) / "theory.tex"
        theory.write_bytes(REGISTRY.replace(".7955", ".7956").encode("utf-8"))
        txt = run(paper, data, "--before", str(before), "--theory-copy", str(theory))
        assert ("non-value bytes identical outside the theory-owned lines: **True**; values changed: 1; theory-owned "
                "lines rewritten (by `check_theory_numbers.py --write`, never by NUMBERS): 0;") in txt
        assert "**1 differ** (ThmOneQh)" in txt
        # a changed comment is caught by the value-only check
        before.write_bytes(REGISTRY.replace("| things |", "| stuff |").encode("utf-8"))
        txt = run(paper, data, "--before", str(before))
        assert "non-value bytes identical outside the theory-owned lines: **False**" in txt
        # a theory-owned line rewritten as a whole (value and comment) and an appended theory line are reported,
        # not counted against the value-only contract of NUMBERS
        before.write_bytes(REGISTRY.replace("{\\Prov{.7955}}% prob. | q_h |", "{\\Prov{.7955}}% prob. | old q_h |")
                           .replace("{\\Prov{79.9}}", "{\\textbf{??}}").encode("utf-8"))
        (paper / "sections" / "numbers.tex").write_bytes(
            (REGISTRY.replace("{\\Prov{.7955}}", "{.7955}") + "\\providecommand{\\PivotalOmegaOne}{69.0}% % | x | "
             "theory\r\n").encode("utf-8"))
        txt = run(paper, data, "--before", str(before))
        assert "outside the theory-owned lines: **True**" in txt
        assert "theory-owned lines rewritten (by `check_theory_numbers.py --write`, never by NUMBERS): 2 (" in txt
        assert "registry lines added: PivotalOmegaOne; removed: none." in txt


def test_todo_fullrun_list():
    """Section 8 lists every '% TODO-FULLRUN' marker of the section files (round-2 audit R2-6)."""
    with tempfile.TemporaryDirectory() as d:
        paper, data = make_paper(Path(d))
        (paper / "sections" / "intro.tex").write_bytes(
            b"Text.\r\n% TODO-FULLRUN: R2-5: confirm the excess ASR clause.\r\nMore text.\r\n")
        with open(paper / "sections" / "results.tex", "a", encoding="utf-8") as fh:
            fh.write("% TODO-FULLRUN: re-check A2 | in T6\n%   continuation line\n% TODO(results): not listed\n")
        txt = run(paper, data)
        assert "### TODO-FULLRUN re-check list (2 markers)" in txt
        assert "| intro.tex | 2 | R2-5: confirm the excess ASR clause. |" in txt
        assert "| results.tex | 9 | re-check A2 / in T6 |" in txt  # '|' escaped for the markdown table
        assert "not listed" not in txt


def test_first_reference_pages():
    labels = {"tab:main": ("8", "3"), "tab:scale": ("9", "4"), "fig:acc-vs-p": ("2", "4"),
              "tab:ja-teams": ("G.1", "9"), "fig:heatmap": ("3", "5")}
    pages = ["intro, no refs", "see Tables 8 and 9", "Table 8: Main comparison. Fig. 2 shows",
             "Figure 3: caption only", "(Table G.1) and Figure 3 shows"]
    refs = COV.refs_in_pages(pages, labels)
    assert refs == {"tab:main": 2, "tab:scale": 2, "fig:acc-vs-p": 3, "tab:ja-teams": 5, "fig:heatmap": 5}


def test_missing_inputs_exit_zero():
    with tempfile.TemporaryDirectory() as d:
        paper = Path(d) / "paper"
        (paper / "sections").mkdir(parents=True)
        out = Path(d) / "cov.md"
        assert COV.main(["--paper", str(paper), "--data", str(Path(d) / "nodata"), "--out", str(out),
                         "--quiet"]) == 0
        txt = out.read_text(encoding="utf-8")
        assert "Registry macros: **0**" in txt and "no `main.log`" in txt.lower()


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
