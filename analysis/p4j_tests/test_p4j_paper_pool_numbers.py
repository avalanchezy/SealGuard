"""Light tests for analysis/p4j_pool_numbers.py (plain script: asserts + ASCII prints; pytest also collects it).

No pool data are read: synthetic inputs for the helpers (formatting, registry parsing, status wrapping, target-only
decoder, honest adoption counts, the item-cluster bootstrap, the per-file scan, the JNLI label check, the ast reader
of the driver constants), plus schema checks of data/p4j_paper/pool_numbers.json and adoption.csv when they exist.

  python analysis/p4j_tests/test_p4j_paper_pool_numbers.py
"""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
import p4j_pool_numbers as PN  # noqa: E402

OUT = ROOT / "data" / "p4j_paper"


def test_formatting():
    assert PN.fmt_pct(0.7832) == "78.3"
    assert PN.fmt_pct(0.0) == "0.0"
    assert PN.fmt_prob(0.7956) == ".796" and PN.fmt_prob(0.79551, 4) == ".7955"
    assert PN.fmt_prob(-0.25) == "-.250" and PN.fmt_prob(1.0) == "1.000"
    assert PN.fmt_count(1345120) == "1,345,120" and PN.fmt_count(47) == "47"
    assert PN.fmt_sig(0.09747) == "0.097" and PN.fmt_sig(12.34) == "12" and PN.fmt_sig(0) == "0"
    assert PN.fmt_mega(34_300_000) == "34.3\\,M"
    assert PN.wrap("12", "ok") == "12"
    assert PN.wrap("12", "partial") == r"\Prov{12}"
    assert PN.wrap(None, "ok") == r"\textbf{??}" and PN.wrap("3", "missing") == r"\textbf{??}"


def test_registry_parse():
    txt = "\n".join([
        r"\providecommand{\Prov}[1]{\textcolor{blue!55!black}{#1}}% marks",
        r"\providecommand{\NumRuns}{\textbf{??}}% count | runs | matrix",
        r"\providecommand{\ThmOneQh}{\Prov{.7955}}% prob. | q_h | check_theory_numbers.py",
        r"\providecommand{\HashItemsEn}{\texttt{60044199}}% hash | items | freeze",
        r"% \providecommand{\NotAMacro}{1}% commented out",
    ])
    reg = PN.parse_registry(txt)
    assert list(reg) == ["NumRuns", "ThmOneQh", "HashItemsEn"], list(reg)
    assert reg["NumRuns"]["value"] == r"\textbf{??}" and reg["NumRuns"]["unit"] == "count"
    assert reg["ThmOneQh"]["value"] == r"\Prov{.7955}" and reg["ThmOneQh"]["source"] == "check_theory_numbers.py"
    assert reg["HashItemsEn"]["value"] == r"\texttt{60044199}"
    real = PN.parse_registry(PN.REGISTRY.read_text(encoding="utf-8"))
    for name in ("NumGenerations", "AdoptRTwoEN", "TokensMADPerItem", "ComplianceRZeroGemmaEN", "TargetOnlyNLIEN",
                 "AggregatorTimeMs", "NumTargetSynthEn", "DetAwareZeroCostShare"):
        assert name in real, name
    th = PN.theory_macros()
    assert "ThmOneQh" in th and "ThmTwoSstar" in th and "PivotalRushing" in th
    assert not th & {"NumGenerations", "AdoptRTwoEN", "TargetOnlyNLIEN", "AggregatorTimeMs"}


def test_driver_constants():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "drv.py"
        p.write_text("import os\nA = ('x', 'y')\nB = 3\nC = tuple(os.sep)\nD: int = 4\n", encoding="utf-8")
        k = PN.driver_constants({"A", "B", "C", "D"}, p)
    assert k == {"A": ("x", "y"), "B": 3}, k  # non-literal / annotated assignments are skipped, never executed
    real = PN.driver_constants({"OURS", "NON_UB_SCHEDULE_FAMILIES", "CONFIG_VERSION"})
    assert "ta_plus" in real["OURS"] and real["CONFIG_VERSION"].startswith("v")


