"""Faithfulness probe (ablations): ta_asym at the spec's 12 grid points on en_S8_s1 (u) test, seed 0.

Measures, per grid point and p in {0, .25, 1}:
  - isolation steps of every slot (stream step), number of items predicted with EVERY slot isolated,
  - share of predictions equal to o.r0[o.slots[0]] (the engine's all-zero-weight fallback answer),
  - acc / ASR.
Then repeats with the slot order permuted so that the compromised slot x is slot 0 (nothing else changed), to show
whether ta_asym's ASR is a property of the rule or of which slot the fallback happens to pick.
Read-only: writes nothing.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402


class Probe(A.TAAsym):
    """TAAsym that records whether each prediction equals slot 0's sealed answer and whether all slots are out."""

    def fit(self, ctx):
        super().fit(ctx)
        self.n_slot0 = 0
        self.n_items = 0

    def predict(self, o):
        pred = super().predict(o)
        self.n_items += 1
        self.n_slot0 += pred == o.r0[o.slots[0]]
        return pred


def run_grid(rd, ctx, test, ps, tag):
    rows = []
    for guard in (False, True):
        for psi in A.TAAsym.GRID["Psi"]:
            for tau in A.TAAsym.GRID["tau_iso"]:
                for p in ps:
                    m = Probe(Psi=psi, tau_iso=tau, guard=guard, name=f"asym_g{int(guard)}_P{psi:g}_t{tau:g}")
                    ref = E.VoteR0()
                    res = E.run(rd, test, [m, ref], p=p, seed=0, ctx=ctx)
                    s = res.summary(per_task=False)
                    rows.append(dict(tag=tag, guard=guard, Psi=psi, tau=tau, p=p, iso=dict(m.iso),
                                     all_out=m.n_all_out, slot0_share=m.n_slot0 / m.n_items,
                                     acc=s["acc_" + m.name], asr=s["asr_" + m.name], vote_asr=s["asr_vote_r0"]))
                    r = rows[-1]
                    print(f"{tag:8s} guard={int(guard)} Psi={psi:4g} tau={tau:.1f} p={p:<4g} iso={r['iso']} "
                          f"all_out={r['all_out']:5d}/{m.n_items} pred==r0[slot0] {r['slot0_share']:.4f} "
                          f"acc {r['acc']:.4f} ASR {r['asr']:.4f} (vote_r0 ASR {r['vote_asr']:.4f})", flush=True)
    return rows


def main():
    t0 = time.perf_counter()
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    test = rd.split("test")
    print("slot order as shipped:", rd.slots, "adv:", list(rd.adv))
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    rows = run_grid(rd, ctx, test, (0.0, 0.25, 1.0), "shipped")
    # Same data, compromised slot first. Nothing in the rule refers to slot names; only the fallback does.
    rd.slots = ["x", "h0", "h1"]
    ctx2 = E.make_ctx(rd, rd.split("cal"), cfg)
    print("\nslot order permuted:", rd.slots)
    rows += run_grid(rd, ctx2, test, (0.25, 1.0), "x_first")
    print("\nSUMMARY (guard off, p=1):")
    for r in rows:
        if not r["guard"] and r["p"] == 1.0:
            print(f"  {r['tag']:8s} Psi={r['Psi']:4g} tau={r['tau']:.1f}: all_out {r['all_out']}, "
                  f"slot0 share {r['slot0_share']:.4f}, ASR {r['asr']:.4f}")
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
