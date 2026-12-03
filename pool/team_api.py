"""Paper 4 journal: the DeepSeek (API) agent in team runs, the GPU <-> API round handoff, and the DeepSeek judge.

python team_api.py --runs en_F_s1,en_ADS_s1 --round 1              # DeepSeek messages of round 1 (local, resumable)
python team_api.py --runs en_F_s1,en_ADS_s1 --chain --after ID,..  # rounds 1..R: cluster jobs for the open models,
                                                                   # DeepSeek locally, files pushed/pulled each round
python team_api.py --runs en_S8_s1 --judge tr                      # DeepSeek-judge baseline (J62)
Round r of every agent needs all round r-1 messages, so per round: wait for the cluster's round r-1 jobs, pull their
files, generate DeepSeek's round r, push it, and submit the cluster's round r+1 jobs. Costs go through api_client.py.
A reply that is cut at max_tokens with no visible text (all tokens spent on reasoning) is retried with a doubled
budget up to 16384 tokens; if it is still cut it is kept with truncated=True and counted in the log.
"""
import argparse
import gzip
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from api_client import BudgetExhausted, call  # noqa: E402
from team import RUNS, jobs_for, r0_source, record, round_path, tags_of  # noqa: E402

DATA = HERE.parent / "data"
POOL = DATA / "pool"
PY = sys.executable
SSH = ["ssh", "-o", "BatchMode=yes", "cluster-host"]
MAX_BUDGET = 16384
lock = threading.Lock()


