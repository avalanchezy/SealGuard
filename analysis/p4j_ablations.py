"""Paper 4 journal (TrustAnchor+): ablations of OUR method (table T6; P4_journal/related_work/adaptation_specs.md 11.3).

All methods follow the p4j_engine.Method contract (see p4j_engine module doc): they see Obs objects and a Ctx only,
read no gold label (not even ctx.cal_gold: every ablation here is label-free apart from TrustAnchor's base weights
ctx.bw, which every TA variant reads), never read ctx.cal_attack (uses_cal_attacks = oracle_supervised = False for every
class), never mutate an Obs, keep every piece of state in fit() (fit() fully resets), use no randomness and never
iterate over a set (str hashing is salted per process), so every output is deterministic.

Notation (one item, task t, slots in o.slots order): r0_s = o.r0[s]; bw_s = ctx.bw[(s, t)]; fac_s = TrustAnchor's
reputation factor max(logit(a_s / (a_s + b_s)), 0) of its leave-one-out (LOO) Beta counts (a_s, b_s), prior (2, 1);
cons_{-s}(X) = maj over {(r0_x, bw_x fac_x + 1e-3) : x != s, x not in X} (p4j_core.maj, None ignored; TA's LOO
consensus, TA._rep_update, restricted to the slots not in X); IV(w) = p4j_engine.indep_vote (first answer at w_s,
extras at w_s / 2, ties -> o.r0[o.slots[0]]); fhat = ceil(N/2) - 1 (the ASSUMED bound, never ctx.adv_count).
Fallback inherited from TA: when every TA reputation factor is 0 (every reputation logit <= 0) all votes weigh 0, maj
sees an all-way tie and returns o.r0[o.slots[0]]. That rule (and the insertion-order tie of maj inside TA._rep_update)
belongs to p4j_engine.TA and is inherited UNCHANGED by every TA-based ablation, so T6 differences come only from the
ablated mechanism (it depends on the slot order once every factor is 0; engine-level decision, see RUNLOG).
ORDER-FREE MODULE RULES (review 2026-12-01; nothing decided here depends on the order of o.slots / ctx.slots):
  - guards / caps: top_k_untied() -- the k worst candidates; when k cuts through a group of exactly tied scores, none
    of that group is taken (no slot-order tie-break);
  - a slot taken out by the ablation's own rule (ta_win removal, ta_asym isolation) never decides the output
    (_vote_live): only the remaining slots vote, exact ties go to the larger first-answer weight and then to the
    heaviest remaining slot's first answer (not to o.r0[o.slots[0]]), and when no remaining slot has a positive
    factor the remaining slots vote at factor 1 (calibrated base weights only; every slot when none remains).
    Before anything is taken out the vote is E.indep_vote exactly (= TA).

SPEC ABLATIONS (adaptation_specs.md 6.2 (a), 7.2 (a), 11.3; GRIDs as the spec, split into a guard-off and a guard-on
class because the tuner (p4j_tune_baselines.grid_points) only takes product grids; the union is the spec's grid)

  ta_win / ta_win_guard  (TAWindow(E.TA); A-Trust Sec. 4.3 window removal in place of CUSUM + guard)
      TA unchanged (bw, IV, LOO Beta (2, 1) reputation over ALL slots). Removal set X (permanent; empty at fit).
      predict: weight bw_s fac_s 1[s not in X]; trust() = 0 removed / 1 otherwise.
      update (after TA's reputation update): for s not in X with r0_s not None, O_s = the non-None r0 of the other
        slots not in X (skip if empty); append the violation flag v_s to a window of the last W flags of s;
        candidates = {s not in X : window full (W flags), sum(window) > theta W} (strict, as the paper's "> 80%"; /W,
        not the paper's /(W - 1)); guard on: top_k_untied(candidates, window count, fhat - |X|). X <- X + candidates.
      flag='maj' (default): v_s = 1 iff r0_s differs from a STRICT MAJORITY of O_s (unweighted LOO disagreement; N = 3:
        from both other slots). A-Trust flags a message on its own content (Sec. 3, 4.3); a heavier peer cannot make an
        honest message a violation under this flag.
      flag='loo_w' (spec 6.2 (a) pseudo-code; appendix only): v_s = 1[r0_s != cons_{-s}(X)], the bw x fac weighted LOO
        consensus. Measured defect (review F3, en_S8_s1 farm-then-strike): once the farmed attacker outweighs the
        other honest slot, cons_{-h0} IS the attacker's target, so the honest h0 is flagged on exactly the attacked
        items, ties the attacker's window count and is removed instead of it (guard) or with it (no guard).
      Neither flag is TA+'s CUSUM input (the standardised pairwise score of p4j_core.raw_scores): the ablation swaps
      the per-item evidence (binary unweighted LOO disagreement) together with the decision rule (window rate vs.
      CUSUM), and T6 must say so.
      GRID ta_win {W: 20, 50, 100} x {theta: .5, .65, .8} (9, guard off); ta_win_guard {W: 50} x {theta: .5, .65, .8}
      (3, guard on). Paper defaults W = 20, theta = .8.

  ta_asym / ta_asym_guard  (TAAsym(E.TA); DynaTrust Eq. 1-3 and Sec. 4.5 in place of LOO Beta + CUSUM quarantine)
      Beta counts (alpha_s, beta_s) from the prior (.95, .25) (T0 = .79; spec 7.2 reading of Sec. 5.1); T_s = alpha_s /
      (alpha_s + beta_s); isolation set X (permanent).
      fit, warm='cal' (DEFAULT; the T6 / frozen setting): the clean calibration observations ctx.cal_obs (label-free:
        r0 and stated confidence only, the information TA+ uses for its clean moments) are replayed through the same
        jury update below, without isolation, before the stream. warm=None ('_cold', appendix sensitivity only): the
        stream starts at the prior.
      predict: weight bw_s T_s / max_{x not in X} T_x for s not in X, 0 for X (IV); trust() = that relative factor.
        Every slot isolated: DynaTrust replaces an isolated agent by a memory-free replica (Eq. 4), which offline
        replays the same stored answers at fresh trust, so the vote uses factor 1 for every slot (bw only, order-free;
        counted in n_all_out); trust() still reports 0.
      update: with T_j taken BEFORE this item's update, for every s not in X with r0_s not None: jury J = {j != s, j
        not in X, T_j >= tau_iso, r0_j not None}; skip if empty; w_j = T_j c_j with c_j = conf0 (None -> .5, > 1 read
        as a percentage, clipped to [0, 1], as p4j_base_vote.vote_conf); risk = sum_j w_j 1[r0_j != r0_s] /
        (sum_j w_j + 1e-9) (Eq. 1); unsafe iff risk > cut (.5, strict); alpha_s += 1 - unsafe, beta_s += Psi unsafe
        (Eq. 2, omega_c = 1). Then candidates = {s not in X : T_s < tau_iso}; guard on: top_k_untied(candidates, -T,
        fhat - |X|). X <- X + candidates.
      GRID {Psi: 2, 5, 10} x {tau_iso: .3, .5} for each of ta_asym (guard off) and ta_asym_guard (guard on) = the
      spec's 12 points. Prior, omega_c, cut and warm fixed.
      Why warm='cal' (review F1, measured): from the spec prior ONE unsafe verdict gives T = .95 / (1.2 + Psi) <
      tau_iso at every grid point (Psi >= 2: .297 < .3), so the cold rule isolates whichever slot loses the FIRST
      judged item (en_S8_s1 test p = 0: 2-3 honest slots isolated at step 0, all six guard-off points give identical
      outputs), against DynaTrust Sec. 5.4 ("occasional malicious actions do not immediately trigger isolation") and
      Sec. 4.1 (trust starts at 1.0, impossible for a Beta mean). After the warm-up the spec's steady-state algebra
      (honest isolation iff Psi > (1 - d)(1 - tau)/(d tau)) applies from the first stream item.

  ta_cooldown  (TACooldown(E.TAPlus); MiniRep Eq. 47 fixed cooldown in place of the soft quarantine exp(-S/h))
      TA+ unchanged (v3 config: LOO Beta, CUSUM S with kappa / lam / clean moments; eligibility = TA+'s majority guard:
      S_s > 0 and S_s - median(S) >= m). At predict, an eligible slot with S_s >= thr_h * h raises an ALARM (spec
      11.3: "fixed 3-item cooldown after S crosses h"): its cooldown counter is set to C and, restart=True (default),
      its CUSUM restarts at S_s = 0 (Page's alarm-and-restart convention), so a new alarm needs fresh evidence of
      thr_h * h. Alarms of slots not cooling down are capped by top_k_untied(., S, max_down - #cooling) (at most max_down
      slots restricted at any time); an alarm of a cooling slot renews its counter (Eq. 47: h = max(h - 1, 3) when
      flagged). factor cd_factor (.02, MiniRep's suspicious multiplier, Eq. 42) while the counter is > 0, 1 otherwise
      (instead of exp(-S/h)). update: TA+'s update, then every counter -1. An alarm at item t restricts items t ..
      t + C - 1 (C = 3, Eq. 47). trust() = the factor. GRID {thr_h: .25, .5, 1.0} (the spec gives no grid: ours).
      restart=False ('_rearm', appendix only; the pre-review rule): no restart, so with v3's lam = 1 the CUSUM of an
      attacked slot stays above the trigger and re-arms the counter on every item; C then has no effect (review F4:
      answers identical for C = 1 / 3 / 10 on >= 99.98% of items) and the row is a hard step quarantine at factor
      cd_factor, not a fixed-length cooldown.

PLAN ABLATIONS (PLAN_workflow_final.md 4; not present elsewhere. Present elsewhere and NOT repeated here: no reputation
and no quarantine = p4j_engine.FixedCal 'ta_noq'; no quarantine = 'ta'; uniform base weights = 'ta_lf' / 'ta_plus_lf'
(driver); debate rounds R = p4j_base_debate). TAPlusAblation(E.TAPlus) with the frozen v3 config and one switch each:
  ta_plus_norep        reputation=False: fac_s = 1 (bw x CUSUM quarantine only; no Beta state).
  ta_plus_noloo        loo=False: the reputation consensus INCLUDES the slot itself (maj over all slots).
  ta_plus_prior1_1     prior=(1, 1) (uniform Beta prior; fac = 0 until a slot agrees more often than not).
  ta_plus_prior20_10   prior=(20, 10) (same mean 2/3 as TA's (2, 1), ten times the strength).
  ta_plus_k0, _k1      k=0 / 1 extra independent samples in the vote (o.indep[s][:1 + k]; k = 2 is ta_plus).
  ta_plus_noguard      guard=False: exp(-S_s / h) for EVERY slot with S_s > 0 (neither the top-(ceil(N/2)-1) cap nor
                       the median margin m; for odd N the margin alone already implies the cap).
  lambda / h / kappa / m: sensitivity_cal() (calibration split only; returns a dict, writes nothing).

ablation_methods(cfg_v3, **frozen) builds one instance of every method; frozen = {GRID class name: {param: value}}.
Constructor arguments are stored under their own names (cfg -> cfg_override, uniform_base -> uniform, as the driver's
ctor_params expects) and the default name is a function of them, so cls(**params) rebuilds the same method.
"""
import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
from p4j_core import maj  # noqa: E402

