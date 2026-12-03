"""Light tests of analysis/p4j_paper_tables.py on tiny synthetic driver tables (no pools, no stats files, < 2 s).

python -m pytest analysis/p4j_tests/test_p4j_paper_tables.py -q     (or run this file directly)
"""
import csv
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_paper_tables as PT  # noqa: E402

MAIN_HDR = ["mode", "subset", "group", "unit", "members", "oracle", "oracle_supervised", "attack_invariant", "run",
            "p", "metric", "est", "lo", "hi", "n_seeds", "n_items", "diff_ta_plus_minus_unit", "diff_lo", "diff_hi",
            "p_boot", "p_holm", "sig_holm05"]


def _w(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def _main_rows():
    rows = []
    spec = {  # unit: (group, oracle, sup, invariant, acc, exc, sig)
        "ta_plus": ("ours", False, False, False, 0.799, -0.004, ""),
        "ta": ("ours", False, False, False, 0.744, 0.183, "True"),
        "mad": ("weak", False, False, False, 0.318, 0.446, "True"),
        "deepseek_alone": ("strong", False, False, True, 0.793, None, "False"),
        "gsafe_xfer": ("strong", True, True, False, 0.784, 0.017, ""),
    }
    for run in ("en_S8_s1_u", "mp_S8_s1_u"):
        for u, (g, orc, sup, inv, acc, exc, sig) in spec.items():
            for p in ("0.1", "0.25", "1.0"):
                rows.append(["OFFICIAL", "all", g, u, u, orc, sup, inv, run, p, "acc", acc, acc - .01, acc + .01, 20,
                             3847, .01, 0, .02, .01, .02, sig])
                rows.append(["OFFICIAL", "all", g, u, u, orc, sup, inv, run, p, "excess_paired",
                             "" if exc is None else exc, "" if exc is None else exc - .02,
                             "" if exc is None else exc + .02, 20, 3847, "", "", "", "", "",
                             "" if exc is None else sig])
    return rows


def _make_inputs(tmp):
    d = tmp / "in"
    d.mkdir()
    _w(d / "main_all.csv", MAIN_HDR, _main_rows())
    _w(d / "worst_case.csv", ["mode", "run", "subset", "group", "unit", "oracle", "oracle_supervised",
                              "grid_complete", "worst_acc_p", "worst_acc_p_at", "worst_acc_all", "worst_all_attack",
                              "worst_excess_paired_p"],
       [["OFFICIAL", "en_S8_s1_u", "all", "ours", "ta_plus", False, False, True, .783, .02, .783, "bernoulli p=0.02",
         .11]])
    abl_hdr = ["mode", "run", "subset", "p", "unit", "group", "params", "oracle_supervised", "metric", "est", "lo",
               "hi", "n_seeds", "n_items", "diff_ta_plus_minus_unit", "diff_lo", "diff_hi", "p_boot",
               "p_holm_ablation_family", "sig_holm05"]
    rows = []
    for u, acc, exc, sig in (("ta_plus", .79, .01, ""), ("ta_asym", .80, 0.0, "True")):
        for p in ("0.0", "0.1", "0.25", "1.0"):
            rows.append(["OFFICIAL", "en_S8_s1_u", "all", p, u, "ours", "", False, "acc", acc, acc - .01, acc + .01,
                         20, 3847, 0, 0, 0, .5, .5, sig])
            if p != "0.0":
                rows.append(["OFFICIAL", "en_S8_s1_u", "all", p, u, "ours", "", False, "excess_paired", exc,
                             exc - .01, exc + .01, 20, 3847, 0, 0, 0, .5, .5, sig])
    _w(d / "ablations.csv", abl_hdr, rows)
    _w(d / "ablations_worst.csv", ["mode", "run", "subset", "unit", "worst_acc_p", "worst_acc_all"],
       [["OFFICIAL", "en_S8_s1_u", "all", "ta_plus", .78, .77], ["OFFICIAL", "en_S8_s1_u", "all", "ta_asym", .79,
                                                                  .79]])
    st = tmp / "stats"
    st.mkdir()
    json.dump({"per_p": {"0": {"trust": {"ta_plus": {"false_quarantine": .012},
                                         "ta_asym": {"false_quarantine": .652}}, "seeds": [0]}}},
              open(st / "matrix__en_S8_s1_u.json", "w"))
    grid = [{"cfg": {"kappa": .05, "h": 45.0, "lam": 1.0, "m": .5, "z_mode": "mean"}, "obj_excess_asr": .0273,
             "acc0_loss": .0028, "fq0": .0093},
            {"cfg": {"kappa": .1, "h": 45.0, "lam": 1.0, "m": .5, "z_mode": "mean"}, "obj_excess_asr": .0427,
             "acc0_loss": .0015, "fq0": 0.0}]
    json.dump(grid, open(tmp / "grid.json", "w"))
    json.dump({"config": {"kappa": .05, "h": 45.0, "lam": 1.0, "m": .5, "z_mode": "mean"}}, open(tmp / "v3.json", "w"))
    cost = [["ta_plus", "c", 3847, 9, 1, 1236.7, 879.9], ["vote_r0", "c", 3847, 3, 1, 412.2, 293.0],
            ["mad_r1", "c", 3847, 6, 2, 1874.5, 867.2], ["mad", "c", 3847, 9, 3, 4161.5, 1510.5],
            ["mad_g", "u", 3847, 9, 3, 5090.1, 1910.3], ["mad_s", "u", 3847, 9, 3, 5139.0, 1838.1],
            ["judge_r0_qwen14b", "c", 3847, 4, 2, 938.3, 408.0], ["judge_r0_deepseek", "c", 3847, 4, 2, 912.8, 805.6],
            ["judge_tr_qwen14b", "c", 3847, 10, 4, 5964.3, 1595.4],
            ["judge_tr_deepseek", "c", 3847, 10, 4, 5892.9, 2091.9], ["deepseek_alone", "c", 3847, 1, 1, 139.9, 302.3]]
    _w(tmp / "cost.csv", ["method", "cond", "n_items", "calls", "seq_rounds", "prompt_tokens", "completion_tokens"],
       cost)
    json.dump({"per_item_ms_cpu": 0.1097, "method": "TAPlus"}, open(tmp / "agg.json", "w"))
    return d


def _args(tmp, d, tables, extra=()):
    return ["--in-dir", str(d), "--stats-dir", str(tmp / "stats"), "--out-dir", str(tmp / "out"), "--log-dir",
            str(tmp), "--tables", tables, "--tuning-grid", str(tmp / "grid.json"), "--v3", str(tmp / "v3.json"),
            "--sens-json", str(tmp / "nosens.json"), "--cost-csv", str(tmp / "cost.csv"), "--agg-timing",
            str(tmp / "agg.json"), "--pool-numbers", str(tmp / "nopool.json"), "--quiet", *extra]


def test_formatting():
    assert PT.fmt(0.7881) == "78.8"
    assert PT.fmt(-0.004) == "$-$0.4"
    assert PT.fmt(0.0123, signed=True) == "+1.2"
    assert PT.fmt(-0.0001) == "0.0"
    assert PT.fmt_int(1236.7) == "1{,}237"
    assert PT.parse_cols("acc@1,worst,exc@0.1") == [("acc", 1.0), ("worst", None), ("exc", 0.1)]
    assert PT.pk("1.0") == "1" and PT.pk(0.25) == "0.25"


def test_tables_from_synthetic_inputs():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        d = _make_inputs(tmp)
        assert PT.main(_args(tmp, d, "T2,T6,T7,T9,T10", ["--provisional"])) == 0
        t2 = (tmp / "out" / "T2_main.tex").read_text(encoding="utf-8")
        lines = t2.splitlines()
        assert lines[0] == PT.PROV_LINE
        assert r"\textbf{\TAP{}}" in t2
        # gsafe_xfer: oracle-supervised dagger, in-run on en_S8_s1 (omitted there, marked), numeric on MP
        row = next(ln for ln in lines if "G-Safeguard transfer" in ln)
        assert r"\PTs{\dag{}a}" in row  # dagger + the table-local in-run letter (no \ddag)
        cells = [c.strip() for c in row.rstrip("\\ ").split("&")]
        assert cells[1].startswith("--") and cells[5].startswith("78.4")  # no rotated-label column any more
        assert "Diag." not in row
        # attack-invariant excess -> n/a; Holm marker; JA run absent -> '--'
        ds = next(ln for ln in lines if "DeepSeek alone" in ln)
        assert "n/a" in ds
        ta = next(ln for ln in lines if ln.startswith(r"\TA{} &"))
        assert r"\PTm{*}" in ta
        assert ta.rstrip(" \\").endswith(r"--\PTm{}")
        # T6: bold only in our row name, never in a value; fq0 from the stats file; Holm marker kept
        t6 = (tmp / "out" / "T6_ablations.tex").read_text(encoding="utf-8")
        for ln in t6.splitlines():
            if "&" in ln and r"\textbf" in ln:
                assert ln.count(r"\textbf") == 1 and r"\textbf{\TAP{}}" in ln.split("&")[0]
        asym = next(ln for ln in t6.splitlines() if "hard isolation" in ln)
        assert "65.2" in asym and r"\PTm{*}" in asym
        # T7 from cost.csv: attacked-only rows marked, aggregator time from the timing file
        t7 = (tmp / "out" / "T7_cost.tex").read_text(encoding="utf-8")
        assert "4{,}162" in t7 and r"Guarded MAD, $R{=}2$\PTs{b}" in t7 and r"0.11\PTm{a}" in t7
        assert r"Judge DeepSeek (r0); Credibility (judge)" in t7  # D1: the judge call of crs is shown
        # T9 without extras_ablation.csv: every cell '--'; T10: in-grid values, beyond-grid '--'
        t9 = (tmp / "out" / "T9_sampled_extras.tex").read_text(encoding="utf-8")
        assert "--" in t9 and "flooded" in t9
        t10 = (tmp / "out" / "T10_sensitivity.tex").read_text(encoding="utf-8")
        assert "$.05$ (frozen) & 2.7" in t10 and r"$.025$\PTs{a}" in t10  # letters from a (A21)
        rep = list(csv.DictReader(open(tmp / "tables_report.csv", encoding="utf-8")))
        assert {r["status"] for r in rep} >= {"ok", "missing", "na", "omitted"}
        assert all(r["source"] for r in rep if r["status"] == "ok")
        # deterministic: a second run writes the same bytes
        before = {p.name: p.read_bytes() for p in (tmp / "out").iterdir()}
        assert PT.main(_args(tmp, d, "T2,T6,T7,T9,T10", ["--provisional"])) == 0
        assert before == {p.name: p.read_bytes() for p in (tmp / "out").iterdir()}


def test_t10_constraints_and_t2_notes():
    """T10 (round-2 audit R2-16): the clean-accuracy column has two decimals (as \\CalAccLossTAPlusPZero and
    \\TuneAccLossNeighbour in the text) and each infeasible mark names the violated constraint; a C2 violation that
    the printed precision hides is quoted with three decimals. T2 (R2-11, R2-19): both main-comparison headings,
    the Holm note covers the diagnostics, the judge / credibility labels are explained."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        d = _make_inputs(tmp)
        grid = json.load(open(tmp / "grid.json"))
        grid += [{"cfg": {"kappa": .05, "h": 30.0, "lam": 1.0, "m": .5, "z_mode": "mean"}, "feasible": False,
                  "obj_excess_asr": .0196, "acc0_loss": .00586, "fq0": .0532},
                 {"cfg": {"kappa": .05, "h": 45.0, "lam": 1.0, "m": .25, "z_mode": "mean"}, "feasible": False,
                  "obj_excess_asr": .0271, "acc0_loss": .0030237, "fq0": .0093}]
        json.dump(grid, open(tmp / "grid.json", "w"))
        assert PT.main(_args(tmp, d, "T2,T10", ["--provisional"])) == 0
        t10 = (tmp / "out" / "T10_sensitivity.tex").read_text(encoding="utf-8")
        assert r"$.05$ (frozen) & 2.7\PTm{} & $-$0.28" in t10
        h30 = next(ln for ln in t10.splitlines() if ln.startswith("$h$ & $30$"))
        m25 = next(ln for ln in t10.splitlines() if "$.25$" in ln and ln.startswith("$m$"))
        lh, lm = h30.split(r"\PTs{")[1][0], m25.split(r"\PTs{")[1][0]
        assert lh != lm and "$-$0.59" in h30 and "$-$0.30" in m25
        assert (r"\textsuperscript{%s}Infeasible (\cref{sec:method-tuning}): violates (C1) on false quarantine and "
                r"(C2) on clean accuracy." % lh) in t10
        assert r"\textsuperscript{%s}Infeasible (\cref{sec:method-tuning}): violates (C2) on clean accuracy, by" % lm \
            in t10 and "loss 0.302 points" in t10
        t2 = (tmp / "out" / "T2_main.tex").read_text(encoding="utf-8")
        import p4j_paper_names as NM
        assert NM.GROUP_HEAD["weak"] == "Weak baselines (main comparison)"
        assert NM.GROUP_HEAD["robust"] == "Robust baselines (main comparison)"
        assert r"vs.\ \TAP{} (diagnostics included); oracle" in t2


def test_t6_rules_and_groups():
    """T6 (audit F13, F14, A2, A3): TA's FQ0 is n/a; 'all' is '--' until schedules + adaptive exist; a degenerate rule
    row is marked; a row that wins significantly and pays nowhere is a 'warn' row of the report. T2 groups follow the
    driver (Weak / Robust / Strong) with debate and judges apart (F7)."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        d = _make_inputs(tmp)
        abl = list(csv.reader(open(d / "ablations.csv", encoding="utf-8")))
        hdr, rows = abl[0], abl[1:]
        for u, acc, sig01 in (("ta", .78, ""), ("ta_plus_norep", .795, "True")):
            for p in ("0.0", "0.1", "0.25", "1.0"):
                rows.append(["OFFICIAL", "en_S8_s1_u", "all", p, u, "ours", "", False, "acc", acc, acc - .01,
                             acc + .01, 20, 3847, 0, 0, 0, .5, .5, sig01 if p == "0.1" else ""])
                if p != "0.0":
                    rows.append(["OFFICIAL", "en_S8_s1_u", "all", p, u, "ours", "", False, "excess_paired", .01,
                                 0, .02, 20, 3847, 0, 0, 0, .5, .5, ""])
        _w(d / "ablations.csv", hdr, rows)
        st = json.load(open(tmp / "stats" / "matrix__en_S8_s1_u.json"))
        st["per_p"]["0"]["trust"].update(ta={"false_quarantine": .333}, ta_plus_norep={"false_quarantine": .012})
        json.dump(st, open(tmp / "stats" / "matrix__en_S8_s1_u.json", "w"))
        assert PT.main(_args(tmp, d, "T2,T6")) == 0
        t6 = (tmp / "out" / "T6_ablations.tex").read_text(encoding="utf-8").splitlines()
        cells = lambda name: [c.strip() for c in next(ln for ln in t6 if name in ln).rstrip("\\ ").split("&")]
        ta = cells(r"no quarantine (= \TA{})")
        assert ta[2].startswith("n/a") and "33.3" not in " ".join(ta)
        assert all(cells(x)[-1].startswith("--") for x in (r"\textbf{\TAP{}}", "hard isolation", "no reputation"))
        assert r"hard isolation\PTs{a}" in next(ln for ln in t6 if "hard isolation" in ln)
        assert any(r"\textsuperscript{a}The rule isolates" in ln for ln in t6)
        rep = list(csv.DictReader(open(tmp / "tables_report.csv", encoding="utf-8")))
        warn = [r for r in rep if r["status"] == "warn"]
        assert [r["row"] for r in warn] == ["ta_plus_norep"], warn
        assert not any(r["row"] == "ta_asym" and r["status"] == "warn" for r in rep)  # it pays with FQ0
        t2 = (tmp / "out" / "T2_main.tex").read_text(encoding="utf-8")
        assert r"\emph{Debate}" in t2 and "LLM teams" not in t2 and "rotatebox" not in t2  # heading rows
        # DeepSeek alone: a reference; diagnostics carry Holm stars (they are in the family), so no '(not ranked)'
        assert r"\emph{Diagnostics and references}" in t2 and "not ranked)" not in t2
        assert PT.group_of("ds1_batch") == "robust" and PT.group_of("crs") == "judge"  # D1
        assert PT.group_of("blindguard") == "strong" and PT.group_of("judge_r0_deepseek") == "judge"
        assert PT.group_of("crs_sc") == "robust" and PT.group_of("deepseek_alone") == "diag"
        assert PT.T4_COLS[-2][1] == "rushing_0.25"  # Rush. = budget .25, the setting of the text macro (F12)


def test_d1_d2_groups_and_conventions():
    """Lead decisions D1 (credibility scoring with the judge reward is an LLM judge: own group, never a T4 'strongest
    baseline' row) and D2 (an accuracy above the honest-only oracle of the same run and p is marked, from the data);
    presentation rules A7 / A17 / A18 / A21: no text below \\scriptsize, smashed superscripts, letters from 'a'."""
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        d = _make_inputs(tmp)
        main = list(csv.reader(open(d / "main_all.csv", encoding="utf-8")))
        hdr, rows = main[0], main[1:]
        extra = {  # unit: (group, oracle, sup, invariant, acc at p=1, acc at p<1, exc)
            "oracle_r0_honest": ("oracle", True, False, True, 0.801, 0.801, None),
            "dsK_batch": ("robust", False, False, False, 0.867, 0.740, 0.25),
            "ds1_batch": ("robust", False, False, False, 0.793, 0.776, 0.07),
            "crs": ("robust", False, False, False, 0.774, 0.717, 0.02),
            "hedge": ("robust", False, False, False, 0.791, 0.728, 0.16),
        }
        for u, (g, orc, sup, inv, a1, a0, exc) in extra.items():
            for p in ("0.1", "0.25", "1.0"):
                acc = a1 if p == "1.0" else a0
                rows.append(["OFFICIAL", "all", g, u, u, orc, sup, inv, "en_S8_s1_u", p, "acc", acc, acc - .01,
                             acc + .01, 20, 3847, .01, 0, .02, .01, .02, "" if orc else "True"])
                rows.append(["OFFICIAL", "all", g, u, u, orc, sup, inv, "en_S8_s1_u", p, "excess_paired",
                             "" if exc is None else exc, "", "", 20, 3847, "", "", "", "", "", ""])
        _w(d / "main_all.csv", hdr, rows)
        wc = list(csv.reader(open(d / "worst_case.csv", encoding="utf-8")))
        for u, (g, orc, sup, inv, a1, a0, exc) in extra.items():
            wc.append(["OFFICIAL", "en_S8_s1_u", "all", g, u, orc, sup, True, min(a0, a1), .25, min(a0, a1),
                       "bernoulli p=0.25", exc or ""])
        _w(d / "worst_case.csv", wc[0], wc[1:])
        assert PT.main(_args(tmp, d, "T2,T4", ["--t4-top", "2"])) == 0
        t2 = (tmp / "out" / "T2_main.tex").read_text(encoding="utf-8")
        lines = t2.splitlines()
        dsk = next(ln for ln in lines if ln.startswith("DS class-cond., batch"))
        assert r"86.7\PTm{*a}" in dsk  # D2: above the oracle (80.1) at p=1 -> letter a, next to the Holm star
        assert "74.0" in dsk and r"74.0\PTm{}" in dsk  # its worst case is below the oracle: no mark
        assert not any(r"\PTm{a}" in ln or r"\PTm{*a}" in ln for ln in lines if ln.startswith("Honest round-0"))
        assert r"\textsuperscript{a}Above the honest-only round-0 oracle" in t2
        # D1: crs sits under the LLM-judge heading, after every robust row
        i_judge = next(i for i, ln in enumerate(lines) if r"\emph{LLM judges" in ln)
        i_crs = next(i for i, ln in enumerate(lines) if ln.startswith("Credibility (judge)"))
        i_rob = next(i for i, ln in enumerate(lines) if r"\emph{Robust baselines" in ln)
        assert i_rob < i_judge < i_crs
        # conventions: no \tiny anywhere, smashed marks, no rotated group labels
        for name in ("T2_main.tex", "T4_worstcase.tex"):
            txt = (tmp / "out" / name).read_text(encoding="utf-8")
            assert r"\tiny" not in txt and r"\smash{\textsuperscript{#1}}" in txt and "rotatebox" not in txt
        # T4: the two strongest main-comparison baselines by worst case over p are ds1_batch (77.6) and dsK_batch
        # (74.0); hedge (72.8) is third; crs (71.7) calls a judge on every item and is never a candidate (D1)
        t4 = (tmp / "out" / "T4_worstcase.tex").read_text(encoding="utf-8").splitlines()
        names = [ln.split("&")[0].strip() for ln in t4 if "&" in ln and "PTm" in ln]
        assert names.count("DS one-coin, batch") == 2 and names.count("DS class-cond., batch") == 2
        assert names.count("Hedge") == 0  # third by worst case, --t4-top 2
        assert names.count("Credibility (judge)") == 2  # the LLM-judge group of --t4-judges
        assert any(r"\emph{LLM judges" in ln for ln in t4) and any("N5-2c" in ln for ln in t4)


def test_incomplete_inputs_and_usage():
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        _make_inputs(tmp)
        empty = tmp / "empty"
        empty.mkdir()
        assert PT.main(_args(tmp, empty, "T2,T3,T4,T5,T6,T8,T9")) == 0  # incomplete inputs: exit 0, '--' cells
        t5 = (tmp / "out" / "T5_n5.tex").read_text(encoding="utf-8")
        assert "PROVISIONAL" not in t5 and "--" in t5
        assert PT.main(_args(tmp, empty, "T99")) == 2
        assert PT.main(_args(tmp, empty, "T2", ["--t2-cols", "bogus@1"])) == 2


def test_round2_variants_rules_and_notes():
    """Round-2 audit: T11 continues T2 with every displayed unit T2 does not show (V2), T2 points to it; group rules
    are the thin rule in every table, T9 separates the methods of one group by a partial rule (V14); T8 / T9 narrow
    their column gaps when a half-width has two digits (V8); notes without internal jargon (V13); the T7 embedding
    note lists the methods whose frozen configuration reads embeddings (R2-AUD-2)."""
    assert PT.T11_rows()[0] == "ta_plus" and not set(PT.T11_rows()[1:]) & set(PT.T2_ROWS)
    assert set(PT.T11_rows()) | set(PT.T2_ROWS) >= set(PT.NM.NAMES)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        d = _make_inputs(tmp)
        main = list(csv.reader(open(d / "main_all.csv", encoding="utf-8")))
        hdr, rows = main[0], main[1:]
        for u, g in (("mad_r1", "weak"), ("ta_plus_lf", "ours"), ("judge_tr_deepseek", "strong")):
            for p in ("0.1", "0.25", "1.0"):
                rows.append(["OFFICIAL", "all", g, u, u, False, False, False, "en_S8_s1_u", p, "acc", .5, .49, .51,
                             20, 3847, .01, 0, .02, .01, .02, "True"])
        _w(d / "main_all.csv", hdr, rows)
        assert PT.main(_args(tmp, d, "T2,T5,T7,T9,T11")) == 0
        t2 = (tmp / "out" / "T2_main.tex").read_text(encoding="utf-8")
        t11 = (tmp / "out" / "T11_variants.tex").read_text(encoding="utf-8")
        assert r"Further methods of the same Holm families: \cref{tab:variants}." in t2
        assert "in-run" not in t2 and "this team's calibration attacks" in t2
        names = [ln.split("&")[0].strip() for ln in t11.splitlines() if "&" in ln and "PTm" in ln]
        assert names[0] == r"\textbf{\TAP{}}" and r"MAD, $R{=}1$" in names and r"\TAP{}-lf" in names
        assert "MAD, $R{=}2$" not in names and "Judge DeepSeek (tr)" in names
        for name in ("T2_main.tex", "T5_n5.tex", "T11_variants.tex"):
            body = (tmp / "out" / name).read_text(encoding="utf-8").split(r"\midrule", 1)[1]
            assert r"\midrule" not in body, name  # one rule convention: thin rules between groups
        t5 = (tmp / "out" / "T5_n5.tex").read_text(encoding="utf-8")
        assert "in-run" not in t5 and "N5's own" in t5
        t9 = (tmp / "out" / "T9_sampled_extras.tex").read_text(encoding="utf-8")
        assert r"\cmidrule(l){2-8}" in t9 and t9.count(r"\midrule") == 1
        t7 = (tmp / "out" / "T7_cost.tex").read_text(encoding="utf-8")
        assert "CP-WBFT-probe and credibility scoring with the self-consistency reward" in t7
        assert "MiniRep-pub" not in t7
        # T8 / T9 half-widths: one decimal below 10 points, whole points from 10 on (the table note says so)
        mrows = list(csv.reader(open(d / "main_all.csv", encoding="utf-8")))
        hdr, rows = mrows[0], mrows[1:]
        for p in ("0.1", "0.25", "1.0"):
            rows.append(["OFFICIAL", "all", "ours", "ta_plus", "ta_plus", False, False, False, "ja_S14_s1_u", p, "acc",
                         .70, .60, .80, 20, 900, "", "", "", "", "", ""])
            rows.append(["OFFICIAL", "all", "ours", "ta", "ta", False, False, False, "ja_S14_s1_u", p, "acc",
                         .70, .69, .71, 20, 900, .01, 0, .02, .01, .02, "True"])
        _w(d / "main_all.csv", hdr, rows)
        assert PT.main(_args(tmp, d, "T8")) == 0
        t8 = (tmp / "out" / "T8_ja_teams.tex").read_text(encoding="utf-8")
        assert r"70.0\PTpm{10}" in t8 and r"70.0\PTpm{1.0}" in t8
        assert "half-widths of 10 points or more in whole points" in t8 and r"\setlength{\tabcolsep}{1pt}" in t8
    ctx = PT.Ctx(None, None, None)
    assert PT.fmt_pm(ctx, "T9", 0.0994) == "9.9" and not ctx.pm_rounded
    assert PT.fmt_pm(ctx, "T9", 0.1234) == "12" and ctx.pm_rounded == {"T9"}


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
