"""Paper 4 journal (TrustAnchor+): weak and robust (non Dawid-Skene) aggregators on the sealed round-0 votes.

All methods follow the p4j_engine.Method contract (see p4j_engine module doc): they see Obs objects and a Ctx only,
read gold labels only through ctx.cal_gold (calibration ids), never mutate an Obs, and fit() fully resets their state.

Notation (one item, task t, slots a = 1..N in o.slots order):
  r0_a        sealed first answer of a (o.r0[a]); v_a = o.indep[a] = [r0_a, e_a1, .., e_ak] (k = k_extra extra votes;
              a compromised slot on an attacked item floods its target into the extras)
  bw_a        ctx.bw[(a, t)] = max(logit(cal acc of a's clean first answer on t) + 1, 0.05) (TrustAnchor base weight)
  IV(w)       independent-first vote: plurality of {(r0_a, w_a)} U {(e_aj, w_a / 2)} over slots with w_a > 0
              (p4j_core.maj; None answers ignored; ties -> o.r0[o.slots[0]], else the first answer seen)
  own(a)      the plurality of ONE slot's own votes (first 1, extras 1/2 unless stated); ties -> r0_a (that slot's own
              first answer), else the first tied answer seen. Used by the rules whose output is a single slot's votes
              (self_consistency, krum): the team-level rule "ties -> slot 0's first answer" would let another agent
              decide 1 vs 1 ties of the selected agent (two agreeing extras against its first answer), i.e. turn the
              single-slot rule into a two-slot ensemble.
  f           ceil(N/2) - 1, the defence's ASSUMED bound on compromised slots (never the true number)
  s_a         vote-share vector of slot a over the candidate set Cand = distinct non-None answers in all v_a (in order
              of first appearance): s_a[c] = (1[r0_a = c] + 0.5 * sum_j 1[e_aj = c]) / (same sum over all c), the
              zero vector if all of a's votes are None
  pick(m)     argmax_c m[c]; ties (within 1e-9) -> o.r0[o.slots[0]] if tied, else the first tied candidate in Cand
  fallback    a rule that votes over a subset of slots (trimmed_vote, krum, multi_krum, and hedge / eigentrust when
              weights underflow to 0) falls back to IV(bw) over all slots if that subset casts no valid vote; trust()
              then reports 1 for every slot (it describes the prediction actually made)

WEAK aggregators (no adversary model; reference points):
  vote_indep        IV(w_a = 1): the independent-first vote with uniform weights.
  vote_conf         plurality of {(r0_a, conf_a)}, conf_a = o.conf0[a] in [0, 1] (None -> 0.5; values > 1 are read as
                    percentages).
  best_single       per task t, b(t) = argmax_a cal acc_t(r0_a) (ties -> slot order); output r0_b(t). If b(t) is the
                    compromised slot, so be it.
  self_consistency  own(b(t)) with all k+1 votes at weight 1 (Wang et al. 2023).

ROBUST aggregators (Byzantine-robust aggregation or reputation):
  trimmed_vote  per item, D_a = TV(s_a, mean_{b != a} s_b) = 0.5 * ||s_a - mean_{b != a} s_b||_1; drop the f slots with
                the largest D_a (ties: the smaller bw_a, then the later slot, is dropped first); output IV(bw) over the
                kept slots. trust() = 1 kept / 0 dropped.
  coord_median  weighted coordinate-wise median: m[c] = weighted median_a of s_a[c] with weights bw_a (the smallest
                value at which the cumulative weight of the sorted values reaches half the total; the mid-point of the
                two middle values when it hits exactly one half, so uniform weights give numpy's median); output
                pick(m).
  geo_median    weighted geometric median m = argmin_y sum_a bw_a ||s_a - y||_2 (Weber point) by Weiszfeld's
                iteration with weights and the Vardi-Zhang (2000) correction at data points, deterministic start at
                the weighted coordinate median, eps = 1e-9 (distance floor and step tolerance), <= 200 iterations;
                output pick(m). A data point x_j that satisfies the exact optimality condition
                ||sum_{x_i != x_j} bw_i (x_i - x_j) / ||x_i - x_j|| || <= sum_{x_i = x_j} bw_i is returned directly
                (Weiszfeld converges only sublinearly toward a data-point optimum).
                Both medians put bw in the OBJECTIVE (the standard weighted medians). weighting="scaled" gives the
                earlier variant that takes the unweighted median of the scaled points bw_a * s_a; it is NOT a weighted
                median: Weiszfeld's pull of a point is a unit vector, so scaling a point outward does not add to its
                pull and the median can favour the answer of the LOWER-bw slots (kept only for the ablation).
  krum          Blanchard et al. (2017) on a stream. Slot representation = its first answers on the window of the
                last W items INCLUDING the current one (label free); d(a,b) = fraction of window items with
                NOT (r0_a is not None and r0_a = r0_b) (the agreement convention of p4j_core.pair_agreement).
                score(a) = sum of the m = max(1, N-f-2) smallest d(a,b)^2, b != a. Blanchard's Krum needs N >= 2f+3;
                at N = 3 (f = 1) and N = 5 (f = 2) m = 1 and score(a) is the squared distance to a's nearest
                neighbour, so the two members of the closest pair ALWAYS tie and the tie rule decides the selection.
                Tie rule (tie=): "random" (default): uniformly random among tied slots, deterministic per item
                (key = blake2b(tie_seed | item id | slot)), attack-agnostic and independent of slot order; average
                over tie_seed for the mean. "vote": all tied slots are selected (krum then outputs IV(bw) over the
                tied set; at the cut of multi_krum the whole tied group is kept). "medoid": the smaller total squared
                distance to all slots, then slot index (the earlier variant). Output: own(selected slot), or IV(bw)
                over the selected set if it has several members. The window is warm-started with W-1 clean,
                label-free calibration observations (a fixed seed-0 permutation of ctx.cal_obs) unless
                warm_start=False. trust() = 1 selected / 0 others.
  multi_krum    as krum, output IV(bw) over the N-f best-ranked slots (same tie rules).
  hedge         Freund & Schapire (1997) with discounted losses (exponential forgetting, a tracking variant in the
                spirit of Fixed-Share, Herbster & Warmuth 1998; rho = 1 is textbook Hedge).
                w_a = exp(-eta L_a) / sum_b exp(-eta L_b). After each item L_a <- rho L_a + l_a with the label-free
                loss l_a = 1[r0_a != maj_{b != a}(r0_b, bw_b N w_b + 1e-3)] (leave-one-out consensus, the pseudo-label
                of TrustAnchor's reputation; a slot is left untouched when r0_a or its consensus is None).
                Warm start (warm=): "count" (default): the calibration items are prior Hedge rounds with TRUE-label
                losses, in expectation: L_a(0) = err_a / n_cal * sum_{k < n_cal} rho^k (= err_a, the raw number of
                calibration errors of a's clean first answer, when rho = 1); "rate": L_a(0) = err_a / n_cal (the
                earlier reading, nearly no effect); "none": L_a(0) = 0. l0_scale multiplies L_a(0).
                Output IV(bw_a * N * w_a). trust() = w_a / max_b w_b.
                Why the discount: with rho = 1 the cumulative pseudo-loss grows linearly, so any difference in
                disagreement rates eventually drives a weight to 0; with N = 3 the leave-one-out consensus of a slot
                is then simply the heavier of the two others, and which slot dies depends on the seed (collapse to
                the compromised slot on some streams). With rho < 1, L_a tends to (recent disagreement rate) /
                (1 - rho), a stationary weight distribution with inverse temperature eta / (1 - rho).
  eigentrust    Kamvar et al. (2003). A_ab = number of items (calibration observations, then every streamed item)
                where r0_b is not None and r0_b = r0_a (a != b, A_aa = 0); C = row-normalised A (an all-zero row is
                replaced by p); pre-trust p_a = cal acc(r0_a) / sum_b cal acc(r0_b). Global trust t solves
                t = (1 - alpha) C^T t + alpha p, by power iteration (warm-started at the previous t; L1 step < 1e-12)
                after every update. Output IV(bw_a * N * t_a). trust() = t_a / max_b t_b.
  beta_forget   TrustAnchor (p4j_engine.TA, abs mode) whose Beta reputation (agree, disagree) counts forget: just
                before each increment, c <- prior + gamma * (c - prior), prior = (2, 1). gamma = 1 is TA exactly.
                Known behaviour (inherited from TA's leave-one-out Beta reputation, not an implementation artefact):
                under TWO colluding compromised slots (en_N5_s1 / f2c) the reputation is bistable; on some stream
                seeds the honest slots lose all trust early and the colluders keep it (e.g. p = 0.5, seed 0:
                gamma .995 and .999 collapse, gamma .99 and TA do not; TA itself collapses at p >= 0.75). Forgetting
                brings the collapse to lower attack rates. Report multi-seed means with spread on N5 runs.

Hyperparameters: GRID class attributes (tuned later on the EN-S8 calibration split by the shared tuner). Definitional
switches (weighting, tie, tie_seed, warm, l0_scale, warm_start) are constructor kwargs, not GRID entries.
vote_methods(**frozen) builds one instance of every method; frozen = {method name: {param: value}}.
"""
import hashlib
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_engine as E  # noqa: E402
from p4j_core import maj  # noqa: E402

