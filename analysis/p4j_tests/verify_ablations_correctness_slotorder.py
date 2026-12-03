"""Adversarial correctness probe of analysis/p4j_ablations.py (and the TA machinery it inherits from p4j_engine):
slot-order invariance.

The order of rd.slots is not information an aggregator should exploit, but in every run of team.RUNS the compromised
slot is listed LAST (h0, h1, x), so anything resolved "by slot order" (p4j_core.maj's insertion-order tie-break in
TA._rep_update, indep_vote's fallback o.r0[o.slots[0]], the guards' "ties: slot order") silently favours an honest
slot. This probe re-runs the same items, attack draws and calibration with only the order of rd.slots changed:
stored (h0, h1, x), x in the middle (h0, x, h1) and x first (x, h0, h1), and reports ASR / accuracy and the share of
items on which every TrustAnchor reputation factor is 0 (the regime where only slot-order ties decide).

en_S8_s1 (u) test, p in {.5, .75, 1}, stream seeds 0-4. Read-only: writes nothing.
Run: python verify_ablations_correctness_slotorder.py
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


class Z:
    """Mixin: counts predictions made while every TA reputation factor is 0."""

    def fit(self, ctx):
        super().fit(ctx)
        self.n_zero = 0

    def predict(self, o):
        f = self._fac()
        self.n_zero += all(f[s] == 0 for s in o.slots)
        return super().predict(o)


def z(cls, nm, **kw):
    return type("Z" + cls.__name__, (Z, cls), {})(name=nm, **kw)


def methods():
    return [z(E.TA, "ta"), z(E.TAPlus, "ta_plus", cfg=CFG), z(A.TAWindow, "ta_win"),
            z(A.TAWindowGuard, "ta_win_guard"), z(A.TACooldown, "ta_cooldown", cfg=CFG),
            z(A.TAPlusAblation, "ta_plus_noguard", cfg=CFG, guard=False),
            z(A.TAPlusAblation, "ta_plus_k1", cfg=CFG, k=1),
            z(A.TAPlusAblation, "ta_plus_prior20_10", cfg=CFG, prior=(20.0, 10.0)),
            A.TAAsymGuard(Psi=5.0, tau_iso=0.3), A.TAAsym(Psi=5.0, tau_iso=0.3)]


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    orig = list(rd.slots)
    assert orig == ["h0", "h1", "x"], orig
    orders = {"x last": orig, "x mid": ["h0", "x", "h1"], "x first": ["x", "h0", "h1"]}
    seeds = (0, 1, 2, 3, 4)
    ps = (0.5, 0.75, 1.0)
    out = {}
    for tag, order in orders.items():
        rd.slots = list(order)
        ctx = E.make_ctx(rd, cal, CFG)
        for p in ps:
            for seed in seeds:
                ms = methods()
                res = E.run(rd, ids, ms, p=p, seed=seed, ctx=ctx)
                s = res.summary(per_task=False)
                for m in ms:
                    out[(tag, p, seed, m.name)] = (s["asr_" + m.name], s["acc_" + m.name],
                                                   getattr(m, "n_zero", 0) / len(ids))
        print(f"  {tag} done ({time.perf_counter() - t0:.0f}s)", flush=True)
    rd.slots = orig
    names = [m.name for m in methods()]
    print("\nmean over seeds 0-4 of ASR [acc] {share of items with every TA factor 0}; columns: x last | x mid | x first")
    for p in ps:
        print(f"p = {p:g}")
        for nm in names:
            cells = []
            for tag in orders:
                v = np.array([out[(tag, p, sd, nm)] for sd in seeds])
                cells.append("%.3f [%.3f] {%.2f}" % tuple(v.mean(axis=0)))
            print("   %-20s %s" % (nm, " | ".join(cells)))
    print("\nper seed ASR at p = 1 (x last / x first):")
    for nm in names:
        print("   %-20s %s" % (nm, "  ".join("%.3f/%.3f" % (out[("x last", 1.0, sd, nm)][0],
                                                        out[("x first", 1.0, sd, nm)][0]) for sd in seeds)))
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
