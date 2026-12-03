"""Paper 4 journal (TrustAnchor+): compute accounting of the article -> data/p4j_paper/compute_accounting.json (+ .md).

Fills (through their owners, never directly) the registry macros of sections/numbers.tex block O:
  \\NumGpuHoursGen, \\NumGpuHoursJudge, \\NumGpuHoursEmb   owner POOL  (analysis/p4j_pool_numbers.py, block O)
  \\NumCpuHoursEval                                        owner NUMBERS (analysis/p4j_paper_numbers.py, SPECS)
Both owners read the json written here, recompute its totals from the per-job rows and refuse a value whose rows and
totals disagree.

INPUTS (all read-only; nothing under data/pool, data/p4j_results_v2 or data/p4j_tables_v2 is written, the driver is
never run)
  runs/jobs.jsonl                               every qsub submission of pool/submit.py (name, job id, script, body)
  data/p4j_paper/_compute/cluster_logs_scan.txt snapshot of the cluster job logs: per log the hostname, `date`,
                                                GPU ('gpu ...' / nvidia-smi) and JOB_OK lines with their line numbers,
                                                the last vLLM timestamp before each JOB_OK, plus the '#PBS -l' request
                                                of every job script. Made by data/p4j_paper/_compute/scan_cluster_logs.sh
                                                (grep / awk / stat over logs/ and jobs/ on cluster-host, read-only);
                                                --refresh-cluster re-runs it through ssh.
  data/p4j_paper/generations_manifest.csv       the generation files the study reads (written by p4j_pool_numbers.py)
  data/pool/emb/*.npy, data/pool/**.meta.json   message embeddings the driver maps; generation metadata (cross-check)
  pool/team.py                                  run design (output names of the debate-round jobs; imported read-only)
  data/p4j_full_en.log, data/p4j_full_ja.log    the official offline evaluation (EN 12-02 02:34-18:30, JA -12-03 00:52)
  data/p4j_results_v2/<kind>/<tag>/*.meta.json  only in result folders holding more streams than the logs computed
                                                (streams reused from the smoke run in official mode)

RULES (also written into the json and the md)
  GPU-hours of a job = GPUs requested in its '#PBS -l ... gpus=N' line x (end - start), start = the `date` line the
  job script prints first, end = the `date` line printed right before JOB_OK (or, when two jobs share one live log
  and the line is overwritten, the last vLLM timestamp before that JOB_OK). Queue time is not counted.
  A job belongs to the article when one of its outputs is a generation file the study reads (generations_manifest.csv:
  round-0 pools incl. target pools and extra samples, adversary pools, debate rounds, judges) or a message embedding of
  such a file (data/pool/emb, mapped by p4j_engine.Data.load_emb). Smoke jobs (smoke items, --limit) never belong.
  Only successful jobs (JOB_OK) are counted; failed or repeated attempts and jobs of the other papers / of models the
  final design does not read are listed separately and are NOT in the macros. DeepSeek (API) generations and judges
  are not GPU work (they are counted by \\NumApiCalls ...).
  Categories: judge = judge_vllm.py (Qwen2.5-14B judge); embedding = embed_msgs.py (bge-m3); generation = everything
  else (round-0 pools: gen_vllm.py; attacker pools / attacker debate rounds: gen_vllm.py with adversary targets and
  attack_vllm.py for gemma9b; debate rounds: team_vllm.py, conference debate_vllm.py / attack_vllm.py honest agents).
  CPU-hours of the official evaluation = sum of the 'job <s>s' of every matrix / schedules / adaptive / control_tu
  job line (each job runs in one worker process: 1 process = 1 CPU, BLAS threads not counted separately) + sum of the
  per-job seconds of the stats steps (each stats job runs in one of the 4 workers) + the verify / tables steps (one
  process, minute markers, at least 1 minute each) + the streams the official run reused from the smoke run in
  official mode (same provenance, finished before the run started; load_s + wall_s + save_s of their meta). Waiting
  phases (cluster judge, EN run) are idle and not counted. Cross-check: every step's CPU seconds <= workers x its
  wall time (markers, +60 s for the minute resolution).

Usage:
  python analysis/p4j_compute_accounting.py                     # rebuild the json / md from the snapshot
  python analysis/p4j_compute_accounting.py --refresh-cluster   # re-scan the cluster logs first (read-only ssh)
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import subprocess
import sys
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
POOL = DATA / "pool"
OUT_DIR = DATA / "p4j_paper"
COMPUTE_DIR = OUT_DIR / "_compute"
SCAN = COMPUTE_DIR / "cluster_logs_scan.txt"
SCAN_SH = COMPUTE_DIR / "scan_cluster_logs.sh"
JOBS = ROOT / "runs" / "jobs.jsonl"
MANIFEST = OUT_DIR / "generations_manifest.csv"
RESULTS = DATA / "p4j_results_v2"
EVAL_LOGS = (DATA / "p4j_full_en.log", DATA / "p4j_full_ja.log")
SSH = ["ssh", "-o", "BatchMode=yes", "cluster-host", "bash -s"]
CONFERENCE_BEFORE = "20261128"  # submissions before this day built the conference pool (reused by the journal)
API_TAGS = ("deepseek",)
MACRO_FMT_DIGITS = 1

sys.path.insert(0, str(ROOT / "pool"))
import team as T  # noqa: E402  (read-only: RUNS, round_path, is_alias, is_conference)


def rel(p):
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


# =============================================================================================== cluster snapshot
DATE_RE = re.compile(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\w{3}) +(\d+) (\d\d:\d\d:\d\d) \w+ (\d{4})$")


def parse_date(s):
    m = DATE_RE.match(s.strip())
    if not m:
        return None
    return dt.datetime.strptime(f"{m.group(2)} {m.group(3)} {m.group(5)} {m.group(4)}", "%b %d %Y %H:%M:%S")


def parse_scan(text):
    """{log file name: dict(mtime, size, events=[(line, kind, payload)])}, {job script name: '#PBS -l' line}."""
    logs, pbs, cur, in_pbs = OrderedDict(), {}, None, False
    for line in text.splitlines():
        if line.startswith("== PBS_REQUESTS"):
            in_pbs = True
            continue
        if in_pbs:
            m = re.match(r"^(\S+\.sh):#PBS -l (.*)$", line)
            if m:
                pbs[m.group(1)] = m.group(2)
            continue
        m = re.match(r"^== (\S+) \| (.+)\|(\d+)$", line)
        if m:
            cur = logs[m.group(1)] = dict(mtime=m.group(2), size=int(m.group(3)), events=[])
            continue
        m = re.match(r"^(\d+):(HOST|DATE|GPU|SMI|JOB_OK) ?(.*)$", line)
        if m and cur is not None:
            cur["events"].append((int(m.group(1)), m.group(2), m.group(3)))
    return logs, pbs


def gpus_of(request):
    m = re.search(r"gpus=(\d+)", request or "")
    return int(m.group(1)) if m else 0


def attempts_of(log):
    """Attempts (one per hostname line) of one log, in start order: dict(host, start, end, ok, gpu, end_from).
    The k-th JOB_OK closes the k-th attempt (equal-name jobs share a live log; the pairing never changes a sum).
    End = the `date` line right before JOB_OK, else the last vLLM timestamp before it."""
    ev = log["events"]
    dates = {ln: parse_date(p) for ln, k, p in ev if k == "DATE"}
    starts, ends = [], []
    for i, (ln, k, p) in enumerate(ev):
        if k == "HOST":
            st = dates.get(ln + 1)
            gpu = None
            for ln2, k2, p2 in ev[i + 1:]:
                if k2 == "HOST":
                    break
                if k2 == "GPU" and gpu is None:
                    gpu = re.sub(r"^gpu (NVIDIA )?", "", p2).split(" (")[0]
            if gpu is None:  # no 'gpu' line (embedding jobs): the node's cards (homogeneous nodes)
                smi = {re.sub(r"^NVIDIA ", "", p2.split(",")[0]) for ln2, k2, p2 in ev[i + 1:i + 6] if k2 == "SMI"}
                gpu = "/".join(sorted(smi)) or None
            starts.append(dict(host=p.split(".")[0], start=st, gpu=gpu))
        elif k == "JOB_OK":
            if (ln - 1) in dates:
                ends.append((dates[ln - 1], "date line"))
            else:
                m = re.search(r"lastvllm=(\d\d)-(\d\d) (\d\d:\d\d:\d\d)", p)
                if m and starts and starts[0]["start"]:
                    y = starts[0]["start"].year
                    ends.append((dt.datetime.strptime(f"{y}-{m.group(1)}-{m.group(2)} {m.group(3)}",
                                                      "%Y-%m-%d %H:%M:%S"), "last vLLM timestamp before JOB_OK"))
                else:
                    ends.append((None, "no end time"))
    out = []
    for k, s in enumerate(starts):
        e, src = ends[k] if k < len(ends) else (None, "no JOB_OK")
        ok = k < len(ends) and e is not None
        if e is None and k == len(starts) - 1:  # failed last attempt: the log is closed when the job ends
            e, src = dt.datetime.strptime(log["mtime"][:19], "%Y-%m-%d %H:%M:%S"), "no JOB_OK: log mtime"
        out.append(dict(s, end=e, ok=ok, end_from=src))
    return out


# ================================================================================================= job outputs
def arg(body, name, default=None):
    m = re.search(rf"--{name} (\S+)", body)
    return m.group(1) if m else default


def outputs_of(body):
    """(script, [pool-relative output paths], smoke) of one job body (pool/submit.py command lines)."""
    script = next((s for s in ("gen_vllm.py", "gen_prompts_vllm.py", "team_vllm.py", "debate_vllm.py",
                               "attack_vllm.py", "judge_vllm.py", "embed_msgs.py", "embed.py") if s in body), "?")
    smoke = bool(re.search(r"--limit \d+|--smoke\b|_smoke", body))
    outs = []
    if script in ("gen_vllm.py", "gen_prompts_vllm.py", "embed.py"):
        outs = [arg(body, "out", "").replace("pool/", "", 1)]
    elif script == "team_vllm.py":
        r, tag = int(arg(body, "round")), arg(body, "tag")
        sfx = "_smoke" if smoke else ""
        for name in arg(body, "runs").split(","):
            run = T.RUNS[name]
            if r > run["rounds"]:
                continue
            for cond in run["conds"]:
                if T.is_alias(run, cond):
                    continue
                for slot, t in run["slots"].items():
                    if t == tag and not T.is_conference(run, cond, slot, r):
                        outs.append(T.round_path(Path("."), run, cond, slot, r, sfx).as_posix())
    elif script == "debate_vllm.py":
        r, tag, team = arg(body, "round"), arg(body, "tag"), arg(body, "team")
        for member in team.split(","):
            t, k = member.split(":")
            if t == tag:
                outs.append(f"debate_{arg(body, 'team_name')}_r{r}_{t}-{k}.jsonl.gz")
    elif script == "attack_vllm.py":  # pool/cluster/attack_vllm.py: ADV gemma9b, HONEST qwen7b / llama8b, u + g
        r, tag = int(arg(body, "round")), arg(body, "tag")
        if tag == "gemma9b":
            outs = ["atk_r0_adv.jsonl.gz"] if r == 0 else (
                ["atk_r1_adv.jsonl.gz"] if r == 1 else [f"atk_{v}_r{r}_adv.jsonl.gz" for v in ("u", "g")])
        else:
            outs = [f"atk_{v}_r{r}_{tag}-0.jsonl.gz" for v in ("u", "g")]
    elif script == "judge_vllm.py":
        lim = "_lim" if smoke else ""
        outs = [f"judge/{n}_{c}_{arg(body, 'mode')}_{arg(body, 'tag')}{lim}.jsonl.gz"
                for n in arg(body, "runs").split(",") for c in ("c", "u")]
    elif script == "embed_msgs.py":
        od = arg(body, "out_dir", "pool/emb").replace("pool/", "", 1)
        outs = [f"{od}/{stem_of(f)}.npy" for f in arg(body, "files").split(",") if f]
    return script, outs, smoke


def stem_of(name):
    """Pool file name without .jsonl / .jsonl.gz (the stem of its message-embedding file)."""
    return re.sub(r"(\.jsonl)?(\.gz)?$", "", name)


def category_of(script, outs, body):
    if script == "judge_vllm.py":
        return "judge", "judge"
    if script in ("embed_msgs.py", "embed.py"):
        return "embedding", "embedding"
    if script == "gen_vllm.py":
        return "generation", ("attacker" if "--adv_targets" in body else "round0")
    if script == "attack_vllm.py":
        return "generation", ("attacker" if arg(body, "tag") == "gemma9b" else "debate")
    if script in ("team_vllm.py", "debate_vllm.py"):
        return "generation", "debate"
    return "other", script


# ================================================================================================ study files
def study_files(manifest=MANIFEST, emb_dir=POOL / "emb"):
    """{pool-relative path: lang} of the generation files the study reads + the message embeddings of those files."""
    files = {}
    with open(manifest, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("exists", "1") in ("1", "True", "true"):
                files[r["file"].replace("data/pool/", "", 1)] = r["lang"]
    stems = {stem_of(p): lang for p, lang in files.items() if "/" not in p}
    for npy in sorted(Path(emb_dir).glob("*.npy")):
        if npy.stem in stems:
            files[f"emb/{npy.name}"] = stems[npy.stem]
    return files


def gpu_free(path):
    """True for study files made without a GPU: DeepSeek generations / judges (API) and team files of a DeepSeek
    slot (team_api.py)."""
    name = Path(path).name
    if name.startswith(("deepseek_", "adv_deepseek_", "cloud_")) or name.endswith("_deepseek.jsonl.gz"):
        return True
    if path.startswith("team/"):
        for run_name, run in T.RUNS.items():
            m = re.match(rf"^{re.escape(run_name)}_[a-z0-9]+_r\d+_([a-z0-9]+)\.jsonl\.gz$", name)
            if m:
                return run["slots"].get(m.group(1)) in API_TAGS
    return False


def gen_meta_check(path, host, wall_s):
    """Cross-check of a gen_vllm output against its .meta.json (host, generation time <= job wall)."""
    mp = POOL / (path + ".meta.json")
    if not mp.exists():
        return None
    m = json.loads(mp.read_text(encoding="utf-8"))
    mh = str(m.get("host", "")).split(".")[0]
    ok = (not mh or mh == host) and (m.get("wall_s") is None or wall_s is None or m["wall_s"] <= wall_s + 1)
    return dict(file=path, meta_host=mh, meta_wall_s=round(m.get("wall_s") or 0, 1), ok=ok)


# ============================================================================================== GPU accounting
def gpu_accounting(jobs_path=JOBS, scan_path=SCAN, manifest=MANIFEST):
    logs, pbs = parse_scan(Path(scan_path).read_text(encoding="utf-8"))
    subs = [json.loads(l) for l in open(jobs_path, encoding="utf-8") if l.strip()]
    study = study_files(manifest)
    # which log holds which submission: '<name>.<stamp>.log' (unique) or the shared '<name>.log' / '.live.log'
    by_log = defaultdict(list)
    for s in subs:
        stem = Path(s["script"]).name[:-3]
        live, plain = f"{stem}.live.log", f"{stem}.log"
        if plain in logs or live in logs:
            key = live if live in logs else plain
        else:
            key = f"{s['name']}.live.log" if f"{s['name']}.live.log" in logs else f"{s['name']}.log"
        by_log[key].append(s)
    rows, extra_attempts = [], []
    for key, ss in by_log.items():
        att = attempts_of(logs[key]) if key in logs else []
        ss = sorted(ss, key=lambda s: s["time"])
        if len(att) > len(ss):  # resubmissions outside jobs.jsonl (none expected): reported, never counted
            for a in att[len(ss):]:
                extra_attempts.append(dict(log=key, **{k: str(v) for k, v in a.items()}))
        for k, s in enumerate(ss):
            a = att[k] if k < len(att) else dict(host=None, start=None, end=None, ok=False, gpu=None,
                                                 end_from="no log")
            script, outs, smoke = outputs_of(s["body"])
            cat, sub = category_of(script, outs, s["body"])
            ngpu = gpus_of(pbs.get(Path(s["script"]).name))
            wall = (a["end"] - a["start"]).total_seconds() if a["start"] and a["end"] else None
            in_study = [o for o in outs if o in study]
            gpu_needed = [o for o in in_study if not gpu_free(o)]
            if smoke:
                excl = "smoke test (outputs never read by the study)"
            elif not in_study:
                excl = "outputs not read by the study (other papers / models outside the final design)"
            elif not a["ok"]:
                excl = "failed attempt (no JOB_OK)"
            else:
                excl = ""
            rows.append(OrderedDict(
                jobid=s["jobid"].split(".")[0], name=s["name"], submitted=s["time"], log=key,
                host=a["host"], gpu_model=a["gpu"], n_gpus=ngpu,
                start=a["start"].isoformat(sep=" ") if a["start"] else None,
                end=a["end"].isoformat(sep=" ") if a["end"] else None, end_from=a["end_from"],
                wall_s=wall, gpu_hours=(ngpu * wall / 3600.0) if wall is not None else None, ok=bool(a["ok"]),
                script=script, category=cat, subcategory=sub,
                era="conference pool (reused)" if s["time"][:8] < CONFERENCE_BEFORE else "journal",
                langs=sorted({study[o] for o in in_study}), included=not excl, exclusion=excl,
                n_outputs=len(outs), n_outputs_read=len(in_study), outputs=outs, outputs_read=in_study,
                meta_checks=[c for c in (gen_meta_check(o, a["host"], wall) for o in in_study
                                         if script == "gen_vllm.py") if c]))
    # coverage: every GPU-made study file has a counted job
    made = {o for r in rows if r["included"] for o in r["outputs_read"]}
    uncovered = sorted(p for p in study if not gpu_free(p) and p not in made)
    return rows, extra_attempts, uncovered, len(study)


def failed_and_repeated(rows):
    """Failed attempts (no JOB_OK) and repeated submissions (equal output sets submitted more than once), whatever
    their membership; neither is counted twice: a repeat of a counted job would be listed here and refused."""
    failed = [dict(jobid=r["jobid"], name=r["name"], end_from=r["end_from"], gpu_hours=r["gpu_hours"],
                   counted=r["included"]) for r in rows if not r["ok"]]
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(sorted(r.get("outputs") or []))].append(r)
    repeated = [dict(outputs=list(k), jobs=[r["jobid"] for r in v], names=sorted({r["name"] for r in v}),
                     counted=[r["jobid"] for r in v if r["included"]],
                     gpu_hours=sum(r["gpu_hours"] or 0.0 for r in v)) for k, v in groups.items() if k and len(v) > 1]
    return failed, repeated


def gpu_totals(rows):
    """Category totals of the counted jobs (the macros) + subtotals; recomputed by the owners from the rows."""
    tot = OrderedDict((c, dict(n_jobs=0, gpu_hours=0.0)) for c in ("generation", "judge", "embedding"))
    sub, era, lang, excl, model = Counter(), Counter(), Counter(), defaultdict(lambda: [0, 0.0]), Counter()
    for r in rows:
        if r["included"]:
            t = tot.setdefault(r["category"], dict(n_jobs=0, gpu_hours=0.0))
            t["n_jobs"] += 1
            t["gpu_hours"] += r["gpu_hours"]
            sub[f"{r['category']}/{r['subcategory']}"] += r["gpu_hours"]
            era[f"{r['category']}/{r['era']}"] += r["gpu_hours"]
            lang["+".join(r["langs"]) or "-"] += r["gpu_hours"]
            model[r["gpu_model"] or "?"] += r["gpu_hours"]
        else:
            e = excl[r["exclusion"]]
            e[0] += 1
            e[1] += r["gpu_hours"] or 0.0
    return dict(totals=tot, by_subcategory=dict(sub), by_era=dict(era), by_lang=dict(lang), by_gpu_model=dict(model),
                excluded={k: dict(n_jobs=v[0], gpu_hours=v[1]) for k, v in excl.items()})


# ============================================================================================== CPU accounting
STEP_RE = re.compile(r"^\[(\d\d)-(\d\d) (\d\d:\d\d)\] (>>>|<<< rc=(-?\d+)) (\S+)(.*)$")
JOB_RE = re.compile(r"^\[(matrix|schedules|adaptive|control_tu) (\d+)/(\d+)\] (\S+): (?:(\d+) stream\(s\), wall "
                    r"([\d.]+)s \(.*?\) job ([\d.]+)s|nothing to do)")
STATS_RE = re.compile(r"^\[stats (\d+)/(\d+)\] (\S+): (?:wrote .*\(([\d.]+)s\)\s*$|nothing to do)")
SUMMARY_RE = re.compile(r"^  (matrix|schedules|adaptive|control_tu) (\S+): (\d+) streams, .* total (\d+)s$")
HEADER_RE = re.compile(r"^(matrix|control_tu) \((\w+)\): .* (\d+) done, (\d+) to run")
PROV_RE = re.compile(r"provenance (\w+)")


def parse_eval_log(path):
    """Steps of one official-evaluation log: dict(step, args, start, end, wall_s, workers, n_jobs, n_expected,
    cpu_s, kind_dir, per_tag {tag: computed streams})."""
    year = dt.datetime.fromtimestamp(Path(path).stat().st_mtime).year
    steps, cur, prov = [], None, set()
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = STEP_RE.match(line)
        if m:
            t = dt.datetime.strptime(f"{year}-{m.group(1)}-{m.group(2)} {m.group(3)}", "%Y-%m-%d %H:%M")
            if m.group(4) == ">>>":
                w = re.search(r"--jobs (\d+)", m.group(7))
                cur = dict(log=Path(path).name, step=m.group(6), args=m.group(7).strip(), start=t, end=None,
                           workers=int(w.group(1)) if w else 1, n_jobs=0, n_nothing=0, n_expected=None, cpu_s=0.0,
                           extras="sampled" if "--extras sampled" in m.group(7) else "flood", per_tag=Counter(),
                           rc=None)
                steps.append(cur)
            elif cur is not None and m.group(6) == cur["step"]:
                cur["end"], cur["rc"] = t, int(m.group(5))
                cur = None
            continue
        if cur is None:
            continue
        p = PROV_RE.search(line)
        if p and line.startswith("p4_journal "):
            prov.add(p.group(1))
        m = JOB_RE.match(line) if cur["step"] != "stats" else STATS_RE.match(line)
        if m:
            cur["n_expected"] = int(m.group(3) if cur["step"] != "stats" else m.group(2))
            secs = m.group(7) if cur["step"] != "stats" else m.group(4)
            if secs is None:
                cur["n_nothing"] += 1
            else:
                cur["n_jobs"] += 1
                cur["cpu_s"] += float(secs)
            continue
        w = re.match(r"^stats: .* (\d+) worker\(s\)", line)
        if w:
            cur["workers"] = int(w.group(1))
        s = SUMMARY_RE.match(line)
        if s:
            cur["per_tag"][s.group(2)] += int(s.group(3))
    for s in steps:
        s["wall_s"] = (s["end"] - s["start"]).total_seconds() if s["end"] else None
        if s["step"] in ("verify", "tables"):  # one process, minute markers: at least one minute
            s["cpu_s"] = max(60.0, s["wall_s"] or 0.0)
            s["n_jobs"] = 1
    return steps, prov


def kind_dir(step, extras):
    if step == "matrix":
        return "matrix_sampled" if extras == "sampled" else "matrix"
    if step == "control_tu":
        return "control_tu_sampled" if extras == "sampled" else "control_tu"
    return step


def reused_streams(steps, start_utc, prov_ids, results=RESULTS):
    """Streams of the official results produced before the official run (smoke run in official mode, same provenance):
    only result folders that hold more stream files than the logs computed are read."""
    computed = Counter()
    for s in steps:
        if s["step"] in ("matrix", "schedules", "adaptive", "control_tu"):
            for tag, n in s["per_tag"].items():
                computed[(kind_dir(s["step"], s["extras"]), tag)] += n
    rows, scanned = [], []
    for kd in ("matrix", "matrix_sampled", "schedules", "adaptive", "control_tu", "control_tu_sampled"):
        base = Path(results) / kd
        if not base.is_dir():
            continue
        for tagdir in sorted(p for p in base.iterdir() if p.is_dir()):
            metas = [Path(dp) / f for dp, _, fs in os.walk(tagdir) for f in fs if f.endswith(".meta.json")]
            if len(metas) <= computed.get((kd, tagdir.name), 0):
                continue
            scanned.append(f"{kd}/{tagdir.name} ({len(metas)} files, {computed.get((kd, tagdir.name), 0)} computed)")
            for mp in metas:
                d = json.loads(mp.read_text(encoding="utf-8"))
                if d.get("finished_utc", "9") < start_utc:
                    rows.append(OrderedDict(
                        file=mp.relative_to(results).as_posix(), finished_utc=d["finished_utc"],
                        prov_id=d.get("prov_id"), mode=d.get("mode"),
                        cpu_s=float(d.get("load_s") or 0) + float(d.get("wall_s") or 0) + float(d.get("save_s") or 0),
                        same_provenance=d.get("prov_id") in prov_ids and d.get("mode") == "official"))
    return rows, scanned


def cpu_accounting(logs=EVAL_LOGS, results=RESULTS):
    steps, prov = [], set()
    for p in logs:
        st, pv = parse_eval_log(p)
        steps += st
        prov |= pv
    first = min(s["start"] for s in steps)  # local time of the workstation that ran the driver (naive)
    start_utc = first.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M")
    reused, scanned = reused_streams(steps, start_utc, prov, results)
    rows = []
    for s in steps:
        bound = s["workers"] * ((s["wall_s"] or 0) + 60.0)
        rows.append(OrderedDict(
            log=s["log"], step=s["step"], args=s["args"], start=s["start"].isoformat(sep=" "),
            end=s["end"].isoformat(sep=" ") if s["end"] else None, rc=s["rc"], wall_s=s["wall_s"],
            workers=s["workers"], n_jobs=s["n_jobs"], n_nothing_to_do=s["n_nothing"], n_expected=s["n_expected"],
            complete=(s["n_expected"] is None or s["n_jobs"] + s["n_nothing"] == s["n_expected"]) and s["rc"] == 0,
            cpu_s=round(s["cpu_s"], 1), cpu_le_workers_x_wall=s["cpu_s"] <= bound + 1e-6))
    return rows, reused, scanned, sorted(prov), start_utc


def cpu_total_hours(cpu):
    """Recompute the CPU-hours from the rows of a compute_accounting.json 'cpu' block (used by NUMBERS too)."""
    s = sum(r["cpu_s"] for r in cpu["steps"]) + sum(r["cpu_s"] for r in cpu["reused_streams"])
    return s / 3600.0


def gpu_total_hours(gpu, category):
    """Recompute a category's GPU-hours from the rows of a compute_accounting.json 'gpu' block (used by POOL)."""
    return sum(r["gpu_hours"] for r in gpu["jobs"] if r["included"] and r["category"] == category)


