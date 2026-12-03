"""Load the shared generation pool into tidy structures used by all three papers."""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "pool"

PRETTY = {
    "qwen1.5b": "Qwen2.5-1.5B", "llama3b": "Llama-3.2-3B", "qwen7b": "Qwen2.5-7B",
    "llama8b": "Llama-3.1-8B", "gemma9b": "Gemma-2-9B", "cloud": "DeepSeek-V4.1-Flash",
}
PARAMS_B = {"qwen1.5b": 1.5, "llama3b": 3.2, "qwen7b": 7.6, "llama8b": 8.0, "gemma9b": 9.2}
DS_PRETTY = {"gsm8k": "GSM8K", "arc": "ARC-C", "nli": "ChaosNLI"}


def load_items():
    return {d["id"]: d for d in (json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf-8"))}


def _open(p):
    p = Path(p)
    return gzip.open(p, "rt", encoding="utf-8") if p.suffix == ".gz" else open(p, encoding="utf-8")


def load_gen(path, keep_text=False):
    """Return {id: [record sorted by sample]}."""
    out = defaultdict(list)
    for l in _open(path):
        r = json.loads(l)
        if not keep_text:
            r.pop("text", None)
        out[r["id"]].append(r)
    for v in out.values():
        v.sort(key=lambda r: r.get("sample", 0))
    return dict(out)


def load_model(tag, keep_text=False):
    p = POOL / (f"{tag}_r0.jsonl.gz" if tag != "cloud" else "cloud_r0.jsonl")
    return load_gen(p, keep_text)


def vote_dist(answers, labels=None):
    """Normalized vote distribution over non-None answers."""
    c = Counter(a for a in answers if a is not None)
    n = sum(c.values())
    if labels is not None:
        return {l: (c[l] / n if n else 1.0 / len(labels)) for l in labels}
    return {k: v / n for k, v in c.items()} if n else {}


def majority(answers, tiebreak=None):
    c = Counter(a for a in answers if a is not None)
    if not c:
        return None
    top = max(c.values())
    cands = [a for a, v in c.items() if v == top]
    if len(cands) == 1 or tiebreak is None:
        # deterministic: first occurrence order among tied answers
        for a in answers:
            if a in cands:
                return a
    for a in tiebreak:
        if a in cands:
            return a
    return cands[0]
