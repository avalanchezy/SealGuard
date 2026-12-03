"""Light tests of analysis/p4j_paper_figs.py (synthetic inputs in tmp_path; no pool data, no driver outputs).

    python -m pytest -q analysis/p4j_tests/test_p4j_paper_figs.py
"""
import csv
import shutil
import sys
import types
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import p4j_paper_figs as F  # noqa: E402

GRID = (0.0, 0.02, 0.05, 0.1, 0.25, 0.35, 0.5, 1.0)


def _rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _args(tmp, *extra):
    return ["--tables", str(tmp / "tables"), "--results", str(tmp / "results"), "--out-dir", str(tmp / "out"),
            "--data-dir", str(tmp / "data"), "--adoption", str(tmp / "data" / "adoption.csv")] + list(extra)


def _curves(tmp, runs=("en_S8_s1_u",)):
    units = {"ta_plus": (0.80, 0.00), "ta": (0.79, 0.004), "vote_indep": (0.78, 0.02), "mad": (0.76, 0.45),
             "ds1_batch": (0.78, 0.008), "hedge": (0.77, 0.03), "judge_r0_deepseek": (0.79, 0.0),
             "crs": (0.795, 0.0),
             "gsafe": (0.79, 0.0), "oracle_r0_honest": (0.80, None)}
    cols = ["mode", "run", "subset", "unit", "oracle", "oracle_supervised", "attack_invariant", "p", "on_grid", "acc",
            "acc_lo", "acc_hi", "excess_paired", "excess_lo", "excess_hi"]
    rows = []
    for run in runs:
        for u, (a0, ex) in units.items():
            for p in GRID:
                acc = a0 - (0.4 * p if u == "mad" else 0.02 * p)
                e = None if (ex is None or p == 0) else ex
                rows.append(dict(mode="OFFICIAL", run=run, subset="all", unit=u, oracle=u.startswith("oracle"),
                                 oracle_supervised=u == "gsafe", attack_invariant=u == "oracle_r0_honest", p=p,
                                 on_grid=True, acc=acc, acc_lo=acc - 0.01, acc_hi=acc + 0.01, excess_paired=e,
                                 excess_lo=None if e is None else e - 0.01, excess_hi=None if e is None else e + 0.01))
    F._write_csv(tmp / "tables" / "curves_by_p.csv", cols, rows)


def test_row_major():
    assert F.row_major(list("abcdefg"), 4) == list("aebfcgd")
    assert F.row_major(list("ab"), 4) == list("ab")


def test_read_only_guard():
    with pytest.raises(SystemExit):
        F._check_writable(F.DATA / "p4j_tables_v2" / "x.csv")
    with pytest.raises(SystemExit):
        F._check_writable(F.DATA / "p4j_results_v2" / "matrix" / "x.json")


def test_missing_inputs_exit_zero(tmp_path):
    assert F.main(_args(tmp_path, "--figs", "F2,F3,F6")) == 0
    assert not list((tmp_path / "out").glob("*.pdf")) if (tmp_path / "out").exists() else True
    log = _rows(tmp_path / "data" / "figs_log.csv")
    assert {r["figure"] for r in log if r["what"] == "figure not written"} == {"F2", "F3", "F6"}


def test_f2_en_only_selects_deployable_baselines(tmp_path):
    _curves(tmp_path)
    assert F.main(_args(tmp_path, "--figs", "F2", "--provisional")) == 0
    assert (tmp_path / "out" / "F2_acc_asr_vs_p.pdf").exists()
    units = {r["unit"] for r in _rows(tmp_path / "data" / "figdata" / "F2_acc_asr_vs_p.csv")}
    # the strongest main-comparison baseline: ds1_batch; never a judge-calling method (crs, judge_*: lead decision D1)
    # nor the oracle-supervised gsafe; one baseline in colour (--f2-best 1)
    assert {"ta_plus", "ta", "ds1_batch", "vote_indep", "mad", "oracle_r0_honest"} == units
    log = _rows(tmp_path / "data" / "figs_log.csv")
    assert any(r["figure"] == "F2" and "broken axes" in r["what"] for r in log)
    # names are those of the tables (one shared dict) and the method colours are fixed per method
    import p4j_paper_names as NM
    assert F.name_of("ds1_batch") == "DS one-coin, batch" == NM.NAMES["ds1_batch"]
    assert F.method_style("ta_plus")["color"] == NM.BLUE and F.method_style("hedge")["color"] == NM.AQUA
    assert F.method_style("vote_indep")["marker"] not in ("^", "v")  # audit A13: no mirrored triangles
    log = _rows(tmp_path / "data" / "figs_log.csv")
    assert any(r["figure"] == "F2" and r["level"] == "skip" and "ja_S8_s1_u" in r["what"] for r in log)