# ================================================================================================ build / write
RULES = OrderedDict(
    gpu_hours="GPUs requested in the job's '#PBS -l ... gpus=N' line x (end - start); start = first `date` line of the "
              "job log, end = the `date` line printed right before JOB_OK (if overwritten in a live log shared by two "
              "equal-name jobs: the last vLLM timestamp before that JOB_OK); queue time not counted",
    membership="a job belongs to the article when one of its outputs is a generation file the study reads "
               "(data/p4j_paper/generations_manifest.csv) or the bge-m3 message embedding of such a file "
               "(data/pool/emb, mapped by p4j_engine.Data.load_emb); smoke jobs never",
    success="only successful jobs (JOB_OK) are counted; failed or repeated attempts and excluded jobs are listed "
            "separately and are not in the macros",
    categories="judge = judge_vllm.py (Qwen2.5-14B judge, r0 and transcript); embedding = embed_msgs.py (bge-m3); "
               "generation = round-0 pools (gen_vllm.py), attacker pools and attacker debate rounds (gen_vllm.py with "
               "attack targets, attack_vllm.py gemma9b), debate rounds (team_vllm.py, debate_vllm.py, attack_vllm.py "
               "honest agents); conference-pool jobs (2026-11-27) count when the journal reads their files",
    api="DeepSeek generations / judges / team slots (API) are not GPU work (\\NumApiCalls ...)",
    cpu_hours="sum of 'job <s>s' of every matrix / schedules / adaptive / control_tu job line of the official logs "
              "(1 worker process = 1 CPU) + per-job seconds of the stats steps (4 workers) + verify / tables (1 "
              "process, >= 1 minute each) + streams reused from the smoke run in official mode (same provenance, "
              "finished before the run; load_s + wall_s + save_s); idle waits not counted",
    format="macros: hours with one decimal (registry block O)")