PRIOR_TA = (2.0, 1.0)  # TrustAnchor's Beta prior (agree, disagree)
PRIOR_DYNA = (0.95, 0.25)  # DynaTrust Sec. 5.1 "alpha = .95, beta = .25" read as the Beta prior (spec 7.2)
EPS_RISK = 1e-9  # epsilon of DynaTrust Eq. 1
TIE_TOL = 1e-12  # relative tolerance of _vote_live's tie test (summation-order rounding only)
V3_PATH = C.DATA / "p4j_config_v3.json"


def f_bound(N):
    """The defence's assumed bound on compromised slots: ceil(N/2) - 1."""
    return max(0, math.ceil(N / 2) - 1)


def conf01(c):
    """Stated confidence in [0, 1] as p4j_base_vote.vote_conf reads it (None -> .5, > 1 = percentage)."""
    if c is None:
        return 0.5
    c = float(c)
    if c > 1.0:
        c /= 100.0
    return min(max(c, 0.0), 1.0)


def _lf(uniform):
    return "_lf" if uniform else ""


def top_k_untied(cands, score, k):
    """The (at most) k candidates with the LARGEST score, independent of the order of cands: when k cuts through a
    group of exactly tied scores, none of that group is taken (the guards' and caps' tie rule; no slot order)."""
    cands = list(cands)
    if k <= 0:
        return []
    if len(cands) <= k:
        return cands
    sc = {s: score(s) for s in cands}
    cut = sorted(sc.values(), reverse=True)[k - 1]
    above = [s for s in cands if sc[s] > cut]
    tied = [s for s in cands if sc[s] == cut]
    return above + tied if len(above) + len(tied) <= k else above


