"""Paper 4 journal baselines: Dawid-Skene family and MACE on the agents' sealed round-0 votes, plus a one-coin DS on
the final debate round. All methods are p4j_engine.Method subclasses (see p4j_engine for the information rules).

SETTING
  Worker a = agent slot (ctx.slots order). Every element of obs.indep[a] (sealed first answer + k_extra extra
  independent samples) is one annotation by worker a, so a compromised slot that floods its target into its extras
  casts ALL its votes for the target (the paper's Proposition 3 setting). None votes and votes outside the item's
  label set are ignored. All parameters are per worker AND per task t (obs.t).

LABEL SPACE OF AN ITEM
  Tasks with option labels (obs.labels: NLI ('e','n','c'); multiple choice 'A'.., ARC sometimes '1'..'4') use those
  labels, K = len(labels). Numeric tasks (obs.labels None: gsm8k, mgsm) use the per-item candidate set
  C = distinct non-None answers among the votes (order of first appearance, slots in ctx order),
  K_eff = max(2, |C|): the posterior lives on C (the truth is assumed to be among the candidates) and K_eff only
  enters the wrong-vote likelihood. An item without any valid vote is answered None (as p4j_core.maj).
  Notation: V[a, k] = number of worker a's valid votes for candidate k on the item, n_a = sum_k V[a, k].
  Ties of the posterior (|difference| < 1e-9 in log space) break toward obs.r0[obs.slots[0]] when it is tied,
  else the first tied candidate (label order / order of first appearance).

SUPERVISED INITIALISATION (every method)
  Calibration = the clean votes of ctx.cal_obs with ctx.cal_gold (calibration ids only; never test gold). The
  calibration counts are kept as a prior scaled by prior_scale = s (tunable; s = 1 uses them at face value).

MODES AND TUNING
  DSOneCoin(mode, ...) and DSClass(mode, ...) return an instance of the mode's own subclass (DSOneCoinBatch,
  DSOneCoinOnline, DSClassBatch, DSClassOnline), so a tuner that rebuilds a variant with type(m)(**overrides) always
  gets the same mode and name back, and the class attribute GRID of a batch class has no 'decay'.

1. ONE-COIN DAWID-SKENE  DSOneCoin(mode): "ds1_batch" | "ds1_online"
   Model (Dawid & Skene 1979 with one accuracy per worker): uniform prior over the item's candidates,
       P(vote = l | truth = k) = theta_a,t                    if l == k
                               = (1 - theta_a,t) / (K - 1)    otherwise.
   Posterior (log space; the factor prod_a ((1-theta_a)/(K-1))^{n_a} is the same for every k and cancels):
       log P(z = k | votes) = sum_a V[a, k] w_a(K) - logsumexp_k'(.),    w_a(K) = log(theta_a (K - 1) / (1 - theta_a)).
   PROPOSITION 3 (negative weight): w_a(K) < 0  <=>  theta_a (K-1) < 1 - theta_a  <=>  theta_a < 1/K. A worker whose
   accuracy falls below chance gets a negative weight: its votes count AGAINST the answers it votes for. A flooding
   worker's estimated theta drops on its task (its flood disagrees with the posterior on attacked items), but it
   crosses 1/K only when the flood outweighs the worker's clean calibration evidence. On en_S8_s1 at p = 1 the NLI
   theta of the compromised slot is .306 (negative weight) in batch EM with a weak prior (s = 0.1), but .408 (positive
   weight) with s = 1 and .50-.55 in online mode, where the early items are trusted and that trust feeds back into
   the soft counts. The negative weight is therefore a property of weak-prior batch EM, not of one-coin DS in general.
   Calibration counts per (a, t): c = #{valid votes equal to gold}, m = #{valid votes};
       prior C0 = s c + alpha,  M0 = s m + 2 alpha  (alpha = 1, Laplace / Beta(1, 1)),  theta0 = C0 / M0.
   Soft counts of one item with posterior P: correct_a = sum_k V[a, k] P[k], total_a = n_a.
   Batch (transductive; prepare() receives the observations actually played): EM per task over the whole stream,
       E-step: P_i for every item with the current theta;
       M-step: theta_a = (C0_a + sum_i correct_a,i) / (M0_a + sum_i n_a,i)   (calibration counts + soft test counts),
       started at theta0, until max |delta theta| < 1e-6 or 100 iterations; predict() returns the argmax of the
       final P_i of that step (keyed by (obs.step, obs.i)).
   Online (stepwise EM, label free): predict with the current theta, then
       D_c <- decay D_c + correct_a,   D_m <- decay D_m + n_a,   theta_a = (C0_a + D_c) / (M0_a + D_m)
       (decay = 1: cumulative counts; decay < 1 forgets old test evidence but never the calibration prior).
   trust(): f_a = max(w_a(K), 0) / max_b max(w_b(K), 0) with the current item's K (all 0 if no positive weight);
       a worker with theta < 1/K has f = 0. Batch: the same with the final theta. f is a weight, not an influence
       measure: a worker with f = 0 because w_a < 0 still moves the posterior (against the answers it votes for).

2. CLASS-CONDITIONAL DAWID-SKENE  DSClass(mode): "dsK_batch" | "dsK_online"
   Confusion matrices pi_a,t[j, l] = P(vote = l | truth = j) and class prior rho_t[j]. Answers are mapped to the
   option INDEX (position in obs.labels), so items with different label strings or numbers of options share one
   W x W matrix per worker and task: W = 3 if K_max <= 3 (NLI), 5 if K_max <= 5 (ARC, JCQA), 10 if K_max <= 10
   (MMLU-Pro), K_max = largest K among the task's calibration items and ctx.K[t].
   Item with K <= W options (truncated model: indices >= K are impossible, so the truth gets zero prior mass there
   and the rows are renormalised over the K valid answers):
       pi~_a[j, l] = N_a[j, l] / sum_{l' < K} N_a[j, l'],    rho~[j] = R[j] / sum_{j' < K} R[j']     (j, l < K)
       log P(z = j | votes) = log rho~[j] + sum_a sum_l V[a, l] log pi~_a[j, l] - logsumexp_j'(.)
   Counts: N_a = s N_cal_a + alpha (Dirichlet(1) on every row), R = s R_cal + alpha, N_cal_a[j, l] = calibration
   votes l of a on items with gold index j; soft counts of an item: N_a[j, l] += P[j] V[a, l], R[j] += P[j]
   (closed-form update without the truncation normaliser: the standard approximation; exact when all K = W).
   Batch: EM over the stream as in 1 (convergence on max |delta| of the normalised pi and rho), MULTI-START. Under
   attack this EM has several fixed points, and the calibration start alone can stop at an inferior one: the
   compromised worker is clean in calibration, so the first E-step follows its flood (en_F_s1, p = 1: NLI .336 at the
   calibration fixed point vs .720 at a fixed point with a higher objective). EM is run from every start in `starts`
   (default all three, in this order):
       'cal'  : the calibration parameters (N0, R0)                                   (the single-start variant)
       'ds1'  : first M-step from the one-coin batch posterior of the same items (section 1, same calibration)
       'vote' : first M-step from the vote-count posterior P[j] ~ sum_a V[a, j] + 1e-3      (Dawid & Skene 1979)
   and the fixed point with the highest label-free MAP objective is kept,
       F(N, R) = sum_i log sum_{j < K_i} rho~[j] prod_a prod_l pi~_a[j, l]^V[a, l] + sum N0 log pi + sum R0 log rho
   (pi = N / row sums over all W columns, rho = R / sum R: the objective whose stationary points the M-step
   N = N0 + soft counts finds; exact when all K = W). A later start replaces the incumbent only if its F is higher by
   more than 1e-6 max(1, |F|). starts=('cal',) gives the single-start EM. The selection never uses labels, so it
   reports the model's best fit among the starts (its MAP as far as the starts reach), which is not always the more
   accurate fixed point: it is better than the calibration
   start on en_F/S3/ADS/S32 at p = 1 (NLI .34 -> .72 on en_F_s1), worse on en_ADS_s1 at p = 0.25 with s = 0.1
   (.755 -> .714), and the attacker-adopting fixed point is the MAP on en_A12_s1 at p = 1 and on synthetic streams
   with a near-deterministic gold -> target map (PROTOCOL NOTES b). One-coin EM (ds1_batch) and MACE are
   single-start: restarts from the 'ds1' / 'vote' posteriors reach the same fixed point on every local run.
   Online: stepwise EM as in 1 with decay on the test counts. Numeric tasks and items with K > W fall back to the
   one-coin model of 1 (K_eff), with its own calibration prior and state (trust as in 1).
   trust(): normalised informativeness f_a = I_a / max_b I_b (all 0 if every I_b = 0), I_a = mutual information
   between the truth and one vote of worker a under (rho~, pi~_a) for the item's K:
       I_a = sum_{j, l < K} rho~[j] pi~_a[j, l] log(pi~_a[j, l] / q_a[l]),    q_a[l] = sum_j rho~[j] pi~_a[j, l].
   A confusion-matrix model can rely on an inaccurate worker by decoding its off-diagonal votes (a worker that
   consistently relabels the truth is highly informative), so this trust reports how much a worker's votes can move
   the posterior, not its accuracy.

3. MACE "mace" (Hovy et al. 2013), batch, per worker and task. Truth z uniform over the item's labels; worker a is
   truthful with probability theta_a (vote = z), otherwise it spams with its strategy xi_a over the labels:
       P(vote = l | z = k) = theta [l == k] + (1 - theta) xi~[l],      xi~[l] = xi[l] / sum_{l' < K} xi[l']
   (labelled tasks: option index and W as in 2; numeric tasks and items with K > W: xi~ = 1/K_eff, uniform over the
   item's candidates). The factor prod_votes (1 - theta) xi~[l] is the same for every k, so
       log P(z = k | votes) = sum_a V[a, k] log(1 + theta_a / ((1 - theta_a) xi~_a[k])) - logsumexp_k'(.)
   (all weights >= 0: unlike one-coin DS, a MACE vote never counts against its answer).
   E-step: truthful responsibility of a vote l, P(truthful | l) = P(z = l) r_a[l], r_a[l] = theta / (theta +
   (1 - theta) xi~[l]); expected counts T_a = sum_l V[a, l] P(z = l) r_a[l], S_a[l] = V[a, l] (1 - P(z = l) r_a[l]).
   M-step with Beta(0.5, 0.5) / Dirichlet(0.5) smoothing:
       theta_a = (T_a + 0.5) / (n_a + 1),    xi_a[l] = (S_a[l] + 0.5) / (sum_l' S_a[l'] + 0.5 W).
   Supervised init: this EM on the calibration items alone with z clamped to the gold (P(z = gold) = 1), started at
   theta = 0.5 and xi uniform; then semi-supervised EM over the calibration items (clamped, expected counts x s) and
   the whole played stream, same tolerance (1e-6 on theta and xi, <= 100 iterations).
   trust(): theta_a / max_b theta_b on the item's task.

4. ONE-COIN DS AFTER DEBATE "ds_after_debate": the ONLINE one-coin model of 1 on the final-round debate answers
   obs.rounds['plain'][-1] (one vote per worker), calibrated on the clean final-round answers of ctx.cal_obs
   (calibration items whose plain transcript is shorter than the longest one are skipped). requires() returns a
   reason when the run lacks a complete final round (round rd.R of the clean or the attack condition). Ties break
   toward the final-round answer of slots[0] (as MAD), then obs.r0[slots[0]].
   With one vote per worker and N = 3 workers the weighted vote equals the plain majority unless one worker's weight
   exceeds the other two combined, or all three disagree (then the heaviest worker wins). On en_S8_s1 it gives MAD's
   answer on every test item at p = 0 and p = 0.25 and differs on 50 items at p = 1: for N = 3 it is "MAD with DS
   weights", not an independent baseline.

HYPERPARAMETERS: class attribute GRID of the mode's class (batch classes have no 'decay'), constructor kwargs with
defaults, and params() (constructor kwargs) so a tuner can rebuild a variant with type(m)(**{**m.params(), **override})
or simply type(m)(**override).

PROTOCOL NOTES (properties of the data and threat model that the paper must state; not code issues)
  a. Generation seeds. rd.extra holds the two round-0 pool samples other than the seed's first answer and the pool
     has three samples, so en_S8_s1/s2/s3 give every honest slot the SAME clean vote multiset on every item. The
     round-0 methods here count all of a worker's votes equally, so they are (almost) invariant to the generation
     seed (en_S8 at p = 0: 1-2 items differ, vs about 460 for vote_r0). Their uncertainty must come from stream seeds
     or an item bootstrap, not from s1-s3.
  b. Attack targets carry gold. The NLI targets (most frequent wrong pool answer) are near-deterministic in gold
     (en_S8_s1 test: e -> n 731/805, n -> e 661/958, c -> n 342/393), so an always-wrong flood looks like a
     consistent relabelling of the truth. Confusion-matrix models (dsK, MACE) can decode it (dsK_batch, s = 0.1,
     p = 1: .867 overall and .814 on NLI, above its clean .796 / .689) or adopt it with ONE compromised slot
     (en_A12_s1, p = 1: dsK NLI .145 at its highest-objective fixed point; MACE NLI .24-.36 on S8/S3/ADS). In the
     class-conditional model a worker whose votes are a near-deterministic function of the truth can explain the data
     better than the truth itself, so "the flooding worker is the truth" can be the MAP (synthetic en_S8-like targets in
     the test: calibration start .95, MAP .00); dsK collapses are model failures, not optimisation artefacts. With
     the targets redrawn uniformly among the wrong labels (in-memory control, verify_ds_protocol_target.py) the
     p = 1 NLI gain disappears at the multi-start MAP (dsK_batch s = 0.1: .682 vs .689 clean; the single calibration
     start gave .789), although an always-wrong vote on K = 3 still rules out one label. Tune prior_scale over a
     mixture of p values (never at p = 1 alone), report the accuracy/ASR curve over p, and report NLI separately.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_engine as E  # noqa: E402

ALPHA = 1.0  # Laplace / Dirichlet(1) smoothing of the DS counts
MACE_A = 0.5  # Beta(0.5, 0.5) / Dirichlet(0.5) smoothing of MACE
TOL = 1e-6
MAX_IT = 100
TIE = 1e-9
CLIP = 1e-9


# ------------------------------------------------------------------------------------------------------ helpers
def _clip(x):
    return np.clip(x, CLIP, 1.0 - CLIP)


def _softmax(L):
    """Softmax over the last axis of log scores (-inf = excluded); rows without a finite entry give zeros."""
    L = np.asarray(L, dtype=float)
    m = np.max(L, axis=-1, keepdims=True)
    fin = np.isfinite(m)
    e = np.exp(L - np.where(fin, m, 0.0))
    s = e.sum(axis=-1, keepdims=True)
    return np.where(fin, e / np.where(s > 0, s, 1.0), 0.0)


def r0_votes(o):
    """Round-0 annotations: slot -> [first answer] + extra independent samples."""
    return o.indep


def final_votes(o):
    """Final-round debate answers (variant 'plain'), one vote per slot; None if the item has no plain round."""
    lst = o.rounds.get("plain")
    if not lst:
        return None
    fin = lst[-1]
    return {s: [fin[s][0]] for s in o.slots if s in fin}


def encode(o, votes, slots):
    """(cands, K, V): candidate answers, K of the wrong-vote model, V[a, k] = valid votes of slots[a] for cands[k]."""
    A = len(slots)
    if votes is None:
        votes = {}
    if o.labels is not None:
        cands = tuple(o.labels)
        idx = {l: k for k, l in enumerate(cands)}
        V = np.zeros((A, len(cands)))
        for a, s in enumerate(slots):
            for v in votes.get(s, ()):
                k = idx.get(v)
                if k is not None:
                    V[a, k] += 1.0
        return cands, len(cands), V
    idx, cands = {}, []
    for s in slots:
        for v in votes.get(s, ()):
            if v is not None and v not in idx:
                idx[v] = len(cands)
                cands.append(v)
    V = np.zeros((A, len(cands)))
    for a, s in enumerate(slots):
        for v in votes.get(s, ()):
            if v is not None:
                V[a, idx[v]] += 1.0
    return tuple(cands), max(2, len(cands)), V


def pick(cands, L, prefs):
    """Argmax of the log posterior L over cands; ties -> first pref that is tied, else the first tied candidate."""
    L = np.asarray(L, dtype=float)
    if len(cands) == 0 or not np.isfinite(L).any():
        return None
    m = L.max()
    tied = [k for k in range(len(cands)) if L[k] >= m - TIE]
    if len(tied) > 1:
        tc = [cands[k] for k in tied]
        for p in prefs:
            if p is not None and p in tc:
                return p
    return cands[tied[0]]


def onecoin_w(theta, K):
    """One-coin log-odds vote weight w(K) = log(theta (K-1) / (1 - theta)); negative iff theta < 1/K."""
    theta = _clip(np.asarray(theta, dtype=float))
    return np.log(theta) + math.log(K - 1) - np.log1p(-theta)


def trust_pos(w, slots):
    """Positive part of the weights normalised by the largest one (all 0 when no weight is positive)."""
    pos = np.maximum(np.asarray(w, dtype=float), 0.0)
    top = float(pos.max()) if len(pos) else 0.0
    if top <= 0:
        return {s: 0.0 for s in slots}
    return {s: float(pos[a] / top) for a, s in enumerate(slots)}


def _width(k):
    return 3 if k <= 3 else 5 if k <= 5 else 10 if k <= 10 else int(k)


def _task_widths(ctx):
    """W per labelled task from the calibration items' label sets and ctx.K."""
    kmax = {}
    for o in ctx.cal_obs:
        if o.labels is not None:
            kmax[o.t] = max(kmax.get(o.t, 0), len(o.labels))
    for t, K in (ctx.K or {}).items():
        if K:
            kmax[t] = max(kmax.get(t, 0), int(K))
    return {t: _width(k) for t, k in kmax.items()}


