"""Light tests of analysis/p4j_paper_patches.py (tiny synthetic paper folder, < 1 s).

python -m pytest analysis/p4j_tests/test_p4j_paper_patches.py -q     (or run this file directly)
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_paper_patches as PP  # noqa: E402

BS = "\\"


def _paper(root, crlf=True):
    sec = root / "sections"
    sec.mkdir(parents=True)
    eol = "\r\n" if crlf else "\n"
    txt = eol.join(["a", "independent vote; the quarantine down-weights an honest agent on " + BS
                    + "FalseQuarantineCleanEN" + BS + "% of the clean English steps.", "b", "c", ""])
    (sec / "results.tex").write_bytes(txt.encode("utf-8"))
    (sec / "intro.tex").write_bytes(("x" + eol + "and at $p=0.1$ the excess attack success rate of " + BS + "TA{} ("
                                     + BS + "ASRTATenEN" + BS + "%)" + eol).encode("utf-8"))
    return sec


def test_status_and_diff():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        _paper(root)
        diff, rows = PP.build(root)
        st = {r["id"]: r["status"] for r in rows}
        assert st["fq-pairs"] == "pending"            # old text present once
        assert st["excess-asr-intro"] == "applied"    # the authors already took it
        assert st["t2-caption"] == "conflict"         # passage absent
        assert "--- a/sections/results.tex" in diff and "+++ b/sections/results.tex" in diff
        assert "-independent vote; the quarantine" in diff and "(item, agent)" in diff
        assert "\r\n" in diff                          # CRLF file: CRLF content lines in the diff
        assert "a/sections/intro.tex" not in diff     # nothing pending there
        assert "# sections/results.tex: fq-pairs  (findings F1, N1)" in diff


def test_applied_obsolete_and_registry_values():
    """Re-wrapped text counts as applied; an insertion patch whose added registry line was filled by a regeneration
    stays applied; RESOLVED markers give 'obsolete'; a resolved passage that drifts again is a conflict."""
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        sec = _paper(root)
        fq = [p for p in PP.PATCHES if p["id"] == "fq-pairs"][0]
        (sec / "results.tex").write_bytes(("a\r\n" + fq["new"].replace(" (item, agent)\n", "\n(item, agent) ")
                                           .replace("\n", "\r\n") + "\r\nb\r\n").encode("utf-8"))
        det = [p for p in PP.PATCHES if p["id"] == "reg-detected"][0]
        reg = det["new"].replace(BS + "textbf{??}", BS + "Prov{85.0}")
        tb = [p for p in PP.PATCHES if p["id"] == "reg-tested-baselines"][0]
        reg += tb["old"] + BS + "providecommand{" + BS + "NumTestedBaselinesEN}{44}% count | other meaning | src\n"
        (sec / "numbers.tex").write_bytes(reg.replace("\n", "\r\n").encode("utf-8"))
        _, rows = PP.build(root)
        st = {r["id"]: r["status"] for r in rows}
        assert st["fq-pairs"] == "applied"           # different line breaks
        assert st["reg-detected"] == "applied"       # VALUE filled after the patch
        assert st["reg-tested-baselines"] == "obsolete"  # adjusted meaning, RESOLVED marker present
        assert st["t2-caption"] == "conflict"        # RESOLVED markers absent and old text absent
        assert "reg-detected" not in PP.build(root)[0] and "NumTestedBaselinesEN" not in PP.build(root)[0]


def test_declarations_are_well_formed():
    ids = [p["id"] for p in PP.PATCHES]
    assert len(ids) == len(set(ids))
    for p in PP.PATCHES:
        assert p["old"] and p["new"] and p["old"] != p["new"], p["id"]
        assert p["file"].startswith("sections/") and p["findings"], p["id"]
        if p["file"].endswith("numbers.tex") and p["new"].count(BS + "providecommand") > p["old"].count(
                BS + "providecommand"):
            for line in p["new"].split("\n"):
                if line.startswith(BS + "providecommand"):  # registry format: value ?? and three '|' fields
                    assert "{" + BS + "textbf{??}}% " in line and line.count(" | ") == 2, line


def test_cli_writes_outputs():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        _paper(root, crlf=False)
        assert PP.main(["--paper", str(root), "--out-dir", str(root / "out"), "--quiet"]) == 0
        rows = json.loads((root / "out" / "proposed_section_patches.json").read_text(encoding="utf-8"))
        assert {r["status"] for r in rows} >= {"pending", "applied", "conflict"}
        d1 = (root / "out" / "proposed_section_patches.diff").read_bytes()
        assert PP.main(["--paper", str(root), "--out-dir", str(root / "out"), "--quiet"]) == 0
        assert d1 == (root / "out" / "proposed_section_patches.diff").read_bytes()  # deterministic
        assert PP.main(["--paper", str(root / "nope"), "--quiet"]) == 2


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