PRIOR = (2.0, 1.0)  # TrustAnchor's Beta prior (agree, disagree)
TIE_TOL = 1e-9
WARM_SEED = 0


class _Ones:
    """Mapping that returns 1.0 for every key (uniform base weights / factors for p4j_engine.indep_vote)."""

    def __getitem__(self, key):
        return 1.0


ONES = _Ones()


# ----------------------------------------------------------------------------------------------------------- helpers
def f_bound(N):
    """The defence's assumed bound on compromised slots: ceil(N/2) - 1."""
    return max(0, math.ceil(N / 2) - 1)


def _tb(o):
    return o.r0[o.slots[0]]


def slot_vote(o, w):
    """Independent-first vote over the slots with w[s] > 0 (first answer at w[s], extras at w[s]/2)."""
    votes = []
    for s in o.slots:
        ws = w.get(s, 0.0)
        if ws > 0:
            iv = o.indep[s]
            votes.append((iv[0], ws))
            votes += [(x, 0.5 * ws) for x in iv[1:]]
    return maj(votes, _tb(o))


def own_vote(o, s, extra_w=0.5):
    """Plurality of slot s's own independent votes (first 1, extras extra_w); ties -> s's own first answer."""
    iv = o.indep[s]
    return maj([(x, 1.0 if q == 0 else extra_w) for q, x in enumerate(iv)], iv[0])


