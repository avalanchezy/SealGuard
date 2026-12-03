"""Faithfulness probe (ablations): does the ta_win GRID (theta in {.5, .65, .8}) give A-Trust's window rule a chance
in the tuner's own scenarios?

(1) d0 per slot on the clean cal split (p4j_ablations.d0_diagnostic: LOO violation rate at the prior state).
(2) The tuner protocol (sensitivity_cal: 2 folds x p0/.05/.1/.25 x 3 seeds + farm x 2, cal split only) for the 12
    GRID points and for theta in {.3, .35, .4} (W in {20, 50, 100} guard off; W = 50 guard on): p0 acc, false
    quarantine at p0, objective (mean excess ASR), and in which scenarios the window rule removed whom (honest slot
    or the compromised slot x), counted over folds x seeds.
Read-only: writes nothing.
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_cusum as TC  # noqa: E402

GRID_PTS = ([(W, t, False) for W in (20, 50, 100) for t in (0.5, 0.65, 0.8)] + [(50, t, True) for t in (0.5, 0.65, 0.8)])
EXT_PTS = ([(W, t, False) for W in (20, 50, 100) for t in (0.3, 0.35, 0.4)] + [(50, t, True) for t in (0.3, 0.35, 0.4)])


def nm(W, t, g):
    return f"win{'G' if g else ''}_W{W}_t{t:g}"


CALLS = []


def extra():
    ms = [A.TAWindow(W=W, theta=t, guard=g, name=nm(W, t, g)) for W, t, g in GRID_PTS + EXT_PTS]
    CALLS.append(ms)
    return ms


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    d = A.d0_diagnostic(ctx)
    print("slots", rd.slots, "adv", list(rd.adv), "n cal", d["n"])
    print("d0_loo (clean cal LOO violation rate):", {s: round(v, 4) for s, v in d["d0_loo"].items()})
    out = A.sensitivity_cal(rd, cfg, grid={}, extra=extra)
    scen = [(fi, sc) for fi, (ev, est) in enumerate(TC.folds(rd)) for sc, *_ in TC.scenarios(len(ev))]
    assert len(scen) == len(CALLS)
    rem = {}
    for (fi, sc), ms in zip(scen, CALLS):
        for m in ms:
            for s in m.removed:
                rem.setdefault(m.name, Counter())[(sc, "x" if s in rd.adv else "honest")] += 1
    v = out["variants"]
    print(f"\n{'variant':16s} {'p0 acc':>7s} {'fq p0':>7s} {'obj':>8s} {'att acc':>8s}  removals (scenario, who): count "
          "over folds x seeds")
    for n in ["ta", "ta_plus"] + [nm(*x) for x in GRID_PTS + EXT_PTS]:
        r = v[n]
        fq = "-" if r["fq0"] is None else f"{r['fq0']:.4f}"
        print(f"{n:16s} {r['p0_acc']:7.4f} {fq:>7s} {r['objective']:8.4f} {r['attacked_acc']:8.4f}  "
              f"{dict(sorted(rem.get(n, {}).items()))}")
    for label, pts in (("spec GRID", GRID_PTS), ("spec GRID + theta .3/.35/.4", GRID_PTS + EXT_PTS)):
        for g in (False, True):
            names = [nm(*x) for x in pts if x[2] == g]
            best = max(v[n]["p0_acc"] for n in names)
            feas = [n for n in names if v[n]["p0_acc"] >= best - 0.003 - 1e-12]
            sel = min(feas, key=lambda n: v[n]["objective"])
            print(f"tuner rule on {label}, guard={g}: {sel} p0 acc {v[sel]['p0_acc']:.4f} obj {v[sel]['objective']:.4f}"
                  f" fq0 {v[sel]['fq0']:.4f} attacked acc {v[sel]['attacked_acc']:.4f}")
    print("maxdiff vs v3:", out["reference_maxdiff"], f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