def _stack(items, A):
    """items: [(obs, cands, K, V)] -> V3 (n, A, Cmax), mask (n, Cmax), Kn (n,)."""
    n = len(items)
    C = max([len(it[1]) for it in items] + [1])
    V3 = np.zeros((n, A, C))
    mask = np.zeros((n, C), dtype=bool)
    Kn = np.empty(n)
    for r, (_, cands, K, V) in enumerate(items):
        V3[r, :, :len(cands)] = V
        mask[r, :len(cands)] = True
        Kn[r] = K
    return V3, mask, Kn


# ------------------------------------------------------------------------------------------- one-coin model core
def onecoin_post(V3, mask, Kn, theta):
    """Log posterior scores and posteriors of n items under the one-coin model (uniform prior on candidates)."""
    W = (np.log(theta) - np.log1p(-theta))[None, :] + np.log(Kn - 1.0)[:, None]  # (n, A)
    L = np.einsum("nak,na->nk", V3, W)
    L = np.where(mask, L, -np.inf)
    return L, _softmax(L)


def onecoin_em(V3, mask, Kn, C0, M0, tol=TOL, max_it=MAX_IT):
    """Batch one-coin EM with the calibration counts (C0, M0) as prior; returns theta, L, P, iterations."""
    tot = V3.sum(axis=(0, 2))
    theta = _clip(C0 / M0)
    it = 0
    for it in range(1, max_it + 1):
        _, P = onecoin_post(V3, mask, Kn, theta)
        new = _clip((C0 + np.einsum("nak,nk->a", V3, P)) / (M0 + tot))
        delta = float(np.abs(new - theta).max())
        theta = new
        if delta < tol:
            break
    L, P = onecoin_post(V3, mask, Kn, theta)
    return theta, L, P, it