def subset_vote_fb(o, bw, keep):
    """(prediction, fell_back): IV(bw) over the kept slots; if they cast no valid vote, IV(bw) over all slots."""
    pred = slot_vote(o, {s: bw[(s, o.t)] for s in keep})
    if pred is None:
        return slot_vote(o, {s: bw[(s, o.t)] for s in o.slots}), True
    return pred, False


def subset_vote(o, bw, keep):
    """IV(bw) over the kept slots; if they cast no valid vote, IV(bw) over all slots."""
    return subset_vote_fb(o, bw, keep)[0]


def share_vectors(o):
    """(Cand, V): candidate answers in order of first appearance and the N x |Cand| matrix of slot vote shares."""
    cand, idx = [], {}
    for s in o.slots:
        for x in o.indep[s]:
            if x is not None and x not in idx:
                idx[x] = len(cand)
                cand.append(x)
    V = np.zeros((len(o.slots), len(cand)))
    for j, s in enumerate(o.slots):
        for k, x in enumerate(o.indep[s]):
            if x is not None:
                V[j, idx[x]] += 1.0 if k == 0 else 0.5
        tot = V[j].sum()
        if tot > 0:
            V[j] /= tot
    return cand, V


def pick(cand, m, o):
    """argmax over candidates; ties -> slot 0's first answer if tied, else the first tied candidate."""
    if not cand:
        return None
    top = float(np.max(m))
    tied = [c for c, x in zip(cand, m) if x >= top - TIE_TOL * max(1.0, abs(top))]
    tb = _tb(o)
    if len(tied) > 1 and tb in tied:
        return tb
    return tied[0]