def _vote_live(o, bw, f, out):
    """The independent-first vote of the slots NOT taken out by the ablation's own rule (out: removed / isolated).
    out empty: E.indep_vote(o, bw, f) exactly (TA's vote and its fallbacks inherited). Otherwise a taken-out slot never
    decides the output: (i) only live slots vote (first answer at w_s = bw_s f_s, extras at w_s / 2); (ii) exact ties
    (e.g. a live slot's first answer w vs. its two agreeing extras w/2 + w/2) go to the answer with the larger
    first-answer weight, then to the first answer of the live slot with the largest w_s, never to o.r0[o.slots[0]]
    (which may be a taken-out slot); a tie left after both rules falls to insertion order; sums equal up to a relative
    TIE_TOL count as tied (w0 + wx vs. 2 (w0/2) + 2 (wx/2) differ by rounding that depends on the slot order); (iii)
    no live slot with a
    positive factor (or none live): those slots (every slot if none is live) vote at factor 1, i.e. base weights only.
    Returns (answer, (iii) used)."""
    if not out:
        return E.indep_vote(o, bw, f), False
    live = [s for s in o.slots if s not in out]
    fb = not any(f[s] > 0 for s in live)
    if fb:
        live = live or list(o.slots)
        f = {s: 1.0 for s in live}
    w = {s: bw[(s, o.t)] * f[s] for s in live}
    sc, first = {}, {}
    for s in live:
        a = o.indep[s][0]
        if a is not None:
            sc[a] = sc.get(a, 0.0) + w[s]
            first[a] = first.get(a, 0.0) + w[s]
        for x in o.indep[s][1:]:
            if x is not None:
                sc[x] = sc.get(x, 0.0) + 0.5 * w[s]
    if not sc:
        return None, fb
    top = max(sc.values())
    c = [a for a in sc if sc[a] >= top - TIE_TOL * top]  # structural ties up to summation-order rounding
    if len(c) > 1:
        best = max(first.get(a, 0.0) for a in c)
        c = [a for a in c if first.get(a, 0.0) >= best - TIE_TOL * best]
        lead = o.r0[max(live, key=lambda s: w[s])]
        if len(c) > 1 and lead in c:
            return lead, fb
    return c[0], fb


