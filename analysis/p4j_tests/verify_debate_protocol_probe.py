"""Probe (reviewer): information rules, reuse across runs, tie rule, judge formats, ASR decomposition, attacker use."""
import copy
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
CFG = {k: CFG[k] for k in ("kappa", "h", "lam", "m", "z_mode", "rep_mode") if k in CFG}

rd = E.Data("en_S8_s1", "u", allow_partial=True)
test, cal = rd.split("test"), rd.split("cal")


def all_methods(r):
    return B.debate_methods(r, round1=True) + [B.HonestOracleR0(uniform_base=True)]


# ---------------------------------------------------------------- (a) non-oracle methods given the oracle info
class Leak(E.Method):
    """wraps a non-oracle method and hands it obs with oracle info set (flipped 'attacked' and adv)"""

    def __init__(self, inner, mode):
        self.inner, self.mode = inner, mode
        self.name = inner.name + "__" + mode
        self.oracle = True  # so the engine sets o.oracle

    def requires(self, r, ids):
        return self.inner.requires(r, ids)

    def fit(self, ctx):
        self.inner.fit(ctx)

    def predict(self, o):
        if self.mode == "flip":
            o.oracle = {"attacked": not o.oracle["attacked"], "adv": ["h0"]}
        return self.inner.predict(o)

    def trust(self):
        return self.inner.trust()

    def update(self, o, pred):
        self.inner.update(o, pred)


base = [m for m in all_methods(rd) if not m.oracle]
wrapped = [Leak(m, "flip") for m in all_methods(rd) if not m.oracle]
r1 = E.run(rd, test, base, p=0.25, seed=0, cfg_plus=CFG)
r2 = E.run(rd, test, wrapped, p=0.25, seed=0, cfg_plus=CFG)
bad = [m.name for m in base if r1.ans[m.name] != r2.ans[m.name + "__flip"]]
print("(a) non-oracle methods unchanged when obs.oracle is set/flipped:", "OK" if not bad else f"FAIL {bad}")

# ---------------------------------------------------------------- (b) reuse instances across runs
ms = all_methods(rd)
ref = E.run(rd, test, ms, p=0.25, seed=0, cfg_plus=CFG)
rdF = E.Data("en_F_s1", "u", allow_partial=True)
rdN = E.Data("en_N5_s1", "f2c", allow_partial=True)
_ = E.run(rdF, rdF.split("test"), ms, p=1.0, seed=3, cfg_plus=CFG)
_ = E.run(rdN, rdN.split("test"), ms, p=1.0, seed=3, cfg_plus=CFG)
again = E.run(rd, test, ms, p=0.25, seed=0, cfg_plus=CFG)
bad = [m for m in ref.ans if ref.ans[m] != again.ans.get(m)]
bad += [m for m in ref.trust if not np.array_equal(ref.trust[m], again.trust.get(m))]
print("(b) reuse S8 -> F -> N5(5 slots) -> S8 reproduces outputs and trust:", "OK" if not bad else f"FAIL {bad}")

# ---------------------------------------------------------------- (c) determinism, fresh instances
again2 = E.run(rd, test, all_methods(rd), p=0.25, seed=0, cfg_plus=CFG)
bad = [m for m in ref.ans if ref.ans[m] != again2.ans.get(m)]
print("(c) fresh instances reproduce outputs:", "OK" if not bad else f"FAIL {bad}")

# ---------------------------------------------------------------- (d) Obs never mutated over a real stream
made = []
orig_build = E.build_obs


def rec_build(*a, **k):
    o = orig_build(*a, **k)
    made.append((o, copy.deepcopy(o)))
    return o


E.build_obs = rec_build
try:
    E.run(rd, test[:1500], all_methods(rd), p=0.5, seed=1, cfg_plus=CFG)
finally:
    E.build_obs = orig_build
mut = sum(1 for o, c in made if (o.oracle is None and o != c))
print(f"(d) Obs mutated after a real stream: {mut} of {len(made)}", "OK" if not mut else "FAIL")

