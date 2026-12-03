"""Tests for analysis/p4j_paper_numbers.py (plain script: asserts + ASCII prints; pytest-compatible). Fast, synthetic
only (temporary directories): no driver output, pool or config of the project is read.

1. formatters (percent, pp, negative sign, thousands separator, probabilities, grid values, p-values, hashes) and the
   brace / % guard;
2. registry parsing and the in-place rewrite: only VALUE fields change, CRLF and every other byte are kept, nested
   braces, the \\Prov helper line and commented \\providecommand lines are not registry entries, idempotence;
3. end to end (main): driver cells, a difference, the best-baseline rule, provisional wrapping, pool values copied
   verbatim, theory-owned and unknown macros untouched, missing sources -> \\textbf{??} with a reason,
   --keep-missing, the report CSV;
4. result readers: DetectorAware at the largest undetected budget (lower median over seeds, adaptive sidecars),
   false quarantine at p = 0 from the stats aggregate; the target-only decoder; attack-label wording.
"""
import csv
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_paper_numbers as N  # noqa: E402

BS = "\\"


def test_formatters():
    assert N.pct1(0.7847673) == "78.5"
    assert N.pct1(-0.0034) == BS + "ensuremath{-}0.3"
    assert N.pct1(-0.0004) == "0.0"  # no negative zero
    assert N.pp2(0.0028435) == "0.28"
    assert N.prob3(0.79512) == ".795" and N.prob3(1.0) == "1.000"
    assert N.count(3847) == "3{,}847" and N.count(165) == "165" and N.count(1459895) == "1{,}459{,}895"
    assert N.short(0.03) == ".03" and N.short(50) == "50" and N.short(1.0) == "1" and N.short(0.995) == ".995"
    assert N.items(31.0) == "31" and N.items(30.5) == "30.5"
    assert N.pval(0.0078125) == ".008" and N.pval(1.0) == "1" and "times10^{-4}" in N.pval(0.00012)
    assert N.hash8("60044199608eea69") == BS + "texttt{60044199}"
    assert N.balanced(BS + "textbf{??}") and N.balanced("$W=50$, " + BS + "Prov{1{,}2}")
    assert not N.balanced("50%") and not N.balanced("{a") and not N.balanced("a}")
    assert N.balanced(BS + "%") and N.balanced(BS + "{")
    print("formatters ok")


def test_attack_names():
    assert N.attack_name("bernoulli p=0.25") == "Bernoulli attacks at $p=0.25$"
    assert N.attack_name("bernoulli p=0") == "the attack-free stream"  # the grid includes p = 0 (audit F16)
    assert N.attack_name("farm_1500") == "farm-then-strike ($T=1{,}500$)"
    assert N.attack_name("task_nli") == "NLI-only attack"
    assert N.attack_name("detector_aware_b0.05_t0.5_m0.3_h4") == "DetectorAware (budget .05)"
    assert N.attack_name("reputation_aware_t0.8_b1") == "ReputationAware (threshold .8, budget 1)"
    assert N.attack_name("weird_label") == "weird" + BS + "_label"
    assert N.unit_name("vote_indep") == "independent vote" and N.unit_name("new_unit") == "new" + BS + "_unit"
    print("attack names ok")


REG = (
    "% header line with a fake entry:\r\n"
    "%   " + BS + "providecommand{" + BS + "Name}{VALUE}% unit | meaning | source\r\n"
    + BS + "providecommand{" + BS + "Prov}[1]{" + BS + "textcolor{blue}{#1}}% helper\r\n"
    "\r\n"
    "% ---- A. Counts ----\r\n"
    + BS + "providecommand{" + BS + "AccTAPlusFullEN}{" + BS + "textbf{??}}% % | TA+ at p=1 | T2\r\n"
    + BS + "providecommand{" + BS + "CleanCostTAPlusEN}{" + BS + "Prov{" + BS + "textbf{x}}}% pp | cost | curves\r\n"
    + BS + "providecommand{" + BS + "BestBaselineEN}{" + BS + "textbf{??}}% name | best | T2\r\n"
    + BS + "providecommand{" + BS + "WorstAccTAPlusJA}{" + BS + "textbf{??}}% % | JA | T2\r\n"
    + BS + "providecommand{" + BS + "AdoptRZeroEN}{" + BS + "textbf{??}}% % | adoption | F6\r\n"
    + BS + "providecommand{" + BS + "NumBaselines}{12}% count | baselines | config\r\n"
    + BS + "providecommand{" + BS + "FooBar}{7}% x | not in the mapping table | -\r\n"
    + BS + "providecommand{" + BS + "ThmOneQh}{" + BS + "Prov{.7955}}% prob. | theory | script\r\n"
    "% ---- T. Theory constants ----\r\n"
    + BS + "providecommand{" + BS + "ThmTwoSstar}{31.19}% units | s* | script\r\n"
    + BS + "providecommand{" + BS + "HonestErrCorrEN}{" + BS + "textbf{??}}% phi | candidate | script\r\n"
)