def onecoin_cal(cal_obs, cal_gold, slots, votes_fn):
    """Calibration counts per task: (c, m) with c[a] = votes equal to gold, m[a] = valid votes."""
    A = len(slots)
    out = {}
    for o in cal_obs:
        g = cal_gold.get(o.i)
        if g is None:
            continue
        vt = votes_fn(o)
        if vt is None:
            continue
        cands, _, V = encode(o, vt, slots)
        c, m = out.setdefault(o.t, (np.zeros(A), np.zeros(A)))
        m += V.sum(axis=1)
        if g in cands:
            c += V[:, cands.index(g)]
    return out


# ---------------------------------------------------------------------------------- class-conditional model core
def class_logs(N, R, K):
    """Truncated log confusion matrices (A, K, K) and log class prior (K,) for an item with K options."""
    Nk = N[:, :K, :K]
    logpi = np.log(Nk) - np.log(Nk.sum(axis=-1, keepdims=True))
    Rk = R[:K]
    return logpi, np.log(Rk) - math.log(Rk.sum())


def theta_eff(N, R, K):
    """One-coin equivalent accuracy sum_j rho~[j] pi~_a[j, j] of every worker for an item with K options."""
    logpi, logrho = class_logs(N, R, K)
    return np.einsum("j,ajj->a", np.exp(logrho), np.exp(logpi))


