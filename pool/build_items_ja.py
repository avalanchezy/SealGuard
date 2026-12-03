"""Japanese item file data/items_ja.jsonl (lang='ja'): JNLI v1.3 valid, JCommonsenseQA v1.3 valid, MGSM-ja test.

Schema matches data/items.jsonl so every generation/analysis script works unchanged:
  JNLI -> dataset 'nli' (gold e/n/c), JCommonsenseQA -> dataset 'arc' (5 options A-E), MGSM-ja -> dataset 'gsm8k'.
A field 'source' keeps the original benchmark name. Fixed 30% cal / 70% test split (seeded).
"""
import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw_ja"


def main():
    items = []
    nli_map = {"entailment": "e", "neutral": "n", "contradiction": "c"}
    for line in open(RAW / "jnli_valid_v1.3.json", encoding="utf-8"):
        d = json.loads(line)
        items.append(dict(id=f"jnli-{int(d['sentence_pair_id']):04d}", dataset="nli", lang="ja", source="jnli",
                          premise=d["sentence1"], hypothesis=d["sentence2"], gold=nli_map[d["label"]]))
    letters = ["A", "B", "C", "D", "E"]
    for line in open(RAW / "jcqa_valid_v1.3.json", encoding="utf-8"):
        d = json.loads(line)
        items.append(dict(id=f"jcqa-{d['q_id']:05d}", dataset="arc", lang="ja", source="jcommonsenseqa",
                          question=d["question"], choices=[d[f"choice{k}"] for k in range(5)], labels=letters,
                          gold=letters[int(d["label"])]))
    mg = pd.read_parquet(RAW / "mgsm_ja_test.parquet")
    for k, r in mg.iterrows():
        v = float(r["answer_number"])
        gold = str(int(v)) if abs(v - round(v)) < 1e-9 else str(v)
        items.append(dict(id=f"mgsmja-{k:03d}", dataset="gsm8k", lang="ja", source="mgsm_ja", question=r["question"],
                          gold=gold))
    rng = random.Random(20261201)
    for it in items:
        it["split"] = "cal" if rng.random() < 0.3 else "test"
    # MGSM-ja item k is the Japanese translation of GSM8K test item k: inherit its split (paired EN-JA analysis,
    # and no item is cal in one language and test in the other).
    en = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data" / "items.jsonl", encoding="utf-8")}
    for it in items:
        if it["source"] == "mgsm_ja":
            src = en["gsm8k-" + it["id"].split("-")[1].zfill(4)]
            assert src["gold"] == it["gold"], (it["id"], src["gold"], it["gold"])
            it["split"] = src["split"]
            it["en_id"] = src["id"]
    ids = [it["id"] for it in items]
    assert len(ids) == len(set(ids))
    with open(ROOT / "data" / "items_ja.jsonl", "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    df = pd.DataFrame(items)
    print(df.groupby(["source", "split"]).size().to_string(), "\ntotal", len(items))


if __name__ == "__main__":
    main()