THEORY_SRC = (
    "THEORY_MACROS = [\n    (\"ThmOneQh\", (\"sup\", \"q_h\"), lambda v: v, \"prob.\", \"q_h\"),\n]\n"
    "THEORY_PLACEHOLDERS = [\n    (\"HonestErrCorrEN\", \"phi\", \"x\", \"y\"),\n]\n")

DRIVER_SRC = (
    "CONFIG_VERSION = \"v2\"\n"
    "MATRIX_RUNS = ((\"en_S8_s1\", \"u\"),)\n"
    "WILCOXON_UNITS = {\"S8\": ((\"en_S8_s1\", \"u\"),)}\n"
    "WILCOXON_HELD_OUT = {\"JA-S8\": ((\"ja_S8_s1\", \"u\"),)}\n")


def _write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mode"] + header)
        for r in rows:
            w.writerow(["OFFICIAL"] + r)


def _fixture(root):
    t, res, data = root / "tables", root / "results", root / "data"
    for d in (t, res, data):
        d.mkdir()
    hdr = ["subset", "group", "unit", "members", "oracle", "oracle_supervised", "attack_invariant", "run", "p",
           "metric", "est", "lo", "hi", "n_seeds", "n_items", "diff_ta_plus_minus_unit", "diff_lo", "diff_hi",
           "p_boot", "p_holm", "sig_holm05"]
    mrow = lambda u, g, est, inv="False": ["all", g, u, u, "False", "False", inv, "en_S8_s1_u", 1.0, "acc", est,
                                           "", "", 1, 100, "", "", "", "", "", ""]
    _write_csv(t / "main_all.csv", hdr, [mrow("ta_plus", "ours", 0.79906), mrow("hedge", "robust", 0.5),
                                         mrow("deepseek_alone", "strong", 0.9, "True")])
    _write_csv(t / "curves_by_p.csv", ["run", "subset", "unit", "oracle", "oracle_supervised", "attack_invariant",
                                       "p", "on_grid", "acc", "acc_lo", "acc_hi", "excess_paired", "excess_lo",
                                       "excess_hi"],
               [["en_S8_s1_u", "all", "ta", "False", "False", "False", 0.0, True, 0.70, "", "", "", "", ""],
                ["en_S8_s1_u", "all", "ta_plus", "False", "False", "False", 0.0, True, 0.71, "", "", "", "", ""]])
    whdr = ["run", "subset", "group", "unit", "oracle", "oracle_supervised", "grid_complete", "worst_acc_p"]
    _write_csv(t / "worst_case.csv", whdr,
               [["en_S8_s1_u", "all", "ours", "ta_plus", "False", "False", False, 0.78],
                ["en_S8_s1_u", "all", "robust", "hedge", "False", "False", False, 0.6],
                ["en_S8_s1_u", "all", "robust", "trimmed_vote", "False", "False", False, 0.65],
                ["en_S8_s1_u", "all", "robust", "crs", "False", "False", False, 0.85],  # judge reward: D1, not main
                ["en_S8_s1_u", "all", "strong", "gsafe", "False", "True", False, 0.9],      # oracle-supervised
                ["en_S8_s1_u", "all", "strong", "judge_r0_deepseek", "False", "False", False, 0.95],  # judge
                ["en_S8_s1_u", "all", "strong", "minirep_pub", "False", "False", False, 0.7],  # strong: not main
                ["en_S8_s1_u", "all", "strong", "deepseek_alone", "False", "False", False, 0.9],  # attack-inv.
                ["en_S8_s1_u", "all", "oracle", "oracle_r0_honest", "True", "False", False, 0.99]])
    (root / "theory.py").write_text(THEORY_SRC, encoding="utf-8")
    (root / "driver.py").write_text(DRIVER_SRC, encoding="utf-8")
    pool = {"AdoptRZeroEN": {"value": BS + "Prov{12.3}", "unit": "%", "source": "pool test"},
            "ThmTwoSstar": {"value": "99", "unit": "x", "source": "must be ignored (theory-owned)"}}
    (root / "pool.json").write_text(json.dumps(pool), encoding="utf-8")
    reg = root / "numbers.tex"
    reg.write_bytes(REG.encode("utf-8"))
    return reg


