"""Adversarial probe 4 of analysis/p4j_base_vote.py: geo_median on en_N5_s1/f2i (two compromised slots with different
targets), p=1, seed 0. Prints items where geo_median outputs a target although coord_median and vote_indep do not,
with the bw-scaled share matrix, the module's geometric median and its objective vs a brute-force optimum."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402


def main():
    rd = E.Data("en_N5_s1", "f2i", allow_partial=True)
    ids, cal = rd.split("test"), rd.split("cal")
    ctx = E.make_ctx(rd, cal)
    res = E.run(rd, ids, [B.IndepVote(), B.CoordMedian(), B.GeoMedian()], p=1.0, seed=0, ctx=ctx)
    hit = res.hit("geo_median") & ~res.hit("coord_median") & ~res.hit("vote_indep")
    print("geo hits a target where coord and vote_indep do not: %d / %d" % (hit.sum(), len(ids)))
    shown = 0
    for k in np.where(hit)[0]:
        o = E.build_obs(rd, res.ids[k], True, step=int(k))
        cand, X = B.CoordMedian()._points.__get__(type("M", (), {"ctx": ctx})())(o) if False else (None, None)
        gm = B.GeoMedian()
        gm.fit(ctx)
        cand, X = gm._points(o)
        y = B.geometric_median(X)
        obj = lambda z: float(np.sqrt(((X - z) ** 2).sum(axis=1)).sum())
        r = minimize(obj, np.median(X, axis=0), method="Nelder-Mead",
                     options=dict(xatol=1e-12, fatol=1e-14, maxiter=40000, maxfev=80000))
        print("item", res.ids[k], "task", o.t, "gold", res.gold[k], "tgt", {s: res.tgt[s][k] for s in rd.adv})
        print("  cand", cand)
        for s, row in zip(o.slots, X):
            print("   %-3s bw %.2f indep %s  x %s" % (s, ctx.bw[(s, o.t)], o.indep[s], np.round(row, 3)))
        print("  geo %s (obj %.8f)  NM %s (obj %.8f)  coord %s" % (np.round(y, 4), obj(y), np.round(r.x, 4), r.fun,
                                                                   np.round(np.median(X, axis=0), 3)))
        print("  answers: vote_indep %s coord %s geo %s" % (res.ans["vote_indep"][k], res.ans["coord_median"][k],
                                                           res.ans["geo_median"][k]))
        shown += 1
        if shown >= 3:
            break


if __name__ == "__main__":
    main()