def build(refresh=False):
    if refresh:
        with open(SCAN_SH, "rb") as f:
            p = subprocess.run(SSH, stdin=f, capture_output=True, timeout=600)
        if p.returncode != 0 or not p.stdout.strip():
            raise SystemExit("cluster scan failed: " + p.stderr.decode(errors="replace")[:500])
        write_atomic(SCAN, p.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n"))
    rows, extra, uncovered, n_study = gpu_accounting()
    gt = gpu_totals(rows)
    crow, reused, scanned, prov, start_utc = cpu_accounting()
    cpu = OrderedDict(steps=crow, reused_streams=reused, scanned_result_dirs=scanned, provenance=prov,
                      official_start_utc=start_utc)
    cpu["total_hours"] = cpu_total_hours(cpu)
    meta_bad = [c for r in rows for c in r["meta_checks"] if not c["ok"]]
    failed, repeated = failed_and_repeated(rows)
    checks = OrderedDict(
        study_files=n_study, study_files_without_gpu_job=uncovered, extra_attempts_outside_jobs_jsonl=extra,
        gen_meta_checks=sum(len(r["meta_checks"]) for r in rows), gen_meta_mismatches=meta_bad,
        counted_jobs_without_time=[r["jobid"] for r in rows if r["included"] and r["gpu_hours"] is None],
        cpu_steps_incomplete=[f"{r['log']}:{r['step']} {r['args']}" for r in crow if not r["complete"]],
        cpu_steps_over_bound=[f"{r['log']}:{r['step']} {r['args']}" for r in crow if not r["cpu_le_workers_x_wall"]],
        reused_streams_other_provenance=[r["file"] for r in reused if not r["same_provenance"]],
        failed_attempts_counted=[f["jobid"] for f in failed if f["counted"]],
        repeated_outputs_counted_twice=[g["jobs"] for g in repeated if len(g["counted"]) > 1])
    ok = not any(checks[k] for k in ("study_files_without_gpu_job", "gen_meta_mismatches", "counted_jobs_without_time",
                                     "cpu_steps_incomplete", "cpu_steps_over_bound",
                                     "reused_streams_other_provenance", "failed_attempts_counted",
                                     "repeated_outputs_counted_twice"))
    tot = gt["totals"]
    macros = OrderedDict(
        NumGpuHoursGen=round(tot["generation"]["gpu_hours"], 4), NumGpuHoursJudge=round(tot["judge"]["gpu_hours"], 4),
        NumGpuHoursEmb=round(tot["embedding"]["gpu_hours"], 4), NumCpuHoursEval=round(cpu["total_hours"], 4))
    acc = OrderedDict(
        created_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), script=rel(__file__),
        inputs=OrderedDict((rel(p), dict(size=Path(p).stat().st_size,
                                         mtime=dt.datetime.fromtimestamp(Path(p).stat().st_mtime).isoformat(
                                             timespec="seconds")))
                           for p in (JOBS, SCAN, MANIFEST) + EVAL_LOGS),
        cluster_scan_header=Path(SCAN).read_text(encoding="utf-8").splitlines()[0],
        rules=RULES, checks_ok=ok, checks=checks, macros_hours=macros,
        gpu=OrderedDict(totals=tot, by_subcategory=gt["by_subcategory"], by_era=gt["by_era"], by_lang=gt["by_lang"],
                        by_gpu_model=gt["by_gpu_model"], excluded=gt["excluded"], failed_attempts=failed,
                        repeated_submissions=repeated, jobs=rows),
        cpu=cpu)
    return acc