def _args(root, *extra):
    return ["--numbers", str(root / "numbers.tex"), "--tables", str(root / "tables"), "--results",
            str(root / "results"), "--data", str(root / "data"), "--pool-json", str(root / "pool.json"),
            "--driver", str(root / "driver.py"), "--theory-script", str(root / "theory.py"),
            "--report", str(root / "report.csv"), "--quiet"] + list(extra)


def test_registry_rewrite():
    text = REG
    reg = N.parse_registry(text)
    names = [n for _, n, _, _, _ in reg]
    assert names[0] == "AccTAPlusFullEN" and "Prov" not in names and "Name" not in names, names
    blocks = {n: b for _, n, _, _, b in reg}
    assert blocks["ThmTwoSstar"] == "T" and blocks["AccTAPlusFullEN"] == "A"
    lines = text.split("\n")
    cur = {n: lines[i][a:b] for i, n, a, b, _ in reg}
    assert cur["CleanCostTAPlusEN"] == BS + "Prov{" + BS + "textbf{x}}", cur["CleanCostTAPlusEN"]
    new = N.rewrite(text, {"CleanCostTAPlusEN": "1.5", "FooBar": None})
    assert new.count("\r\n") == text.count("\r\n") and len(new.split("\n")) == len(lines)
    diff = [(a, b) for a, b in zip(text.split("\n"), new.split("\n")) if a != b]
    assert len(diff) == 1 and diff[0][1].startswith(BS + "providecommand{" + BS + "CleanCostTAPlusEN}{1.5}% pp")
    assert diff[0][1].endswith("\r")
    assert N.rewrite(new, {"CleanCostTAPlusEN": "1.5"}) == new  # idempotent
    try:
        N.parse_registry(BS + "providecommand{" + BS + "Bad}{" + BS + "textbf{??}% unbalanced\n")
        raise AssertionError("unbalanced value accepted")
    except ValueError:
        pass
    print("registry rewrite ok")


