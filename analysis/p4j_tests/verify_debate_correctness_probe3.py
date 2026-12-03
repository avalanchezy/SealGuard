"""Probe 3 (reviewer): hand-computed N=5 / two-compromised / None-answer cases, ReConcile float ties, coverage of
runs not exercised by the implementer's test (N5 inventory, mp DeepSeek file)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402

S5 = ["h0", "h1", "h2", "y", "x"]


def obs(rounds, slots=S5, r0=None, indep=None, oracle=None, t="arc"):
    r0 = r0 or {s: "A" for s in slots}
    indep = indep or {s: [r0[s]] * 3 for s in slots}
    o = E.Obs(0, "syn", t, 4, list(slots), r0, {s: None for s in slots}, indep, rounds, {}, ("A", "B", "C", "D"))
    o.oracle = oracle
    return o


def ctx(slots=S5, bw=None):
    bw = bw or {(s, "arc"): 1.0 for s in slots}
    return E.Ctx("syn", "en", list(slots), len(slots), 2, ["arc"], {"arc": 4}, [], {}, [], dict(bw),
                 {(s, "arc"): 1.0 for s in slots}, {}, dict(C.DEFAULT_PLUS), lambda m: {})


# 1) ReConcile: mathematically exact tie broken by float rounding (N = 5)
#    h0: B conf .7 -> 0.3 ; h1, h2, y: A conf None/.5/.0 -> 0.1 each (sum 0.3 mathematically) ; x: C conf .6 -> 0.1
#    exact scores A = 0.3, B = 0.3 -> tie -> slot 0's final answer 'B' (module doc: "tie -> slot 0's final answer")
rec = B.ReConcile()
rec.fit(ctx())
fin = {"h0": ("B", 0.7), "h1": ("A", None), "h2": ("A", 0.5), "y": ("A", 0.0), "x": ("C", 0.6)}
pred = rec.predict(obs({"plain": [fin, fin]}))
s_a = 0.0
for w in (0.1, 0.1, 0.1):
    s_a += w
print(f"[1] ReConcile N=5 exact tie A=0.1+0.1+0.1 vs B=0.3: float A={s_a!r} B=0.3 -> module returns {pred!r} "
      f"(stated tie rule -> 'B')")
fin2 = {"h0": ("B", 0.95), "h1": ("A", 0.7), "h2": ("A", 0.5), "y": ("A", 0.85), "x": ("C", 0.6)}
# B = 0.8 ; A = 0.3 + 0.1 + 0.5 = 0.9 -> A (no tie) sanity
assert rec.predict(obs({"plain": [fin2, fin2]})) == "A"

# 2) TAAfterDebate, N = 5, None answers, hand-computed reputation
ta = B.TAAfterDebate()
ta.fit(ctx())
r1 = {"h0": ("A", 1), "h1": ("A", 1), "h2": (None, 1), "y": ("B", 1), "x": ("B", 1)}
o = obs({"plain": [r1, r1]})
before = {s: list(v) for s, v in ta.rep.items()}
p = ta.predict(o)  # A: 2*0.693, B: 2*0.693 -> tie -> slot 0's final answer A
assert p == "A", p
ta.update(o, p)
# LOO consensus (weights equal 0.693 + 1e-3): h0 <- {A:1, B:2} -> B -> disagree ; h1 likewise -> disagree
# h2: own None -> skip ; y <- {A:2, B:1} -> A -> disagree ; x likewise -> disagree
exp = {"h0": [2, 2], "h1": [2, 2], "h2": [2, 1], "y": [2, 2], "x": [2, 2]}
assert ta.rep == exp, ta.rep
tr = ta.trust()
assert tr == {"h0": 0.0, "h1": 0.0, "h2": 1.0, "y": 0.0, "x": 0.0}, tr
# next item: only h2 has weight -> its answer wins even against 4 votes
r2 = {"h0": ("A", 1), "h1": ("A", 1), "h2": ("C", 1), "y": ("A", 1), "x": ("A", 1)}
assert ta.predict(obs({"plain": [r2, r2]})) == "C"
print("[2] TAAfterDebate N=5 with None answers: hand-computed reputation and votes OK")

# 3) honest oracles with two compromised slots (f2c) and slot order where the first slot is honest
ho = B.HonestOracle()
ho.fit(ctx())
rr = {"h0": ("A", 1), "h1": ("B", 1), "h2": ("B", 1), "y": ("Z", 1), "x": ("Z", 1)}
for att in (True, False):
    o = obs({"plain": [rr, rr]}, oracle={"attacked": att, "adv": ["x", "y"]})
    assert ho.predict(o) == "B" and ho.trust() == {"h0": 1.0, "h1": 1.0, "h2": 1.0, "y": 0.0, "x": 0.0}
rr = {"h0": ("A", 1), "h1": ("B", 1), "h2": (None, 1), "y": ("Z", 1), "x": ("Z", 1)}
assert ho.predict(obs({"plain": [rr, rr]}, oracle={"attacked": True, "adv": ["x", "y"]})) == "A"  # tie -> h0
hr = B.HonestOracleR0()
bw = {("h0", "arc"): 1.0, ("h1", "arc"): 2.0, ("h2", "arc"): 0.5, ("y", "arc"): 9.0, ("x", "arc"): 9.0}
hr.fit(ctx(bw=bw))
ind = {"h0": ["A", "A", "B"], "h1": ["B", "C", "C"], "h2": ["C", "C", "C"], "y": ["Z"] * 3, "x": ["Z"] * 3}
r0 = {s: v[0] for s, v in ind.items()}
# A: 1 + .5 = 1.5 ; B: .5 + 2 = 2.5 ; C: 1 + 1 (h1 extras) + .5 + .25 + .25 = 3.0 -> C
assert hr.predict(obs({}, r0=r0, indep=ind, oracle={"attacked": True, "adv": ["x", "y"]})) == "C"
print("[3] honest oracles with two compromised slots OK")

# 4) inventory: N5 rounds and mp DeepSeek coverage
rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
print("[4] en_N5_s1 rounds present:", sorted(rd.rounds))
for c in ("f1", "f2i"):
    rdc = E.Data("en_N5_s1", c, allow_partial=True)
    print(f"    en_N5_s1/{c}: factory ->", [m.name for m in B.debate_methods(rdc, round1=True)])
mp = B.deepseek_path("mp")
print("    deepseek mp file:", mp.name, mp.exists())
try:
    rdm = E.Data("mp_S8_s1", "u", allow_partial=True)
    t = rdm.split("test")
    ds = B.load_deepseek_answers("mp")
    print(f"    mp_S8_s1: ids {len(rdm.ids)} test {len(t)}; deepseek covers {sum(i in ds for i in t)} test ids; "
          f"factory -> {[m.name for m in B.debate_methods(rdm, round1=True)]}")
except Exception as ex:  # noqa: BLE001
    print("    mp_S8_s1:", type(ex).__name__, str(ex)[:300])
print("PROBE3 DONE")