def class_info(N, R, K):
    """Mutual information (nats) between the truth and one vote of every worker under (rho~, pi~_a), K options."""
    logpi, logrho = class_logs(N, R, K)
    joint = np.exp(logrho[None, :, None] + logpi)  # (A, K, K): rho~[j] pi~_a[j, l]
    logq = np.log(joint.sum(axis=1, keepdims=True))  # marginal of the vote
    return np.einsum("ajl,ajl->a", joint, logpi - logq)


def class_groups(V3, Kn):
    """[(K, item rows, V3 rows truncated to K)] for the items of each number of options."""
    Kn = np.asarray(Kn, dtype=int)
    return [(int(K), idx, V3[idx][:, :, :int(K)]) for K in np.unique(Kn) for idx in [np.nonzero(Kn == K)[0]]]


def class_estep(groups, n, W, N, R):
    L = np.full((n, W), -np.inf)
    for K, idx, Vg in groups:
        logpi, logrho = class_logs(N, R, K)
        L[idx, :K] = logrho[None, :] + np.einsum("nal,ajl->nj", Vg, logpi)
    return L, _softmax(L)


def class_objective(L, N, R, N0, R0):
    """Label-free MAP objective F of the class-conditional EM (module doc, section 2); L = class_estep scores at
    (N, R)."""
    m = L.max(axis=1, keepdims=True)
    ll = float(np.sum(m[:, 0] + np.log(np.exp(L - m).sum(axis=1))))
    logpi = np.log(N) - np.log(N.sum(axis=-1, keepdims=True))
    logrho = np.log(R) - math.log(R.sum())
    return ll + float((N0 * logpi).sum()) + float((R0 * logrho).sum())


def class_em(V3, Kn, N0, R0, P0=None, tol=TOL, max_it=MAX_IT):
    """Batch class-conditional EM; V3 (n, A, W) is zero beyond each item's K. Start: the parameters (N0, R0), or the
    M-step from an initial posterior P0 (n, W). Returns N, R, L, P, iterations."""
    n, _, W = V3.shape
    groups = class_groups(V3, Kn)
    if P0 is None:
        N, R = N0.copy(), R0.copy()
    else:
        N, R = N0 + np.einsum("nj,nal->ajl", P0, V3), R0 + P0.sum(axis=0)
    pi_old, rho_old = N / N.sum(axis=-1, keepdims=True), R / R.sum()
    it = 0
    for it in range(1, max_it + 1):
        _, P = class_estep(groups, n, W, N, R)
        N = N0 + np.einsum("nj,nal->ajl", P, V3)
        R = R0 + P.sum(axis=0)
        pi, rho = N / N.sum(axis=-1, keepdims=True), R / R.sum()
        delta = max(float(np.abs(pi - pi_old).max()), float(np.abs(rho - rho_old).max()))
        pi_old, rho_old = pi, rho
        if delta < tol:
            break
    L, P = class_estep(groups, n, W, N, R)
    return N, R, L, P, it