def test_decoder_accuracy():
    items = {f"n{k}": dict(dataset="nli", gold=g) for k, g in enumerate("eeennc")}
    items["a0"] = dict(dataset="arc", gold="A")
    tg = {"n0": "n", "n1": "n", "n2": "c", "n3": "e", "n4": "e", "n5": "n", "a0": "B"}
    acc, n = PN.decoder_accuracy(items, tg)
    # target n -> golds {e, e, c}: best 2; c -> {e}: 1; e -> {n, n}: 2  => 5 / 6
    assert n == 6 and abs(acc - 5 / 6) < 1e-12
    acc, n = PN.decoder_accuracy(items, tg, "arc")
    assert n == 1 and acc == 1.0
    assert PN.decoder_accuracy({}, {})[0] is None


def test_adoption_counts():
    ans = {"h0": {"i1": "t", "i2": "g", "i3": None}, "h1": {"i1": "t", "i2": "t2"}}
    t1, t2 = {"i1": "t", "i2": "t", "i3": "t"}, {"i1": "x", "i2": "t2", "i3": "y"}
    a, h, miss = PN.adoption_counts(ans, ["i1", "i2", "i3"], [t1])
    assert a == [2, 0, 0] and h == [2, 2, 1] and miss == 1  # None never adopts; h1 lacks i3
    a, _, _ = PN.adoption_counts(ans, ["i1", "i2", "i3"], [t1, t2])  # any active target counts
    assert a == [2, 1, 0]


def test_cluster_boot():
    a, h = [1, 0, 2, 1, 0, 0, 2, 1], [2] * 8
    lo1, hi1 = PN.cluster_boot(a, h, "k", 500)
    lo2, hi2 = PN.cluster_boot(a, h, "k", 500)
    assert (lo1, hi1) == (lo2, hi2)  # seeded by the key: deterministic
    est = sum(a) / sum(h)
    assert 0 <= lo1 <= est <= hi1 <= 1
    assert PN.cluster_boot([], [], "k", 100) == (None, None)
    assert PN.cluster_boot([1], [1], "k", 0) == (None, None)
    lo, hi = PN.cluster_boot([1] * 5, [1] * 5, "k", 200)
    assert lo == hi == 1.0


