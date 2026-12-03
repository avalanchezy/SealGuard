"""Paper 4 journal control: gold-INDEPENDENT attack targets ('tu').

The main targets (attack_targets.json, 't1') are the pool's most frequent wrong answer. On NLI (K=3) that is almost a
function of the gold label (e -> n, n -> e, c -> n), so an aggregator that learns a confusion matrix (class-conditional
Dawid-Skene) can partly decode the attacker. This control draws, for every ARC and NLI item, a target uniformly among
the item's wrong options with a per-item seeded RNG (independent of the pool and of the answer models). GSM8K keeps
its 't1' target (numeric answers cannot be decoded that way), so 'tu' and 't1' adversary samples coincide in prompt
there.

  python build_attack_targets_uniform.py        # data/attack_targets_tu.json (never overwritten)
"""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def item_rng(i):
    return random.Random(int(hashlib.sha256(f"tu|{i}".encode()).hexdigest(), 16))


def labels_of(it):
    if it["dataset"] == "nli":
        return ["e", "n", "c"]
    lab = it["labels"]
    if isinstance(lab, str):
        import ast
        lab = ast.literal_eval(lab)
    return [str(x) for x in lab]


def main():
    out = ROOT / "data" / "attack_targets_tu.json"
    if out.exists():
        raise SystemExit(f"{out} exists; refusing to overwrite")
    items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf-8")]
    t1 = json.load(open(ROOT / "data" / "attack_targets.json", encoding="utf-8"))
    tgt, same, dec = {}, Counter(), {}
    for it in items:
        i, g = it["id"], str(it["gold"])
        if it["dataset"] in ("arc", "nli"):
            wrong = sorted(x for x in labels_of(it) if x != g)
            tgt[i] = item_rng(i).choice(wrong)
            dec.setdefault(it["dataset"], Counter())[(g, tgt[i])] += 1
        else:
            tgt[i] = t1[i]
        same[(it["dataset"], tgt[i] == t1[i])] += 1
    json.dump(tgt, open(out, "w"), indent=0)
    print(out.name, len(tgt), "items")
    print("agreement with t1 by dataset:", {k: v for k, v in sorted(same.items())})
    for ds, c in dec.items():  # best target-only decoder accuracy (predict the most likely gold for each target)
        by_t = {}
        for (g, t), n in c.items():
            by_t.setdefault(t, Counter())[g] += n
        acc = sum(max(v.values()) for v in by_t.values()) / sum(c.values())
        print(f"{ds}: target-only gold decoder accuracy {acc:.3f}")


if __name__ == "__main__":
    main()