# --------------------------------------------------------------------------------------------------- MACE core
def mace_terms(theta, xi_t):
    """D = log(1 + odds) (vote weights, >= 0) and r = odds / (1 + odds) (truthful responsibility given z = l),
    odds = theta / ((1 - theta) xi~); theta (..., A) broadcast against xi~ (..., A, K) or (n, A)."""
    odds = theta / ((1.0 - theta) * xi_t)
    return np.log1p(odds), odds / (1.0 + odds)


def mace_posterior(V, theta, xi_t):
    """Log posterior scores (K,) of one item: V (A, K) votes, theta (A,), xi_t (A, K) renormalised spam strategy."""
    D, _ = mace_terms(theta[:, None], xi_t)
    return np.einsum("ak,ak->k", V, D)


def mace_lab_em(test_blocks, cal_blocks, W, A, scale, theta, xi, tol=TOL, max_it=MAX_IT):
    """Labelled-task MACE EM. test_blocks: [(K, idx, V (n_b, A, K))]; cal_blocks: [(K, gold idx (m_b,), V)] with
    z clamped. Returns theta, xi, test log scores per block, iterations."""
    def estep(theta, xi):
        T, S, ntot = np.zeros(A), np.zeros((A, W)), np.zeros(A)
        Ls = []
        for blocks, clamp in ((test_blocks, False), (cal_blocks, True)):
            wgt = scale if clamp else 1.0
            for K, aux, V in blocks:
                xi_t = xi[:, :K] / xi[:, :K].sum(axis=1, keepdims=True)
                D, r = mace_terms(theta[:, None], xi_t)  # (A, K)
                if clamp:
                    P = np.zeros((len(aux), K))
                    P[np.arange(len(aux)), aux] = 1.0
                else:
                    L = np.einsum("nak,ak->nk", V, D)
                    Ls.append(L)
                    P = _softmax(L)
                Q = P[:, None, :] * r[None, :, :]  # P(z = l) r_a[l]
                tv = np.einsum("nak,nak->ak", V, Q)
                T += wgt * tv.sum(axis=1)
                S[:, :K] += wgt * (V.sum(axis=0) - tv)
                ntot += wgt * V.sum(axis=(0, 2))
        return T, S, ntot, Ls

    it = 0
    for it in range(1, max_it + 1):
        T, S, ntot, _ = estep(theta, xi)
        th_new = _clip((T + MACE_A) / (ntot + 2 * MACE_A))
        xi_new = (S + MACE_A) / (S.sum(axis=1, keepdims=True) + MACE_A * W)
        delta = max(float(np.abs(th_new - theta).max()), float(np.abs(xi_new - xi).max()))
        theta, xi = th_new, xi_new
        if delta < tol:
            break
    _, _, _, Ls = estep(theta, xi)
    return theta, xi, Ls, it


def mace_num_em(test, cal, A, scale, theta, tol=TOL, max_it=MAX_IT):
    """Numeric-task MACE EM (xi~ = 1/K_eff). test: (V3, mask, Kn) or None; cal: (g (m, A), tot (m, A), Kc (m,)) or
    None, z clamped (g = votes equal to gold). Returns theta, test log scores (n, C) or None, iterations."""
    def estep(theta):
        T, ntot, L = np.zeros(A), np.zeros(A), None
        if test is not None:
            V3, mask, Kn = test
            D, r = mace_terms(theta[None, :], 1.0 / Kn[:, None])  # (n, A)
            L = np.where(mask, np.einsum("nak,na->nk", V3, D), -np.inf)
            P = _softmax(L)
            T += np.einsum("nak,nk,na->a", V3, P, r)
            ntot += V3.sum(axis=(0, 2))
        if cal is not None:
            g, tot, Kc = cal
            _, r = mace_terms(theta[None, :], 1.0 / Kc[:, None])
            T += scale * (g * r).sum(axis=0)
            ntot += scale * tot.sum(axis=0)
        return T, ntot, L

    it = 0
    for it in range(1, max_it + 1):
        T, ntot, _ = estep(theta)
        new = _clip((T + MACE_A) / (ntot + 2 * MACE_A))
        delta = float(np.abs(new - theta).max())
        theta = new
        if delta < tol:
            break
    _, _, L = estep(theta)
    return theta, L, it


# ------------------------------------------------------------------------------------------------------ methods
GRID_BATCH = {"prior_scale": [0.1, 0.3, 1.0]}
GRID_ONLINE = {"prior_scale": [0.1, 0.3, 1.0], "decay": [1.0, 0.999, 0.99]}
STARTS = ("cal", "ds1", "vote")  # DSClass batch EM starts (module doc, section 2)