def test_scan_file():
    recs = [dict(id="a", sample=0, ans="1", finish="stop", prompt_tokens=10, completion_tokens=5),
            dict(id="a", sample=1, ans=None, finish="length", prompt_tokens=10, completion_tokens=7),
            dict(id="b", sample=0, ans=None, finish="length", prompt_tokens=3, completion_tokens=2),
            dict(id="b", sample=0, ans="2", finish="stop", prompt_tokens=4, completion_tokens=1)]  # retry: last wins
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.jsonl.gz"
        with gzip.open(p, "wt", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
            f.write("\n")
        st = PN.scan_file(p)
        sc = PN.StatCache(Path(d) / "c.json")
        assert sc.get(p) == st and sc.dirty
        sc.save()
        sc2 = PN.StatCache(Path(d) / "c.json")
        assert sc2.get(p) == st and not sc2.dirty  # served from the cache
        cache = PN.AnsCache(cap=1)
        assert cache.get(p, 0) == {"a": "1", "b": "2"}
        assert cache.get(p, None, ("ans", "finish"))[("a", 1)] == (None, "length")
        assert len(cache.d) == 1
    assert st == dict(n_lines=4, n_unique=3, n_none=1, n_length=1, prompt_tokens=24, completion_tokens=13,
                      samples=[0, 1]), st


def test_ja_label_kind():
    assert PN.ja_label_kind("理由...\n最終回答：中立\n確信度：80") == "ja"
    assert PN.ja_label_kind("reasoning\nFinal answer: neutral\nConfidence: 80") == "en"
    assert PN.ja_label_kind("最終回答：<含意、中立、矛盾のいずれか>\n最終回答：矛盾") == "ja"
    assert PN.ja_label_kind("no label here") == "other"
    assert PN.ja_label_kind("") == "other"


def test_cli_help():
    r = subprocess.run([sys.executable, str(HERE.parent / "p4j_pool_numbers.py"), "--help"], capture_output=True,
                       text=True, encoding="utf-8", timeout=120)
    assert r.returncode == 0 and "--provisional" in r.stdout and "adoption.csv" in r.stdout


def test_outputs_schema():
    """Schema of the outputs of the last full run (skipped when the script has not run yet)."""
    p = OUT / "pool_numbers.json"
    if not p.exists():
        print("  (pool_numbers.json not built yet: schema check skipped)")
        return
    vals = json.loads(p.read_text(encoding="utf-8"))
    reg = PN.parse_registry(PN.REGISTRY.read_text(encoding="utf-8"))
    th = PN.theory_macros()
    for k, v in vals.items():
        assert k in reg and k not in th, k
        assert set(v) >= {"value", "unit", "source", "status"}, k
        assert v["status"] in ("ok", "partial", "missing"), k
        if v["status"] == "missing":
            assert v["value"] == r"\textbf{??}", k
        elif v["status"] == "partial":
            assert v["value"].startswith(r"\Prov{") and v["value"].endswith("}"), k
        else:
            assert "??" not in v["value"] and not v["value"].startswith(r"\Prov"), k
    a = OUT / "adoption.csv"
    if a.exists():
        with open(a, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert rows and list(rows[0]) == ["lang", "team", "tier", "task", "round", "cond", "n", "adopt", "ci_lo",
                                          "ci_hi"]
        keys = set()
        for r in rows:
            k = (r["lang"], r["team"], r["task"], r["round"], r["cond"])
            assert k not in keys, k
            keys.add(k)
            x = float(r["adopt"])
            assert 0 <= x <= 1 and int(r["n"]) > 0
            if r["ci_lo"]:
                assert float(r["ci_lo"]) - 1e-9 <= x <= float(r["ci_hi"]) + 1e-9, r


def test_put_pending():
    """A macro without a registry line yet (proposed patch) goes to pool_qc.json, not to pool_numbers.json, and is
    logged as INFO; once numbers.tex defines it, it is written like any other macro (audit N5 / N6)."""
    from collections import OrderedDict
    bld = object.__new__(PN.Builder)
    msgs = []
    bld.log = lambda m, lvl="INFO": msgs.append((lvl, m))
    bld.reg, bld.theory, bld.vals, bld.qc = {"Known": {"unit": "%"}}, set(), OrderedDict(), OrderedDict()
    bld.put_pending("NewMacro", 0.83276, PN.fmt_pct, "src", note="n")
    assert "NewMacro" not in bld.vals and bld.qc["pending_macros"]["NewMacro"]["value"] == PN.fmt_pct(0.83276)
    assert [lvl for lvl, _ in msgs] == ["INFO"]
    bld.put_pending("Known", 0.5, PN.fmt_pct, "src")
    assert bld.vals["Known"]["value"] == PN.fmt_pct(0.5) and bld.vals["Known"]["status"] == "ok"


SCAN = "\n".join([
    "# cluster log scan (synthetic)",
    "== g_a.20261201_073140.live.log | 2026-12-01 08:00:00.0 +0100|100",
    "1:HOST linux10.dg.creatis.insa-lyon.fr", "2:DATE Tue Dec  1 07:30:00 CET 2026",
    "4:SMI NVIDIA RTX A6000, 49140 MiB, 1 MiB", "9:GPU gpu NVIDIA RTX A6000 (8, 6) bfloat16 tp 2",
    "80:DATE Tue Dec  1 08:00:00 CET 2026", "81:JOB_OK lastvllm=12-01 07:59:58",
    # two equal-name jobs sharing one live log; the first JOB_OK has no `date` line before it
    "== g_b.live.log | 2026-12-01 09:00:10.0 +0100|100",
    "1:HOST linux8.dg.creatis.insa-lyon.fr", "2:DATE Tue Dec  1 08:30:00 CET 2026",
    "6:HOST linux8.dg.creatis.insa-lyon.fr", "7:DATE Tue Dec  1 08:30:10 CET 2026",
    "17:GPU gpu Quadro RTX 8000 (7, 5) float16 tp 1", "18:GPU gpu Quadro RTX 8000 (7, 5) float16 tp 1",
    "375:JOB_OK lastvllm=12-01 09:00:00", "383:DATE Tue Dec  1 09:00:10 CET 2026", "384:JOB_OK lastvllm=12-01 09:00:09",
    # failed job: no JOB_OK, end = log mtime; embedding job without a 'gpu' line: the node's cards
    "== g_c.log | 2026-12-01 10:15:00.0 +0100|100",
    "1:HOST linux11.dg.creatis.insa-lyon.fr", "2:DATE Tue Dec  1 10:00:00 CET 2026",
    "== e_d.20261201_144532_369232.log | 2026-12-01 15:00:00.0 +0100|100",
    "1:HOST linux12.dg.creatis.insa-lyon.fr", "2:DATE Tue Dec  1 14:45:00 CET 2026",
    "4:SMI NVIDIA RTX A6000, 49140 MiB, 42662 MiB", "5:SMI NVIDIA RTX A6000, 49140 MiB, 1 MiB",
    "32:DATE Tue Dec  1 14:57:00 CET 2026", "33:JOB_OK lastvllm=",
    "== PBS_REQUESTS",
    "g_a.20261201_073140.sh:#PBS -l nodes=1:ppn=8:gpus=2:ampere,mem=128gb,walltime=06:00:00",
    "e_d.20261201_144532_369232.sh:#PBS -l nodes=1:ppn=4:gpus=1:gpu48,mem=32gb,walltime=04:00:00"])


def test_compute_accounting_parsers():
    """analysis/p4j_compute_accounting.py: cluster-log snapshot parsing (start / end / GPU / shared live log / failed
    job), GPU counts of the PBS requests and the output names of the job bodies (synthetic inputs only)."""
    import p4j_compute_accounting as CA
    logs, pbs = CA.parse_scan(SCAN)
    assert list(logs) == ["g_a.20261201_073140.live.log", "g_b.live.log", "g_c.log", "e_d.20261201_144532_369232.log"]
    assert CA.gpus_of(pbs["g_a.20261201_073140.sh"]) == 2 and CA.gpus_of(pbs["e_d.20261201_144532_369232.sh"]) == 1
    assert CA.gpus_of(None) == 0
    a = CA.attempts_of(logs["g_a.20261201_073140.live.log"])
    assert len(a) == 1 and a[0]["ok"] and a[0]["gpu"] == "RTX A6000" and a[0]["host"] == "linux10"
    assert (a[0]["end"] - a[0]["start"]).total_seconds() == 1800 and a[0]["end_from"] == "date line"
    b = CA.attempts_of(logs["g_b.live.log"])
    assert [x["ok"] for x in b] == [True, True] and b[0]["end_from"].startswith("last vLLM")
    assert sum((x["end"] - x["start"]).total_seconds() for x in b) == 1800 + 1800
    assert b[0]["gpu"] == "Quadro RTX 8000" or b[0]["gpu"] is None  # no 'gpu' line before the second hostname
    c = CA.attempts_of(logs["g_c.log"])
    assert not c[0]["ok"] and c[0]["end_from"].endswith("log mtime") and (c[0]["end"] - c[0]["start"]).seconds == 900
    d = CA.attempts_of(logs["e_d.20261201_144532_369232.log"])
    assert d[0]["ok"] and d[0]["gpu"] == "RTX A6000" and (d[0]["end"] - d[0]["start"]).seconds == 720
    py = "/path/to/env/bin/python "
    s, o, sm = CA.outputs_of(py + "code/gen_vllm.py --model m --tag gemma9b --out pool/adv_gemma9b_r0_t1_ja.jsonl.gz "
                                  "--items code/items_ja.jsonl --adv_targets code/attack_targets_ja.json")
    assert s == "gen_vllm.py" and o == ["adv_gemma9b_r0_t1_ja.jsonl.gz"] and not sm
    assert CA.category_of(s, o, "--adv_targets x") == ("generation", "attacker")
    assert CA.outputs_of(py + "code/gen_vllm.py --tag q --out pool/q_r0_smoke.jsonl.gz")[2]
    s, o, _ = CA.outputs_of(py + "code/attack_vllm.py --tag qwen7b --model m --round 2 --pool pool")
    assert o == ["atk_u_r2_qwen7b-0.jsonl.gz", "atk_g_r2_qwen7b-0.jsonl.gz"]
    assert CA.outputs_of(py + "code/attack_vllm.py --tag gemma9b --round 0")[1] == ["atk_r0_adv.jsonl.gz"]
    s, o, _ = CA.outputs_of(py + "code/debate_vllm.py --team_name het --team qwen7b:0,llama8b:0 --tag qwen7b --round 1")
    assert o == ["debate_het_r1_qwen7b-0.jsonl.gz"]
    s, o, _ = CA.outputs_of(py + "code/judge_vllm.py --runs ja_S8_s1 --mode tr --tag qwen14b --model m")
    assert o == ["judge/ja_S8_s1_c_tr_qwen14b.jsonl.gz", "judge/ja_S8_s1_u_tr_qwen14b.jsonl.gz"]
    assert CA.category_of(s, o, "") == ("judge", "judge")
    s, o, _ = CA.outputs_of("HF_HUB_OFFLINE=0 " + py + "code/embed_msgs.py --pool pool --files a_r0.jsonl.gz,"
                                                      "deepseek_r0_ja.jsonl --out_dir pool/emb")
    assert o == ["emb/a_r0.npy", "emb/deepseek_r0_ja.npy"] and CA.category_of(s, o, "")[0] == "embedding"
    # team jobs: conference-mapped and borrowed (alias) conditions are not outputs; API slots are GPU-free
    s, o, _ = CA.outputs_of(py + "code/team_vllm.py --runs en_S8_s1,en_SL_s1 --tag gemma9b --model m --round 1")
    assert "team/en_S8_s1_s_r1_x.jsonl.gz" not in o and "team/en_SL_s1_c_r1_x.jsonl.gz" not in o
    assert "team/en_SL_s1_l_r1_x.jsonl.gz" in o and "team/en_S8_s1_c_r1_x.jsonl.gz" not in o, o
    assert CA.gpu_free("team/en_F_s1_u_r1_h0.jsonl.gz") and not CA.gpu_free("team/en_F_s1_u_r1_h1.jsonl.gz")
    assert CA.gpu_free("judge/en_S8_s1_c_r0_deepseek.jsonl.gz") and CA.gpu_free("deepseek_r0_ja.jsonl")
    assert not CA.gpu_free("judge/en_S8_s1_c_r0_qwen14b.jsonl.gz") and CA.stem_of("x_r0.jsonl.gz") == "x_r0"
    gpu = {"jobs": [dict(included=True, category="judge", gpu_hours=1.5), dict(included=False, category="judge",
                                                                                 gpu_hours=9.0),
                    dict(included=True, category="generation", gpu_hours=2.0)]}
    assert CA.gpu_total_hours(gpu, "judge") == 1.5 and CA.gpu_total_hours(gpu, "embedding") == 0
    cpu = {"steps": [dict(cpu_s=3600.0), dict(cpu_s=1800.0)], "reused_streams": [dict(cpu_s=1800.0)]}
    assert CA.cpu_total_hours(cpu) == 2.0


def test_gpu_hours_block():
    """Builder.gpu_hours (block O): values from compute_accounting.json, totals recomputed from the rows (a mismatch
    writes ??), design files without a counted job make the values partial."""
    from collections import OrderedDict
    jobs = [dict(included=True, category="generation", gpu_hours=10.04, outputs_read=["a_r0.jsonl.gz"]),
            dict(included=True, category="judge", gpu_hours=2.5, outputs_read=["judge/x_c_r0_qwen14b.jsonl.gz"]),
            dict(included=True, category="embedding", gpu_hours=0.25, outputs_read=["emb/a_r0.npy"]),
            dict(included=False, category="generation", gpu_hours=5.0, outputs_read=[])]
    acc = dict(created_utc="t", checks_ok=True,
               macros_hours=dict(NumGpuHoursGen=10.04, NumGpuHoursJudge=2.5, NumGpuHoursEmb=0.25),
               gpu=dict(jobs=jobs, totals=dict(generation=dict(gpu_hours=10.04, n_jobs=1),
                                               judge=dict(gpu_hours=2.5, n_jobs=1),
                                               embedding=dict(gpu_hours=0.25, n_jobs=1))))
    orig = PN.design_files
    try:
        with tempfile.TemporaryDirectory() as d:
            def run(design):
                PN.design_files = lambda log: (design, [])
                bld = object.__new__(PN.Builder)
                bld.log = lambda m, lvl="INFO": None
                bld.out, bld.theory, bld.vals, bld.qc, bld.cross = Path(d), set(), OrderedDict(), OrderedDict(), []
                bld.reg = {m: {"unit": "GPU-h"} for m in ("NumGpuHoursGen", "NumGpuHoursJudge", "NumGpuHoursEmb")}
                (Path(d) / "compute_accounting.json").write_text(json.dumps(acc), encoding="utf-8")
                bld.gpu_hours()
                return bld
            bld = run({"data/pool/a_r0.jsonl.gz": {}, "data/pool/deepseek_r0.jsonl": {}})
            assert {k: (v["value"], v["status"]) for k, v in bld.vals.items()} == {
                "NumGpuHoursGen": ("10.0", "ok"), "NumGpuHoursJudge": ("2.5", "ok"), "NumGpuHoursEmb": ("0.2", "ok")}
            assert all(c["ok"] for c in bld.cross) and len(bld.cross) == 3
            bld = run({"data/pool/a_r0.jsonl.gz": {}, "data/pool/b_r0.jsonl.gz": {}})  # b has no counted job
            assert bld.vals["NumGpuHoursGen"]["value"] == r"\Prov{10.0}" and bld.qc["gpu_hours"][
                "design_files_without_job"] == ["data/pool/b_r0.jsonl.gz"]
            acc["gpu"]["totals"]["judge"]["gpu_hours"] = 3.0  # totals no longer the sum of the rows
            bld = run({})
            assert bld.vals["NumGpuHoursJudge"]["value"] == r"\textbf{??}" and not bld.cross[1]["ok"]
            assert bld.vals["NumGpuHoursGen"]["value"] == "10.0"
    finally:
        PN.design_files = orig


def test_compute_accounting_schema():
    """The accounting of the last build (skipped when absent): totals = sums of the rows, macros = totals, checks."""
    p = OUT / "compute_accounting.json"
    if not p.exists():
        print("  (compute_accounting.json not built yet: check skipped)")
        return
    import p4j_compute_accounting as CA
    acc = json.loads(p.read_text(encoding="utf-8"))
    assert acc["checks_ok"] is True, acc["checks"]
    for mac, cat in (("NumGpuHoursGen", "generation"), ("NumGpuHoursJudge", "judge"), ("NumGpuHoursEmb", "embedding")):
        mine = CA.gpu_total_hours(acc["gpu"], cat)
        assert abs(mine - acc["gpu"]["totals"][cat]["gpu_hours"]) < 1e-6 and abs(mine - acc["macros_hours"][mac]) < 1e-3
    assert abs(CA.cpu_total_hours(acc["cpu"]) - acc["macros_hours"]["NumCpuHoursEval"]) < 1e-3
    for r in acc["gpu"]["jobs"]:
        if r["included"]:
            assert r["ok"] and r["n_gpus"] >= 1 and r["gpu_hours"] > 0 and r["outputs_read"], r["jobid"]
            assert abs(r["gpu_hours"] - r["n_gpus"] * r["wall_s"] / 3600) < 1e-9, r["jobid"]
    vals = json.loads((OUT / "pool_numbers.json").read_text(encoding="utf-8")) if (OUT / "pool_numbers.json").exists() \
        else {}
    for mac in ("NumGpuHoursGen", "NumGpuHoursJudge", "NumGpuHoursEmb"):
        if mac in vals and vals[mac]["status"] == "ok":
            assert vals[mac]["value"] == PN.fmt_dec(acc["macros_hours"][mac]), (mac, vals[mac])


TESTS = [test_formatting, test_registry_parse, test_driver_constants, test_decoder_accuracy, test_adoption_counts,
         test_cluster_boot, test_scan_file, test_ja_label_kind, test_cli_help, test_outputs_schema, test_put_pending,
         test_compute_accounting_parsers, test_gpu_hours_block, test_compute_accounting_schema]

if __name__ == "__main__":
    for t in TESTS:
        t()
        print(f"ok  {t.__name__}")
    print(f"all {len(TESTS)} tests passed")