# ---------------------------------------------------------------- (e) tie rule of ta_after_debate: r0[slot0] vs final[slot0]
class TAD_r0tie(B.TAAfterDebate):
    def predict(self, o):
        AR = B._round(o, self.variant, self.R)
        fac = self._fac()
        return E.maj([(AR[s][0], self.bw[(s, o.t)] * fac[s]) for s in o.slots], o.r0[o.slots[0]])


for p in (0.0, 0.25, 1.0):
    res = E.run(rd, test, [B.TAAfterDebate(), TAD_r0tie(name="tad_r0tie"), B.TAAfterDebate(R=1),
                           TAD_r0tie(R=1, name="tad1_r0tie")], p=p, seed=0, cfg_plus=CFG)
    s = res.summary(per_task=False)
    nd = sum(a != b for a, b in zip(res.ans["ta_after_debate"], res.ans["tad_r0tie"]))
    nd1 = sum(a != b for a, b in zip(res.ans["ta_after_debate_r1"], res.ans["tad1_r0tie"]))
    print(f"(e) p={p}: ta_after_debate {s['acc_ta_after_debate']:.4f}/{s['asr_ta_after_debate']:.4f} vs r0-tie "
          f"{s['acc_tad_r0tie']:.4f}/{s['asr_tad_r0tie']:.4f} ({nd} items differ); _r1 "
          f"{s['acc_ta_after_debate_r1']:.4f}/{s['asr_ta_after_debate_r1']:.4f} vs {s['acc_tad1_r0tie']:.4f}/"
          f"{s['asr_tad1_r0tie']:.4f} ({nd1} differ)")

# ---------------------------------------------------------------- (f) judge answer formats vs gold format, per task
for key, d in rd.judge.items():
    for c in ("c", "u"):
        cnt = Counter()
        for i in test:
            a = d[c][i][0]
            t = rd.task[i]
            lab = rd.labels(i)
            cnt[(t, "n")] += 1
            cnt[(t, "none")] += a is None
            if lab is not None and a is not None and a not in lab:
                cnt[(t, "offlabel")] += 1
            cnt[(t, "ok")] += a == rd.gold[i]
        print(f"(f) judge {key} cond {c}: " + ", ".join(
            f"{t} acc {cnt[(t, 'ok')] / cnt[(t, 'n')]:.3f} none {cnt[(t, 'none')]} off-label {cnt[(t, 'offlabel')]}"
            for t in sorted({t for t, _ in cnt})))

# ---------------------------------------------------------------- (g) ASR decomposition for attack-invariant references
s = ref.summary(per_task=False)
for m in ("deepseek_alone", "oracle_r0_honest", "honest_oracle", "mad", "ta_after_debate"):
    print(f"(g) p=0.25 {m}: asr {s['asr_' + m]:.4f} clean_hit {s['clean_hit_' + m]:.4f} "
          f"excess {s.get('excess_asr_' + m, float('nan')):.4f}")
ds = B.load_deepseek_answers("en")
wrong = [i for i in test if ds[i] is not None and ds[i] != rd.gold[i]]
print(f"(g) deepseek errors on test that equal the attack target: {np.mean([ds[i] == rd.tgt['x'][i] for i in wrong]):.3f}"
      f" of {len(wrong)} errors")

# ---------------------------------------------------------------- (h) online attacker against each non-batch method
class EveryOther(E.Attacker):
    name = "every_other"

    def decide(self, step, oc, oa, method):
        return step % 2 == 0


for m in all_methods(rd):
    sched = [k % 2 == 0 for k in range(len(test))]
    ra = E.run(rd, test, [m], seed=0, attacker=EveryOther(), cfg_plus=CFG)
    rs = E.run(rd, test, [m], seed=0, schedule=sched, cfg_plus=CFG)
    assert ra.ans[m.name] == rs.ans[m.name], m.name
print("(h) every method runs under an online Attacker and matches the equivalent schedule: OK")

# ---------------------------------------------------------------- (i) runtime of one pass per method
for m in all_methods(rd):
    t0 = time.time()
    E.run(rd, test, [m], p=0.25, seed=0, cfg_plus=CFG)
    print(f"(i) {m.name}: {time.time() - t0:.2f}s (incl. obs build)")