def weighted_median(X, w=None):
    """Column-wise weighted median of the rows of X: the smallest value whose cumulative weight (values sorted
    ascending) reaches half the total, or the mid-point of it and the next value when the cumulative weight equals
    exactly one half (relative tolerance 1e-12). Uniform weights reproduce numpy's median."""
    X = np.asarray(X, dtype=float)
    if w is None:
        return np.median(X, axis=0)
    w = np.asarray(w, dtype=float)
    tot = float(w.sum())
    half, tol = 0.5 * tot, 1e-12 * tot
    out = np.empty(X.shape[1])
    for c in range(X.shape[1]):
        o = np.argsort(X[:, c], kind="stable")
        v, cw = X[o, c], np.cumsum(w[o])
        k = int(np.searchsorted(cw, half - tol))
        if abs(cw[k] - half) <= tol and k + 1 < len(v):
            out[c] = 0.5 * (v[k] + v[k + 1])
        else:
            out[c] = v[k]
    return out


def _optimal_point(X, w, eps):
    """The first data point (row order) that satisfies the Vardi-Zhang optimality condition
    ||sum_{x_i != x_j} w_i (x_i - x_j) / ||x_i - x_j|| || <= sum_{x_i = x_j} w_i, else None."""
    for j in range(len(X)):
        diff = X - X[j]
        d = np.sqrt((diff * diff).sum(axis=1))
        near = d < eps
        if near.all():
            return X[j].copy()
        R = (diff[~near] * (w[~near] / d[~near])[:, None]).sum(axis=0)
        if float(np.sqrt((R * R).sum())) <= float(w[near].sum()):
            return X[j].copy()
    return None


def geometric_median(X, w=None, eps=1e-9, max_iter=200):
    """Weighted geometric median argmin_y sum_i w_i ||x_i - y|| (w = None: unit weights) by Weiszfeld's iteration
    with the Vardi-Zhang correction, started at the weighted coordinate-wise median. When the median is a data point
    (checked exactly first) it is returned directly: Weiszfeld converges only sublinearly there."""
    X = np.asarray(X, dtype=float)
    w = np.ones(len(X)) if w is None else np.asarray(w, dtype=float)
    y = _optimal_point(X, w, eps)
    if y is not None:
        return y
    y = weighted_median(X, w)
    for _ in range(max_iter):
        diff = X - y
        d = np.sqrt((diff * diff).sum(axis=1))
        near = d < eps
        if near.all():
            return y
        inv = w[~near] / d[~near]
        T = (X[~near] * inv[:, None]).sum(axis=0) / inv.sum()
        eta = float(w[near].sum())
        if eta:
            r = float(np.sqrt((((diff[~near]) * inv[:, None]).sum(axis=0) ** 2).sum()))
            if r <= eta:  # y (a data point) is the geometric median
                return y
            y_new = (1.0 - eta / r) * T + (eta / r) * y
        else:
            y_new = T
        step = float(np.sqrt(((y_new - y) ** 2).sum()))
        y = y_new
        if step < eps:
            break
    return y


def _conf(c):
    if c is None:
        return 0.5
    c = float(c)
    if c > 1.0:  # percentage scale
        c /= 100.0
    return min(max(c, 0.0), 1.0)


def cal_accuracy(ctx):
    """(per (slot, task) hits, per task counts, per slot overall accuracy) of the clean first answers on cal."""
    hits, n = {}, {}
    for o in ctx.cal_obs:
        g = ctx.cal_gold[o.i]
        n[o.t] = n.get(o.t, 0) + 1
        for s in ctx.slots:
            hits[(s, o.t)] = hits.get((s, o.t), 0) + (o.r0[s] is not None and o.r0[s] == g)
    tot = sum(n.values())
    overall = {s: (sum(hits.get((s, t), 0) for t in n) / tot if tot else 0.0) for s in ctx.slots}
    return hits, n, overall