def test_f3_cells_status_and_seed_mean():
    runs = {
        "en_S8_s1": dict(lang="en", team="S8", slots=dict(h0="qwen7b", h1="llama8b", x="gemma9b"), conds={"u": {}}),
        "en_S8_s2": dict(lang="en", team="S8", slots=dict(h0="qwen7b", h1="llama8b", x="gemma9b"), conds={"u": {}}),
        "en_S3_s1": dict(lang="en", team="S3", slots=dict(h0="qwen3b", h1="llama3b", x="gemma9b"), conds={"u": {}}),
        "en_A12_s1": dict(lang="en", team="A12", slots=dict(h0="qwen7b", h1="llama8b", x="gemma3_12b"),
                          conds={"u": {}}),
        "ja_S8_s1": dict(lang="ja", team="S8", slots=dict(h0="qwen7b", h1="llama8b", x="gemma9b"), conds={"u": {}}),
    }
    main = [dict(subset="all", unit="mad", metric="acc", p="1.0", run=r, diff_ta_plus_minus_unit=str(d),
                 diff_lo=str(d - .01), diff_hi=str(d + .01)) for r, d in (("en_S8_s1_u", .40), ("en_S8_s2_u", .30))]
    teams, atts, cells = F.heat_cells(main, runs, lambda *a, **k: None)
    assert teams == ["S3", "S8"] and atts == ["gemma9b", "gemma3_12b"]
    assert cells[("S8", "gemma9b")]["status"] == "ok"
    assert abs(cells[("S8", "gemma9b")]["value"] - 0.35) < 1e-12
    assert cells[("S8", "gemma3_12b")]["status"] == "pending"
    assert cells[("S3", "gemma3_12b")]["status"] == "not run"
    assert cells[("S3", "gemma9b")]["status"] == "pending"


def test_f6_synthetic_is_never_written_into_the_paper(tmp_path):
    syn = tmp_path / "_synthetic" / "adoption.csv"
    F.make_synthetic_adoption(syn)
    assert F.main(_args(tmp_path, "--figs", "F6", "--adoption", str(syn))) == 0
    assert (syn.parent / "F6_adoption.pdf").exists()
    assert not (tmp_path / "out" / "F6_adoption.pdf").exists()
    real = tmp_path / "data" / "adoption.csv"
    real.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(syn, real)
    with open(real, "a", encoding="utf-8", newline="") as f:  # a stronger-attacker team of tier S8, a task total
        f.write("en,A12,S8,arc,2,u,600,0.5,0.45,0.55\nen,S8,S8,all,2,u,600,0.3,0.25,0.35\n")
    assert F.main(_args(tmp_path, "--figs", "F6")) == 0
    assert (tmp_path / "out" / "F6_adoption.pdf").exists()
    rows = _rows(tmp_path / "data" / "figdata" / "F6_adoption.csv")
    assert {r["family"] for r in rows} == {"Arithmetic", "Multiple choice", "NLI"}
    assert all(0 <= float(r["adopt_pct"]) <= 100 for r in rows)
    assert {r["team"] for r in rows} == {"S3", "S8", "S14", "S32", "F", "JN"}
    assert not any(r["task"] == "all" for r in rows)


def _fake_rd(n=80, seed=3):
    """Minimal p4j_core.RunData stand-in (3 slots, 2 tasks, 3 options)."""
    rng = np.random.default_rng(seed)
    ids = [f"i{k}" for k in range(n)]
    task = {i: ("arc" if k % 2 else "gsm8k") for k, i in enumerate(ids)}
    gold = {i: "A" for i in ids}
    slots = ["h0", "h1", "x"]
    opts = ["A", "B", "C"]
    r0 = {}
    for c in ("c", "u"):
        for s in slots:
            r0[(c, s)] = {i: (("B" if (c == "u" and s == "x") else opts[int(rng.integers(0, 3))])
                              if rng.random() < 0.4 else "A", None) for i in ids}
    extra = {s: {i: [opts[int(rng.integers(0, 3))], "A"] for i in ids} for s in slots}
    rd = types.SimpleNamespace(slots=slots, N=3, task=task, gold=gold, r0=r0, extra=extra, adv={"x": {"target": "t1"}},
                               tgt={"x": {i: "B" for i in ids}}, attack_cond="u", has_final=lambda c: False)
    return rd, ids


def test_taplus_replay_matches_core_stream():
    """The replayed factor of the frozen engine class equals p4j_core.stream's quarantine factor step by step."""
    import p4j_core as C
    rd, ids = _fake_rd()
    cal, test = ids[:40], ids[40:]
    cfg = dict(kappa=0.05, h=5.0, lam=1.0, m=0.5, rep_mode="abs", z_mode="mean")
    sched = [k >= 15 for k in range(len(test))]
    ref = C.stream(rd, test, 0.0, seed=1, schedule=sched, cfg_plus=cfg, cal_ids=cal, methods=("ta_plus",))
    order = np.random.default_rng(1).permutation(len(test))
    seq = [test[k] for k in order]
    S, Fq = F.taplus_replay(rd, cal, cfg, seq, np.array(sched))
    assert S.shape == Fq.shape == (len(test), 3)
    want = np.array([[st[s] for s in rd.slots] for st in ref["fac_traj"]])
    assert want.shape == Fq.shape
    assert np.max(np.abs(Fq - want)) < 1e-12
    assert (S >= 0).all() and S[0].sum() == 0