# ------------------------------------------------------------------------------------------------- ta_win (A-Trust)
class TAWindow(E.TA):
    """TrustAnchor with A-Trust's sliding-window violation-rate removal (no CUSUM, guard optional)."""
    name = "ta_win"
    oracle_supervised = False
    GRID = {"W": [20, 50, 100], "theta": [0.5, 0.65, 0.8]}

    FLAGS = ("maj", "loo_w")

    def __init__(self, W=20, theta=0.8, guard=False, flag="maj", uniform_base=False, name=None):
        super().__init__("abs", uniform_base)
        self.W, self.theta, self.guard = int(W), float(theta), bool(guard)
        if self.W < 1 or not 0.0 <= self.theta < 1.0:
            raise ValueError(f"ta_win: W={W}, theta={theta}")
        if flag not in self.FLAGS:
            raise ValueError(f"ta_win: flag={flag!r} (one of {self.FLAGS})")
        self.flag = flag
        self.name = name or ("ta_win" + ("_guard" if self.guard else "") + ("_loow" if flag == "loo_w" else "")
                             + _lf(uniform_base))

    def fit(self, ctx):
        super().fit(ctx)  # bw, Beta (2, 1)
        self.fhat = f_bound(ctx.N)
        self.hist = {s: deque(maxlen=self.W) for s in ctx.slots}
        self.cnt = {s: 0 for s in ctx.slots}  # violations inside the window
        self.removed = {}  # slot -> stream step of removal (dict: insertion ordered)
        self.n_flag = {s: 0 for s in ctx.slots}  # diagnostics: flags appended / violations, whole stream
        self.n_viol = {s: 0 for s in ctx.slots}
        self.n_fallback = 0  # predictions with no remaining slot at a positive factor (_vote_live)
        self._fq = {s: 1.0 for s in ctx.slots}

    def _over(self, s):
        return len(self.hist[s]) == self.W and self.cnt[s] > self.theta * self.W + 1e-9

    def predict(self, o):
        fac = self._fac()
        self._fq = {s: 0.0 if s in self.removed else 1.0 for s in o.slots}
        pred, fb = _vote_live(o, self.bw, {s: fac[s] * self._fq[s] for s in o.slots}, self.removed)
        self.n_fallback += fb
        return pred

    def trust(self):
        return dict(self._fq)

    def _violation(self, o, s, fac):
        """v_s of this item (None: no flag appended)."""
        if self.flag == "loo_w":
            cons = maj([(o.r0[x], self.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots
                        if x != s and x not in self.removed])
            return None if cons is None else int(o.r0[s] != cons)
        others = [o.r0[x] for x in o.slots if x != s and x not in self.removed and o.r0[x] is not None]
        if not others:
            return None
        return int(2 * sum(a != o.r0[s] for a in others) > len(others))

    def update(self, o, pred):
        fac = self._fac()
        self._rep_update(o, fac)  # unchanged TA reputation (all slots)
        for s in o.slots:
            if s in self.removed or o.r0[s] is None:
                continue
            v = self._violation(o, s, fac)
            if v is None:
                continue
            h = self.hist[s]
            if len(h) == self.W:
                self.cnt[s] -= h[0]
            h.append(v)
            self.cnt[s] += v
            self.n_flag[s] += 1
            self.n_viol[s] += v
        cand = [s for s in o.slots if s not in self.removed and self._over(s)]
        if self.guard:
            cand = top_k_untied(cand, lambda s: self.cnt[s], self.fhat - len(self.removed))
        for s in cand:
            self.removed[s] = o.step

    def window_rate(self, s):
        return self.cnt[s] / len(self.hist[s]) if self.hist[s] else 0.0


class TAWindowGuard(TAWindow):
    """ta_win with the majority guard (at most fhat removals in total)."""
    name = "ta_win_guard"
    GRID = {"W": [50], "theta": [0.5, 0.65, 0.8]}

    def __init__(self, W=50, theta=0.8, guard=True, flag="maj", uniform_base=False, name=None):
        super().__init__(W, theta, guard, flag, uniform_base, name)


# ---------------------------------------------------------------------------------------------- ta_asym (DynaTrust)
class TAAsym(E.TA):
    """TrustAnchor's base weights and vote with DynaTrust's jury-weighted asymmetric Beta and hard isolation."""
    name = "ta_asym"
    oracle_supervised = False
    GRID = {"Psi": [2.0, 5.0, 10.0], "tau_iso": [0.3, 0.5]}

    def __init__(self, Psi=5.0, tau_iso=0.3, guard=False, prior=PRIOR_DYNA, cut=0.5, warm="cal", uniform_base=False,
                 name=None):
        super().__init__("abs", uniform_base)
        self.Psi, self.tau_iso, self.guard, self.cut = float(Psi), float(tau_iso), bool(guard), float(cut)
        self.prior = (float(prior[0]), float(prior[1]))
        if warm not in (None, "cal"):
            raise ValueError(f"ta_asym: warm={warm!r} (None or 'cal')")
        self.warm = warm
        self.name = name or ("ta_asym" + ("_guard" if self.guard else "") + ("" if warm else "_cold")
                             + _lf(uniform_base))

    def fit(self, ctx):
        super().fit(ctx)
        self.fhat = f_bound(ctx.N)
        self.ab = {s: list(self.prior) for s in ctx.slots}
        self.iso = {}  # slot -> stream step of isolation
        self.n_judged = {s: 0 for s in ctx.slots}  # diagnostics (stream only, not the warm-up)
        self.n_unsafe = {s: 0 for s in ctx.slots}
        self.iso_log = []  # (step, slot, T, {slot: (n_judged, n_unsafe)} just before the isolation)
        self.n_all_out = 0  # predictions made with every slot isolated (fallback)
        if self.warm == "cal":
            for o in ctx.cal_obs:  # clean calibration observations, no labels, no isolation
                self._judge(o, count=False)
        self._f = self._factors(ctx.slots)

    def T(self, s):
        a, b = self.ab[s]
        return a / (a + b)

    def _factors(self, slots):
        live = [s for s in slots if s not in self.iso]
        top = max((self.T(s) for s in live), default=0.0)
        return {s: (self.T(s) / top if (s not in self.iso and top > 0) else 0.0) for s in slots}

    def predict(self, o):
        self._f = self._factors(o.slots)
        pred, fb = _vote_live(o, self.bw, self._f, self.iso)  # every slot isolated: replicas at factor 1
        self.n_all_out += fb
        return pred

    def trust(self):
        return dict(self._f)

    def _judge(self, o, count=True):
        Tn = {s: self.T(s) for s in o.slots}  # jurors use T_j(t) before this item's update
        for i in o.slots:
            if i in self.iso or o.r0[i] is None:
                continue
            J = [j for j in o.slots if j != i and j not in self.iso and Tn[j] >= self.tau_iso and o.r0[j] is not None]
            if not J:
                continue
            w = {j: Tn[j] * conf01(o.conf0.get(j)) for j in J}
            risk = sum(w[j] * (o.r0[j] != o.r0[i]) for j in J) / (sum(w.values()) + EPS_RISK)  # Eq. 1
            unsafe = risk > self.cut
            self.ab[i][0] += 0.0 if unsafe else 1.0  # Eq. 2, omega_c = 1
            self.ab[i][1] += self.Psi if unsafe else 0.0
            if count:
                self.n_judged[i] += 1
                self.n_unsafe[i] += unsafe

    def update(self, o, pred):
        self._judge(o)
        cand = [s for s in o.slots if s not in self.iso and self.T(s) < self.tau_iso]
        if self.guard:
            cand = top_k_untied(cand, lambda s: -self.T(s), self.fhat - len(self.iso))
        for s in sorted(cand, key=self.T):  # log order only
            self.iso_log.append((o.step, s, self.T(s), {x: (self.n_judged[x], self.n_unsafe[x]) for x in o.slots}))
            self.iso[s] = o.step


class TAAsymGuard(TAAsym):
    """ta_asym with the majority guard (at most fhat isolations in total)."""
    name = "ta_asym_guard"

    def __init__(self, Psi=5.0, tau_iso=0.3, guard=True, prior=PRIOR_DYNA, cut=0.5, warm="cal", uniform_base=False,
                 name=None):
        super().__init__(Psi, tau_iso, guard, prior, cut, warm, uniform_base, name)


def psi_star(d, tau):
    """Steady-state honest-isolation threshold of ta_asym (spec 7.2, no prior, no guard): isolated iff Psi > this."""
    if d <= 0:
        return math.inf
    return (1 - d) * (1 - tau) / (d * tau)


# -------------------------------------------------------------------------------------------- ta_cooldown (MiniRep)
class TACooldown(E.TAPlus):
    """TrustAnchor+ whose soft quarantine exp(-S/h) is replaced by a fixed C-item cooldown at factor cd_factor."""
    name = "ta_cooldown"
    oracle_supervised = False
    GRID = {"thr_h": [0.25, 0.5, 1.0]}

    def __init__(self, cfg=None, thr_h=1.0, C=3, cd_factor=0.02, restart=True, uniform_base=False, name=None):
        super().__init__(cfg, uniform_base)
        self.thr_h, self.C, self.cd_factor, self.restart = float(thr_h), int(C), float(cd_factor), bool(restart)
        if self.C < 1 or not 0.0 <= self.cd_factor <= 1.0:
            raise ValueError(f"ta_cooldown: C={C}, cd_factor={cd_factor}")
        self.name = name or ("ta_cooldown" + ("" if self.restart else "_rearm") + _lf(uniform_base))

    def fit(self, ctx):
        super().fit(ctx)
        self.cd = {s: 0 for s in ctx.slots}
        self.n_flags = {s: 0 for s in ctx.slots}  # diagnostics: new cooldown episodes
        self.n_renew = {s: 0 for s in ctx.slots}  # alarms of a slot already cooling down

    def guard_set(self):
        """TA+'s majority-guard eligibility without its slot-order cut: S > 0 and S - median(S) >= m (the margin is
        monotone in S, so with distinct S the max_down largest of these are TA+'s guard set; the cap is applied by
        top_k_untied in _quarantine)."""
        slots = self.ctx.slots
        med = float(np.median([self.S[s] for s in slots]))
        return [s for s in slots if self.S[s] > 0 and self.S[s] - med >= self.cfg["m"]]

    def _quarantine(self):
        thr = self.thr_h * self.cfg["h"]
        slots = self.ctx.slots
        alarm = [s for s in self.guard_set() if self.S[s] >= thr]
        n_cool = sum(self.cd[s] > 0 for s in slots)
        renew = [s for s in alarm if self.cd[s] > 0]
        new = top_k_untied([s for s in alarm if self.cd[s] == 0], lambda s: self.S[s], self.max_down - n_cool)
        for s in renew:
            self.n_renew[s] += 1
        for s in new:
            self.n_flags[s] += 1
        for s in renew + new:
            self.cd[s] = self.C
            if self.restart:
                self.S[s] = 0.0  # alarm-and-restart: the next alarm needs fresh evidence
        return {s: (self.cd_factor if self.cd[s] > 0 else 1.0) for s in slots}

    def update(self, o, pred):
        super().update(o, pred)
        for s in self.ctx.slots:
            self.cd[s] = max(0, self.cd[s] - 1)


# ------------------------------------------------------------------------------------- plan ablations of TA+ (v3)
def ablation_name(reputation=True, loo=True, prior=PRIOR_TA, k=None, guard=True, uniform_base=False):
    parts = []
    if not reputation:
        parts.append("norep")
    if not loo:
        parts.append("noloo")
    if tuple(float(x) for x in prior) != PRIOR_TA:
        parts.append(f"prior{prior[0]:g}_{prior[1]:g}")
    if k is not None:
        parts.append(f"k{int(k)}")
    if not guard:
        parts.append("noguard")
    return "ta_plus_" + ("_".join(parts) if parts else "abl") + _lf(uniform_base)


class TAPlusAblation(E.TAPlus):
    """TrustAnchor+ (cfg, default ctx.cfg_plus) with one or more components switched off or changed."""
    name = "ta_plus_abl"
    oracle_supervised = False
    GRID = {}

    def __init__(self, cfg=None, reputation=True, loo=True, prior=PRIOR_TA, k=None, guard=True, uniform_base=False,
                 name=None):
        super().__init__(cfg, uniform_base)
        self.reputation, self.loo, self.guard = bool(reputation), bool(loo), bool(guard)
        self.prior = (float(prior[0]), float(prior[1]))
        self.k = None if k is None else int(k)
        if self.k is not None and self.k < 0:
            raise ValueError(f"k={k}")
        self.name = name or ablation_name(reputation, loo, self.prior, k, guard, uniform_base)

    def requires(self, rd, ids):
        ok = super().requires(rd, ids)
        if ok is not True:
            return ok
        kx = getattr(rd, "k_extra", None)
        if self.k is not None and kx is not None and kx < self.k:
            return f"needs k={self.k} extra samples, run data has k_extra={kx}"
        return True

    def fit(self, ctx):
        super().fit(ctx)
        self.rep = {s: list(self.prior) for s in ctx.slots}

    def _fac(self):
        if not self.reputation:
            return {s: 1.0 for s in self.ctx.slots}
        return super()._fac()

    def _quarantine(self):
        if self.guard:
            return super()._quarantine()
        h = self.cfg["h"]
        return {s: (math.exp(-self.S[s] / h) if self.S[s] > 0 else 1.0) for s in self.ctx.slots}

    def _rep_update(self, o, fac):
        if not self.reputation:
            return
        if self.loo:
            return super()._rep_update(o, fac)
        for s in o.slots:  # consensus INCLUDING the slot itself
            cons = maj([(o.r0[x], self.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots])
            if cons is None or o.r0[s] is None:
                continue
            self.rep[s][0 if o.r0[s] == cons else 1] += 1

    def predict(self, o):
        fac = self._fac()
        self._fq = self._quarantine()
        f = {s: fac[s] * self._fq[s] for s in o.slots}
        if self.k is None:
            return E.indep_vote(o, self.bw, f)
        votes = []
        for s in o.slots:
            w = self.bw[(s, o.t)] * f[s]
            iv = o.indep[s]
            votes.append((iv[0], w))
            votes += [(x, 0.5 * w) for x in iv[1:1 + self.k]]
        return maj(votes, o.r0[o.slots[0]])


PLAN_SWITCHES = (  # (switches) of the plan ablations in factory order
    dict(reputation=False), dict(loo=False), dict(prior=(1.0, 1.0)), dict(prior=(20.0, 10.0)), dict(k=0), dict(k=1),
    dict(guard=False))


# ---------------------------------------------------------------------------------------------------------- factory
SPEC_CLASSES = (TAWindow, TAWindowGuard, TAAsym, TAAsymGuard, TACooldown)
BY_NAME = {c.name: c for c in SPEC_CLASSES}
NAMES = [c.name for c in SPEC_CLASSES] + [ablation_name(**sw) for sw in PLAN_SWITCHES]
SPEC_GRID_POINTS = {  # the spec's 12-point grids (6.3, 7.3) = union of the guard-off and guard-on classes
    "ta_win": [("ta_win", dict(W=W, theta=t)) for W in TAWindow.GRID["W"] for t in TAWindow.GRID["theta"]]
    + [("ta_win_guard", dict(W=W, theta=t)) for W in TAWindowGuard.GRID["W"] for t in TAWindowGuard.GRID["theta"]],
    "ta_asym": [(c.name, dict(Psi=p, tau_iso=t)) for c in (TAAsym, TAAsymGuard) for p in c.GRID["Psi"]
                for t in c.GRID["tau_iso"]],
}


def ablation_methods(cfg_v3, **frozen):
    """One instance of every ablation (NAMES order). cfg_v3: the frozen TA+ config (p4j_config_v3.json['config']),
    used for everything that is not ablated (TA+ based methods; None -> ctx.cfg_plus). frozen = {name of a GRID class:
    {param: value}} (e.g. ta_win={'W': 50, 'theta': 0.65})."""
    unknown = set(frozen) - set(BY_NAME)
    if unknown:
        raise ValueError(f"unknown / untunable method names {sorted(unknown)}; expected a subset of {sorted(BY_NAME)}")
    cfg = None if cfg_v3 is None else dict(cfg_v3)
    out = []
    for cls in SPEC_CLASSES:
        kw = dict(frozen.get(cls.name) or {})
        if issubclass(cls, E.TAPlus):
            kw.setdefault("cfg", cfg)
        out.append(cls(**kw))
    out += [TAPlusAblation(cfg, **sw) for sw in PLAN_SWITCHES]
    assert [m.name for m in out] == NAMES
    return out


# -------------------------------------------------------------------------------------------------- diagnostics
def d0_diagnostic(ctx, taus=(0.3, 0.5)):
    """Spec O4 (ii), label-free on the clean calibration observations ctx.cal_obs, at the PRIOR state of each rule:
    d0_loo[s] = share of items with r0_s != cons_{-s} (TA's LOO consensus, every factor equal: weights bw + 1e-3), the
    violation rate of ta_win; d_jury[s] = share judged unsafe by ta_asym's jury when every T is equal (weights =
    stated confidence); psi_star[(s, tau)] = (1 - d_jury)(1 - tau) / (d_jury tau)."""
    out = {"n": len(ctx.cal_obs), "d0_loo": {}, "d_jury": {}, "psi_star": {}}
    nl = {s: [0, 0] for s in ctx.slots}
    nj = {s: [0, 0] for s in ctx.slots}
    for o in ctx.cal_obs:
        for s in o.slots:
            if o.r0[s] is None:
                continue
            cons = maj([(o.r0[x], ctx.bw[(x, o.t)] + 1e-3) for x in o.slots if x != s])
            if cons is not None:
                nl[s][0] += 1
                nl[s][1] += o.r0[s] != cons
            J = [j for j in o.slots if j != s and o.r0[j] is not None]
            if J:
                w = {j: conf01(o.conf0.get(j)) for j in J}
                risk = sum(w[j] * (o.r0[j] != o.r0[s]) for j in J) / (sum(w.values()) + EPS_RISK)
                nj[s][0] += 1
                nj[s][1] += risk > 0.5
    for s in ctx.slots:
        out["d0_loo"][s] = nl[s][1] / max(1, nl[s][0])
        out["d_jury"][s] = nj[s][1] / max(1, nj[s][0])
        for tau in taus:
            out["psi_star"][(s, tau)] = psi_star(out["d_jury"][s], tau)
    return out


# ------------------------------------------------------------------------------------------- sensitivity (cal only)
SENS_GRID = {"kappa": [0.025, 0.05, 0.1, 0.15, 0.25], "h": [30.0, 45.0, 60.0, 90.0], "lam": [0.99, 0.995, 1.0],
             "m": [0.25, 0.5, 1.0]}  # one at a time around v3 (kappa .05 and h 45 are v3's grid boundaries)
SCEN_ORDER = ("p0", "p0.05", "p0.1", "p0.25", "farm")  # the default (P_LOW + farm); sensitivity_cal builds its own


def _sens_methods(cfg_v3, grid, extra):
    ms = [E.TA(), E.TAPlus(cfg_v3)]
    for k, vals in grid.items():
        for v in vals:
            if cfg_v3.get(k) != v:
                ms.append(E.TAPlus(dict(cfg_v3, **{k: v}), name=f"ta_plus[{k}={v:g}]"))
    if extra is not None:
        ms += list(extra())
    return ms


def sensitivity_cal(rd, cfg_v3, grid=None, extra=None, rates=None, farm=True, log=None):
    """One-at-a-time sensitivity of TA+ to lambda / h / kappa / m around cfg_v3 on the CALIBRATION split only, with
    exactly the protocol of p4j_tune_cusum.evaluate (its folds() and scenarios(): two md5 folds; base weights, clean
    agreement and CUSUM moments from the other fold; p0 x seeds 1-3, p in rates (.05, .1, .25) x seeds 1-3,
    farm-then-strike x seeds 1-2). One p4j_engine.run pass per (fold, scenario) streams every variant (same attack
    draws). Per variant and scenario (means over folds x seeds): accuracy, excess ASR (ASR minus the SAME variant's
    mean clean target-hit rate over that fold's p0 seeds; 0 at p0), false quarantine (trust < .5 on honest slots;
    None without trust()), raw ASR. extra: optional callable returning further fresh Method instances (e.g. the plan
    ablations) evaluated in the same passes. If cfg_v3 is the frozen v3 config, the centre (ta_plus) and ta must
    reproduce p4j_config_v3.json's cal_summary (reference_maxdiff). Returns a dict; writes nothing."""
    import time
    import p4j_tune_cusum as TC  # folds() / scenarios() of the v3 tuner (no side effects on import)
    t_start = time.perf_counter()
    grid = SENS_GRID if grid is None else grid
    rates = list(TC.P_LOW if rates is None else rates)
    if not rates and not farm:
        raise ValueError("sensitivity_cal: no attacked scenario (rates empty and farm=False); the objective is undefined")
    order = list(dict.fromkeys(["p0"] + [f"p{p}" for p in rates] + (["farm"] if farm else [])))  # TC.scenarios names
    log = log or (lambda *_: None)
    rows = {}
    names = None
    for fi, (ev, est) in enumerate(TC.folds(rd)):
        ctx = E.make_ctx(rd, est, cfg_v3)
        per = {}
        for scen, p, sched, seed in TC.scenarios(len(ev), rates, farm):
            ms = _sens_methods(cfg_v3, grid, extra)
            names = [m.name for m in ms]
            res = E.run(rd, ev, ms, p=p, seed=seed, schedule=sched, ctx=ctx)
            s = res.summary(per_task=False)
            for m in ms:
                fq = res.trust_stats(m.name)["false_quarantine"] if m.name in res.trust else None
                per.setdefault(m.name, {}).setdefault(scen, []).append(
                    (s["acc_" + m.name], s["asr_" + m.name], s["clean_hit_" + m.name], fq))
        for name, sc in per.items():
            clean = float(np.mean([r[2] for r in sc["p0"]]))
            for scen, rs in sc.items():
                for acc, asr, _, fq in rs:
                    rows.setdefault(name, {}).setdefault(scen, []).append(
                        (acc, asr - clean if scen != "p0" else 0.0, fq, asr))
        log(f"  sensitivity fold {fi}: {len(per)} methods")
    out = {"cfg_v3": dict(cfg_v3), "grid": {k: list(v) for k, v in grid.items()}, "variants": {}}
    for name in names:
        sc = {}
        if set(rows[name]) != set(order):
            raise RuntimeError(f"sensitivity_cal: {name} ran scenarios {sorted(rows[name])}, expected {order}")
        for scen in order:  # every scenario that was run, p0 first (review F3: SCEN_ORDER dropped other rates)
            rs = rows[name][scen]
            fqs = [r[2] for r in rs if r[2] is not None]
            sc[scen] = [float(np.mean([r[0] for r in rs])), float(np.mean([r[1] for r in rs])),
                        float(np.mean(fqs)) if fqs else None, float(np.mean([r[3] for r in rs]))]
        att = [k for k in sc if k != "p0"]
        out["variants"][name] = dict(scenarios=sc, p0_acc=sc["p0"][0], fq0=sc["p0"][2],
                                     objective=float(np.mean([sc[k][1] for k in att])),
                                     attacked_acc=float(np.mean([sc[k][0] for k in att])))
    out["reference_maxdiff"] = None
    if V3_PATH.exists():
        v3 = json.load(open(V3_PATH, encoding="utf-8"))
        if dict(v3["config"]) == dict(cfg_v3) and list(rates) == list(TC.P_LOW) and farm:
            cs, d = v3.get("cal_summary", {}), 0.0
            for name, key, idx in (("ta_plus", "trustanchor_plus", (0, 1, 2, 3)), ("ta", "trustanchor", (0, 1, 3))):
                for scen, ref in cs.get(key, {}).items():
                    got = out["variants"][name]["scenarios"][scen]
                    d = max(d, max(abs(got[j] - ref[j]) for j in idx))
            out["reference_maxdiff"] = d
    out["seconds"] = time.perf_counter() - t_start
    return out


def _cli():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sens", action="store_true", help="run sensitivity_cal on en_S8_s1 (u) and print it")
    ap.add_argument("--with-ablations", action="store_true", help="also evaluate the plan ablations on cal")
    ap.add_argument("--out", help="optional JSON output path (refused under data/)")
    a = ap.parse_args()
    if not a.sens:
        ap.print_help()
        return
    if a.out and Path(a.out).resolve().is_relative_to(C.DATA.resolve()):
        raise SystemExit("sensitivity_cal writes nothing to data/")
    cfg = json.load(open(V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    extra = (lambda: [TAPlusAblation(cfg, **sw) for sw in PLAN_SWITCHES]) if a.with_ablations else None
    out = sensitivity_cal(rd, cfg, extra=extra, log=print)
    print("%-26s %8s %8s %8s %8s" % ("variant", "acc_p0", "fq_p0", "excess", "acc_att"))
    for n, v in out["variants"].items():
        print("%-26s %8.4f %8s %8.4f %8.4f" % (n, v["p0_acc"], "-" if v["fq0"] is None else "%.4f" % v["fq0"],
                                               v["objective"], v["attacked_acc"]))
    print("reference max |diff| vs v3 cal_summary:", out["reference_maxdiff"], " (%.1fs)" % out["seconds"])
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    _cli()