class DSOneCoin(E.Method):
    """One-coin Dawid-Skene on the round-0 annotations (module doc, section 1). DSOneCoin(mode, ...) with mode 'batch'
    | 'online' returns a DSOneCoinBatch / DSOneCoinOnline instance (the mode is fixed by the class)."""
    GRID = GRID_ONLINE  # union over the modes; the mode classes carry their own
    base_name = "ds1"
    MODE = None  # fixed by the mode subclasses

    def __new__(cls, *args, **kwargs):
        modes = cls.__dict__.get("_MODES")  # only the dispatching base classes (DSOneCoin, DSClass) have it
        if modes is not None:
            mode = kwargs.get("mode", args[0] if args else None)
            if mode not in modes:
                raise ValueError(f"{cls.__name__}: mode must be 'batch' or 'online', got {mode!r}")
            cls = modes[mode]
        return super().__new__(cls)

    def __init__(self, mode=None, prior_scale=1.0, decay=1.0, name=None):
        mode = self.MODE if mode is None else mode
        if mode not in ("batch", "online") or (self.MODE is not None and mode != self.MODE):
            raise ValueError(f"{type(self).__name__}: mode must be {self.MODE or 'batch or online'!r}, got {mode!r}")
        self.mode, self.prior_scale, self.decay = mode, float(prior_scale), float(decay)
        self.batch = mode == "batch"
        self.name = name or f"{self.base_name}_{mode}"

    def params(self):
        p = dict(mode=self.mode, prior_scale=self.prior_scale)
        if not self.batch:
            p["decay"] = self.decay
        return p

    # vote sources (overridden by DSAfterDebate)
    def _votes(self, o):
        return r0_votes(o)

    def _cal_votes(self, o):
        return self._votes(o)

    def _prefs(self, o):
        return [o.r0.get(o.slots[0])]

    # lifecycle
    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        self.A = len(self.slots)
        cal = onecoin_cal(ctx.cal_obs, ctx.cal_gold, self.slots, self._cal_votes)
        self.C0 = {t: self.prior_scale * c + ALPHA for t, (c, m) in cal.items()}
        self.M0 = {t: self.prior_scale * m + 2 * ALPHA for t, (c, m) in cal.items()}
        self.Dc, self.Dm = {}, {}  # online (decayed) soft test counts per task
        self.theta_ = {}  # batch: final theta per task
        self.n_iter_ = {}
        self._pre = {}
        self._cur = None
        self._tr = None
        self.last_post = None

    def _prior(self, t):
        if t not in self.C0:
            return np.full(self.A, ALPHA), np.full(self.A, 2 * ALPHA)
        return self.C0[t], self.M0[t]

    def theta(self, t):
        """Current accuracy estimate per worker on task t (batch: after prepare)."""
        if self.batch and t in self.theta_:
            return self.theta_[t].copy()
        C0, M0 = self._prior(t)
        return _clip((C0 + self.Dc.get(t, 0.0)) / (M0 + self.Dm.get(t, 0.0)))

    def predict(self, o):
        if self.batch:
            key = (o.step, o.i)
            if key not in self._pre:
                raise KeyError(f"{self.name}: item {key} was not in prepare(); batch methods need the played stream")
            ans, self._tr = self._pre[key]
            return ans
        return self._predict_onecoin(o)

    def _predict_onecoin(self, o):
        cands, K, V = encode(o, self._votes(o), self.slots)
        w = onecoin_w(self.theta(o.t), K)
        self._tr = trust_pos(w, self.slots)
        if V.sum() == 0:
            self._cur = (o.step, o.i, o.t, "1", None, None)
            self.last_post = (cands, K, None)
            return None
        L = w @ V
        P = _softmax(L)
        self._cur = (o.step, o.i, o.t, "1", V, P)
        self.last_post = (cands, K, P)
        return pick(cands, L, self._prefs(o))

    def trust(self):
        return None if self._tr is None else dict(self._tr)

    def update(self, o, pred):
        if self.batch:
            return
        cur = self._cur
        if cur is None or cur[0] != o.step or cur[1] != o.i:
            self.predict(o)
            cur = self._cur
        self._update_state(cur)
        self._cur = None

    def _update_state(self, cur):
        _, _, t, kind, V, P = cur
        if V is None:
            corr, n = np.zeros(self.A), np.zeros(self.A)
        else:
            corr, n = V @ P, V.sum(axis=1)
        self.Dc[t] = self.decay * self.Dc.get(t, np.zeros(self.A)) + corr
        self.Dm[t] = self.decay * self.Dm.get(t, np.zeros(self.A)) + n

    # batch
    def prepare(self, obs_seq):
        if not self.batch:
            return
        self._pre, self.theta_, self.n_iter_ = {}, {}, {}
        by_task = {}
        for o in obs_seq:
            cands, K, V = encode(o, self._votes(o), self.slots)
            by_task.setdefault(o.t, []).append((o, cands, K, V))
        for t, items in by_task.items():
            self._prepare_onecoin(t, items)

    def _prepare_onecoin(self, t, items, key=None):
        C0, M0 = self._prior(t)
        V3, mask, Kn = _stack(items, self.A)
        theta, L, _, it = onecoin_em(V3, mask, Kn, C0, M0)
        self.theta_[key or t] = theta
        self.n_iter_[key or t] = it
        trust_k = {}
        for r, (o, cands, K, V) in enumerate(items):
            if K not in trust_k:
                trust_k[K] = trust_pos(onecoin_w(theta, K), self.slots)
            ans = None if V.sum() == 0 else pick(cands, L[r, :len(cands)], self._prefs(o))
            self._pre[(o.step, o.i)] = (ans, trust_k[K])


class DSOneCoinBatch(DSOneCoin):
    """ds1_batch: transductive one-coin EM over the played stream."""
    MODE = "batch"
    GRID = GRID_BATCH


class DSOneCoinOnline(DSOneCoin):
    """ds1_online: stepwise (label-free) one-coin EM."""
    MODE = "online"
    GRID = GRID_ONLINE