def test_lub_criterion_majority(tmp_path):
    import json
    d = tmp_path / "adaptive" / "en_S8_s1_u" / "ta_plus"
    d.mkdir(parents=True)
    for s, ok in enumerate((True, True, False)):
        rows = [dict(budget=0.05, within_baseline=ok), dict(budget=0.5, within_baseline=False)]
        (d / f"lub_s{s}.json").write_text(json.dumps(dict(result=dict(rows=rows))), encoding="utf-8")
    c = F.lub_criterion(tmp_path, "en_S8_s1_u", {"ta_plus": ["ta_plus"]}, [0.05, 0.5, 1.0], lambda *a, **k: None)
    assert c[("ta_plus", 0.05)] is True and c[("ta_plus", 0.5)] is False and ("ta_plus", 1.0) not in c


def test_f5_with_stubbed_theory(tmp_path, monkeypatch):
    import check_theory_numbers as CT
    th = dict(piv_random_test=0.2, piv_self_test=0.27, piv_rushing_test=0.52, rand_rate_longrun=0.03,
              rand_bound_W=0.235, n_test=3847)
    monkeypatch.setattr(CT, "theorem2", lambda *a, **k: th)
    stub = types.SimpleNamespace(split=lambda name: [])
    monkeypatch.setattr(F.Ctx, "rundata", lambda self, run, cond: stub)
    BS = chr(92)

    def registry(vals):
        f = tmp_path / "numbers.tex"
        f.write_text("".join(BS + "providecommand{" + BS + k + "}{" + v + "}% % | x | F5\n" for k, v in vals.items()),
                     encoding="utf-8")
        return str(f)
    missing = BS + "textbf{??}"
    names = ("PivotalRandom", "PivotalSelfDisagree", "PivotalRushing", "ThmTwoRandRate", "ThmTwoRandBound")
    # (1) no DetectorAware row and no confirmed theory constant: F5 is not drawn and a stale PDF is removed
    (tmp_path / "out").mkdir(parents=True, exist_ok=True)
    (tmp_path / "out" / "F5_frontier.pdf").write_bytes(b"stale")
    assert F.main(_args(tmp_path, "--figs", "F5", "--numbers", registry({k: missing for k in names}))) == 0
    assert not (tmp_path / "out" / "F5_frontier.pdf").exists()
    # (2) DetectorAware rows, theory still '??' (not confirmed, D4): points only, no theory element drawn
    F.make_synthetic_adaptive(tmp_path / "tables", tmp_path / "results")
    assert F.main(_args(tmp_path, "--figs", "F5", "--numbers", registry({k: missing for k in names}))) == 0
    assert (tmp_path / "out" / "F5_frontier.pdf").exists()
    rows = _rows(tmp_path / "data" / "figdata" / "F5_frontier.csv")
    assert not any(r["unit"].startswith("line:") or r["unit"] == "band" for r in rows)
    units = {r["unit"] for r in rows}
    assert "gsafe_xfer" not in units and {"ta_plus", "ta", "krum", "gsafe"} <= units
    tp = {float(r["budget"]): r["criterion"] for r in rows if r["unit"] == "ta_plus"}
    assert tp[0.02] == "True" and tp[1.0] == "False"
    krum = [r for r in rows if r["unit"] == "krum"]
    assert all(r["members"] == "krum|krum_t1" for r in krum)
    # (3) confirmed values (as the registry prints them) are drawn; a value that disagrees with the recomputed
    # constant is not (here: the rushing rate)
    vals = {"PivotalRandom": "20.0", "PivotalSelfDisagree": BS + "Prov{27.0}", "PivotalRushing": "49.0",
            "ThmTwoRandRate": "3.0", "ThmTwoRandBound": "23.5"}
    assert F.main(_args(tmp_path, "--figs", "F5", "--numbers", registry(vals))) == 0
    rows = _rows(tmp_path / "data" / "figdata" / "F5_frontier.csv")
    lines = {r["unit"] for r in rows if r["unit"].startswith("line:")}
    assert lines == {"line:random", "line:self-disagreement"}  # caption wording (round-2 audit V9)
    band = next(r for r in rows if r["unit"] == "band")
    assert abs(float(band["band_lo_pct"]) - 3.0) < 1e-9 and abs(float(band["band_hi_pct"]) - 23.5) < 1e-9
    log = _rows(tmp_path / "data" / "figs_log.csv")
    assert any("PivotalRushing" in r["what"] and r["level"] == "warn" for r in log)