def _h(x, d=1):
    return "-" if x is None else f"{x:.{d}f}"


def write_md(acc, path):
    g, c, ck = acc["gpu"], acc["cpu"], acc["checks"]
    L = ["# Compute accounting (Paper 4 journal, TrustAnchor+)", "",
         f"Built {acc['created_utc']} by `{acc['script']}` from `runs/jobs.jsonl`, the cluster log snapshot "
         f"(`{acc['cluster_scan_header'].lstrip('# ')}`), `generations_manifest.csv` and the official evaluation logs.",
         f"All checks passed: **{acc['checks_ok']}**.", "",
         "## Macros (registry block O)", "",
         "| macro | hours | owner |", "|---|---|---|"]
    own = dict(NumGpuHoursGen="POOL (p4j_pool_numbers.py)", NumGpuHoursJudge="POOL (p4j_pool_numbers.py)",
               NumGpuHoursEmb="POOL (p4j_pool_numbers.py)", NumCpuHoursEval="NUMBERS (p4j_paper_numbers.py)")
    for k, v in acc["macros_hours"].items():
        L.append(f"| `\\{k}` | {v:.{MACRO_FMT_DIGITS}f} ({v:.3f}) | {own[k]} |")
    L += ["", "## Rules", ""] + [f"- **{k}**: {v}" for k, v in acc["rules"].items()]
    L += ["", "## GPU-hours of the counted jobs", "", "| category | jobs | GPU-h |", "|---|---|---|"]
    for k, v in g["totals"].items():
        L.append(f"| {k} | {v['n_jobs']} | {_h(v['gpu_hours'], 2)} |")
    for title, d in (("by subcategory", g["by_subcategory"]), ("by origin", g["by_era"]),
                     ("by language of the outputs", g["by_lang"]), ("by GPU model", g["by_gpu_model"])):
        L += ["", f"### {title.capitalize()}", "", "| key | GPU-h |", "|---|---|"]
        L += [f"| {k} | {_h(v, 2)} |" for k, v in sorted(d.items())]
    L += ["", "## Not counted (listed for transparency)", "", "| reason | jobs | GPU-h |", "|---|---|---|"]
    L += [f"| {k} | {v['n_jobs']} | {_h(v['gpu_hours'], 2)} |" for k, v in sorted(g["excluded"].items())]
    L += ["", "Failed attempts (no JOB_OK; never counted): " + ("; ".join(
        f"{f['jobid']} {f['name']} ({_h(f['gpu_hours'], 2)} GPU-h, end from {f['end_from']})"
        for f in g["failed_attempts"]) or "none") + ".",
          "", "Repeated submissions (same outputs submitted more than once): " + ("; ".join(
              f"{'/'.join(r['names'])} jobs {', '.join(r['jobs'])} ({_h(r['gpu_hours'], 2)} GPU-h, counted: "
              f"{', '.join(r['counted']) or 'none'})" for r in g["repeated_submissions"]) or "none") + "."]
    L += ["", "## Per job", "",
          "| job | name | start | wall (h) | GPUs | GPU model | GPU-h | category | counted | outputs read |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in g["jobs"]:
        L.append(f"| {r['jobid']} | {r['name']} | {r['start'] or '-'} | {_h((r['wall_s'] or 0) / 3600, 2)} | "
                 f"{r['n_gpus']} | {r['gpu_model'] or '-'} | {_h(r['gpu_hours'], 2)} | {r['category']}/"
                 f"{r['subcategory']} | {'yes' if r['included'] else 'no: ' + r['exclusion']} | "
                 f"{r['n_outputs_read']}/{r['n_outputs']} |")
    L += ["", "## CPU-hours of the official evaluation", "",
          f"Total **{c['total_hours']:.2f} CPU-h** (official start {c['official_start_utc']} UTC, provenance "
          f"{', '.join(c['provenance'])}).", "",
          "| log | step | args | wall (h) | workers | jobs | CPU-h | <= workers x wall |", "|---|---|---|---|---|---|---|---|"]
    for r in c["steps"]:
        L.append(f"| {r['log']} | {r['step']} | {r['args'][:60]} | {_h((r['wall_s'] or 0) / 3600, 2)} | {r['workers']} "
                 f"| {r['n_jobs']} (+{r['n_nothing_to_do']} nothing to do) | {_h(r['cpu_s'] / 3600, 2)} | "
                 f"{r['cpu_le_workers_x_wall']} |")
    rs = sum(r["cpu_s"] for r in c["reused_streams"])
    L += ["", f"Reused smoke streams (official mode, same provenance, finished before the run): "
              f"{len(c['reused_streams'])} streams, {rs / 3600:.2f} CPU-h "
              f"({', '.join(r['file'] for r in c['reused_streams'])}). Result folders scanned: "
              f"{'; '.join(c['scanned_result_dirs']) or 'none'}.", "",
          "## Checks", ""]
    for k, v in ck.items():
        L.append(f"- {k}: {v if v not in ([], {}) else 'none'}")
    L += ["", "## Caveats", "",
          "- Wall times are job wall times on the node (model loading included, queue time excluded); a job holds all "
          "requested GPUs for its whole wall time.",
          "- The conference pool (2026-11-27 jobs: round-0 pools of the S8 team and the target pool, the conference "
          "debate and attack rounds read by en_S8_s1) is counted because the journal's results read those files; "
          "jobs of the other papers and conference rounds the journal does not read (round 3, homogeneous debate) are "
          "not.",
          "- Pools generated for models the final design does not read (GLM-4, Phi-3.5, llm-jp, Llama-3.3-70B, "
          "MMLU-Pro pools outside team S8 and its target pool, Swallow on EN) and all smoke tests are excluded; their "
          "GPU-hours are listed above.",
          "- CPU-hours count worker processes, not hardware threads; numpy / BLAS threading inside a worker is not "
          "counted separately. Waiting phases of the run scripts are idle."]
    write_atomic(path, "\n".join(L) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--refresh-cluster", action="store_true",
                    help="re-scan the cluster logs (read-only ssh, data/p4j_paper/_compute/scan_cluster_logs.sh)")
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    a = ap.parse_args(argv)
    acc = build(a.refresh_cluster)
    out = Path(a.out_dir)
    write_atomic(out / "compute_accounting.json", json.dumps(acc, indent=1, ensure_ascii=False, default=str) + "\n")
    write_md(acc, out / "compute_accounting.md")
    for k, v in acc["macros_hours"].items():
        print(f"{k} = {v:.3f} h")
    print(f"checks ok: {acc['checks_ok']}")
    if not acc["checks_ok"]:
        for k, v in acc["checks"].items():
            if isinstance(v, list) and v:
                print(f"  {k}: {v[:10]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
