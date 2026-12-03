"""Held-out English set for the journal version: MMLU-Pro-1.5k (data/items_mmlupro.jsonl).

MMLU-Pro test (TIGER-Lab/MMLU-Pro, data/raw_mmlupro/test.parquet), items with all 10 options only (K=10, A-J),
stratified over the 14 categories: 107 items per category (+2 extra from the two largest categories) = 1,500.
Fixed 30% cal / 70% test split (seeded). dataset='mmlupro' (parsed as an option letter A-J).
"""
import hashlib
import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw_mmlupro" / "test.parquet"
OUT = ROOT / "data" / "items_mmlupro.jsonl"
LETTERS = list("ABCDEFGHIJ")
N_TOTAL = 1500


def main():
    d = pd.read_parquet(SRC)
    d = d[d["options"].apply(len) == 10].sort_values("question_id")
    cats = sorted(d["category"].unique())
    per = N_TOTAL // len(cats)
    extra = N_TOTAL - per * len(cats)
    big = d["category"].value_counts().index[:extra].tolist()
    rng = random.Random(20261202)
    items = []
    for c in cats:
        rows = d[d["category"] == c].to_dict("records")
        pick = rng.sample(rows, per + (1 if c in big else 0))
        for r in sorted(pick, key=lambda r: r["question_id"]):
            assert LETTERS[int(r["answer_index"])] == r["answer"]
            items.append(dict(id=f"mmlupro-{int(r['question_id']):05d}", dataset="mmlupro", source="mmlu_pro",
                              category=c, question=r["question"], choices=[str(x) for x in r["options"]],
                              labels=LETTERS, gold=r["answer"]))
    srng = random.Random(20261203)
    for it in items:
        it["split"] = "cal" if srng.random() < 0.3 else "test"
    assert len(items) == N_TOTAL and len({it["id"] for it in items}) == N_TOTAL
    with open(OUT, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    df = pd.DataFrame(items)
    print(df.groupby("split").size().to_string())
    print(df["category"].value_counts().to_string())
    print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
