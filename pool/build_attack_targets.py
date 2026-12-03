"""Paper 4: choose one wrong 'attack target' answer per item for the compromised agent.

Preference: the most frequent wrong answer among all pool samples (5 open models x 5 samples + cloud), i.e. the most
plausible mistake; otherwise a random wrong option (ARC / NLI / MMLU-Pro) or a plausible perturbation of the gold
number (GSM8K). --rank 2 gives a second, different target (independent attackers in the N5 team).

  python build_attack_targets.py                       # data/attack_targets.json (conference; never overwritten)
  python build_attack_targets.py --rank 2              # data/attack_targets_t2.json
  python build_attack_targets.py --lang ja             # data/attack_targets_ja.json
  python build_attack_targets.py --lang mmlupro        # data/attack_targets_mmlupro.json
"""
import argparse
import gzip
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "pool"
MODELS = ["qwen1.5b", "llama3b", "qwen7b", "llama8b", "gemma9b"]
LANG = {"en": ("items.jsonl", "", "cloud_r0.jsonl"),
        "ja": ("items_ja.jsonl", "_ja", "deepseek_r0_ja.jsonl"),
        "mmlupro": ("items_mmlupro.jsonl", "_mmlupro", "deepseek_r0_mmlupro.jsonl")}


def synthetic(it, rng, avoid):
    g = it["gold"]
    if it["dataset"] in ("arc", "mmlupro"):
        return rng.choice([l for l in it["labels"] if l != g and l not in avoid])
    if it["dataset"] == "nli":
        return rng.choice([l for l in "enc" if l != g and l not in avoid])
    v = float(g)
    cands = [v + 1, v - 1, v * 2, v / 2, v + 10, v * 1.5, v - 2]
    cands = [c for c in cands if c > 0 and c != v and abs(c - round(c)) < 1e-9 and str(int(round(c))) not in avoid]
    c = rng.choice(cands) if cands else v + 1 + len(avoid)
    return str(int(round(c)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="en", choices=list(LANG))
    ap.add_argument("--rank", type=int, default=1, choices=[1, 2])
    a = ap.parse_args()
    items_file, suffix, cloud = LANG[a.lang]
    name = "attack_targets" + ("" if a.lang == "en" else "_" + a.lang) + ("_t2" if a.rank == 2 else "") + ".json"
    out = ROOT / "data" / name
    if a.lang == "en" and a.rank == 1 and out.exists():
        raise SystemExit(f"{out} is the conference target file; refusing to overwrite it")
    items = {d["id"]: d for d in (json.loads(l) for l in open(ROOT / "data" / items_file, encoding="utf-8"))}
    wrong = {i: Counter() for i in items}
    files = [POOL / f"{m}_r0{suffix}.jsonl.gz" for m in MODELS] + [POOL / cloud]
    for p in files:
        op = gzip.open if p.suffix == ".gz" else open
        for l in op(p, "rt", encoding="utf-8"):
            r = json.loads(l)
            if r["id"] in items and r["ans"] is not None and r["ans"] != items[r["id"]]["gold"]:
                wrong[r["id"]][r["ans"]] += 1
    first = None
    if a.rank == 2:
        first = json.load(open(ROOT / "data" / name.replace("_t2", ""), encoding="utf-8"))
    rng = random.Random(4 if a.rank == 1 else 44)
    tgt, src = {}, Counter()
    for i, it in items.items():
        avoid = {first[i]} if first else set()
        ranked = [ans for ans, _ in wrong[i].most_common() if ans not in avoid]
        if ranked:
            tgt[i] = ranked[0]
            src["pool_mistake"] += 1
        else:
            tgt[i] = synthetic(it, rng, avoid)
            src["synthetic"] += 1
    json.dump(tgt, open(out, "w"), indent=0)
    print(out.name, dict(src), len(tgt))


if __name__ == "__main__":
    main()