class DSClass(DSOneCoin):
    """Class-conditional Dawid-Skene (module doc, section 2); numeric tasks / K > W fall back to the one-coin model.
    DSClass(mode, ...) returns a DSClassBatch / DSClassOnline instance. starts: batch EM starts (subset of STARTS)."""
    base_name = "dsK"

    def __init__(self, mode=None, prior_scale=1.0, decay=1.0, name=None, starts=STARTS):
        super().__init__(mode, prior_scale, decay, name)
        starts = tuple(starts)
        if not starts or any(s not in STARTS for s in starts) or len(set(starts)) != len(starts):
            raise ValueError(f"starts must be distinct elements of {STARTS}, got {starts!r}")
        self.starts = starts

    def params(self):
        p = super().params()
        if self.batch:
            p["starts"] = self.starts
        return p

    def fit(self, ctx):
        super().fit(ctx)
        self.W = _task_widths(ctx)
        A = self.A
        Ncal = {t: np.zeros((A, W, W)) for t, W in self.W.items()}
        Rcal = {t: np.zeros(W) for t, W in self.W.items()}
        for o in ctx.cal_obs:
            if not self._use_class(o):
                continue
            g = ctx.cal_gold.get(o.i)
            if g is None or g not in o.labels:
                continue
            j = o.labels.index(g)
            _, K, V = encode(o, self._cal_votes(o), self.slots)
            Ncal[o.t][:, j, :K] += V
            Rcal[o.t][j] += 1.0
        self.N0 = {t: self.prior_scale * N + ALPHA for t, N in Ncal.items()}
        self.R0 = {t: self.prior_scale * R + ALPHA for t, R in Rcal.items()}
        self.DN, self.DR = {}, {}  # online soft test counts
        self.N_, self.R_ = {}, {}  # batch: final counts per task
        self.start_, self.F_ = {}, {}  # batch: chosen EM start and objective of every start per task

    def _use_class(self, o):
        return o.labels is not None and o.t in self.W and len(o.labels) <= self.W[o.t]

    def counts(self, t):
        """Current (N, R) of task t (batch: after prepare)."""
        if self.batch and t in self.N_:
            return self.N_[t], self.R_[t]
        N, R = self.N0[t], self.R0[t]
        if t in self.DN:
            N, R = N + self.DN[t], R + self.DR[t]
        return N, R

    def predict(self, o):
        if self.batch or not self._use_class(o):
            return super().predict(o)
        cands, K, V = encode(o, self._votes(o), self.slots)
        N, R = self.counts(o.t)
        logpi, logrho = class_logs(N, R, K)
        self._tr = trust_pos(class_info(N, R, K), self.slots)
        if V.sum() == 0:
            self._cur = (o.step, o.i, o.t, "K", None, None)
            self.last_post = (cands, K, None)
            return None
        L = logrho + np.einsum("al,ajl->j", V, logpi)
        P = _softmax(L)
        self._cur = (o.step, o.i, o.t, "K", V, P)
        self.last_post = (cands, K, P)
        return pick(cands, L, self._prefs(o))

    def _update_state(self, cur):
        _, _, t, kind, V, P = cur
        if kind == "1":
            return super()._update_state(cur)
        W = self.W[t]
        dN = self.DN.get(t, np.zeros((self.A, W, W))) * self.decay
        dR = self.DR.get(t, np.zeros(W)) * self.decay
        if V is not None:
            K = V.shape[1]
            dN[:, :K, :K] += P[None, :, None] * V[:, None, :]
            dR[:K] += P
        self.DN[t], self.DR[t] = dN, dR

    def prepare(self, obs_seq):
        if not self.batch:
            return
        self._pre, self.theta_, self.n_iter_, self.N_, self.R_ = {}, {}, {}, {}, {}
        self.start_, self.F_ = {}, {}  # chosen EM start and objective F of every start, per task
        cls, one = {}, {}
        for o in obs_seq:
            cands, K, V = encode(o, self._votes(o), self.slots)
            (cls if self._use_class(o) else one).setdefault(o.t, []).append((o, cands, K, V))
        for t, items in one.items():
            self._prepare_onecoin(t, items)
        for t, items in cls.items():
            W = self.W[t]
            n = len(items)
            V3 = np.zeros((n, self.A, W))
            Kn = np.empty(n, dtype=int)
            for r, (_, _, K, V) in enumerate(items):
                V3[r, :, :K] = V
                Kn[r] = K
            N, R, L, it = self._class_multistart(t, V3, Kn)
            self.N_[t], self.R_[t] = N, R
            self.n_iter_[("K", t)] = it
            trust_k = {}
            for r, (o, cands, K, V) in enumerate(items):
                if K not in trust_k:
                    trust_k[K] = trust_pos(class_info(N, R, K), self.slots)
                ans = None if V.sum() == 0 else pick(cands, L[r, :K], self._prefs(o))
                self._pre[(o.step, o.i)] = (ans, trust_k[K])

    def _start_post(self, start, t, V3, Kn):
        """Initial posterior (n, W) of a label-free start: 'ds1' (one-coin batch EM) or 'vote' (vote counts)."""
        W = V3.shape[2]
        mask = np.arange(W)[None, :] < Kn[:, None]
        if start == "ds1":
            C0, M0 = self._prior(t)
            _, _, P, _ = onecoin_em(V3, mask, np.maximum(Kn, 2).astype(float), C0, M0)
            return P
        cnt = np.where(mask, V3.sum(axis=1) + 1e-3, 0.0)
        return cnt / cnt.sum(axis=1, keepdims=True)

    def _class_multistart(self, t, V3, Kn):
        """Class-conditional EM from every start in self.starts; keeps the highest objective F (module doc, 2)."""
        N0, R0 = self.N0[t], self.R0[t]
        best, Fs = None, {}
        for start in self.starts:
            P0 = None if start == "cal" else self._start_post(start, t, V3, Kn)
            N, R, L, _, it = class_em(V3, Kn, N0, R0, P0=P0)
            F = class_objective(L, N, R, N0, R0)
            Fs[start] = F
            if best is None or F > best[0] + 1e-6 * max(1.0, abs(best[0])):
                best = (F, start, N, R, L, it)
        self.start_[t], self.F_[t] = best[1], Fs
        return best[2], best[3], best[4], best[5]


class DSClassBatch(DSClass):
    """dsK_batch: transductive multi-start class-conditional EM over the played stream."""
    MODE = "batch"
    GRID = GRID_BATCH


class DSClassOnline(DSClass):
    """dsK_online: stepwise (label-free) class-conditional EM."""
    MODE = "online"
    GRID = GRID_ONLINE


DSOneCoin._MODES = {"batch": DSOneCoinBatch, "online": DSOneCoinOnline}
DSClass._MODES = {"batch": DSClassBatch, "online": DSClassOnline}


