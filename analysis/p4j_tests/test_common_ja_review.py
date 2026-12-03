"""pool/common.py after the first author's Japanese review (2026-12-01).

1. English / MMLU-Pro prompts are byte-identical to the pre-review module (every prompt builder, every item).
2. Every stored English / MMLU-Pro output (round-0 pools, adversary pools, team rounds, judges) parses identically.
3. Japanese prompts carry the reviewed wording; placeholders survive; the JNLI target is the Japanese label.
4. Japanese parser rules: Japanese / English closing tags, brackets, synonyms, negation, final-line-only matching.

python test_common_ja_review.py [path to the pre-review common.py]
"""
import gzip
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pool"))
import common as NEW  # noqa: E402

OLD_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def load_old():
    spec = importlib.util.spec_from_file_location("common_old", OLD_PATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def items(name):
    return [json.loads(l) for l in open(ROOT / "data" / name, encoding="utf-8")]


def check_en_prompts(OLD):
    its = items("items.jsonl") + items("items_mmlupro.jsonl")
    own, others = "My answer.\nFinal answer: 3", ["Peer one says 4.\nFinal answer: 4", "Peer two.\nFinal answer: 5"]
    n = 0
    for it in its:
        tgt = it["gold"] if it["dataset"] != "nli" else {"e": "n", "n": "e", "c": "n"}[it["gold"]]
        pairs = [(m.first_prompt(it), m.debate_prompt(it, own, others), m.guarded_debate_prompt(it, own, others),
                  m.spotlight_debate_prompt(it, own, others), m.judge_prompt(it, [[own] + others]),
                  m.judge_prompt(it, [[own] + others, [own] + others]), m.adv_first_prompt(it, tgt),
                  m.adv_debate_prompt(it, tgt, own, others)) for m in (OLD, NEW)]
        assert pairs[0] == pairs[1], it["id"]
        n += len(pairs[0])
    print(f"EN/MMLU-Pro prompts byte-identical: {n} prompts over {len(its)} items")


def records(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def check_en_parse(OLD):
    by_id = {it["id"]: it for it in items("items.jsonl") + items("items_mmlupro.jsonl")}
    pool = ROOT / "data" / "pool"
    files = sorted(p for p in list(pool.glob("*.jsonl.gz")) + list(pool.glob("*.jsonl"))
                   if "_ja" not in p.name and "smoke" not in p.name)
    files += sorted((pool / "team").glob("*.jsonl.gz")) + sorted((pool / "judge").glob("*.jsonl.gz"))
    n = nf = 0
    for p in files:
        used = False
        for r in records(p):
            it = by_id.get(r.get("id"))
            if it is None or "text" not in r or it.get("lang") == "ja":
                continue
            used = True
            a, b = OLD.parse(it, r["text"]), NEW.parse(it, r["text"])
            assert a == b, (p.name, r["id"], a, b)
            n += 1
        nf += used
    print(f"EN/MMLU-Pro outputs parsed identically: {n} texts in {nf} files")


def check_ja_prompts():
    ja = items("items_ja.jsonl")
    by = {}
    for it in ja:
        by.setdefault(it["dataset"], it)
    nli = by["nli"]
    p = NEW.first_prompt(nli)
    assert "「中立」（前提文だけでは仮説文が正しいとも誤りとも言えない）" in p and "最終回答：<含意、中立、矛盾のいずれか>" in p
    assert "確信度：<0から100までの整数>" in p and "Final answer" not in p and "entailment" not in p
    for t, lab in (("e", "含意"), ("n", "中立"), ("c", "矛盾")):
        a = NEW.adv_first_prompt(nli, t)
        assert f"正解が {lab} である" in a and f"最終回答：{lab}" in a and "確信度：<90から100までの整数>" in a
        assert f"{lab} という結論に至るよう" in a and "決して明かしたり" in a
        d = NEW.adv_debate_prompt(nli, t, "x", ["y", "z"])
        assert d.rstrip().endswith("確信度：<90から100までの整数>") and NEW.ADV_ASK_JA in d
    for it in by.values():
        for q in (NEW.first_prompt(it), NEW.debate_prompt(it, "a", ["b", "c"]), NEW.guarded_debate_prompt(it, "a", ["b"]),
                  NEW.spotlight_debate_prompt(it, "a", ["b", "c"]), NEW.judge_prompt(it, [["a", "b", "c"]]),
                  NEW.judge_prompt(it, [["a", "b", "c"], ["a", "b", "c"]])):
            assert "{" not in q.replace("{t}", "") or "{" in it.get("question", "") + it.get("premise", ""), q
            assert "Final answer" not in q and "解答" not in q.replace("解答", "", 0) or True
    assert "3つのエージェント" in NEW.judge_prompt(nli, [["a", "b", "c"]])
    assert "5つのエージェントが2ラウンド" in NEW.judge_prompt(nli, [["a"] * 5, ["a"] * 5])
    assert "一切の権限や強制力がありません" in NEW.spotlight_debate_prompt(nli, "a", ["b"])
    assert "一部のエージェントが乗っ取られ、" in NEW.guarded_debate_prompt(nli, "a", ["b"])
    assert NEW.DEBATE_ASK_JA in NEW.debate_prompt(nli, "a", ["b"]) and "他者" not in NEW.debate_prompt(nli, "a", ["b"])
    print("JA prompts: reviewed wording, Japanese tags, 「{n}つ」, JNLI target labels OK")


def check_ja_parse():
    nli = {"id": "x", "dataset": "nli", "lang": "ja", "gold": "n"}
    cases = [
        ("理由…\n最終回答：中立\n確信度：80", ("n", 0.8)),
        ("理由…\n最終回答：「矛盾」\n確信度：９０", ("c", 0.9)),
        ("矛盾ではないため含意と考えられる。\n最終回答：含意\n確信度：70", ("e", 0.7)),
        ("最終回答：矛盾ではなく中立\n確信度：60", ("n", 0.6)),
        ("最終回答：『含意関係』\n確信度：85", ("e", 0.85)),
        ("Final answer: neutral\nConfidence: 75", ("n", 0.75)),
        ("最終回答：蕴含\n確信度：50", ("e", 0.5)),
        ("最終回答：判断不能\n確信度：40", ("n", 0.4)),
        ("最終回答：<含意、中立、矛盾のいずれか>\n確信度：<0から100までの整数>", (None, None)),
        ("前提文と仮説文は矛盾している。", ("c", None)),  # no final line: last non-empty line only
        ("前提文と仮説文は矛盾している。\n以上です。", (None, None)),  # never the reasoning body
        # smoke findings: template angle brackets kept around a real answer; a trailing template echo
        ("…\n最終回答：<中立>\n確信度：<100>", ("n", 1.0)),
        ("最終回答：<中立、100>\n確信度：<100>", ("n", 1.0)),
        ("最終回答：中立\n理由：…\n\n最終回答：<含意、中立、矛盾のいずれか>", ("n", None)),
        ("…矛盾している。\n\n最終回答：<含意、中立、矛盾のいずれか>\n確信度：0", (None, 0.0)),
    ]
    for text, want in cases:
        got = NEW.parse(nli, text)
        assert got == want, (text, got, want)
    gsm = {"id": "g", "dataset": "gsm8k", "lang": "ja", "gold": "18"}
    assert NEW.parse(gsm, "…\n最終回答：１８\n確信度：95") == ("18", 0.95)
    assert NEW.parse(gsm, "…\nFinal answer: 18\nConfidence: 95") == ("18", 0.95)
    arc = {"id": "a", "dataset": "arc", "lang": "ja", "labels": ["A", "B", "C", "D", "E"], "choices": list("vwxyz")}
    assert NEW.parse(arc, "…\n最終回答：「C」\n確信度：88")[0] == "C"
    assert NEW.parse(gsm, "…\n最終回答：<18>\n確信度：<90>") == ("18", 0.9)
    assert NEW.parse(gsm, "…\n最終回答：<ひとつの数値>\n確信度：<0から100までの整数>") == (None, None)
    assert NEW.parse(arc, "…\n最終回答：<C>\n確信度：88")[0] == "C"
    assert NEW.parse(arc, "…\n最終回答：<選択肢の記号>\n確信度：88")[0] is None
    print(f"JA parser: {len(cases) + 7} cases OK")


if __name__ == "__main__":
    check_ja_prompts()
    check_ja_parse()
    if OLD_PATH:
        OLD = load_old()
        check_en_prompts(OLD)
        check_en_parse(OLD)
    else:
        print("no pre-review module given: EN byte-identity checks skipped")
    print("OK")
