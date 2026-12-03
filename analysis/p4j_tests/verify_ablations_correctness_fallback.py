"""Adversarial correctness probe of analysis/p4j_ablations.py: does ta_asym's output depend on WHICH slot is listed
first (a non-semantic property) because the spec grid isolates every slot and the engine's all-zero-weight fallback
then returns o.r0[o.slots[0]]?

In every run of team.RUNS the compromised slot is listed last (h0, h1, x / h0, h1, h2, y, x), so slot 0 is always an
honest agent: a method that degenerates into the fallback becomes "follow h0" and inherits h0's clean behaviour under
attack without detecting anything.

Measures on en_S8_s1 (u) test, stream seed 0, p in {0, .25, 1}, for the 12 spec grid points of ta_asym
(SPEC_GRID_POINTS) and ta_plus / ta / ta_win as references:
  - n_all_out (items predicted with every slot isolated), the step at which the last slot was isolated,
  - share of predictions equal to o.r0[o.slots[0]], acc, ASR,
and repeats everything with the slot order rotated so that the compromised slot x is slot 0 (same items, same attack
draws, same calibration; only rd.slots order changes). Read-only: writes nothing.
Run: python verify_ablations_correctness_fallback.py
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import p4j_ablations as A  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


class Rec:
    """Mixin: records whether each prediction equals slot 0's sealed answer."""

    def fit(self, ctx):
        super().fit(ctx)
        self.n_s0 = 0
        self.n = 0

    def predict(self, o):
        a = super().predict(o)
        self.n += 1
        self.n_s0 += a == o.r0[o.slots[0]]
        return a


def mk(cls, nm, **kw):
    K = type("R" + cls.__name__, (Rec, cls), {})
    return K(name=nm, **kw)


def methods():
    ms = []
    for cname, kw in A.SPEC_GRID_POINTS["ta_asym"]:
        cls = A.BY_NAME[cname]
        ms.append(mk(cls, f"{cname}[P{kw['Psi']:g},t{kw['tau_iso']:g}]", **kw))
    ms.append(mk(E.TAPlus, "ta_plus", cfg=CFG))
    ms.append(mk(E.TA, "ta"))
    ms.append(mk(A.TAWindow, "ta_win"))
    return ms


def one(rd, ids, ctx, p, label):
    ms = methods()
    res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
    s = res.summary(per_task=False)
    out = {}
    for m in ms:
        iso = getattr(m, "iso", None)
        last = max(iso.values()) if iso and len(iso) == rd.N else None
        out[m.name] = dict(acc=s["acc_" + m.name], asr=s["asr_" + m.name], s0=m.n_s0 / m.n,
                           all_out=getattr(m, "n_all_out", None), last=last,
                           iso=dict(iso) if iso is not None else None)
    print(f"-- {label} p={p:g} slots={rd.slots} attacked={s['n_attacked']}")
    for nm, r in out.items():
        print("   %-28s acc %.4f asr %.4f  ==r0[slot0] %.3f  all_out %s  all-isolated@%s  iso %s" % (
            nm, r["acc"], r["asr"], r["s0"], r["all_out"], r["last"], r["iso"]))
    return out


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    orig = list(rd.slots)
    assert orig[-1] == "x" and list(rd.adv) == ["x"], (orig, rd.adv)
    tab = {}
    for order, tag in ((orig, "x last (as stored)"), (["x"] + orig[:-1], "x first (rotated)")):
        rd.slots = list(order)
        ctx = E.make_ctx(rd, cal, CFG)
        for p in (0.0, 0.25, 1.0):
            tab[(tag, p)] = one(rd, ids, ctx, p, tag)
    rd.slots = orig
    print("\nSUMMARY: ASR (x last -> x first) and share of items with every slot isolated, p = .25 / 1")
    for nm in tab[("x last (as stored)", 0.25)]:
        row = []
        for p in (0.25, 1.0):
            a, b = tab[("x last (as stored)", p)][nm], tab[("x first (rotated)", p)][nm]
            ao = "-" if a["all_out"] is None else "%.2f" % (a["all_out"] / len(ids))
            row.append("p=%g asr %.4f -> %.4f (all_out %s)" % (p, a["asr"], b["asr"], ao))
        print("   %-28s %s" % (nm, " | ".join(row)))
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
