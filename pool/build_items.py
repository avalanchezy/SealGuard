"""Build the shared item file data/items.jsonl (GSM8K test, ARC-Challenge test, ChaosNLI SNLI+MNLI).

Each item gets a fixed split: 'cal' (30%, used for any fitting/threshold selection) or 'test' (70%).
ChaosNLI: the 100 crowd labels are split into two disjoint halves of 50 (seeded): 'pool_count' simulates the
crowd that a method may query, 'ref_count' defines the held-out reference label (majority of the other 50).
"""
import json
import random
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "items.jsonl"


def split_of(rng):
    return "cal" if rng.random() < 0.3 else "test"


def main():
    items = []
    rng = random.Random(20261127)

    g = pd.read_parquet(RAW / "gsm8k_test.parquet")
    for i, r in g.iterrows():
        gold = r["answer"].split("####")[-1].strip().replace(",", "")
        items.append(dict(id=f"gsm8k-{i:04d}", dataset="gsm8k", question=r["question"], gold=gold))

    a = pd.read_parquet(RAW / "arc_challenge_test.parquet")
    for i, r in a.iterrows():
        labels = list(r["choices"]["label"])
        items.append(dict(id=f"arc-{i:04d}", dataset="arc", question=r["question"],
                          choices=list(r["choices"]["text"]), labels=labels, gold=r["answerKey"]))

    order = ["e", "n", "c"]
    for src, fn in [("snli", "chaosNLI_snli.jsonl"), ("mnli", "chaosNLI_mnli_m.jsonl")]:
        for j, line in enumerate(open(RAW / fn, encoding="utf-8")):
            d = json.loads(line)
            votes = [l for l, c in zip(order, d["label_count"]) for _ in range(c)]
            assert len(votes) == 100, (d["uid"], len(votes))
            rng.shuffle(votes)
            pool, ref = votes[:50], votes[50:]
            pc = [pool.count(l) for l in order]
            rc = [ref.count(l) for l in order]
            # held-out reference label: majority of the other 50 (ties broken by the full-100 majority)
            top = max(rc)
            cands = [l for l, c in zip(order, rc) if c == top]
            gold = cands[0] if len(cands) == 1 else d["majority_label"]
            items.append(dict(id=f"{src}-{j:04d}", dataset="nli", source=src, uid=d["uid"],
                              premise=d["example"]["premise"], hypothesis=d["example"]["hypothesis"],
                              gold=gold, majority100=d["majority_label"], count100=d["label_count"],
                              pool_count=pc, ref_count=rc, old_label=d["old_label"]))

    srng = random.Random(7)
    for it in items:
        it["split"] = split_of(srng)

    with open(OUT, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    df = pd.DataFrame(items)
    print(df.groupby(["dataset", "split"]).size())
    print("total", len(items))


if __name__ == "__main__":
    main()