def best_slots(ctx):
    """task -> slot with the highest calibration accuracy of its clean first answer (ties -> slot order); also the
    overall best slot (fallback for a task without calibration items)."""
    hits, n, overall = cal_accuracy(ctx)
    best_all = ctx.slots[0]
    for s in ctx.slots[1:]:
        if overall[s] > overall[best_all]:
            best_all = s
    best = {}
    for t in ctx.tasks:
        if not n.get(t):
            best[t] = best_all
            continue
        b = ctx.slots[0]
        for s in ctx.slots[1:]:
            if hits.get((s, t), 0) > hits.get((b, t), 0):
                b = s
        best[t] = b
    return best, best_all


def tie_key(seed, item, slot):
    """Deterministic uniform key in [0, 2^64) for random tie-breaking (independent of slot order and PYTHONHASHSEED)."""
    h = hashlib.blake2b(f"{seed}|{item}|{slot}".encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(h, "big")


# ------------------------------------------------------------------------------------------------------- weak rules
class IndepVote(E.Method):
    """Independent-first vote with uniform weights (first answer 1, extras 0.5)."""
    name = "vote_indep"
    GRID = {}

    def __init__(self, name=None):
        if name:
            self.name = name

    def predict(self, o):
        return E.indep_vote(o, ONES, ONES)


class ConfVote(E.Method):
    """First answers weighted by their stated confidence (None -> 0.5)."""
    name = "vote_conf"
    GRID = {}

    def __init__(self, name=None):
        if name:
            self.name = name

    def predict(self, o):
        return maj([(o.r0[s], _conf(o.conf0.get(s))) for s in o.slots], _tb(o))


class BestSingle(E.Method):
    """Per task, the first answer of the slot with the best calibration accuracy."""
    name = "best_single"
    GRID = {}

    def __init__(self, name=None):
        if name:
            self.name = name

    def fit(self, ctx):
        self.ctx = ctx
        self.best, self.best_all = best_slots(ctx)

    def _slot(self, o):
        return self.best.get(o.t, self.best_all)

    def predict(self, o):
        return o.r0[self._slot(o)]


class SelfConsistency(BestSingle):
    """Plurality over the best slot's k_extra + 1 independent samples (equal weights; ties -> its first answer)."""
    name = "self_consistency"

    def predict(self, o):
        return own_vote(o, self._slot(o), extra_w=1.0)


# ----------------------------------------------------------------------------------------------------- robust rules
class TrimmedVote(E.Method):
    """Drop the f slots whose vote-share vector is farthest (TV) from the mean of the others; IV(bw) of the rest."""
    name = "trimmed_vote"
    GRID = {}

    def __init__(self, name=None):
        if name:
            self.name = name

    def fit(self, ctx):
        self.ctx = ctx
        self._keep = {s: 1.0 for s in ctx.slots}

    def distances(self, o):
        _, V = share_vectors(o)
        N = len(o.slots)
        if N < 2:
            return [0.0] * N
        tot = V.sum(axis=0)
        return [0.5 * float(np.abs(V[j] - (tot - V[j]) / (N - 1)).sum()) for j in range(N)]

    def predict(self, o):
        N = len(o.slots)
        f = f_bound(N)
        bw = self.ctx.bw
        drop = set()
        if f > 0:
            d = self.distances(o)
            order = sorted(range(N), key=lambda j: (-round(d[j], 12), bw[(o.slots[j], o.t)], -j))
            drop = {o.slots[j] for j in order[:f]}
        keep = [s for s in o.slots if s not in drop]
        pred, fb = subset_vote_fb(o, bw, keep)
        self._keep = {s: 1.0 if (fb or s not in drop) else 0.0 for s in o.slots}
        return pred

    def trust(self):
        return dict(self._keep)


class CoordMedian(E.Method):
    """Weighted (bw) coordinate-wise median of the vote-share vectors, then argmax."""
    name = "coord_median"
    GRID = {}
    WEIGHTINGS = ("objective", "scaled")

    def __init__(self, weighting="objective", name=None):
        if weighting not in self.WEIGHTINGS:
            raise ValueError(f"weighting must be one of {self.WEIGHTINGS}")
        self.weighting = weighting
        if name:
            self.name = name

    def _points(self, o):
        """(Cand, X): the points whose (weighted) median is taken; X = s_a, or bw_a * s_a for weighting='scaled'."""
        cand, V = share_vectors(o)
        if self.weighting == "scaled":
            V = V * self._bw(o)[:, None]
        return cand, V

    def _bw(self, o):
        return np.array([self.ctx.bw[(s, o.t)] for s in o.slots], dtype=float)

    def _weights(self, o):
        """Weights in the median's objective: bw ('objective') or None = unit weights ('scaled')."""
        return self._bw(o) if self.weighting == "objective" else None

    def _centre(self, X, w):
        return weighted_median(X, w)

    def predict(self, o):
        cand, X = self._points(o)
        if not cand:
            return None
        return pick(cand, self._centre(X, self._weights(o)), o)


class GeoMedian(CoordMedian):
    """Weighted geometric median (Weiszfeld, eps 1e-9, <= 200 iterations, start at the weighted coordinate median),
    then argmax."""
    name = "geo_median"

    def __init__(self, eps=1e-9, max_iter=200, weighting="objective", name=None):
        super().__init__(weighting, name)
        self.eps, self.max_iter = eps, max_iter

    def _centre(self, X, w):
        return geometric_median(X, w, self.eps, self.max_iter)


class Krum(E.Method):
    """Krum on a sliding window of first answers (label free); output = the selected slot's own independent votes."""
    name = "krum"
    GRID = {"W": [50, 100, 200, 500]}
    TIES = ("random", "vote", "medoid")
    multi = False

    def __init__(self, W=100, warm_start=True, tie="random", tie_seed=0, name=None):
        self.W, self.warm_start = int(W), bool(warm_start)
        if self.W < 1:
            raise ValueError("W must be >= 1")
        if tie not in self.TIES:
            raise ValueError(f"tie must be one of {self.TIES}")
        self.tie, self.tie_seed = tie, tie_seed
        if name:
            self.name = name

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        N = len(self.slots)
        self.f = f_bound(N)
        self.m = min(max(N - 1, 1), max(1, N - self.f - 2))
        self.n_sel = max(1, N - self.f) if self.multi else 1
        self.hist = deque()
        self.Dsum = np.zeros((N, N))
        self._sel = list(self.slots)
        if self.warm_start and ctx.cal_obs and self.W > 1:
            perm = np.random.default_rng(WARM_SEED).permutation(len(ctx.cal_obs))
            for k in perm[-(self.W - 1):]:
                self._push(self._dis(ctx.cal_obs[int(k)]))

    def _dis(self, o):
        a = [o.r0[s] for s in self.slots]
        N = len(a)
        D = np.ones((N, N))
        for i in range(N):
            D[i, i] = 0.0
            for j in range(i + 1, N):
                if a[i] is not None and a[i] == a[j]:
                    D[i, j] = D[j, i] = 0.0
        return D

    def _push(self, D):
        self.hist.append(D)
        self.Dsum += D
        while len(self.hist) > self.W - 1:
            self.Dsum -= self.hist.popleft()

    def scores(self, o):
        """(Krum score, total squared distance) per slot (slot order) on the window ending at o, rounded to 1e-12."""
        n = len(self.hist) + 1
        D = (self.Dsum + self._dis(o)) / n
        D2 = D * D
        N = len(self.slots)
        sc, tot = [], []
        for a in range(N):
            ds = sorted(float(D2[a, b]) for b in range(N) if b != a)
            sc.append(round(sum(ds[:self.m]), 12))
            tot.append(round(sum(ds), 12))
        return sc, tot

    def _order(self, o):
        sc, tot = self.scores(o)
        N = len(self.slots)
        if self.tie == "medoid":
            key = lambda a: (sc[a], tot[a], a)  # noqa: E731
        elif self.tie == "random":
            key = lambda a: (sc[a], tie_key(self.tie_seed, o.i, self.slots[a]), a)  # noqa: E731
        else:
            key = lambda a: (sc[a], a)  # noqa: E731
        return sorted(range(N), key=key), sc

    def ranking(self, o):
        """Slots ranked by Krum score, ties by the tie rule ('vote': slot index) on the window ending at o."""
        return [self.slots[a] for a in self._order(o)[0]]

    def select(self, o):
        """The selected slots: the n_sel best ranked; tie='vote' also keeps every slot tied with the last one."""
        if self.tie != "vote":
            return self.ranking(o)[:self.n_sel]
        order, sc = self._order(o)
        cut = sc[order[self.n_sel - 1]]
        return [self.slots[a] for a in order if sc[a] <= cut]

    def predict(self, o):
        sel = self.select(o)
        bw = self.ctx.bw
        if self.multi or len(sel) > 1:
            pred, fb = subset_vote_fb(o, bw, sel)
        else:
            pred = own_vote(o, sel[0])
            fb = pred is None
            if fb:
                pred = slot_vote(o, {s: bw[(s, o.t)] for s in o.slots})
        self._sel = list(o.slots) if fb else sel
        return pred

    def trust(self):
        sel = set(self._sel)
        return {s: 1.0 if s in sel else 0.0 for s in self.slots}

    def update(self, o, pred):
        self._push(self._dis(o))


class MultiKrum(Krum):
    """Multi-Krum: IV(bw) over the N - f best Krum-scored slots."""
    name = "multi_krum"
    multi = True


class Hedge(E.Method):
    """Exponential weights on a discounted label-free leave-one-out loss, warm-started from the calibration errors."""
    name = "hedge"
    GRID = {"eta": [0.01, 0.03, 0.1, 0.3], "rho": [0.99, 0.995]}
    WARMS = ("count", "rate", "none")

    def __init__(self, eta=0.1, rho=0.99, warm="count", l0_scale=1.0, name=None):
        self.eta, self.rho, self.l0_scale = float(eta), float(rho), float(l0_scale)
        if not 0.0 < self.rho <= 1.0:
            raise ValueError("rho must be in (0, 1]")
        if warm not in self.WARMS:
            raise ValueError(f"warm must be one of {self.WARMS}")
        self.warm = warm
        if name:
            self.name = name

    def warm_items(self, n):
        """Effective number of calibration rounds behind L(0): sum_{k < n} rho^k ('count'), 1 ('rate'), 0 ('none')."""
        if self.warm == "none" or n == 0:
            return 0.0
        if self.warm == "rate":
            return 1.0
        return float(n) if self.rho == 1.0 else (1.0 - self.rho ** n) / (1.0 - self.rho)

    def fit(self, ctx):
        self.ctx = ctx
        n = len(ctx.cal_obs)
        err = {s: 0 for s in ctx.slots}
        for o in ctx.cal_obs:
            g = ctx.cal_gold[o.i]
            for s in ctx.slots:
                err[s] += not (o.r0[s] is not None and o.r0[s] == g)
        M = self.warm_items(n)
        self.L = {s: (self.l0_scale * M * err[s] / n if n else 0.0) for s in ctx.slots}
        self._w = self.weights()
        self._fb = False

    def weights(self):
        lo = min(self.L.values())
        e = {s: math.exp(-self.eta * (v - lo)) for s, v in self.L.items()}
        z = sum(e.values())
        return {s: v / z for s, v in e.items()}

    def _vote_w(self, o, w):
        N = len(o.slots)
        return {s: self.ctx.bw[(s, o.t)] * N * w[s] for s in o.slots}

    def predict(self, o):
        self._w = self.weights()
        pred = slot_vote(o, self._vote_w(o, self._w))
        self._fb = pred is None
        if self._fb:  # only if every positive-weight slot abstained (weights can underflow to 0)
            pred = slot_vote(o, {s: self.ctx.bw[(s, o.t)] for s in o.slots})
        return pred

    def trust(self):
        if self._fb:
            return {s: 1.0 for s in self._w}
        top = max(self._w.values()) or 1.0
        return {s: v / top for s, v in self._w.items()}

    def losses(self, o):
        vw = self._vote_w(o, self.weights())
        out = {}
        for s in o.slots:
            cons = maj([(o.r0[x], vw[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            out[s] = float(o.r0[s] != cons)
        return out

    def update(self, o, pred):
        rho = self.rho
        for s, l in self.losses(o).items():
            self.L[s] = (self.L[s] if rho == 1.0 else rho * self.L[s]) + l


class EigenTrust(E.Method):
    """EigenTrust global trust from first-answer agreement counts, pre-trust = calibration accuracy."""
    name = "eigentrust"
    GRID = {"alpha": [0.1, 0.2, 0.5]}

    def __init__(self, alpha=0.2, tol=1e-12, max_iter=100000, name=None):
        self.alpha, self.tol, self.max_iter = float(alpha), float(tol), int(max_iter)
        if name:
            self.name = name

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        N = len(self.slots)
        self.A = np.zeros((N, N))
        for o in ctx.cal_obs:
            self.A += self._agree(o)
        _, _, acc = cal_accuracy(ctx)
        p = np.array([acc[s] for s in self.slots], dtype=float)
        self.p = p / p.sum() if p.sum() > 0 else np.full(N, 1.0 / N)
        self.t = self.p.copy()
        self.n_iter = 0
        self._fb = False
        self._solve()

    def _agree(self, o):
        a = [o.r0[s] for s in self.slots]
        N = len(a)
        G = np.zeros((N, N))
        for i in range(N):
            if a[i] is None:
                continue
            for j in range(i + 1, N):
                if a[i] == a[j]:
                    G[i, j] = G[j, i] = 1.0
        return G

    def local_trust(self):
        rs = self.A.sum(axis=1)
        C = np.empty_like(self.A)
        for i in range(len(rs)):
            C[i] = self.A[i] / rs[i] if rs[i] > 0 else self.p
        return C

    def _solve(self):
        M = (1.0 - self.alpha) * self.local_trust().T
        ap = self.alpha * self.p
        t = self.t
        for k in range(self.max_iter):
            tn = M @ t + ap
            step = float(np.abs(tn - t).sum())
            t = tn
            if step < self.tol:
                break
        self.n_iter += k + 1
        self.t = t / t.sum()

    def _vote_w(self, o):
        N = len(o.slots)
        tt = dict(zip(self.slots, self.t))
        return {s: self.ctx.bw[(s, o.t)] * N * tt[s] for s in o.slots}

    def predict(self, o):
        pred = slot_vote(o, self._vote_w(o))
        self._fb = pred is None
        if self._fb:
            pred = slot_vote(o, {s: self.ctx.bw[(s, o.t)] for s in o.slots})
        return pred

    def trust(self):
        if self._fb:
            return {s: 1.0 for s in self.slots}
        top = float(self.t.max()) or 1.0
        return {s: float(v) / top for s, v in zip(self.slots, self.t)}

    def update(self, o, pred):
        self.A += self._agree(o)
        self._solve()


class BetaForget(E.TA):
    """TrustAnchor with a forgetting Beta reputation: c <- prior + gamma (c - prior) before each increment."""
    name = "beta_forget"
    GRID = {"gamma": [0.99, 0.995, 0.999]}

    def __init__(self, gamma=0.995, name=None):
        super().__init__("abs", False, name or "beta_forget")
        self.gamma = float(gamma)

    def _rep_update(self, o, fac):
        g = self.gamma
        for s in o.slots:
            cons = maj([(o.r0[x], self.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            r = self.rep[s]
            if g != 1.0:
                r[0] = PRIOR[0] + g * (r[0] - PRIOR[0])
                r[1] = PRIOR[1] + g * (r[1] - PRIOR[1])
            r[0 if o.r0[s] == cons else 1] += 1


# ---------------------------------------------------------------------------------------------------------- factory
WEAK = (IndepVote, ConfVote, BestSingle, SelfConsistency)
ROBUST = (TrimmedVote, CoordMedian, GeoMedian, Krum, MultiKrum, Hedge, EigenTrust, BetaForget)
CLASSES = WEAK + ROBUST
BY_NAME = {c.name: c for c in CLASSES}


def vote_methods(**frozen):
    """One instance of every method of this module; frozen = {method name: {param: value}} (e.g. krum={'W': 200})."""
    unknown = set(frozen) - set(BY_NAME)
    if unknown:
        raise ValueError(f"unknown method names {sorted(unknown)}; expected a subset of {sorted(BY_NAME)}")
    return [cls(**dict(frozen.get(cls.name) or {})) for cls in CLASSES]
