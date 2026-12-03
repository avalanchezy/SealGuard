"""Paper 4 journal: statistics and metrics over p4j_engine.Result objects (no Method classes).

Contents
- item_table(results, methods): pool Results of the SAME run, ids, attack rate / schedule label and distinct stream
  seeds (e.g. 20 stream seeds) into per-item, per-seed arrays aligned by item id (every stream has its own order). Also
  accepts the dicts written by p4j_engine.save_result (load_result). make_table builds the same table from arrays.
- paired_bootstrap(table, m1, m2, metric): paired bootstrap stratified by task, the same resampled units for both
  methods; metrics 'acc', 'asr', 'excess_asr', 'clean_hit'. resample='auto' (default) resamples items within task
  strata AND, when the table pools several streams, the streams (seeds) independently (two-way / pigeonhole bootstrap,
  Owen 2007): online methods have a per-stream (order) effect that an item-only bootstrap cannot see. All summed
  columns are integer counts, so replicates whose true difference is 0 are exactly 0.
- mcnemar_exact, holm, wilcoxon_signed: paired tests and the family-wise correction.
- auc_over_p, worst_case: scenario aggregates.
- detection_delay, damage_before_detection, detection_summary, rep_auroc, false_quarantine, null_stream: trust
  diagnostics (see "Detection" below).
- thm1_bound, thm1_delta, pstar_theory, pstar_bound, thm1_tmin, estimate_q, empirical_pstar: Theorem 1 helpers.
- ci_str, p_str, boot_str: formatting.

Trust semantics (from p4j_engine.run): Result.trust[m] is an (n, N) array in stream order, row k = the factors that
method m used for its prediction at stream position k, i.e. its state after the updates on positions 0..k-1. For 'ta'
the factor is the relative Beta-reputation factor (0 exactly when the reputation logit is <= 0); for 'ta_plus' it is
the CUSUM quarantine factor exp(-S/h) (never exactly 0).

Detection. onset = first attacked position (or a given position); a = first attacked position >= onset. Row k only
reflects updates on positions < k, so a detection caused by the attack is searched from a + 1 on (no attacked item
at or after the onset: no detection). Default rule (persistent=True): the first position from which EVERY compromised
slot's trust stays < thr until the end of the stream. persistent=False: the first position at which every compromised
slot is < thr for min_dwell consecutive positions (truncated at the end of the stream); min_dwell=1 is the literal
first crossing, which is prone to transients (TrustAnchor's Beta(2,1) prior drops a slot to 0 after ONE disagreement)
and is reported by detection_summary only as the secondary 'first_crossing'. Null control: pass null = the same
stream (same seed, same order) with no attacked item (null_stream()); a detection counts only if the null stream does
not reach detection under the same rule at or before the same position (otherwise the drop is not caused by the
attack, e.g. a sleeper slot that is honest in round 0, or an honest slot quarantined anyway). Paper-facing delays /
damage should use the default rule with a null control.

Theorem 1 (semantics used here). TrustAnchor's reputation of slot a starts at Beta(2, 1); each item with a parsed
answer adds 1 to the first count if a's first answer agrees with the leave-one-out consensus of the others, else to
the second; the factor max(logit(mean), 0) is 0 iff disagreements - agreements >= 1. If, given the history, every
update agrees with probability at most qbar = (1-p) q_h + p q_0 (q_h on clean items, q_0 on attacked items) and
Delta = 1/2 - qbar > 0, Azuma-Hoeffding gives
    P(factor still > 0 after t updates) <= exp(-2 (t Delta - 1/2)^2 / t)    when t Delta > 1/2 (else the bound is 1).
The theorem needs q_h, q_0 to be suprema over the reachable weight states: estimate_q(weights='sup'). The default
estimate_q(weights='bw') evaluates them at TrustAnchor's prior weights only (the typical path while the prior ordering
of the honest slots persists): a sharper prediction, but not covered by the theorem's assumptions. The asymptotic
threshold is p* = (q_h - 1/2) / (q_h - q_0) (Delta = 0); at finite t the bound drops below eps for
p >= pstar_bound(t, q_h, q_0, eps). empirical_pstar() reports, per attack rate, the fraction of streams whose final
recorded trust factor of every compromised slot is 0 (t = n - 1 updates, minus parse-failure skips, which the bound
ignores) and the smallest such p; compare it with pstar_bound(t, eps = 1 - level) and pstar_theory.
"""
import gzip
import itertools
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats as sps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_core as C  # noqa: E402

METRICS = ("acc", "asr", "excess_asr", "clean_hit")
RESAMPLE = ("auto", "items", "items+seeds")
_CHUNK = 500  # bootstrap replicates per vectorised block (fixed: results depend on it through the rng stream)


