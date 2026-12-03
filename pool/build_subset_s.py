"""Subset S of the English development set (data/subset_S.txt): 2,000 items, 600 cal / 1,400 test.

Used for the expensive teams (S32, F, ADS, N5). Stratified by dataset within each split, proportional to the full
set (largest-remainder rounding). Seeded; the file hash is recorded in data/freeze.json.
"""
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "subset_S.txt"
TARGET = {"cal": 600, "test": 1400}


def main():
    items = [json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf-8")]
    rng = random.Random(20261204)
    keep = []
    for split, n in TARGET.items():
        groups = defaultdict(list)
        for it in items:
            if it["split"] == split:
                groups[it["dataset"]].append(it["id"])
        tot = sum(len(v) for v in groups.values())
        quota = {k: n * len(v) / tot for k, v in groups.items()}
        alloc = {k: int(q) for k, q in quota.items()}
        for k in sorted(quota, key=lambda k: quota[k] - alloc[k], reverse=True)[: n - sum(alloc.values())]:
            alloc[k] += 1
        for k in sorted(groups):
            keep += sorted(rng.sample(sorted(groups[k]), alloc[k]))
            print(split, k, alloc[k], "of", len(groups[k]))
    assert len(keep) == sum(TARGET.values()) == len(set(keep))
    OUT.write_text("\n".join(keep) + "\n", encoding="utf-8")
    print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