def test_end_to_end():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        reg = _fixture(root)
        before = reg.read_bytes()
        out = root / "out.tex"
        assert N.main(_args(root, "--provisional", "--out", str(out))) == 0
        assert reg.read_bytes() == before  # --out leaves the source alone
        new = out.read_bytes().decode("utf-8")
        assert new.count("\r\n") == REG.count("\r\n")
        cur = {n: new.split("\n")[i][a:b] for i, n, a, b, _ in N.parse_registry(new)}
        assert cur["AccTAPlusFullEN"] == BS + "Prov{79.9}", cur["AccTAPlusFullEN"]
        assert cur["CleanCostTAPlusEN"] == BS + "Prov{" + BS + "ensuremath{-}1.0}", cur["CleanCostTAPlusEN"]
        # main comparison = weak + robust: strong (judge, MiniRep-pub), oracle-supervised and attack-invariant out;
        # credibility scoring with the judge reward (crs, driver group robust) calls a judge on every item: out (D1)
        # the name as in the tables and figure legends (p4j_paper_names.tex_name; round-2 audit V9)
        assert cur["BestBaselineEN"] == BS + "Prov{Trimmed vote}", cur["BestBaselineEN"]
        assert cur["WorstAccTAPlusJA"] == N.MISSING
        assert cur["AdoptRZeroEN"] == BS + "Prov{12.3}"  # pool, verbatim (not double-wrapped)
        assert cur["NumBaselines"] == N.MISSING  # config absent -> ??
        assert cur["FooBar"] == "7"  # unknown: untouched
        assert cur["ThmOneQh"] == BS + "Prov{.7955}" and cur["ThmTwoSstar"] == "31.19"  # theory-owned
        assert cur["HonestErrCorrEN"] == BS + "textbf{??}"
        with open(root / "report.csv", encoding="utf-8", newline="") as f:
            rep = {r["macro"]: r for r in csv.DictReader(f)}
        assert list(rep)[0] == "AccTAPlusFullEN" and len(rep) == 10, list(rep)
        assert rep["WorstAccTAPlusJA"]["status"] == "missing" and "[needs JA]" in rep["WorstAccTAPlusJA"]["reason"]
        assert rep["AdoptRZeroEN"]["status"] == "pool" and rep["ThmTwoSstar"]["status"] == "theory-owned"
        assert rep["FooBar"]["status"] == "unknown" and rep["AccTAPlusFullEN"]["source"].startswith("driver: ")
        # without --provisional: plain driver values; --keep-missing keeps NumBaselines' 12
        assert N.main(_args(root, "--keep-missing")) == 0
        new2 = reg.read_bytes().decode("utf-8")
        cur2 = {n: new2.split("\n")[i][a:b] for i, n, a, b, _ in N.parse_registry(new2)}
        assert cur2["AccTAPlusFullEN"] == "79.9" and cur2["NumBaselines"] == "12"
        with open(root / "report.csv", encoding="utf-8", newline="") as f:
            assert {r["macro"]: r["status"] for r in csv.DictReader(f)}["NumBaselines"] == "kept"
        # a second identical run changes nothing
        snap = reg.read_bytes()
        assert N.main(_args(root, "--keep-missing")) == 0 and reg.read_bytes() == snap
        # pool owns a macro that the mapping table can also compute: verbatim value + cross-check in the reason
        ctx = N.Ctx(root / "tables", root / "results", root / "data", root / "driver.py")
        for pv, word in (("79.9", "agrees"), (BS + "Prov{80.0}", "gives")):
            r = N.compute(ctx, ["AccTAPlusFullEN"], {"AccTAPlusFullEN": {"value": pv}}, set(), provisional=True)
            v, status, _, reason = r["AccTAPlusFullEN"]
            assert v == pv and status == "pool" and word in reason, (v, status, reason)
        assert N.normalize(BS + "Prov{3{,}847}") == "3,847" and N.normalize(BS + "Prov{a}" + BS + "Prov{b}") != "a"
        # a pool placeholder (\textbf{??}) does not block a value of the mapping table; for a pool-only macro it stays
        r = N.compute(ctx, ["AccTAPlusFullEN", "AdoptRTwoEN"], {"AccTAPlusFullEN": {"value": N.MISSING},
                                                                "AdoptRTwoEN": {"value": N.MISSING}}, set())
        assert r["AccTAPlusFullEN"][:2] == ("79.9", "filled") and r["AdoptRTwoEN"][:2] == (N.MISSING, "pool"), r
    print("end to end ok")