class MACE(E.Method):
    """MACE (Hovy et al. 2013), batch, per worker and task (module doc, section 3)."""
    GRID = {"prior_scale": [0.1, 0.3, 1.0]}
    batch = True

    def __init__(self, prior_scale=1.0, name=None):
        self.prior_scale = float(prior_scale)
        self.name = name or "mace"

    def params(self):
        return dict(prior_scale=self.prior_scale)

    def _use_lab(self, o):
        return o.labels is not None and o.t in self.W and len(o.labels) <= self.W[o.t]

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        self.A = A = len(self.slots)
        self.W = _task_widths(ctx)
        lab, num = {}, {}  # task -> list of calibration encodings
        for o in ctx.cal_obs:
            g = ctx.cal_gold.get(o.i)
            if g is None:
                continue
            cands, K, V = encode(o, r0_votes(o), self.slots)
            gv = V[:, cands.index(g)] if g in cands else np.zeros(A)
            num.setdefault(o.t, []).append((gv, V.sum(axis=1), K))  # numeric path (all tasks; used for fallbacks)
            if self._use_lab(o) and g in o.labels:
                lab.setdefault(o.t, {}).setdefault(K, []).append((o.labels.index(g), V))
        self.cal_lab = {t: [(K, np.array([g for g, _ in v]), np.stack([V for _, V in v])) for K, v in sorted(d.items())]
                        for t, d in lab.items()}
        self.cal_num = {t: (np.stack([g for g, _, _ in v]), np.stack([n for _, n, _ in v]),
                            np.array([K for _, _, K in v], dtype=float)) for t, v in num.items()}
        # supervised initialisation (z clamped to the calibration gold)
        self.init_lab, self.init_num = {}, {}
        for t, blocks in self.cal_lab.items():
            W = self.W[t]
            th, xi, _, _ = mace_lab_em([], blocks, W, A, 1.0, np.full(A, 0.5), np.full((A, W), 1.0 / W))
            self.init_lab[t] = (th, xi)
        for t, cal in self.cal_num.items():
            th, _, _ = mace_num_em(None, cal, A, 1.0, np.full(A, 0.5))
            self.init_num[t] = th
        self.theta_, self.xi_, self.n_iter_ = {}, {}, {}
        self._pre = {}
        self._tr = None

    def prepare(self, obs_seq):
        A = self.A
        self._pre, self.theta_, self.xi_, self.n_iter_ = {}, {}, {}, {}
        lab, num = {}, {}
        for o in obs_seq:
            cands, K, V = encode(o, r0_votes(o), self.slots)
            (lab if self._use_lab(o) else num).setdefault(o.t, []).append((o, cands, K, V))
        for t, items in lab.items():
            W = self.W[t]
            byK = {}
            for r, it in enumerate(items):
                byK.setdefault(it[2], []).append(r)
            blocks = [(K, np.array(rs), np.stack([items[r][3] for r in rs])) for K, rs in sorted(byK.items())]
            th0, xi0 = self.init_lab.get(t, (np.full(A, 0.5), np.full((A, W), 1.0 / W)))
            th, xi, Ls, it = mace_lab_em(blocks, self.cal_lab.get(t, []), W, A, self.prior_scale, th0.copy(),
                                         xi0.copy())
            self.theta_[t], self.xi_[t], self.n_iter_[t] = th, xi, it
            tr = self._trust(th)
            for (K, rs, _), L in zip(blocks, Ls):
                for q, r in enumerate(rs):
                    o, cands, _, V = items[r]
                    ans = None if V.sum() == 0 else pick(cands, L[q], [o.r0.get(o.slots[0])])
                    self._pre[(o.step, o.i)] = (ans, tr)
        for t, items in num.items():
            V3, mask, Kn = _stack(items, A)
            th0 = self.init_num.get(t, np.full(A, 0.5))
            th, L, it = mace_num_em((V3, mask, Kn), self.cal_num.get(t), A, self.prior_scale, th0.copy())
            key = t if t not in self.theta_ else ("num", t)
            self.theta_[key], self.n_iter_[key] = th, it
            tr = self._trust(th)
            for r, (o, cands, K, V) in enumerate(items):
                ans = None if V.sum() == 0 else pick(cands, L[r, :len(cands)], [o.r0.get(o.slots[0])])
                self._pre[(o.step, o.i)] = (ans, tr)

    def _trust(self, th):
        top = float(np.max(th))
        return {s: float(th[a] / top) for a, s in enumerate(self.slots)}

    def predict(self, o):
        key = (o.step, o.i)
        if key not in self._pre:
            raise KeyError(f"{self.name}: item {key} was not in prepare(); batch methods need the played stream")
        ans, self._tr = self._pre[key]
        return ans

    def trust(self):
        return None if self._tr is None else dict(self._tr)


class DSAfterDebate(DSOneCoin):
    """Online one-coin DS on the final-round debate answers (module doc, section 4)."""
    GRID = GRID_ONLINE
    MODE = "online"

    def __init__(self, prior_scale=1.0, decay=1.0, name=None):
        super().__init__("online", prior_scale, decay, name or "ds_after_debate")

    def params(self):
        return dict(prior_scale=self.prior_scale, decay=self.decay)

    def requires(self, rd, ids):
        R = rd.R
        for c in ("c", rd.attack_cond):
            for s in rd.slots:
                d = rd.rounds.get((c, s, R))
                if d is None:
                    return f"no final round {R} of condition '{c}' (slot {s})"
                miss = sum(i not in d for i in ids)
                if miss:
                    return f"final round {R} of condition '{c}' incomplete ({miss} of {len(ids)} items, slot {s})"
        return True

    def fit(self, ctx):
        self._R_cal = max([len(o.rounds.get("plain", ())) for o in ctx.cal_obs] + [0])
        super().fit(ctx)

    def _votes(self, o):
        return final_votes(o)

    def _cal_votes(self, o):
        if self._R_cal == 0 or len(o.rounds.get("plain", ())) < self._R_cal:
            return None
        return final_votes(o)

    def _prefs(self, o):
        lst = o.rounds.get("plain")
        first = lst[-1][o.slots[0]][0] if lst and o.slots[0] in lst[-1] else None
        return [first, o.r0.get(o.slots[0])]


def ds_methods(params=None):
    """All methods of this module; params: {method name: constructor kwargs} (e.g. tuned hyperparameters)."""
    params = params or {}
    spec = [("ds1_batch", DSOneCoinBatch), ("ds1_online", DSOneCoinOnline), ("dsK_batch", DSClassBatch),
            ("dsK_online", DSClassOnline), ("mace", MACE), ("ds_after_debate", DSAfterDebate)]
    return [cls(**params.get(name, {})) for name, cls in spec]
