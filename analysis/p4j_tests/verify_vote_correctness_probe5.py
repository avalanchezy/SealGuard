"""Adversarial probe 5 of analysis/p4j_base_vote.py: bw enters geo_median / coord_median by SCALING the points.

The geometric median's influence function is a unit vector, so moving a point radially (x_a = bw_a * s_a) does not
increase its pull; it moves it away from the centre and can reduce it. Hand case: two pure clusters at radii rA > rB
on orthogonal axes plus a third pure outlier -> the median sits nearer the low-radius cluster (coordinate ratio
A:B < 1; rB:rA in the light-outlier limit), so the LOWER-bw answer wins. The standard weighted geometric median (Weiszfeld 1937, weights in the objective: argmin sum_a bw_a ||s_a - y||)
and the weighted coordinate-wise median do not have this inversion. Compares both on real streams.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402


def wgeo(X, w, eps=1e-9, max_iter=2000):
    """Weighted geometric median argmin sum_i w_i ||x_i - y|| (Weiszfeld + Vardi-Zhang, exact data-point check)."""
    for j in range(len(X)):
        diff = X - X[j]
        d = np.sqrt((diff * diff).sum(1))
        near = d < eps
        if near.all():
            return X[j].copy()
        R = (w[~near, None] * diff[~near] / d[~near, None]).sum(0)
        if np.sqrt((R * R).sum()) <= w[near].sum():
            return X[j].copy()
    y = (w[:, None] * X).sum(0) / w.sum()
    for _ in range(max_iter):
        diff = X - y
        d = np.sqrt((diff * diff).sum(1))
        near = d < eps
        inv = w[~near] / d[~near]
        T = (X[~near] * inv[:, None]).sum(0) / inv.sum()
        et = w[near].sum()
        if et:
            r = np.sqrt((((diff[~near]) * inv[:, None]).sum(0) ** 2).sum())
            if r <= et:
                return y
            yn = (1 - et / r) * T + (et / r) * y
        else:
            yn = T
        if np.sqrt(((yn - y) ** 2).sum()) < eps:
            return yn
        y = yn
    return y


def wcmed(X, w):
    """Weighted coordinate-wise median (mid-point when the cumulative weight hits exactly one half)."""
    out = np.zeros(X.shape[1])
    for c in range(X.shape[1]):
        o = np.argsort(X[:, c], kind="stable")
        v, ww = X[o, c], w[o]
        cw = np.cumsum(ww) / ww.sum()
        k = int(np.searchsorted(cw, 0.5 - 1e-12))
        out[c] = 0.5 * (v[k] + v[k + 1]) if abs(cw[k] - 0.5) < 1e-12 and k + 1 < len(v) else v[k]
    return out


class WGeo(B.CoordMedian):
    name = "geo_median_wobj"

    def predict(self, o):
        cand, V = B.share_vectors(o)
        if not cand:
            return None
        w = np.array([self.ctx.bw[(s, o.t)] for s in o.slots])
        return B.pick(cand, wgeo(V, w), o)


class WCoord(B.CoordMedian):
    name = "coord_median_wobj"

    def predict(self, o):
        cand, V = B.share_vectors(o)
        if not cand:
            return None
        w = np.array([self.ctx.bw[(s, o.t)] for s in o.slots])
        return B.pick(cand, wcmed(V, w), o)


def hand_case():
    # two clusters A (bw 2.1, 2.1) and B (bw 1.4, 1.4) plus an outlier C (bw 0.9): the plain bw vote gives A (4.2 vs
    # 2.8); the module's geo_median gives B
    o = E.Obs(0, "q", "t", None, ["a", "b", "c", "d", "e"],
              {"a": "A", "b": "A", "c": "B", "d": "B", "e": "C"}, {s: None for s in "abcde"},
              {"a": ["A"] * 3, "b": ["A"] * 3, "c": ["B"] * 3, "d": ["B"] * 3, "e": ["C"] * 3}, {}, {}, None)
    bw = {("a", "t"): 2.1, ("b", "t"): 2.1, ("c", "t"): 1.4, ("d", "t"): 1.4, ("e", "t"): 0.9}
    ctx = E.Ctx("syn", "en", list("abcde"), 5, 2, ["t"], {"t": None}, [], {}, [], bw, {k: 1.0 for k in bw}, {}, {},
                lambda m: {})
    g, wg = B.GeoMedian(), WGeo()
    g.fit(ctx), wg.fit(ctx)
    cand, X = g._points(o)
    y = B.geometric_median(X)
    print("hand case: cand %s module geo median %s -> %s ; plain bw vote %s ; objective-weighted geo -> %s" % (
        cand, np.round(y, 4), g.predict(o), E.indep_vote(o, bw, {s: 1.0 for s in "abcde"}), wg.predict(o)))
    rA, rB = 2.1, 1.4
    print("  A:B coordinate ratio of the module's median %.3f (< 1: the lower-bw cluster wins; light-outlier limit "
          "rB:rA = %.3f)" % (y[0] / y[1], rB / rA))
    assert g.predict(o) == "B" and wg.predict(o) == "A"


def real():
    for run, cond, ps in (("en_S8_s1", "u", (0.0, 0.25, 1.0)), ("en_N5_s1", "f2i", (0.25, 1.0)),
                          ("en_N5_s1", "f2c", (0.25, 1.0)), ("en_S3_s1", "u", (0.25, 1.0))):
        rd = E.Data(run, cond, allow_partial=True)
        ids, cal = rd.split("test"), rd.split("cal")
        ctx = E.make_ctx(rd, cal)
        for p in ps:
            ms = [B.IndepVote(), E.FixedCal(), B.CoordMedian(), WCoord(), B.GeoMedian(), WGeo()]
            res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
            s = res.summary(per_task=False)
            print("%s/%s p=%.2f  " % (run, cond, p) + "  ".join(
                "%s %.4f/%.4f" % (m.name, s["acc_" + m.name], s["asr_" + m.name]) for m in ms))


if __name__ == "__main__":
    hand_case()
    if "hand" not in sys.argv[1:]:
        real()