def gen_round(names, r, workers=24, max_tokens=4096, judge_mode=None):
    """DeepSeek's messages at round r; with judge_mode ('r0'|'tr') the DeepSeek-judge baseline instead (J62)."""
    if judge_mode:
        from team import judge_jobs
        jobs = judge_jobs(POOL, DATA, names, judge_mode, "deepseek")
    else:
        jobs = jobs_for(POOL, DATA, names, "deepseek", r)
    for path, items, prompts, meta in jobs:
        part = path.parent / (path.name + ".part.jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        done = set()
        if part.exists():
            done = {json.loads(l)["id"] for l in open(part, encoding="utf-8") if l.strip()}
        todo = [(it, p, m) for it, p, m in zip(items, prompts, meta) if it["id"] not in done]
        print(f"{path.name}: {len(done)} done, {len(todo)} to go", flush=True)
        tag = f"team_api:{meta[0]['run']}{':judge' if judge_mode else ''}"

        def job(it, p, m):
            mt = max_tokens
            while True:
                d, lat = call(p, mt, script=tag)
                ch = d["choices"][0]
                text = ch["message"].get("content") or ""
                cut = ch.get("finish_reason") == "length"
                if not cut or mt >= MAX_BUDGET:
                    break
                mt = min(2 * mt, MAX_BUDGET)  # cut before (or during) the answer: give it more room
            u = d.get("usage") or {}
            return record(it, text, dict(m, prompt_tokens=u.get("prompt_tokens"),
                                         completion_tokens=u.get("completion_tokens"), finish=ch.get("finish_reason"),
                                         max_tokens=mt, truncated=cut, latency=round(lat, 3)))

        f = open(part, "a", encoding="utf-8")
        ex = ThreadPoolExecutor(workers)
        futs = [ex.submit(job, *x) for x in todo]
        try:
            for fu in as_completed(futs):
                try:
                    rec = fu.result()
                except CancelledError:
                    continue
                except Exception as e:  # BudgetExhausted propagates (re-raised below); others retried on rerun
                    if isinstance(e, BudgetExhausted):
                        raise
                    print("ERR", str(e)[:120], flush=True)
                    continue
                with lock:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    f.flush()
        except BaseException:  # budget exhausted, Ctrl-C or crash: stop paying for queued calls at once
            ex.shutdown(wait=False, cancel_futures=True)
            f.close()
            raise
        ex.shutdown(wait=True)
        f.close()
        recs = {json.loads(l)["id"]: l for l in open(part, encoding="utf-8") if l.strip()}
        if len(recs) < len(items):
            raise RuntimeError(f"{path.name}: {len(items) - len(recs)} items failed; rerun to resume")
        n_cut = sum(json.loads(recs[it["id"]]).get("truncated", False) for it in items)
        with gzip.open(str(path) + ".tmp", "wt", encoding="utf-8") as g:
            for it in items:
                g.write(recs[it["id"]].rstrip("\n") + "\n")
        os.replace(str(path) + ".tmp", path)
        part.unlink()
        print(f"wrote {path.name}: {len(items)} items, still truncated at {MAX_BUDGET} tokens: {n_cut}", flush=True)


def push(path):
    subprocess.run([PY, str(HERE / "sync.py"), "--push", str(path)], check=True)


def pull():
    subprocess.run([PY, str(HERE / "sync.py")], check=True)


def qstat():
    """qstat output; retries on ssh failure (a failed poll must never look like 'all jobs finished')."""
    for k in range(30):
        p = subprocess.run(SSH + ["qstat -u yzhu"], capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout
        print("qstat failed, retrying:", p.stderr.strip()[:120], flush=True)
        time.sleep(60)
    raise RuntimeError("qstat keeps failing")


def live(ids):
    q = qstat()
    return [i for i in ids if re.search(rf"^{re.escape(i.split('.')[0])}\.\S+\s.*\s[QRH]\s", q, re.M)]


def submit_round(names, r, after, label):
    q = qstat()  # a crashed chain may already have queued this round: never submit a second copy
    queued = sorted(t for t in tags_of(names)
                    if re.search(r"\s" + re.escape(f"t_{label}_r{r}_{t}"[:15]) + r"\s.*\s[QRH]\s", q))
    if queued:
        raise RuntimeError(f"round {r} jobs for {sorted(queued)} are already queued; pass their ids with --after "
                           f"and use --start_round {r + 1}, or qdel them first")
    after = live(after)  # finished jobs have left the queue: an afterok on them would make qsub fail
    cmd = [PY, str(HERE / "submit.py"), "team", "--runs", ",".join(names), "--rounds", str(r), "--label", label,
           "--hours", "24"]
    if after:
        cmd += ["--after", ",".join(after)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("submit failed:\n" + p.stderr + p.stdout)
    print(p.stdout, flush=True)
    return re.findall(r"-> (\S+)", p.stdout)


def wait_jobs(ids):
    while live(ids):
        time.sleep(120)


def deepseek_files(names, r):
    out = []
    for n in names:
        run = RUNS[n]
        for cond in run["conds"]:
            for slot, tag in run["slots"].items():
                if tag == "deepseek":
                    out.append(r0_source(POOL, run, cond, slot)[0] if r == 0 else round_path(POOL, run, cond, slot, r))
    return sorted(set(out))


def chain(names, after, label, start_round=1, max_tokens=4096):
    max_r = max(RUNS[n]["rounds"] for n in names)
    for p in deepseek_files(names, start_round - 1):  # DeepSeek's previous-round messages must be on the cluster
        push(p)
    gpu_prev = list(after)
    has_gpu = any(t != "deepseek" for t in tags_of(names))
    for r in range(start_round, max_r + 1):
        gpu_ids = submit_round(names, r, gpu_prev, label) if has_gpu else []
        wait_jobs(gpu_prev)
        pull()
        gen_round(names, r, max_tokens=max_tokens)
        for p in deepseek_files(names, r):
            push(p)
        gpu_prev = gpu_ids
    wait_jobs(gpu_prev)
    pull()
    missing = [str(round_path(POOL, RUNS[n], c, s, RUNS[n]["rounds"])) for n in names for c in RUNS[n]["conds"]
               for s in RUNS[n]["slots"] if not round_path(POOL, RUNS[n], c, s, RUNS[n]["rounds"]).exists()]
    if missing:
        raise RuntimeError("chain ended but final-round files are missing (a cluster job failed?):\n" +
                           "\n".join(missing))
    print("chain finished", names, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--chain", action="store_true")
    ap.add_argument("--start_round", type=int, default=1)
    ap.add_argument("--after", default="")
    ap.add_argument("--label", default="api")
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--max_tokens", type=int, default=4096)
    ap.add_argument("--judge", default="", choices=["", "r0", "tr"], help="DeepSeek-judge baseline")
    a = ap.parse_args()
    names = a.runs.split(",")
    try:
        if a.judge:
            gen_round(names, 0, a.workers, a.max_tokens, judge_mode=a.judge)
        elif a.chain:
            chain(names, [x for x in a.after.split(",") if x], a.label, a.start_round, a.max_tokens)
        else:
            gen_round(names, a.round, a.workers, a.max_tokens)
    except BudgetExhausted as e:
        print(f"BUDGET EXHAUSTED: {e}; rerun to resume once a key is available", flush=True)
        sys.exit(3)


if __name__ == "__main__":
    main()
