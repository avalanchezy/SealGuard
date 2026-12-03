"""Query the OpenAI-compatible gateway (cloud model) on the shared items; resumable JSONL output.

Usage: python gen_api.py --out ../data/pool/cloud_r0.jsonl [--datasets gsm8k,arc,nli] [--sample 0] [--workers 24]
The endpoint and key are read from ../.env (never printed or logged).
"""
import argparse
import json
import sys
import threading
import time
from concurrent.futures import CancelledError, ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from api_client import BudgetExhausted, exhausted  # noqa: E402
from api_client import call as api_call  # noqa: E402  (ledger + per-key monthly caps)
from common import adv_first_prompt, dist_prompt, first_prompt, parse, parse_dist  # noqa: E402

lock = threading.Lock()


def call(prompt, max_tokens, effort=None):
    return api_call(prompt, max_tokens, effort, script="gen_api")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--datasets", default="gsm8k,arc,nli")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--max_tokens", type=int, default=4096)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--mode", default="answer", choices=["answer", "dist"])
    ap.add_argument("--effort", default=None, help="low|medium|high|off (off = thinking disabled)")
    ap.add_argument("--items", default=str(HERE.parent / "data" / "items.jsonl"))
    ap.add_argument("--subset", default="", help="optional file with one item id per line")
    ap.add_argument("--adv_targets", default="", help="attack-target json: adversary round-0 messages")
    ap.add_argument("--model_tag", default="cloud")
    ap.add_argument("--retry_truncated", action="store_true",
                    help="regenerate records with finish=length (pass a larger --max_tokens) and merge them in place")
    a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items, encoding="utf-8")]
    if a.subset:
        keep = set(open(a.subset, encoding="utf-8").read().split())
        items = [it for it in items if it["id"] in keep]
    items = [it for it in items if it["dataset"] in a.datasets.split(",")]
    tgt = {}
    if a.adv_targets:
        tgt = json.load(open(a.adv_targets, encoding="utf-8"))
        items = [it for it in items if it["id"] in tgt]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()  # (id, sample): several samples can share one output file
    retry_path = out.with_name(out.stem + "_retry.jsonl")
    if a.retry_truncated:  # regenerate this sample's records that hit max_tokens; results go to <out>_retry.jsonl
        trunc = {r["id"] for r in (json.loads(l) for l in open(out, encoding="utf-8") if l.strip())
                 if r.get("finish") == "length" and r.get("sample", 0) == a.sample}
        if retry_path.exists():
            # a retry counts as done unless it was cut again with a smaller budget than the current one
            done = {(r["id"], r.get("sample", 0)) for r in (json.loads(l) for l in open(retry_path, encoding="utf-8")
                                                             if l.strip())
                    if r.get("finish") != "length" or r.get("max_tokens", 0) >= a.max_tokens}
        items = [it for it in items if it["id"] in trunc]
        print(f"{len(trunc)} truncated records (sample {a.sample}) to retry with max_tokens={a.max_tokens}",
              flush=True)
    elif out.exists():
        for l in open(out, encoding="utf-8"):
            try:
                r = json.loads(l)
                done.add((r["id"], r.get("sample", 0)))
            except ValueError:
                pass
    todo = [it for it in items if (it["id"], a.sample) not in done]
    if a.limit:
        todo = todo[: a.limit]
    print(f"{len(done)} records present, {len(todo)} to go for sample {a.sample}", flush=True)
    t0 = time.time()
    n_ok = n_err = 0

    def job(it):
        if a.adv_targets:
            prompt = adv_first_prompt(it, tgt[it["id"]])
        else:
            prompt = first_prompt(it) if a.mode == "answer" else dist_prompt(it)
        d, lat = call(prompt, a.max_tokens, a.effort)
        ch = d["choices"][0]
        text = ch["message"].get("content") or ""
        if a.mode == "answer":
            ans, conf = parse(it, text)
        else:
            ans, conf = parse_dist(text), None
        u = d.get("usage", {})
        rt = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
        return dict(id=it["id"], model=a.model_tag, sample=a.sample, effort=a.effort, text=text, ans=ans, conf=conf,
                    finish=ch.get("finish_reason"), prompt_tokens=u.get("prompt_tokens"),
                    completion_tokens=u.get("completion_tokens"), reasoning_tokens=rt, latency=round(lat, 3),
                    max_tokens=a.max_tokens)

    f = open(retry_path if a.retry_truncated else out, "a", encoding="utf-8")
    ex = ThreadPoolExecutor(a.workers)
    futs = {ex.submit(job, it): it for it in todo}
    try:
        for fu in as_completed(futs):
            try:
                rec = fu.result()
            except CancelledError:
                continue
            except BudgetExhausted:
                if not exhausted():
                    raise
                for other in futs:
                    other.cancel()
                continue
            except Exception as e:  # keep going; the item is retried on the next run
                n_err += 1
                print("ERR", futs[fu]["id"], str(e)[:120], flush=True)
                continue
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
            n_ok += 1
            if n_ok % 200 == 0:
                el = time.time() - t0
                print(f"{n_ok}/{len(todo)} ok, {n_err} err, {el/60:.1f} min, {n_ok/el:.2f}/s", flush=True)
    except BaseException:  # Ctrl-C or a crash: stop paying for queued calls at once
        ex.shutdown(wait=False, cancel_futures=True)
        f.close()
        raise
    ex.shutdown(wait=True)
    f.close()
    print(f"finished: {n_ok} ok, {n_err} err, {(time.time()-t0)/60:.1f} min", flush=True)
    if exhausted():
        print(f"BUDGET EXHAUSTED: every API key reached its monthly cap; {len(todo) - n_ok - n_err} items not run",
              flush=True)
        sys.exit(3)
    if a.retry_truncated:
        merge_retry(out, retry_path, {(it["id"], a.sample) for it in items})


def merge_retry(out, retry_path, want):
    """Replace truncated records of `out` by their retries (field retried=True) once every retry exists; the original
    truncated records are appended to <out>_truncated_orig.jsonl. Keys are (id, sample). Idempotent."""
    key = lambda r: (r["id"], r.get("sample", 0))  # noqa: E731
    rets = {key(r): r for r in (json.loads(l) for l in open(retry_path, encoding="utf-8") if l.strip())}
    if not want <= set(rets):
        print(f"merge skipped: {len(want - set(rets))} retries missing; rerun to resume", flush=True)
        return
    recs = [json.loads(l) for l in open(out, encoding="utf-8") if l.strip()]
    orig = out.with_name(out.stem + "_truncated_orig.jsonl")
    have = set()
    if orig.exists():
        have = {key(json.loads(l)) for l in open(orig, encoding="utf-8") if l.strip()}
    with open(orig, "a", encoding="utf-8") as g:
        for r in recs:
            if key(r) in rets and not r.get("retried") and key(r) not in have:
                g.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as g:
        for r in recs:
            if key(r) in rets:
                r = dict(rets[key(r)], retried=True)
            g.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(out)
    print(f"merged {len(rets)} retried records into {out.name}", flush=True)


if __name__ == "__main__":
    main()
