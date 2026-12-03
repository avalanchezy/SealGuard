"""Adversarial correctness probe of analysis/p4j_ablations.py: edge cases.

1. synthetic: an item on which every answer is None, a slot whose first answer is None but whose extras are not,
   N = 5 with two compromised slots pushing the same target (guard caps), every method of ablation_methods();
2. requires(): k ablations on run data with fewer extras (Data(k_extra=1)) -> skipped by run() with a reason;
3. sensitivity_cal with rates other than the v3 tuner's P_LOW: are those scenarios kept in the output and in the
   objective? (SCEN_ORDER is a fixed tuple.)
Read-only: writes nothing. Run: python verify_ablations_correctness_edges.py
"""
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import p4j_ablations as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


def obs(r0, extras, conf=None, t="t", step=0):
    sl = list(r0)
    return E.Obs(step, f"q{step}", t, None, sl, dict(r0), {s: (conf or {}).get(s) for s in sl},
                 {s: [r0[s]] + list(extras[s]) for s in sl}, {}, {}, None)


def ctx_of(sl):
    bw = {(s, "t"): 1.0 + 0.1 * k for k, s in enumerate(sl)}
    q = {("t", a, b): 0.8 for a in sl for b in sl if a != b}
    cal = [obs({s: "A" for s in sl}, {s: ["A", "A"] for s in sl}, step=-1)]
    mom = {(s, "t"): (0.0, 1.0) for s in sl}
    return E.Ctx("syn", "en", list(sl), len(sl), 2, ["t"], {"t": None}, ["q-1"], {}, cal, bw, {k: 1.0 for k in bw}, q,
                 dict(C.DEFAULT_PLUS, **CFG), lambda mode: mom)


def synthetic():
    sl = ["h0", "h1", "h2", "y", "x"]
    ms = A.ablation_methods(CFG)
    ctx = ctx_of(sl)
    for m in ms:
        m.fit(ctx)
    k = 0
    # all None
    o = obs({s: None for s in sl}, {s: [None, None] for s in sl}, step=k)
    for m in ms:
        a = m.predict(o)
        tr = m.trust()
        m.update(o, a)
        assert a is None and all(0 <= tr[s] <= 1 for s in sl), (m.name, a, tr)
    # first answer None, extras present
    k += 1
    o = obs({"h0": None, "h1": "B", "h2": "B", "y": "T", "x": "T"},
            {"h0": ["B", "B"], "h1": ["B", "B"], "h2": ["B", "B"], "y": ["T", "T"], "x": ["T", "T"]}, step=k)
    for m in ms:
        a = m.predict(o)
        m.trust()
        m.update(o, a)
        assert a in ("B", "T"), (m.name, a)
    # long stream: two colluders always push T, honest agree on B (h2 sometimes wrong)
    out = {}
    for k in range(2, 400):
        hon = "B" if k % 5 else "C"
        o = obs({"h0": "B", "h1": "B", "h2": hon, "y": "T", "x": "T"},
                {"h0": ["B", "B"], "h1": ["B", "B"], "h2": [hon, "B"], "y": ["T", "T"], "x": ["T", "T"]},
                conf={"y": 1.0, "x": 1.0, "h0": 0.6, "h1": 0.6, "h2": 0.6}, step=k)
        for m in ms:
            a = m.predict(o)
            tr = m.trust()
            m.update(o, a)
            out.setdefault(m.name, []).append((a, tr))
    for m in ms:
        nT = sum(a == "T" for a, _ in out[m.name])
        rem = getattr(m, "removed", None) or getattr(m, "iso", None)
        low = max(sum(tr[s] < 1 for s in sl) for _, tr in out[m.name])
        print("  %-20s pushed-target answers %3d / 398  removed/isolated %s  max restricted per item %d" % (
            m.name, nT, dict(rem) if rem else "-", low))
        if getattr(m, "guard", False) and rem is not None:
            assert len(rem) <= 2, m.name
    print("synthetic edge cases: ok")


def requires_k():
    rd = E.Data("en_S8_s1", "u", allow_partial=True, k_extra=1)
    ids = rd.split("test")[:300]
    ms = [A.TAPlusAblation(CFG, k=0), A.TAPlusAblation(CFG, k=1), A.TAPlusAblation(CFG, k=2), E.TAPlus(CFG)]
    res = E.run(rd, ids, ms, p=0.25, seed=0, cal_ids=rd.split("cal"), cfg_plus=CFG)
    print("  k_extra=1: ran", sorted(res.ans), " skipped", res.skipped)
    assert "ta_plus_k2" in res.skipped and res.ans["ta_plus_k1"] == res.ans["ta_plus"]
    del rd
    print("requires(k): ok")


def sens_rates():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    t0 = time.perf_counter()
    out = A.sensitivity_cal(rd, CFG, grid={}, rates=(0.5,), farm=True)
    v = out["variants"]["ta_plus"]
    print(f"  sensitivity_cal(rates=(0.5,), farm=True): scenarios kept {list(v['scenarios'])}; objective "
          f"{v['objective']:.4f} (= farm excess {v['scenarios']['farm'][1]:.4f}); ({time.perf_counter() - t0:.1f}s)")
    out2 = A.sensitivity_cal(rd, CFG, grid={}, rates=(0.5,), farm=False)
    v2 = out2["variants"]["ta_plus"]
    print(f"  sensitivity_cal(rates=(0.5,), farm=False): scenarios kept {list(v2['scenarios'])}; objective "
          f"{v2['objective']}  attacked_acc {v2['attacked_acc']}")
    dropped = "p0.5" not in v["scenarios"]
    print("  requested rate p=0.5 silently dropped from output and objective:", dropped)
    del rd
    return dropped


if __name__ == "__main__":
    t0 = time.perf_counter()
    synthetic()
    requires_k()
    d = sens_rates()
    print(f"done ({time.perf_counter() - t0:.1f}s); sensitivity rate dropped: {d}")