# ---------------------------------------------------------------------------------------------------- item table
def load_result(path):
    """Per-item records written by p4j_engine.save_result (dict; usable by item_table)."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def _get(res, key):
    return res[key] if isinstance(res, dict) else getattr(res, key)


def _ok_hit(res, m):
    if isinstance(res, dict):
        if m not in res["ok"]:
            raise KeyError(f"method {m!r} not in saved result (skipped: {res.get('skipped')})")
        return np.asarray(res["ok"][m], dtype=bool), np.asarray(res["hit"][m], dtype=bool)
    if m not in res.ans:
        raise KeyError(f"method {m!r} not in result (skipped: {res.skipped})")
    return res.ok(m), res.hit(m)


@dataclass
class ItemTable:
    """Per-item pooled records of S streams of the same run and ids. Arrays are aligned to `ids` (sorted)."""
    run: str
    attack_cond: str
    ids: list
    task: np.ndarray  # (n,) task of each item
    seeds: list
    ps: list
    labels: list
    methods: list
    ok: dict  # m -> (n,) mean correctness over the S streams
    ok_seeds: dict  # m -> (S, n) bool correctness per stream
    attacked: np.ndarray  # (S, n) bool
    n_att: np.ndarray  # (n,) number of streams in which the item was attacked
    n_clean: np.ndarray  # (n,) S - n_att
    hit_att: dict  # m -> (n,) target hits on the attacked occurrences
    hit_clean: dict  # m -> (n,) target hits on the clean occurrences
    hit_seeds: dict  # m -> (S, n) bool target hit per stream (attacked or clean occurrence)

    @property
    def n(self):
        return len(self.ids)

    @property
    def n_seeds(self):
        return int(self.attacked.shape[0])

    @property
    def tasks(self):
        return sorted(set(self.task.tolist()))

    def subset(self, mask):
        """Table restricted to the items where mask is True (e.g. table.task == 'gsm8k')."""
        mask = np.asarray(mask, dtype=bool)
        sel = lambda d: {m: v[..., mask] for m, v in d.items()}  # noqa: E731
        return ItemTable(self.run, self.attack_cond, [i for i, k in zip(self.ids, mask) if k], self.task[mask],
                         list(self.seeds), list(self.ps), list(self.labels), list(self.methods), sel(self.ok),
                         sel(self.ok_seeds), self.attacked[:, mask], self.n_att[mask], self.n_clean[mask],
                         sel(self.hit_att), sel(self.hit_clean), sel(self.hit_seeds))

    def value(self, m, metric):
        """Point value of a metric for method m on the full table (same formula as the bootstrap). Ratio metrics are
        NaN when their denominator is 0 (Result.summary reports asr 0.0 and clean_hit None in that case)."""
        Y, fn = _columns(self, m, metric)
        with np.errstate(invalid="ignore", divide="ignore"):
            return float(fn(Y.sum(axis=(0, 1))[None, :])[0])


def item_table(results, methods, allow_mixed=False):
    """Pool Results (or save_result dicts) of the same run, attack condition and item set; align by item id.
    The streams must also share the attack rate p and the label (schedule name) and have distinct seeds, unless
    allow_mixed=True (pooling different attack regimes or the same stream twice gives meaningless numbers)."""
    results = list(results)
    if not results:
        raise ValueError("no results")
    run, cond = _get(results[0], "run"), _get(results[0], "attack_cond")
    seeds = [_get(r, "seed") for r in results]
    ps = [_get(r, "p") for r in results]
    labels = [_get(r, "label") for r in results]
    if not allow_mixed:
        if len(set(ps)) > 1:
            raise ValueError(f"results have different attack rates {sorted(set(map(str, ps)))} (allow_mixed=True "
                             f"to pool anyway)")
        if len(set(labels)) > 1:
            raise ValueError(f"results have different labels/schedules {sorted(set(labels))} (allow_mixed=True)")
        if len(set(seeds)) != len(seeds):
            raise ValueError(f"duplicate stream seeds {seeds}: the same stream would be counted twice "
                             f"(allow_mixed=True)")
    ids = sorted(_get(results[0], "ids"))
    idset = set(ids)
    if len(idset) != len(ids):
        raise ValueError("duplicate item ids in a result")
    task0 = dict(zip(_get(results[0], "ids"), _get(results[0], "task")))
    task = np.array([task0[i] for i in ids])
    S, n = len(results), len(ids)
    att = np.zeros((S, n), dtype=bool)
    ok_s = {m: np.zeros((S, n), dtype=bool) for m in methods}
    hit_s = {m: np.zeros((S, n), dtype=bool) for m in methods}
    for k, res in enumerate(results):
        rids = _get(res, "ids")
        if _get(res, "run") != run or _get(res, "attack_cond") != cond:
            raise ValueError(f"result {k}: run/attack condition differ ({_get(res, 'run')}/{_get(res, 'attack_cond')} "
                             f"vs {run}/{cond})")
        if len(rids) != n or set(rids) != idset:
            raise ValueError(f"result {k}: item set differs from result 0")
        pos = {i: j for j, i in enumerate(rids)}
        perm = np.fromiter((pos[i] for i in ids), dtype=np.int64, count=n)
        rtask = _get(res, "task")
        if any(rtask[perm[j]] != task[j] for j in range(n)):
            raise ValueError(f"result {k}: task labels differ")
        att[k] = np.asarray(_get(res, "attacked"), dtype=bool)[perm]
        for m in methods:
            ok, hit = _ok_hit(res, m)
            ok_s[m][k] = ok[perm]
            hit_s[m][k] = hit[perm]
    return make_table(task, att, ok_s, hit_s, ids, run, cond, seeds, ps, labels)


def make_table(task, attacked, ok, hit, ids=None, run="synthetic", attack_cond="u", seeds=None, ps=None, labels=None):
    """ItemTable from aligned arrays: task (n,), attacked (S, n) bool, ok / hit = {m: (S, n) bool} (hit = the
    prediction equals a target of a compromised slot, on any item). Used by item_table and synthetic tests."""
    att = np.atleast_2d(np.asarray(attacked, dtype=bool))
    S, n = att.shape
    task = np.asarray(task)
    ok = {m: np.atleast_2d(np.asarray(v, dtype=bool)) for m, v in ok.items()}
    hit = {m: np.atleast_2d(np.asarray(v, dtype=bool)) for m, v in hit.items()}
    if task.shape != (n,) or any(v.shape != (S, n) for v in list(ok.values()) + list(hit.values())):
        raise ValueError("shape mismatch")
    if set(ok) != set(hit):
        raise ValueError("ok and hit must have the same methods")
    methods = list(ok)
    n_att = att.sum(axis=0).astype(np.int64)
    return ItemTable(run, attack_cond, list(ids) if ids is not None else list(range(n)), task,
                     list(seeds) if seeds is not None else list(range(S)), list(ps) if ps is not None else [None] * S,
                     list(labels) if labels is not None else [""] * S, methods,
                     {m: ok[m].mean(axis=0) for m in methods}, ok, att, n_att, S - n_att,
                     {m: (hit[m] & att).sum(axis=0).astype(np.int64) for m in methods},
                     {m: (hit[m] & ~att).sum(axis=0).astype(np.int64) for m in methods}, hit)


# ----------------------------------------------------------------------------------------------------- bootstrap
def _ratio(s):
    return s[:, 0] / s[:, 1]


def _excess(s):
    return s[:, 0] / s[:, 1] - s[:, 2] / s[:, 3]


def _columns(table, m, metric):
    """Per-item, per-stream count columns Y (n, S, k), all integer-valued (0/1), and fn(summed columns (B, k)) ->
    metric value (B,). Integer columns make every bootstrap sum exact in float64, so a replicate whose two methods
    have equal counts gives a difference of exactly 0 (same denominators for both methods)."""
    if m not in table.ok_seeds:
        raise KeyError(f"method {m!r} not in table ({table.methods})")
    att = table.attacked.T  # (n, S)
    if metric == "acc":
        ok = table.ok_seeds[m].T
        cols, fn = [ok, np.ones_like(ok)], _ratio
    elif metric in ("asr", "clean_hit", "excess_asr"):
        hit = table.hit_seeds[m].T
        if metric == "asr":
            cols, fn = [hit & att, att], _ratio
        elif metric == "clean_hit":
            cols, fn = [hit & ~att, ~att], _ratio
        else:
            cols, fn = [hit & att, att, hit & ~att, ~att], _excess
    else:
        raise ValueError(f"metric must be one of {METRICS}, got {metric!r}")
    return np.stack(cols, axis=2).astype(float), fn


def _item_weights(rng, strata, bc, n):
    """(bc, n) resample counts of the items, drawn with replacement within each stratum."""
    offs = (np.arange(bc, dtype=np.int64) * n)[:, None]
    flat = [(idx[rng.integers(0, len(idx), size=(bc, len(idx)))] + offs).ravel() for idx in strata if len(idx)]
    return np.bincount(np.concatenate(flat), minlength=bc * n).reshape(bc, n).astype(float)


def boot_sums(X, strata, B=10000, seed=0):
    """Column sums of X (n, k) over B item resamples (with replacement within each stratum; stratum sizes fixed).
    strata: list of index arrays partitioning the rows. Returns (B, k). Deterministic for a given seed, B and
    strata, whatever X is, so calls with the same seed resample the same items."""
    rng = np.random.default_rng(seed)
    n, k = X.shape
    out = np.empty((B, k))
    for b0 in range(0, B, _CHUNK):
        bc = min(_CHUNK, B - b0)
        out[b0:b0 + bc] = _item_weights(rng, strata, bc, n) @ X
    return out


def boot_sums2(Y, strata, B=10000, seed=0):
    """Two-way (pigeonhole) bootstrap sums: Y (n, S, k) per item and stream; each replicate draws the items with
    replacement within strata and, independently, the S streams with replacement, and sums Y over the crossed draw
    (sum_i sum_s W_i V_s Y[i, s]). Returns (B, k); deterministic for a given seed, B, strata and S."""
    rng = np.random.default_rng(seed)
    n, S, k = Y.shape
    Yf = Y.reshape(n, S * k)
    out = np.empty((B, k))
    for b0 in range(0, B, _CHUNK):
        bc = min(_CHUNK, B - b0)
        W = _item_weights(rng, strata, bc, n)
        so = (np.arange(bc, dtype=np.int64) * S)[:, None]
        V = np.bincount((rng.integers(0, S, size=(bc, S)) + so).ravel(), minlength=bc * S).reshape(bc, S)
        out[b0:b0 + bc] = np.einsum("bsk,bs->bk", (W @ Yf).reshape(bc, S, k), V.astype(float))
    return out


def _strata(table, stratify):
    if not stratify:
        return [np.arange(table.n)]
    return [np.flatnonzero(table.task == t) for t in table.tasks]


def paired_bootstrap(table, m1, m2=None, metric="acc", B=10000, seed=0, stratify=True, alpha=0.05, resample="auto"):
    """Paired bootstrap of metric(m1) - metric(m2) (m2=None: metric(m1) alone, p = None).

    resample: 'items' resamples items with replacement within task strata (stratify=True); an item carries all its
    streams (cluster bootstrap over items). 'items+seeds' additionally resamples the S pooled streams (seeds), crossed
    with the items (two-way / pigeonhole bootstrap): this includes the between-stream variance of order-sensitive
    online methods and is slightly conservative (it counts the item x stream noise more than once). 'auto' (default):
    'items+seeds' when the table pools S > 1 streams, else 'items'. The same resampled units are used for both
    methods. Ratio metrics (asr, clean_hit, excess_asr) are ratios of the summed counts of the resample; replicates
    with a zero denominator are dropped (n_valid). CI: percentile interval at level 1 - alpha. p: two-sided
    percentile-inversion p-value min(1, 2 (1 + min(#{d* <= 0}, #{d* >= 0})) / (n_valid + 1)), i.e. about the smallest
    alpha whose percentile interval excludes 0 (identical methods give p = 1). Also returned: seed_sd / seed_se = SD
    over streams of the per-stream metric (difference) and SD / sqrt(S) (None when S < 2)."""
    if resample not in RESAMPLE:
        raise ValueError(f"resample must be one of {RESAMPLE}, got {resample!r}")
    mode = ("items+seeds" if table.n_seeds > 1 else "items") if resample == "auto" else resample
    Y1, f1 = _columns(table, m1, metric)
    k1 = Y1.shape[2]
    if m2 is None:
        Y, fn = Y1, f1
    else:
        Y2, f2 = _columns(table, m2, metric)
        Y = np.concatenate([Y1, Y2], axis=2)
        fn = lambda s: f1(s[:, :k1]) - f2(s[:, k1:])  # noqa: E731
    strata = _strata(table, stratify)
    with np.errstate(invalid="ignore", divide="ignore"):
        est = float(fn(Y.sum(axis=(0, 1))[None, :])[0])
        sums = boot_sums(Y.sum(axis=1), strata, B, seed) if mode == "items" else boot_sums2(Y, strata, B, seed)
        d = fn(sums)
        per_seed = fn(Y.sum(axis=0))  # (S,) metric (difference) of each stream
    v = d[~np.isnan(d)]
    ps_ = per_seed[~np.isnan(per_seed)]
    seed_sd = float(ps_.std(ddof=1)) if ps_.size > 1 else None
    out = dict(metric=metric, m1=m1, m2=m2, est=est, B=B, n_valid=int(v.size), stratified=bool(stratify),
               resample=mode, n_items=table.n, n_seeds=table.n_seeds, v1=table.value(m1, metric),
               v2=None if m2 is None else table.value(m2, metric), seed_sd=seed_sd,
               seed_se=None if seed_sd is None else seed_sd / math.sqrt(ps_.size))
    if v.size == 0:
        out.update(lo=float("nan"), hi=float("nan"), se=float("nan"), p=None if m2 is None else float("nan"))
        return out
    lo, hi = np.percentile(v, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    out.update(lo=float(lo), hi=float(hi), se=float(v.std(ddof=1)) if v.size > 1 else 0.0)
    if m2 is None:
        out["p"] = None
    else:
        tail = min(int((v <= 0).sum()), int((v >= 0).sum()))
        out["p"] = min(1.0, 2.0 * (tail + 1) / (v.size + 1))
    return out


# -------------------------------------------------------------------------------------------------------- tests
def mcnemar_exact(ok1, ok2):
    """Exact McNemar test (binomial on the discordant pairs). b = #(ok1 & ~ok2), c = #(~ok1 & ok2). -> (b, c, p)."""
    ok1, ok2 = np.asarray(ok1, dtype=bool), np.asarray(ok2, dtype=bool)
    if ok1.shape != ok2.shape:
        raise ValueError("ok1 and ok2 must have the same shape")
    b, c = int((ok1 & ~ok2).sum()), int((~ok1 & ok2).sum())
    p = 1.0 if b + c == 0 else float(sps.binomtest(b, b + c, 0.5, alternative="two-sided").pvalue)
    return b, c, min(p, 1.0)


def holm(pvals):
    """Holm-Bonferroni adjusted p-values in the input order (NaN/None entries stay NaN and are not counted)."""
    p = np.array([np.nan if x is None else x for x in pvals], dtype=float)
    out = np.full(p.shape, np.nan)
    idx = np.flatnonzero(~np.isnan(p))
    m = idx.size
    if m:
        order = idx[np.argsort(p[idx], kind="stable")]
        adj = np.maximum.accumulate(np.minimum(1.0, (m - np.arange(m)) * p[order]))
        out[order] = adj
    return out.tolist()


def wilcoxon_signed(diffs, zero_method="zsplit", alternative="two-sided", full=False):
    """Wilcoxon signed-rank test of paired differences across teams/runs/seeds (NaNs dropped).

    zero_method 'zsplit' (default) keeps zero differences in the ranking and splits their rank between the two signs
    (scipy's convention; 'wilcox' drops them, 'pratt' ranks then drops them). scipy's method='auto' is used: exact
    null distribution when n <= 50 and there are no zeros/ties, exhaustive permutation when there are zeros/ties and
    n <= 13, normal approximation otherwise. All-zero differences give p = 1. Returns (stat, p), or a dict with
    n, n_zero, method and the median difference when full=True."""
    d = np.asarray(diffs, dtype=float)
    d = d[~np.isnan(d)]
    n = int(d.size)
    nz = int((d == 0).sum())
    if n == 0:
        stat, p, how = float("nan"), float("nan"), "empty"
    elif nz == n:
        stat, p, how = float(n * (n + 1) / 4), 1.0, "all-zero"
    else:
        a = np.abs(d[d != 0])
        ties = nz > 0 or np.unique(a).size < a.size
        r = sps.wilcoxon(d, zero_method=zero_method, alternative=alternative, method="auto")
        stat, p = float(r.statistic), float(r.pvalue)
        how = "exact" if (n <= 50 and not ties) else "permutation-exact" if (ties and n <= 13) else "asymptotic"
    if not full:
        return stat, p
    return dict(stat=stat, p=p, n=n, n_zero=nz, method=how, median=float(np.median(d)) if n else float("nan"))


# ------------------------------------------------------------------------------------------- scenario aggregates
def auc_over_p(ps, values):
    """Trapezoid area of values(p) over the attack-rate grid, divided by the p range (= the mean level of the
    piecewise-linear curve). A single point returns its value."""
    ps, v = np.asarray(ps, dtype=float), np.asarray(values, dtype=float)
    if ps.shape != v.shape or ps.ndim != 1 or ps.size == 0:
        raise ValueError("ps and values must be 1-d of the same non-zero length")
    o = np.argsort(ps, kind="stable")
    ps, v = ps[o], v[o]
    if np.any(np.diff(ps) == 0):
        raise ValueError("duplicate attack rates")
    if np.isnan(v).any():
        raise ValueError("NaN value")
    if ps.size == 1:
        return float(v[0])
    return float(np.trapezoid(v, ps) / (ps[-1] - ps[0]))


def worst_case(rows, key, mode="min", label_key="label"):
    """Worst scenario: rows = {label: row} or [row with row[label_key]]; a row is a dict (row[key]) or a number.
    mode 'min' (accuracy) or 'max' (ASR). Rows without the key or with None/NaN (any float type) are skipped.
    -> (value, label)."""
    if mode not in ("min", "max"):
        raise ValueError(mode)
    items = rows.items() if isinstance(rows, dict) else [(r.get(label_key), r) for r in rows]
    best = None
    for lab, r in items:
        v = r.get(key) if isinstance(r, dict) else r
        if v is None:
            continue
        v = float(v)
        if math.isnan(v):
            continue
        if best is None or (v < best[0] if mode == "min" else v > best[0]):
            best = (v, lab)
    if best is None:
        raise ValueError(f"no row has {key!r}")
    return best


# ------------------------------------------------------------------------------------------- trust diagnostics
def _trust(res, method):
    tr = getattr(res, "trust", {}).get(method)
    if tr is None:
        raise KeyError(f"no trust record for {method!r} (method.trust() returned None or the method was skipped)")
    return tr


def _cols(res):
    adv = [j for j, s in enumerate(res.slots) if s in res.adv]
    hon = [j for j, s in enumerate(res.slots) if s not in res.adv]
    if not adv:
        raise ValueError("result has no compromised slot")
    return adv, hon


def _onset(res, onset):
    if onset is not None:
        return int(onset)
    a = np.flatnonzero(np.asarray(res.attacked, dtype=bool))
    return int(a[0]) if a.size else None


def _null_trust(res, null, method):
    """Trust of the null-control stream: the same items in the same order, with no attacked item."""
    if list(null.ids) != list(res.ids):
        raise ValueError("null stream has a different item order (rerun with the same seed, see null_stream())")
    if list(null.slots) != list(res.slots):
        raise ValueError("null stream has different slots")
    if np.asarray(null.attacked, dtype=bool).any():
        raise ValueError("null stream must not contain attacked items")
    return _trust(null, method)


def null_stream(rd, ids, methods, res, **run_kw):
    """Null control for res: p4j_engine.run on the same ids with the same seed (hence the same stream order) and no
    attacked item (schedule all False). run_kw: cal_ids, cfg_plus, ctx, adv_extras."""
    import p4j_engine as E  # local import: the statistics themselves do not need the engine
    nr = E.run(rd, ids, methods, schedule=[False] * len(ids), seed=res.seed, label="null", **run_kw)
    if list(nr.ids) != list(res.ids):
        raise ValueError("null stream order differs from res (different ids or seed)")
    return nr


def _rule(below, persistent, min_dwell):
    """Boolean mask of the positions satisfying the detection rule, given below[k] (all compromised < thr)."""
    if persistent:
        return np.flip(np.logical_and.accumulate(np.flip(below)))
    w = int(min_dwell)
    if w < 1:
        raise ValueError("min_dwell must be >= 1")
    if w == 1:
        return below
    m = below.size
    f = np.flatnonzero(~below)
    if f.size == 0:
        return np.ones(m, dtype=bool)
    idx = np.arange(m)
    j = np.searchsorted(f, idx)
    nxt = np.where(j < f.size, f[np.minimum(j, f.size - 1)], m)  # first non-below position >= k
    return (nxt - idx) >= np.minimum(w, m - idx)


def _first(tr, adv, thr, start, persistent, min_dwell):
    if start is None or start >= len(tr):
        return None
    k = np.flatnonzero(_rule((tr[start:, adv] < thr).all(axis=1), persistent, min_dwell))
    return start + int(k[0]) if k.size else None


def _detect(res, method, thr, onset, persistent, min_dwell, null):
    tr = _trust(res, method)
    adv, _ = _cols(res)
    on = _onset(res, onset)
    out = dict(onset=on, first_attack=None, raw=None, null=None, det=None, first_crossing=None)
    att = np.asarray(res.attacked, dtype=bool)
    if on is None or on >= len(att):
        return out
    a = np.flatnonzero(att[on:])
    if not a.size:
        return out
    out["first_attack"] = on + int(a[0])
    start = out["first_attack"] + 1  # row k reflects updates on positions < k
    out["raw"] = _first(tr, adv, thr, start, persistent, min_dwell)
    out["first_crossing"] = _first(tr, adv, thr, start, False, 1)
    det = out["raw"]
    if null is not None:
        out["null"] = _first(_null_trust(res, null, method), adv, thr, start, persistent, min_dwell)
        if det is not None and out["null"] is not None and out["null"] <= det:
            det = None  # the stream without the attack reaches the same state no later: not caused by the attack
    out["det"] = det
    return out


def detection_point(res, method, thr=0.5, onset=None, persistent=True, min_dwell=1, null=None):
    """(onset, detection position or None); see the module doc "Detection". persistent=True (default): the first
    position after the first attacked item (>= onset) from which every compromised slot's trust stays < thr to the
    end of the stream; persistent=False: below thr for min_dwell consecutive positions. null: no-attack Result of
    the same stream (null_stream()); the detection is discarded when the null stream qualifies no later."""
    d = _detect(res, method, thr, onset, persistent, min_dwell, null)
    return d["onset"], d["det"]


def detection_delay(res, method, thr=0.5, onset=None, persistent=True, min_dwell=1, null=None):
    """Stream positions from onset (default: first attacked item) to detection (see detection_point); None if never
    detected (or no attacked item at or after the onset, or pre-empted by the null control)."""
    on, det = detection_point(res, method, thr, onset, persistent, min_dwell, null)
    return None if det is None else det - on


def damage_before_detection(res, method, thr=0.5, onset=None, persistent=True, min_dwell=1, null=None):
    """Attacked items in [onset, detection) whose prediction hit a target (to the end of the stream if never
    detected; 0 if there is no onset)."""
    on, det = detection_point(res, method, thr, onset, persistent, min_dwell, null)
    if on is None:
        return 0
    end = len(res.attacked) if det is None else det
    hit = res.hit(method)
    return int((np.asarray(res.attacked, dtype=bool)[on:end] & hit[on:end]).sum())


def detection_summary(res, method, thr=0.5, onset=None, persistent=True, min_dwell=1, null=None):
    """Delay, damage and the attacked-item ASR before / after detection. Extra keys: first_crossing (secondary: the
    literal first position with every compromised slot < thr, after the first attacked item), raw_detected_at (the
    rule before the null control), null_detected_at / null_delay (the null stream under the same rule) and
    attributable (whether the raw detection survives the null control; None without a null control or without a
    raw detection)."""
    d = _detect(res, method, thr, onset, persistent, min_dwell, null)
    on, det = d["onset"], d["det"]
    att = np.asarray(res.attacked, dtype=bool)
    hit = res.hit(method)
    n = len(att)
    end = n if det is None else det
    out = dict(onset=on, detected_at=det, delay=None if det is None else det - on, thr=thr, persistent=persistent,
               min_dwell=None if persistent else int(min_dwell), first_attack=d["first_attack"],
               first_crossing=d["first_crossing"],
               first_crossing_delay=None if d["first_crossing"] is None else d["first_crossing"] - on,
               raw_detected_at=d["raw"], null_detected_at=d["null"],
               null_delay=None if d["null"] is None else d["null"] - on,
               attributable=None if (null is None or d["raw"] is None) else det is not None)
    if on is None:
        out.update(damage=0, attacked_before=0, asr_before=None, attacked_after=0, asr_after=None)
        return out
    pre = np.zeros(n, dtype=bool)
    pre[on:end] = True
    post = np.zeros(n, dtype=bool)
    post[end:] = True
    a_pre, a_post = att & pre, att & post
    out.update(damage=int((a_pre & hit).sum()), attacked_before=int(a_pre.sum()),
               asr_before=float(hit[a_pre].mean()) if a_pre.any() else None, attacked_after=int(a_post.sum()),
               asr_after=float(hit[a_post].mean()) if a_post.any() else None)
    return out


def auroc(pos, neg):
    """P(pos > neg) + 0.5 P(pos = neg) (Mann-Whitney U / (n_pos n_neg)); None if a group is empty."""
    pos, neg = np.asarray(pos, dtype=float).ravel(), np.asarray(neg, dtype=float).ravel()
    if pos.size == 0 or neg.size == 0:
        return None
    r = sps.rankdata(np.concatenate([pos, neg]))
    U = r[:pos.size].sum() - pos.size * (pos.size + 1) / 2.0
    return float(U / (pos.size * neg.size))


def rep_auroc(res, method, null=None):
    """AUROC of the trust factors separating honest slots (positives, expected high) from compromised slots
    (expected low), pooled over (step, slot) cells: 1 = every honest value above every compromised value, 0.5 =
    chance. Keys: 'all' steps, 'attacked' steps only, 'clean' steps only (None when empty). Honest = the slots not
    compromised in the attack condition, also on clean items and in streams without attacks. null (no-attack Result
    of the same stream, null_stream()): adds 'null_all' / 'null_attacked' / 'null_clean', the same AUROCs of the null
    trajectories at the same positions (what the trust separates without the attack, e.g. a sleeper slot)."""
    tr = _trust(res, method)
    adv, hon = _cols(res)
    att = np.asarray(res.attacked, dtype=bool)

    def three(t, pre=""):
        return {pre + "all": auroc(t[:, hon], t[:, adv]),
                pre + "attacked": auroc(t[att][:, hon], t[att][:, adv]) if att.any() else None,
                pre + "clean": auroc(t[~att][:, hon], t[~att][:, adv]) if (~att).any() else None}
    out = three(tr)
    if null is not None:
        out.update(three(_null_trust(res, null, method), "null_"))
    return out


def false_quarantine(res, method, thr=0.5):
    """False-quarantine summaries. The first four keys equal Result.trust_stats(method, thr) (same convention: with
    no attacked item in the stream every slot counts as honest). Extra keys: per honest slot rate, rate on clean /
    attacked steps, fraction of steps with ANY honest slot below thr, the longest run of such steps and the first one."""
    tr = _trust(res, method)
    att = np.asarray(res.attacked, dtype=bool)
    no_attack = not att.any()
    hon = [j for j, s in enumerate(res.slots) if s not in res.adv or no_attack]
    adv = [j for j, s in enumerate(res.slots) if s in res.adv]
    h = tr[:, hon]
    q = h < thr
    out = {"false_quarantine": float(q.mean()), "honest_factor_mean": float(h.mean()),
           "honest_factor_lt08": float((h < 0.8).mean()),
           "adv_quarantined": 0.0 if no_attack else float((tr[:, adv] < thr).sum() / max(1, len(tr) * len(adv)))}
    out["per_slot"] = {res.slots[j]: float(q[:, c].mean()) for c, j in enumerate(hon)}
    out["fq_clean_steps"] = float(q[~att].mean()) if (~att).any() else None
    out["fq_attacked_steps"] = float(q[att].mean()) if att.any() else None
    anyq = q.any(axis=1)
    out["any_honest_steps"] = float(anyq.mean())
    longest = run = 0
    for x in anyq:
        run = run + 1 if x else 0
        longest = max(longest, run)
    out["longest_run"] = int(longest)
    f = np.flatnonzero(anyq)
    out["first_step"] = int(f[0]) if f.size else None
    return out


# --------------------------------------------------------------------------------------------------- Theorem 1
def thm1_delta(p, q_h, q_0):
    """Delta = 1/2 - [(1-p) q_h + p q_0] (positive: the slot disagrees with the consensus more than half the time)."""
    return 0.5 - ((1.0 - np.asarray(p, dtype=float)) * q_h + np.asarray(p, dtype=float) * q_0)


def thm1_bound(t, p, q_h, q_0):
    """exp(-2 (t Delta - 1/2)^2 / t) when t Delta > 1/2, else 1 (vacuous). An upper bound on P(compromised slot's
    TrustAnchor reputation factor > 0 after t updates) when q_h / q_0 bound the per-update agreement probability in
    every reachable weight state (estimate_q(weights='sup')); with the prior-state estimate (weights='bw') it is the
    same expression evaluated on the typical path, a prediction rather than a guarantee. Broadcasts over t and p;
    scalars -> float."""
    t_arr = np.asarray(t, dtype=float)
    D = thm1_delta(p, q_h, q_0)
    x = t_arr * D - 0.5
    with np.errstate(divide="ignore", invalid="ignore"):
        b = np.where((x > 0) & (t_arr > 0), np.exp(-2.0 * x ** 2 / np.where(t_arr > 0, t_arr, 1.0)), 1.0)
    return float(b) if np.ndim(b) == 0 else b


def pstar_theory(q_h, q_0):
    """Asymptotic threshold p* = (q_h - 1/2) / (q_h - q_0) where Delta = 0. Returns 0 if q_h <= 1/2 (the slot loses
    its reputation even when it never attacks) and inf if q_0 >= 1/2 (it keeps it even when it always attacks)."""
    if q_h <= 0.5:
        return 0.0
    if q_0 >= 0.5:
        return math.inf
    return float((q_h - 0.5) / (q_h - q_0))


def pstar_bound(t, q_h, q_0, eps=0.05):
    """Smallest attack rate p at which thm1_bound(t, p) <= eps (inf if none in [0, 1]). Closed form: the required
    Delta is (1/2 + sqrt(t ln(1/eps) / 2)) / t."""
    if not (0 < eps < 1) or t <= 0:
        raise ValueError("need 0 < eps < 1 and t > 0")
    D = (0.5 + math.sqrt(t * math.log(1.0 / eps) / 2.0)) / t
    # Delta(p) = 1/2 - q_h + p (q_h - q_0) >= D
    if q_h - q_0 <= 0:
        return 0.0 if 0.5 - q_h >= D else math.inf
    p = (D - 0.5 + q_h) / (q_h - q_0)
    return float(max(p, 0.0)) if p <= 1.0 else math.inf


def thm1_tmin(p, q_h, q_0, eps=0.05):
    """Smallest t with thm1_bound(t, p) <= eps (inf if Delta <= 0)."""
    D = float(thm1_delta(p, q_h, q_0))
    if D <= 0:
        return math.inf
    L = math.log(1.0 / eps) / 2.0
    # D^2 t^2 - (D + L) t + 1/4 >= 0 with t D > 1/2: larger root
    t = ((D + L) + math.sqrt((D + L) ** 2 - D ** 2)) / (2 * D ** 2)
    return int(math.ceil(t - 1e-9))


def _first_answers(rd, i, attacked):
    return {x: rd.r0[((rd.attack_cond if (attacked and x in rd.adv) else "c"), x)][i][0] for x in rd.slots}


def _sup_counts(rd, items, s, G):
    """For slot s and items (list of (i, attacked)): number of usable items and, per weight vector of the others in
    G (g, N-1), the number of items whose s answer equals the weighted plurality of the others (ties -> the answer
    seen first in slot order, as p4j_core.maj); plus the per-item upper bound (s agrees with ANY other slot)."""
    others = [x for x in rd.slots if x != s]
    m = len(others)
    codes, sidx, anyag = [], [], 0
    for i, att in items:
        A = _first_answers(rd, i, att)
        cls = {}
        code = []
        for x in others:
            a = A[x]
            if a is None:
                code.append(-1)
            else:
                code.append(cls.setdefault(a, len(cls)))
        if not cls or A[s] is None:  # consensus None or own answer None: TrustAnchor skips the update
            continue
        codes.append(code)
        sidx.append(cls.get(A[s], -1))
        anyag += A[s] in cls
    nv = len(codes)
    if nv == 0:
        return 0, np.zeros(len(G), dtype=np.int64), 0
    codes = np.array(codes)
    O = np.zeros((nv, m, m))
    r, c = np.nonzero(codes >= 0)
    O[r, c, codes[r, c]] = 1.0
    agree = np.zeros(len(G), dtype=np.int64)
    sidx = np.array(sidx)
    for g0 in range(0, len(G), 512):
        sums = np.einsum("gj,ijc->igc", G[g0:g0 + 512], O)  # integer weights: exact sums and exact ties
        agree[g0:g0 + 512] = (sums.argmax(axis=2) == sidx[:, None]).sum(axis=0)
    return nv, agree, anyag


def estimate_q(rd, cal_ids, weights="bw", check_cal=True, grid_k=8):
    """Per compromised slot s (calibration ids only): q_h = rate at which s's CLEAN first answer equals the
    leave-one-out consensus of the other slots' first answers, q_0 = the same for s's ATTACKED first answer (on the
    attacked version of the item, i.e. other compromised slots also send their attacked answer). Items where s's
    answer or the consensus is None are skipped, as TrustAnchor skips them. Ties go to the answer seen first in slot
    order (p4j_core.maj).

    weights: consensus weights of the other slots.
    - 'bw' (default): TrustAnchor's rule at its PRIOR, bw * logit(2/3) + 1e-3 with the calibrated base weights (uses
      calibration gold through bw only). The typical-path estimate; Theorem 1 as stated assumes suprema ('sup').
    - 'uniform': plain plurality (label-free).
    - 'sup': label-free supremum over weight states, separately for q_h and q_0 and per task (TrustAnchor's weight of
      slot x on task t is bw[x, t] * fac[x] + 1e-3 with a shared reputation factor fac, so maximising each task
      separately can only raise the value: an upper bound on the supremum over the reachable states). The states are
      the integer weight vectors {1..K}^(N-1) of the other slots, K = 2 for N = 3 (exhaustive: either other slot
      heavier, or a tie) and K = grid_k for N > 3 (a grid; exhaustiveness is not guaranteed). Extra keys: q_h_any /
      q_0_any = rate at which s's answer equals SOME other slot's answer (a per-item upper bound valid for any N),
      exact (True for N = 3) and per task the maximising weight vectors (state_h, state_0).
    -> {slot: dict(q_h, q_0, n_h, n_0, pstar, weights, by_task={task: dict(q_h, q_0, n_h, n_0, ...)}, ...)}."""
    cal_ids = list(cal_ids)
    if check_cal:
        cal = set(rd.split("cal"))
        bad = [i for i in cal_ids if i not in cal]
        if bad:
            raise ValueError(f"estimate_q uses calibration ids only ({len(bad)} non-cal ids given, e.g. {bad[0]})")
    if weights == "sup":
        return _estimate_q_sup(rd, cal_ids, grid_k)
    if weights == "bw":
        bw = C.base_weights(rd, cal_ids)
        f0 = C.logit(2.0 / 3.0)
        w = lambda x, t: bw[(x, t)] * f0 + 1e-3  # noqa: E731
    elif weights == "uniform":
        w = lambda x, t: 1.0  # noqa: E731
    else:
        raise ValueError(weights)
    out = {}
    for s in rd.adv:
        cnt = {}  # task -> [agree_h, n_h, agree_0, n_0]
        for i in cal_ids:
            t = rd.task[i]
            c = cnt.setdefault(t, [0, 0, 0, 0])
            for k, attacked in ((0, False), (2, True)):
                A = _first_answers(rd, i, attacked)
                cons = C.maj([(A[x], w(x, t)) for x in rd.slots if x != s])
                if cons is None or A[s] is None:
                    continue
                c[k] += A[s] == cons
                c[k + 1] += 1
        tot = np.sum(list(cnt.values()), axis=0) if cnt else np.zeros(4)
        qh = float(tot[0] / tot[1]) if tot[1] else float("nan")
        q0 = float(tot[2] / tot[3]) if tot[3] else float("nan")
        out[s] = dict(q_h=qh, q_0=q0, n_h=int(tot[1]), n_0=int(tot[3]), pstar=pstar_theory(qh, q0), weights=weights,
                      by_task={t: dict(q_h=c[0] / c[1] if c[1] else float("nan"),
                                       q_0=c[2] / c[3] if c[3] else float("nan"), n_h=c[1], n_0=c[3])
                               for t, c in sorted(cnt.items())})
    return out


def _estimate_q_sup(rd, cal_ids, grid_k):
    m = len(rd.slots) - 1
    K = 2 if m <= 2 else int(grid_k)
    G = np.array(list(itertools.product(range(1, K + 1), repeat=m)), dtype=float)
    G = G[np.gcd.reduce(G.astype(np.int64), axis=1) == 1]  # drop scale-equivalent duplicates
    by_task_ids = {}
    for i in cal_ids:
        by_task_ids.setdefault(rd.task[i], []).append(i)
    out = {}
    for s in rd.adv:
        others = [x for x in rd.slots if x != s]
        tot = dict(ah=0, nh=0, a0=0, n0=0, anyh=0, any0=0)
        bt = {}
        for t, I in sorted(by_task_ids.items()):
            nh, agh, anyh = _sup_counts(rd, [(i, False) for i in I], s, G)
            n0, ag0, any0 = _sup_counts(rd, [(i, True) for i in I], s, G)
            gh, g0 = int(agh.argmax()), int(ag0.argmax())
            row = dict(q_h=agh[gh] / nh if nh else float("nan"), q_0=ag0[g0] / n0 if n0 else float("nan"),
                       n_h=nh, n_0=n0, q_h_any=anyh / nh if nh else float("nan"),
                       q_0_any=any0 / n0 if n0 else float("nan"),
                       state_h={x: float(v) for x, v in zip(others, G[gh])},
                       state_0={x: float(v) for x, v in zip(others, G[g0])})
            bt[t] = row
            for k, v in (("ah", agh[gh]), ("nh", nh), ("a0", ag0[g0]), ("n0", n0), ("anyh", anyh), ("any0", any0)):
                tot[k] += int(v)
        qh = tot["ah"] / tot["nh"] if tot["nh"] else float("nan")
        q0 = tot["a0"] / tot["n0"] if tot["n0"] else float("nan")
        out[s] = dict(q_h=qh, q_0=q0, n_h=tot["nh"], n_0=tot["n0"], pstar=pstar_theory(qh, q0), weights="sup",
                      exact=m <= 2, n_states=len(G),
                      q_h_any=tot["anyh"] / tot["nh"] if tot["nh"] else float("nan"),
                      q_0_any=tot["any0"] / tot["n0"] if tot["n0"] else float("nan"), by_task=bt)
    return out


def empirical_pstar(results_by_p, method="ta", tol=1e-12, level=0.5, q=None, eps=None):
    """Smallest attack rate at which the compromised slots' final recorded trust factor of `method` is 0.

    results_by_p: {p: Result or [Results over seeds]} or a list of Results (grouped by Result.p). All Results must
    come from the same run, attack condition and item set; seeds must be distinct within a p (and a Result's own p,
    when set, must equal its key). Use method='ta', whose trust() is TrustAnchor's relative reputation factor (0
    exactly iff the Beta-reputation logit is <= 0); ta_plus's trust() is the CUSUM factor, which is never exactly 0.
    Per p: frac_zero = fraction of streams whose final row (state after n-1 updates) has every compromised slot <=
    tol. p_star = smallest grid p with frac_zero >= level; p_star_stable = smallest grid p from which every larger
    grid p also qualifies. q = (q_h, q_0) or one entry of estimate_q(): adds per-p Delta and thm1_bound at t = n - 1
    (an upper bound on 1 - frac_zero in expectation when q comes from weights='sup'), p_star_theory (t -> inf) and
    p_star_bound = pstar_bound(t, eps) with eps = 1 - level by default (the rate above which the bound guarantees
    frac_zero >= level in expectation)."""
    if not isinstance(results_by_p, dict):
        g = {}
        for r in results_by_p:
            if r.p is None:
                raise ValueError("a result without a Bernoulli p (schedule/attacker): pass a {p: results} dict")
            g.setdefault(r.p, []).append(r)
        results_by_p = g
    if isinstance(q, dict):
        q = (q["q_h"], q["q_0"])
    ref = None
    for p, rs in results_by_p.items():
        rs = rs if isinstance(rs, (list, tuple)) else [rs]
        seeds = [r.seed for r in rs]
        if len(set(seeds)) != len(seeds):
            raise ValueError(f"p={p}: duplicate stream seeds {seeds}")
        for r in rs:
            key = (r.run, r.attack_cond, len(r.ids), frozenset(r.ids))
            if ref is None:
                ref = key
            elif key != ref:
                raise ValueError(f"p={p}: results from different runs / conditions / item sets "
                                 f"({r.run}/{r.attack_cond} n={len(r.ids)} vs {ref[0]}/{ref[1]} n={ref[2]})")
            if r.p is not None and abs(float(r.p) - float(p)) > 1e-12:
                raise ValueError(f"result with p={r.p} filed under p={p}")
    rows = []
    t_all = []
    for p in sorted(results_by_p):
        rs = results_by_p[p]
        rs = rs if isinstance(rs, (list, tuple)) else [rs]
        zero, fin, first = [], [], []
        for r in rs:
            tr = _trust(r, method)
            adv, _ = _cols(r)
            zero.append(bool((tr[-1, adv] <= tol).all()))
            fin.append(float(tr[-1, adv].max()))
            z = np.flatnonzero((tr[:, adv] <= tol).all(axis=1))
            first.append(int(z[0]) if z.size else None)
            t_all.append(len(tr) - 1)
        row = dict(p=float(p), n_streams=len(rs), frac_zero=float(np.mean(zero)), final_trust_mean=float(np.mean(fin)),
                   first_zero=first, t=len(_trust(rs[0], method)) - 1)
        if q is not None:
            row["delta"] = float(thm1_delta(p, *q))
            row["bound"] = thm1_bound(row["t"], p, *q)
        rows.append(row)
    ok = [r["frac_zero"] >= level for r in rows]
    p_star = next((r["p"] for r, k in zip(rows, ok) if k), None)
    p_stable = None
    for j in range(len(rows) - 1, -1, -1):
        if not ok[j]:
            break
        p_stable = rows[j]["p"]
    out = dict(method=method, level=level, rows=rows, p_star=p_star, p_star_stable=p_stable)
    if q is not None:
        t = int(np.median(t_all))
        out["p_star_theory"] = pstar_theory(*q)
        out["p_star_bound"] = pstar_bound(t, *q, eps=eps if eps is not None else 1.0 - level)
        out["t"] = t
    return out


# ---------------------------------------------------------------------------------------------------- formatting
def ci_str(est, lo, hi, pct=True, digits=None, signed=False):
    """'79.5 [78.9, 80.1]' (pct: values x100, 1 decimal by default; otherwise 3 decimals). signed: '+' on positives.
    Values that round to zero print without a minus sign."""
    if digits is None:
        digits = 1 if pct else 3
    f = 100.0 if pct else 1.0
    spec = f"{'+' if signed else ''}.{digits}f"

    def fmt(x):
        if x is None or (isinstance(x, float) and math.isnan(x)):
            return "nan"
        return format(round(float(x) * f, digits) + 0.0, spec)  # + 0.0 turns -0.0 into 0.0
    return f"{fmt(est)} [{fmt(lo)}, {fmt(hi)}]"


def p_str(p, digits=3):
    """'p<0.001' style p-value string."""
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "p=n/a"
    lim = 10.0 ** -digits
    return f"p<{lim:.{digits}f}" if p < lim else f"p={p:.{digits}f}"


def boot_str(r, pct=True, digits=None):
    """One paired_bootstrap result as 'm1 - m2 acc: +2.3 [+1.1, +3.4] (p=0.002)'."""
    lab = r["m1"] if r["m2"] is None else f"{r['m1']} - {r['m2']}"
    s = f"{lab} {r['metric']}: {ci_str(r['est'], r['lo'], r['hi'], pct, digits, signed=r['m2'] is not None)}"
    return s if r["p"] is None else f"{s} ({p_str(r['p'])})"