def test_sidecars_and_decoder():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ctx = N.Ctx(root / "tables", root / "results", root / "data", root / "driver.py")
        d = root / "results" / "adaptive" / "en_S8_s1_u" / "ta_plus"
        d.mkdir(parents=True)
        # per seed at its OWN largest undetected budget (audit F5): s0 -> .1, s1 -> .05, s2 -> none (no attack)
        for s, b in ((0, 0.1), (1, 0.05), (2, None)):
            rows = [dict(budget=bud, attacks=att + s, n=1000, d_acc=-0.01 * (s + 1),
                         first_unchanged_share=0.5 if s else 1.0) for bud, att in ((0.05, 50), (0.1, 100))]
            (d / f"lub_s{s}.json").write_text(json.dumps(dict(seed=s, best_budget_baseline=b, result=dict(
                best_budget_baseline=b, rows=rows))), encoding="utf-8")
        assert abs(N.DAatLUB("en_S8_s1_u", "ta_plus", "share").get(ctx) - (100 / 1000 + 51 / 1000 + 0) / 3) < 1e-12
        assert abs(N.DAatLUB("en_S8_s1_u", "ta_plus", "cost").get(ctx) - (0.01 + 0.02 + 0) / 3) < 1e-12
        zero = (1.0 * 100 + 0.5 * 51) / 151
        assert abs(N.DAatLUB("en_S8_s1_u", "ta_plus", "zero").get(ctx) - zero) < 1e-12
        try:
            N.DAatLUB("en_S8_s1_u", "ta", "share").get(ctx)
            raise AssertionError("missing defence accepted")
        except N.Missing as e:
            assert str(e).startswith("[full run]")
        # T5 'DA' rule: worst over budgets (rows of one attacker averaged first); budget 1 only on request (F6)
        (root / "tables").mkdir()
        _write_csv(root / "tables" / "adaptive.csv", ["run", "defence", "unit", "attacker", "family", "setting",
                                                      "acc"],
                   [["en_N5_s1_f2c", "ta_plus", "ta_plus", "da_b1", "detector_aware", '{"budget": 1.0}', 0.6],
                    ["en_N5_s1_f2c", "ta_plus", "ta_plus", "da_b.25", "detector_aware", '{"budget": 0.25}', 0.5],
                    ["en_N5_s1_f2c", "ta_plus", "ta_plus", "da_b.25", "detector_aware", '{"budget": 0.25}', 0.4],
                    ["en_N5_s1_f2c", "ta_plus", "ta_plus", "ra", "reputation_aware", '{"budget": 1.0}', 0.1]])
        assert abs(N.AdaptiveAcc("en_N5_s1_f2c", "ta_plus", "detector_aware", None).get(ctx) - 0.45) < 1e-12
        assert abs(N.AdaptiveAcc("en_N5_s1_f2c", "ta_plus", "detector_aware", 1.0).get(ctx) - 0.6) < 1e-12
        # round-2 audit R2-15: the EN Rep./Det. macros are the worst setting, i.e. the T4 cells
        for nm in ("AccTAPlusRepAware", "AccTARepAware", "AccTAPlusDetAware", "AccTADetAware"):
            assert N.SPEC_BY_NAME[nm].src.budget is None, nm
        # D2 macros (R2-9): max over the p<1 grid of the curve, and the uniform-target cell at p=1
        src = N.SPEC_BY_NAME["AccDSKBatchMaxBelowFullEN"].src
        assert [n for n, _ in src.members] == [f"p={p:g}" for p in N.GRID_BELOW_1] and 1.0 not in N.GRID_BELOW_1
        assert N.SPEC_BY_NAME["AccDSKBatchFullTU"].src.where["unit"] == "dsK_batch"
        assert N.SPEC_BY_NAME["RepAdvQuarterTA"].src.reason.startswith("[unused]")
        # a difference quoted next to its two accuracies is the difference of the printed values (N4: 1.2, not 1.1)
        _write_csv(root / "tables" / "ablations.csv", ["run", "subset", "unit", "p", "metric", "est"],
                   [["en_S8_s1_u", "all", "ta_plus", 0.0, "acc", 0.784767], ["en_S8_s1_u", "all", "ta_plus_lf", 0.0,
                                                                            "acc", 0.773330]])
        v = N.RoundedDiff(N.abl_cell("en_S8_s1_u", "ta_plus", 0.0), N.abl_cell("en_S8_s1_u", "ta_plus_lf", 0.0))
        assert N.pp1(v.get(ctx)) == "1.2" and N.pp1(0.784767 - 0.773330) == "1.1"
        st = root / "results" / "stats"
        st.mkdir()
        (st / "matrix__en_S8_s1_u.json").write_text(json.dumps({"per_p": {
            "0": {"seeds": [0, 1], "trust": {"x": {"false_quarantine": 0.02, "honest_factor_lt08": 0.2547}, "y": {}}},
            "1": {"trust": {"x": {"false_quarantine": 0.5}}}}}), encoding="utf-8")
        assert abs(N.StatsFQ0("en_S8_s1_u", "x").get(ctx) - 0.02) < 1e-12
        # what the guard changes at N = 3 (round-2 audit R2-AUD-1): the p=0 share of honest factors below 0.8
        assert N.pct1(N.StatsTrust("en_S8_s1_u", "x", "honest_factor_lt08").get(ctx)) == "25.5"
        try:
            N.StatsTrust("en_S8_s1_u", "y", "honest_factor_lt08").get(ctx)
            raise AssertionError("missing trust field accepted")
        except N.Missing:
            pass
        for unit, tag in (("y", "en_S8_s1_u"), ("x", "en_S3_s1_u")):
            try:
                N.StatsFQ0(tag, unit).get(ctx)
                raise AssertionError("missing fq0 accepted")
            except N.Missing:
                pass
        (root / "data").mkdir()
        rows = [dict(id=f"i{k}", dataset="nli", gold=g) for k, g in enumerate("eencc")] + [
            dict(id="g0", dataset="gsm8k", gold="3")]
        (root / "data" / "items.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        tg = {"i0": "n", "i1": "n", "i2": "e", "i3": "n", "i4": "e", "g0": "4"}
        (root / "data" / "t.json").write_text(json.dumps(tg), encoding="utf-8")
        acc, skipped = N.decoder_accuracy(root / "data" / "items.jsonl", root / "data" / "t.json", "nli")
        # target n -> golds {e, e, c}: 2 right; target e -> golds {n, c}: 1 right -> 3 / 5
        assert abs(acc - 0.6) < 1e-12 and skipped == 0
        assert abs(N.Decoder("items.jsonl", "t.json").get(ctx) - 0.6) < 1e-12
    print("sidecars and decoder ok")


def test_cpu_hours_eval():
    """\\NumCpuHoursEval from data/p4j_paper/compute_accounting.json: recomputed from the step rows + reused streams;
    missing file -> [full run]; rows / total disagreement, an incomplete or over-bound step -> [check]."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        _fixture(root)
        ctx = N.Ctx(root / "tables", root / "results", root / "data", root / "driver.py")
        try:
            N.cpu_hours_eval(ctx)
            raise AssertionError("missing accounting accepted")
        except N.Missing as e:
            assert str(e).startswith("[full run]"), e
        step = dict(log="en.log", step="matrix", complete=True, cpu_le_workers_x_wall=True, rc=0)
        acc = dict(checks_ok=True, cpu=dict(steps=[dict(step, cpu_s=7200.0), dict(step, step="stats", cpu_s=1800.0)],
                                            reused_streams=[dict(cpu_s=900.0)], total_hours=2.75))
        (root / "data" / "p4j_paper").mkdir()
        p = root / "data" / "p4j_paper" / "compute_accounting.json"
        p.write_text(json.dumps(acc), encoding="utf-8")
        ctx = N.Ctx(root / "tables", root / "results", root / "data", root / "driver.py")  # the json cache is per ctx
        assert abs(N.cpu_hours_eval(ctx) - 2.75) < 1e-12
        spec = N.SPEC_BY_NAME["NumCpuHoursEval"]
        assert spec.kind == "driver" and spec.fmt(2.75) == "2.8" and spec.fmt(79.939) == "79.9"
        assert N.own_value(ctx, spec) == ("2.8", None)
        for change in (dict(total_hours=3.0), dict(steps=[dict(step, cpu_s=7200.0, complete=False)])):
            bad = dict(acc, cpu=dict(acc["cpu"], **change))
            p.write_text(json.dumps(bad), encoding="utf-8")
            ctx = N.Ctx(root / "tables", root / "results", root / "data", root / "driver.py")  # fresh json cache
            v, why = N.own_value(ctx, spec)
            assert v is None and why.startswith("[check]"), (v, why)
    print("cpu hours ok")


def test_spec_table():
    """Every spec has a formatter unless it can never produce a value; names are unique letters-only macros."""
    import re
    for s in N.SPECS:
        assert re.fullmatch(r"[A-Za-z]+", s.name), s.name
        assert s.kind in ("driver", "cal", "config", "data", "pool", "none"), (s.name, s.kind)
        assert s.fmt is not None or s.kind in ("pool", "none"), s.name
        assert isinstance(s.src.describe(), str)
    print(f"spec table ok ({len(N.SPECS)} entries)")


if __name__ == "__main__":
    test_formatters()
    test_attack_names()
    test_registry_rewrite()
    test_end_to_end()
    test_sidecars_and_decoder()
    test_cpu_hours_eval()
    test_spec_table()
    print("ALL OK")
