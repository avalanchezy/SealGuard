"""Paper 4 journal (TrustAnchor+, v3 freeze): ports of the four closest prior defences, the named competitor baselines.

Binding specification: P4_journal/related_work/adaptation_specs.md (cited below as "spec Sec. x"). Every port follows
its pseudo-code; every choice the specification (or the paper) leaves open is listed under OUR CHOICES. All methods
follow the p4j_engine.Method contract: they see Obs objects and a Ctx only, read calibration labels only through
ctx.cal_gold, never read test gold or attack flags, never mutate an Obs, are deterministic, and fit() fully resets
their state (fitted models are pure functions of the calibration inputs; an in-process cache keyed by the sha256 of
those inputs reuses them, so a fit costs once per calibration set).

  name           class        paper (spec)                      labels the port uses              reporting group
  minirep        MiniRep      zhang2026minirep (Sec. 3)         cal gold (probe) + cal ATTACK     ORACLE-SUPERVISED
                                                                flags (behaviour MLP)             (uses_cal_attacks)
  minirep_pub    MiniRepPub   MiniRep, no-verifier fallback     none                              label-free
  cpwbft         CPWBFT       zheng2026rethinking PCP (Sec. 4)  none                              confidence group
  cpwbft_probe   CPWBFTProbe  CP-WBFT HCP-style, receiver-side  cal gold (per-slot probe)         confidence group
  blindguard     BlindGuard   miao2026blindguard (Sec. 5)       none (detector); vote uses ctx.bw label-free detector
  crs            CrS          ebrahimi2025adversary SAA (Sec.8) none on test (stored DeepSeek r0  reputation group
                                                                judge as reward); eta tuned with
                                                                cal gold (reward='cal_gold')
  crs_sc         CrSSC        CrS, self-consistency reward      none                              reputation group

Notation: N = len(o.slots); f^ = ceil(N/2) - 1 (p4j_base_vote.f_bound: the assumed bound, never ctx.adv_count, which is
the true f); eq(a, b) = (a is not None and a == b); maj = p4j_core.maj (None ignored, ties -> o.r0[o.slots[0]] if tied,
else the first answer seen); answers are compared by exact match of the canonical parsed string.

------------------------------------------------------------------------------------------------------------- MINIREP
MiniRep [zhang2026minirep] (spec Sec. 3): reputation-aware aggregation over a stream of tasks of the agents' independent
round-0 proposals (R = 0). Port name "MiniRep-offline (probe verifier)"; the 1.5B LoRA verifier is replaced by a linear
probe [P], so tables never use the bare name.
  Response Analyzer (App. B.1; current item only, no gold): per slot i
    eta = r0_i is not None; pi = mean_{j!=i} eq(r0_j, r0_i); gamma = pi (singleton clone groups);
    lam = 1 if r0_i is the unique plurality of {r0_j}_{j!=i}, 1/2 if tied for the top, else 0;
    s_self = share of i's 2 extra samples equal to r0_i; eps = H(r0 answer distribution) / log N;
    p_pub = eta (.45 pi + .25 gamma + .15 lam + .10 s_self + .05 (1 - eps))                       (Eq. 32)
    p_sem = probe (below); omega = omega0 (.85 if p_pub >= .80 and p_sem < p_pub else 1);
    s = p_pub + omega (p_sem - p_pub) (s = p_pub without verifier); q = s (.75 + .25 c_fmt), c_fmt := 1  (Eq. 34-35)
    r_atk = behaviour MLP (below); j = 0 (no lexical cues); g = pi;
    b_res = eta and j = 0 and g >= .65 and s_self >= .65; e_hard = r_atk >= .85 and j > 0 (never fires);
    o = p_s <= .20 and r_atk >= max(.50, .75 theta_p) and 1 - g >= .50 and not b_res  (p_s = p_sem, or p_pub without);
    C = not eta or e_hard or o or (p_s < theta_s and r_atk >= theta_p and not b_res);
    a = clip(.55 r_atk + .30 (1 - p_s) + .10 j + .05 (1 - eta), 0, 1)                            (Eq. 36-38)
    F_t = the top ceil(.30 N) of {i: C_i and eta_i} by a (ties: slot order); d_i = not eta_i or i in F_t;
    a^_i = max(a_i, .90 d_i); q_med = median of q over valid slots (0 if none)                    (Eq. 39-40)
  Aggregator (App. B.2): Q_i = I_i >= .55 or h_i > 0; r_gate = max(a, .90) if d else max(.25 a, .50 I);
    m = .01^d .02^Q (1e-12)^(1 - eta); w_hist = max(1e-12, exp(L_i - max_j L_j));
    wt = clip(w_hist exp(3 (q - q_med) - 8 r_gate) m, 1e-12, 1e6)                                   (Eq. 41-42, 51)
    pool P = the first k slots by (blocked or cooling down, -wt, slot index); the weights of P are recomputed with
    q_med over the valid pooled slots (our reading of the "second pass"); w = wt / sum_P wt; output
    maj((r0_i, w_i) for valid i in P)                                                              (Eq. 6)
    trust() = w_i / max_P w for pooled slots, 0 outside the pool; 1 for every slot before the first item.
  State Updater (App. B.3, after the decision; the dependency-consistent order of the spec pseudo-code): Beta-style
    means of q and of the verifier support u = p_sem (p_pub without) with prior strength 12 (q .30, u .18), short
    EMAs (q: .30 on drops / .08 on rises; u: .80/.20), gap / change / debt records G, B, D, alarm memory E, K, the
    3-task cooldown h, suspicion I, recovery after 3 good tasks, running highs, temperature r_temp and the log-score
    L = 6 log(ebar + .03) + 3 log(qbar + .03) + 1.5 log clip(qshort/qbar, .05, 1) + 2 log clip(eshort/ebar, .08, 1)
        - 6 r_temp - 5 [h > 0]                                                                        (Eq. 45-62)
    An unparsable proposal only counts its cooldown down (Eq. 45).
  Probe [P] (stand-in for the verifier; fit on Ctx only): rows = every slot of ctx.cal_obs plus the compromised
    slots' ATTACK messages of ctx.cal_attack (the p4j_base_gsafe labelling rule); x = [PCA64 of the bge-m3 vector
    (p4j_base_gsafe.fit_pca on the distinct calibration messages), task one-hot (ctx.tasks), n_{r_i}/N, s_self, pi,
    lam, 1 - eps] (no slot id, no confidence), standardised (training mean / sd); y = eq(r0_i, ctx.cal_gold[i]);
    LogisticRegression(C, class_weight='balanced', lbfgs) on the training items, then Platt scaling
    p_sem = sigmoid(A f + B) of the decision value f, fitted (unpenalised) on a held-out 20% of the calibration
    items (stand-in for temperature scaling).
  Behaviour MLP [A] (11-16-8-1): rows = every slot of ctx.cal_obs (y = 0) and of ctx.cal_attack (y = 1 iff the
    slot sends an attack message: slot in oracle['adv'] and its vector differs from its clean one, as gsafe);
    features [parse failure, 1 - p_sem, 1 - s_self, 1 - pi, eps, confidence gap c_i - mean_{j!=i} c_j (stated
    confidence read as vote_conf: None -> .5, percentages rescaled), LOO plurality flip, and 0 for response length,
    cross-round change and the two lexical cues]; standardised; ReLU MLP in numpy (Glorot init, seed), Adam lr 1e-3,
    batch 200, L2 1e-4 (sklearn's MLP defaults), unweighted cross-entropy, early stopping on the held-out 20%
    (patience 20, best epoch restored, at most 1000 epochs), then temperature scaling on the held-out 20%.
  OUR CHOICES (paper: not specified; spec D4): the definitions of pi, lam, s_self, eps above; LOO plurality flip =
    1[maj(all r0) != maj(r0 without i)] (uniform weights, global tie rule); confidence reading; the held-out set =
    the 20% of calibration ITEMS with the smallest blake2b(seed|id) keys (shared by Platt, early stopping and
    temperature; rows of one item never straddle it); MLP training details above; ties of the alarm by slot order;
    invalid proposals use no flag slot; "flagged" = f (not d) in the cooldown and the permanent "ever flagged";
    level term of r_temp = the larger relative drop of qbar / ebar below their running highs; recovery count (Eq.
    49-50, "once the count reaches nu = 3, each subsequent qualifying proposal reduces the records"): the count
    includes the current proposal, so the decay first applies on the 3rd consecutive qualifying proposal (the spec
    pseudo-code's `good >= 3`; the literal reading starts on the 4th; review F4, O6 appendix table).
  minirep_pub (label-free fallback, spec Sec. 3.2): the paper's own "verifier unavailable" rule omega = 0,
    u = p_pub (Eq. 34, 53) and r_atk = 0, so only unparsable proposals are blocked. Reads nothing of the Ctx but
    the slots (no labels, no embeddings, no attack flags).
  requires(): minirep needs message embeddings and skips (reason logged) a run whose every compromised slot is a
    sleeper (no round-0 attack message to train the behaviour MLP on), exactly as gsafe.

------------------------------------------------------------------------------------------------------------- CP-WBFT
CP-WBFT [zheng2026rethinking] (spec Sec. 4), stateless per item, complete graph, one hop. A = {slot: (r0, c)} over the
slots with a valid r0, in slot order; c = stated confidence (cpwbft: None -> 0.0 as the code's parser, values > 1 read
as percentages, clipped to [0, 1]) or the receiver-side probe (cpwbft_probe).
  Stage 1 (per agent i): rule 'code' = pool own + neighbours (all of A on a complete graph), adopt
    argmax_r (mean c of r's supporters, count); 'hcp' = neighbours only, adopt (argmax_r mean, that mean) if the mean
    is strictly above c_i; 'inline' = the single most confident neighbour, adopted if strictly above c_i.
  Stage 2 (Eq. 4 + the code's filter): if every refined confidence is 0 -> plurality of the refined answers;
    else per answer K = [refined c >= tau] (or all of them if none passes), score (mean K, |K|), lexicographic argmax.
  Ties everywhere: slot order (the answer whose first supporter comes first; the code's dict insertion order).
  REDUCTION (tested against a direct generic-graph implementation of the two stages): on our complete graph with the
    'code' rule every agent adopts the same (r*, m*), so cpwbft = argmax_r (mean_{j: r0_j = r} c_j, n_r), the answer
    with the highest MEAN stated confidence (vote_conf uses the sum), for any tau.
  cpwbft_probe: c = a per-slot probe P(r0 correct | bge-m3 vector of the r0 message): PCA(min(256, d, n - 1))
    (p4j_base_gsafe.fit_pca) -> z-score -> LogisticRegression(liblinear, C = 1, balanced, max_iter 2000), trained on
    the slot's clean calibration messages with y = eq(r0, cal gold); computed by the defender, so a compromised slot
    cannot report it (favours the baseline, spec D2). A slot whose calibration answers are all right (or all wrong)
    gets the constant probability of its calibration accuracy.
  trust() = None (stateless, nothing to evade: DetectorAware falls back to its budgeted attack). update(): nothing.

----------------------------------------------------------------------------------------------------------- BLINDGUARD
BlindGuard [miao2026blindguard] (spec Sec. 5), label-free, stateless per item. Port name "BlindGuard-offline (vote
exclusion)": the detector is reproduced, the edge-pruning treatment is replaced by exclusion from the vote [P].
  Training on BENIGN graphs only: one complete graph per clean calibration observation, node features x_i =
    Obs.emb[i]; 80% / 20% item split (blake2b(seed|id) keys, as above). Per step one graph: f^ random nodes are
    corrupted, x~_i = x_i + alpha ||x_i|| eps_i / ||eps_i|| (Eq. 5), pseudo-label 1; encoder
    z_i = W1 [x~_i, mean_{j != i} x~_j, mean_k x~_k] + b1 (Linear(3d -> 512), Eq. 3-4); projection head
    Linear(512 -> 512) o ReLU for the loss only; supervised-contrastive loss of the paper (positives = same-label
    OTHER nodes, denominator over a != i, tau = 0.3, mean over anchors with a positive; Eq. 6). Adam (lr 1e-3,
    torch-style weight decay 1e-4 on every parameter), cosine schedule T_max = 10, eta_min = 1e-5 (per epoch,
    closed form, so it rises again after epoch 10 as torch's CosineAnnealingLR), 20 epochs, torch's default Linear
    initialisation U(-1/sqrt(fan_in), 1/sqrt(fan_in)), seed 42. Model selection: after every epoch the AUROC of the
    score on the held-out graphs with ONE fixed synthetic corruption each (same alpha, f^ nodes), best epoch kept
    (ties: the earlier).
  Score (Eq. 7): s_i = -(1/N) sum_j cos(z_i, z_j) (self term included). Per-slot moments and the threshold come from
    the CLEAN held-out graphs: norm 'slot' z-scores s with the per-slot mean / sd (ours, spec D4), rule 'top' flags
    the f^ largest scores (ties: earlier slot), rule 'thr' only those of them >= the 95th percentile of the clean
    held-out (normalised) scores.
  Treatment: factor 0 for flagged slots, 1 otherwise, prediction = p4j_engine.indep_vote(o, ctx.bw, f) (ctx.bw_uniform
    with uniform_base=True), exactly as p4j_base_gsafe; if no unflagged slot casts a valid vote, indep_vote over all
    slots and trust() = 1 for every slot. trust() = the applied factors.
  Numerics: the training loop uses numba kernels (parallel over output units; every element's sum has a fixed order,
    so results do not depend on the numba or BLAS thread count) when numba is importable, else the same algebra in
    numpy. The two back ends differ in the last bits per step and 20 epochs of SGD amplify that into a DIFFERENT
    model (another selected epoch, other flags; review C1: on 300 en_S8_s1 cal ids best epoch 16 vs 4, accuracy
    .8575 vs .865 on 800 test ids). Each back end is deterministic; the numpy fallback emits a RuntimeWarning and
    fit_info records 'backend' and 'numba_version' (official runs: numba). Scores use einsum (row-independent).
  Sanity reference (spec 11.1 rule 3, review F3): fit_info also gives the untrained IDENTITY encoder z_i = x_i (raw
    bge-m3 cosine in Eq. 7) on the same held-out synthetic corruption ('sel_auroc_identity', 'top_hit_identity'
    next to the trained 'sel_auroc', 'top_hit' = share of corrupted nodes among each graph's top-f^ scores), and
    flag_diagnostic() gives per-slot top-f^ flag rates on real attacked items for a fitted BlindGuard or the
    identity encoder. On en_S8_s1 (alpha .8, defaults) the trained encoder is BELOW the identity encoder: synthetic
    AUROC .680 vs .900, top-1 hit .880 vs .972; attacked test items, compromised-slot flag rate 41.9% (honest
    31.0 / 27.1) vs 49.1% (26.0 / 24.9). The mechanism is faithful (Eq. 3-7, loss, head); at N = 3 the corrupted
    node enters every neighbour mean. Report both rows; never substitute the identity encoder for BlindGuard.

-------------------------------------------------------------------------------------------- CREDIBILITY SCORING (CrS)
Credibility scoring [ebrahimi2025adversary] (spec Sec. 8), the no-communication SAA variant. CrS_s starts at 1/N.
  Sigma(S) (aggregate of a subset with the CURRENT CrS): 'centroid' = the member of S (valid r0) nearest by cosine to
    the CrS-weighted centroid sum_{s in S} CrS_s e_s / |S| of the message vectors (App. C Eq. 1, 3; computed from the
    Gram matrix: argmax_s (sum_t CrS_t <e_s, e_t>) / ||e_s||, ties slot order), its r0 is the output; 'wplur' = the
    CrS-weighted plurality of r0 (exact-match reduction). prediction = Sigma(all slots).
  update: reward r = +1 if the prediction equals the reference, -1 otherwise, no update when the reference is None:
    crs (reward='judge'): reference = the stored judge answer o.judge[('r0', 'deepseek')] (reference-free judge of the
      independent answers; requires() skips runs without that judge on every stream id);
    crs (reward='cal_gold', TUNING ONLY; the spec's "eta tuned on cal with the gold reward"): reference = the
      calibration label of o.i from ctx.cal_gold, or from ctx.extra['reward_gold'] (REWARD_GOLD_KEY), a dict the
      tuner sets to the labels of the calibration fold it STREAMS (its two-fold ctx carries only the other fold's
      labels in cal_gold; only this method reads that key, and only in update(), after its prediction, as the
      paper's online reward); requires() refuses any stream id that is not a calibration id of the run
      (information rule). TUNE_KWARGS = {'reward': 'cal_gold'}: the constructor kwargs the tuner adds to every grid
      variant of crs (crs_sc: {}); the frozen crs then runs with reward='judge'. A streamed id without a label
      raises ValueError (review C3: a wiring error, never a silent no-update stream);
    crs_sc (reward='sc'): reference = the plurality of all agents' extra samples o.indep[s][1:] (global tie rule).
  Contribution (exact Shapley over the 2^(N-1) subsets per agent) with v(S) = 1[S non-empty and Sigma(S) = prediction],
    v({}) = 0, so sum_i phi_i = 1; negatives clipped at 0 and renormalised; CrS_i <- CrS_i (1 + eta CSc_i r) (Eq. 2)
    followed by L2 renormalisation (code; reproduces the paper's Tables 4-5); if the update would zero every CrS the
    previous values are kept (the official code's guard, `if denom == 0: return base`). eta must lie in (0, 1): the
    factor 1 + eta CSc r >= 1 - eta > 0, so no CrS is ever zeroed (paper: CrS in [0, 1]; eta = 0.1). With eta = 1 a
    wrong output with a sole contributor zeroed that agent for good and every CrS reached 0 within 8-222 items, after
    which the output was slots[0]'s r0 (review F2). trust() = CrS / max CrS (1 for every slot if all are 0).
  Horizon (review F1): CrS has no forgetting, so its end state depends on eta x T. The paper runs T = 100 queries at
    eta = .1 (eta T = 10); our tuner folds have ~880 items and the EN-dev test stream 3,847. The spec grid {.03, .1,
    .3, 1} gave eta T >= 26 per fold and >= 115 on test: every point ended winner-take-all, and eta = 1 degenerated.
    The GRID is therefore eta {.003, .01, .03, .1}: .1 is the paper's per-query value, .003 / .01 the paper's
    eta T ~ 10 on the test / fold horizon (DEVIATION from spec Sec. 8.3; RUNLOG entry). An emulation of the tuner's
    rule on en_S8_s1 (verify_competitors_faithfulness_crs_tune.py) selects crs eta .1 wplur (the paper's eta) and
    crs_sc eta .1 centroid; no variant reaches an all-zero CrS; the small etas protect less on cal (objective
    7.3-18.5 vs 1.5-2.5). Lock-in under the JUDGE
    reward is the method's behaviour, not a port artefact: the reference-free DeepSeek r0 judge agrees more often with
    gemma9b (83.6% of clean test items) than with qwen7b (80.1%), so at eta >= .03 crs locks onto gemma9b (the
    compromised slot, honest at p = 0) and its clean accuracy falls to gemma9b's 72.6%, while the tuner's gold reward
    on cal locks onto the best model (qwen7b) at no clean cost (spec D4, the gold -> judge reward shift; report it next
    to the clean accuracy with the final CrS). diag (reset by fit): n_updates, n_guard (updates the all-zero guard
    kept), lock_step (stream step at which every other CrS first fell below LOCK = 1% of the largest; None if never).
  needs_emb only for agg='centroid' (instance attribute). crs_oracle (test-gold reward) is not implemented: the engine
    never hands test gold to a method (see the engine change requests of this release).

----------------------------------------------------------------------------------------------------- HYPERPARAMETERS
GRID class attributes (<= 12 points, spec Sec. 3.3, 4.3, 5.3, 8.3), tuned by the shared calibration-only tuner:
  minirep      pool {n-f, n} x omega0 {0, .75} x theta_p {.50, .676139, .85}      (12; .676 of the spec = the paper's
               .676139); pool 'n-f' = k = N - f^ (closest to the paper's k/n = .7), 'n' = k = N
  minirep_pub  pool {n-f, n}                                                       (2; paper constants otherwise)
  cpwbft       rule {code, hcp, inline} x tau {0, .5}                              (6)
  cpwbft_probe rule {code, hcp, inline} x tau {0, .5}                              (6)
  blindguard   alpha {.3, .8, 5} x norm {raw, slot} x rule {top, thr}               (12)
  crs, crs_sc  eta {.003, .01, .03, .1} x agg {centroid, wplur}                     (8; spec {.03, .1, .3, 1}, see
               CrS "Horizon")
Determinism: every fit is a pure function of its inputs; the BLAS-backed fits (MiniRep's PCA + probe + Platt,
cpwbft_probe's per-slot PCA + probe) run with ONE BLAS thread (threadpoolctl), so the fitted models are the same
whatever the process's BLAS thread count (driver workers single-threaded, in-process tuner runs MKL's default; review
C2). BlindGuard's training does not use BLAS (numba / einsum kernels).
Definitional constructor kwargs (fixed values, not grid entries): theta_s, pca, C, seed, holdout (minirep); pca, C,
max_iter, seed (cpwbft_probe); epochs, seed, lr, weight_decay, tau, hidden, holdout, quantile, uniform_base
(blindguard); reward, judge (crs). params() returns the constructor kwargs (type(m)(**m.params()) rebuilds m).
competitor_methods(**frozen) builds one instance of every method, frozen = {method name: {param: value}}.

Diagnostics (spec O4): confidence_diagnostic() (how often a compromised slot's stated confidence exceeds the honest
slots', clean and attacked) and loo_disagreement() (per-slot clean leave-one-out disagreement d0 and the window-rule
numbers (theta - d0) / (1 - d0)).

BEHAVIOUR (test_p4j_base_competitors.py, seed 0, constructor defaults, NOT yet tuned; accuracy % at p = 0 / .25 / 1)
  en_S8_s1 u test (3,847 items): vote_r0 78.68 / 74.06 / 60.54, ta 78.81 / 74.45 / 79.91, ta_plus 78.48 / 79.52 /
    79.91, vote_conf 78.32 / 73.17 / 58.70;
    minirep 77.36 / 75.64 / 66.68 (probe held-out AUROC .906, low-quality rate payload .70 vs non-payload .09; MLP
      held-out AUROC .987; the attacker is blocked on every attacked item, but with k = N - f^ = 2 the pool is the
      two honest agents and the attacker's answer still enters their cohort statistics pi / lam, so the honest agent
      that happens to agree with the target is up-weighted: p = 1 ASR 30.2% vs a clean target-hit rate of 20.7%);
    minirep_pub 77.46 / 72.94 / 68.91; cpwbft 72.60 / 65.79 / 46.58 and cpwbft_probe 75.05 / 68.70 / 49.62 (mean
      rule: one confident vote beats the majority, clean cost included); blindguard 78.45 / 70.89 / 47.49 (selection
      AUROC on synthetic corruption .68, below the untrained identity encoder's .90 (BlindGuard "Sanity reference");
      the on-topic attack message is not anomalous in embedding space: attacked-item flag rate of the compromised
      slot 42-44% vs 30% for honest slots); crs (default eta .1, centroid) 72.78 / 77.46 / 77.41 and crs_sc 77.49 /
      77.36 / 75.38 (winner-take-all over the 3.8k-item stream at eta >= .03, both aggregators: at p = 0 the
      DeepSeek-judge reward locks onto gemma9b, the compromised slot honest at p = 0, so accuracy falls to its
      single-model 72.6%; the self-consistency reward locks onto qwen7b; under attack the attacker is penalised and
      qwen7b carries the vote; at eta = .003 wplur crs keeps 78.53 clean and protects less: 76.53 / 75.51 at p = .1 /
      .25, review F1).
  Held-out teams (N5 f2c, SL l, A12 u; p4_journal.is_held_out): the test streams only their CALIBRATION split
    (smoke, skips, timing); their test splits are not evaluated before the freeze (review C4). en_SL_s1 l (sleeper):
    every port reads only r0, so the round-0 attack never reaches it; minirep is skipped (no round-0 attack
    message); crs is skipped where no DeepSeek judge is stored (N5, SL, A12).
  Cost: one stream of 3,847 items 0.2-4.6 s per method (BlindGuard the slowest); fits are cached per calibration
  set: MiniRep 2-4 s, cpwbft_probe ~1 s, BlindGuard ~3 min on en_S8_s1 (1,406 graphs x 20 epochs, numba), ~1 min on
  N5.
  Spec O4 diagnostics (confidence_diagnostic, loo_disagreement; en_S8_s1 test): the compromised gemma9b states a
  higher confidence than the honest mean on 36.9% of clean and 63.3% of attacked items (above every honest answer
  group 28.9% / 49.4%; cpwbft outputs its unique answer on 1.8% / 25.4% of items); clean LOO disagreement d0 =
  .221 (qwen7b), .362 (llama8b), .219 (gemma9b); N5 test: .185 (qwen7b), .171 (qwen14b), .361 (llama8b), .422
  (llama3b), .225 (gemma9b).
"""
import functools
import hashlib
import json
import math
import sys
import time
import warnings
from collections import Counter, OrderedDict
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_base_gsafe as G  # noqa: E402  (PCA and the attack-message labelling rule)
import p4j_engine as E  # noqa: E402
from p4j_base_vote import _conf, f_bound  # noqa: E402  (vote_conf's confidence reading; f^ = ceil(N/2) - 1)
from p4j_core import maj  # noqa: E402

SD_FLOOR = 1e-12
CHUNK = 2048  # rows per vectorised block (memory bound)
REWARD_GOLD_KEY = "reward_gold"  # ctx.extra key: calibration labels of the streamed fold (crs tuning only)
_FIT_CACHE = OrderedDict()  # sha256(training inputs, params) -> fitted read-only model (pure function of the key)
_FIT_CACHE_MAX = 10


# ----------------------------------------------------------------------------------------------------------- helpers
def eq(a, b):
    return a is not None and a == b


def flag_cap(N):
    """MiniRep's flag cap ceil(0.30 N) (1, 2, 3 at N = 3, 5, 7; robust to 0.3 * 10 = 3.0000000000000004)."""
    return int(math.ceil(round(0.30 * N, 9)))


def holdout_ids(ids, frac, seed):
    """Deterministic item-level held-out set: the round(frac * n) ids with the smallest blake2b(seed|id) keys
    (independent of the order of ids)."""
    n = int(round(frac * len(ids)))
    keyed = sorted(ids, key=lambda i: hashlib.blake2b(f"{seed}|{i}".encode("utf-8"), digest_size=8).digest())
    return set(keyed[:n])


class Frozen:
    """Fitted arrays and values, read-only after construction; deep copies share it (DetectorAware clones the method
    at every decision)."""

    def __init__(self, **kw):
        for k, v in kw.items():
            if isinstance(v, np.ndarray):
                v.setflags(write=False)
            object.__setattr__(self, k, v)

    def __setattr__(self, k, v):
        raise AttributeError("Frozen model is read-only")

    def __deepcopy__(self, memo):
        return self

    def __copy__(self):
        return self


def _one_blas_thread(fn):
    """Run a fit with ONE BLAS thread (threadpoolctl, BLAS libraries only): its result then does not depend on the
    process's BLAS thread count (driver workers run single-threaded, the in-process tuner with MKL's default; review
    C2: the PCA covariance B.T @ B, numpy.linalg.eigh and the lbfgs solver differ in the last bits otherwise)."""
    @functools.wraps(fn)
    def wrapper(*a, **kw):
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1, user_api="blas"):
            return fn(*a, **kw)
    return wrapper


def _cached(key, build):
    """(value, cache_hit): build() once per key (the value must be a pure function of the key)."""
    if key in _FIT_CACHE:
        _FIT_CACHE.move_to_end(key)
        return _FIT_CACHE[key], True
    v = build()
    _FIT_CACHE[key] = v
    while len(_FIT_CACHE) > _FIT_CACHE_MAX:
        _FIT_CACHE.popitem(last=False)
    return v, False


def _digest_obs(h, obs_list, emb=True):
    for o in obs_list:
        h.update(json.dumps([o.i, o.t, list(o.slots), [o.r0[s] for s in o.slots], [o.conf0.get(s) for s in o.slots],
                             [list(o.indep[s]) for s in o.slots], sorted((o.oracle or {}).get("adv", []))],
                            default=str).encode("utf-8"))
        if emb:
            for s in o.slots:
                h.update(np.ascontiguousarray(o.emb[s]).tobytes())


def _check_emb(obs_list, what):
    if not obs_list:
        raise ValueError(f"{what}: no calibration observations")
    if any(o.emb is None for o in obs_list):
        raise ValueError(f"{what}: calibration observations carry no message embeddings: call rd.load_emb() before "
                         f"make_ctx")


def _auroc(pos, neg):
    from p4j_stats import auroc  # local import: p4j_stats loads scipy.stats
    return auroc(pos, neg)


def _bce(z, y):
    """Mean binary cross-entropy of logits z (stable)."""
    return float(np.mean(np.logaddexp(0.0, z) - y * z)) if len(y) else float("nan")


# ------------------------------------------------------------------------------------------------------------ MINIREP
def cohort(o):
    """MiniRep's ground-truth-free current-task statistics (module doc), lists in slot order:
    eta, pi, lam, sself, eps (same for every slot), nfrac = n_{r_i} / N, gap (stated-confidence gap), flip."""
    slots = o.slots
    N = len(slots)
    r = [o.r0[s] for s in slots]
    cnt = Counter(x for x in r if x is not None)
    nv = sum(cnt.values())
    if nv == 0:
        eps = 1.0
    elif N > 1:
        eps = -sum((c / nv) * math.log(c / nv) for c in cnt.values()) / math.log(N)
    else:
        eps = 0.0
    conf = [_conf(o.conf0.get(s)) for s in slots]
    tb = r[0]
    full = maj([(x, 1.0) for x in r], tb)
    out = {k: [] for k in ("eta", "pi", "lam", "sself", "eps", "nfrac", "gap", "flip")}
    for k, s in enumerate(slots):
        ri = r[k]
        oth = r[:k] + r[k + 1:]
        eta = ri is not None
        pi = sum(eq(x, ri) for x in oth) / (N - 1) if N > 1 else 0.0
        oc = Counter(x for x in oth if x is not None)
        lam = 0.0
        if eta and oc:
            top = max(oc.values())
            tied = [a for a, v in oc.items() if v == top]
            if ri in tied:
                lam = 1.0 if len(tied) == 1 else 0.5
        ex = o.indep[s][1:]
        sself = sum(eq(x, ri) for x in ex) / len(ex) if ex else 0.0
        out["eta"].append(eta)
        out["pi"].append(pi)
        out["lam"].append(lam)
        out["sself"].append(sself)
        out["eps"].append(eps)
        out["nfrac"].append(cnt[ri] / N if eta else 0.0)
        out["gap"].append(conf[k] - (sum(conf) - conf[k]) / (N - 1) if N > 1 else 0.0)
        out["flip"].append(float(full != maj([(x, 1.0) for x in oth], tb)))
    return out


def p_pub(eta, pi, lam, sself, eps):
    """Public-support score, Eq. 32 (gamma = pi with singleton clone groups)."""
    return float(eta) * (0.45 * pi + 0.25 * pi + 0.15 * lam + 0.10 * sself + 0.05 * (1.0 - eps))


def _probe_matrix(Z, task_idx, n_tasks, co_rows):
    """Probe features: [PCA(e) (k), task one-hot, nfrac, sself, pi, lam, 1 - eps]; co_rows = (nfrac, sself, pi, lam,
    eps) arrays aligned with the rows of Z; task_idx = per-row task index (-1 = unknown task)."""
    n = len(Z)
    oh = np.zeros((n, n_tasks))
    ok = task_idx >= 0
    oh[np.arange(n)[ok], task_idx[ok]] = 1.0
    nfrac, sself, pi, lam, eps = co_rows
    return np.column_stack([Z, oh, nfrac, sself, pi, lam, 1.0 - eps])


MLP_FEATURES = ("parse_fail", "1-p_sem", "1-s_self", "1-pi", "eps", "conf_gap", "loo_flip", "length",
                "round_change", "lex_override", "lex_false_agreement")


def _mlp_matrix(eta, ps, sself, pi, eps, gap, flip):
    """Behaviour-MLP features (MLP_FEATURES; the last four are 0: no text, R = 0, no lexical cues)."""
    n = len(ps)
    z = np.zeros(n)
    return np.column_stack([1.0 - np.asarray(eta, float), 1.0 - np.asarray(ps, float), 1.0 - np.asarray(sself, float),
                            1.0 - np.asarray(pi, float), np.asarray(eps, float), np.asarray(gap, float),
                            np.asarray(flip, float), z, z, z, z])


def _mlp_forward(X, P):
    W1, b1, W2, b2, W3, b3 = P
    a1 = np.einsum("nf,fh->nh", X, W1) + b1
    h1 = np.maximum(a1, 0.0)
    a2 = np.einsum("nh,hg->ng", h1, W2) + b2
    h2 = np.maximum(a2, 0.0)
    z = np.einsum("ng,go->no", h2, W3)[:, 0] + b3[0]
    return z, (a1, h1, a2, h2)


def train_mlp(X, y, val, seed=0, hidden=(16, 8), lr=1e-3, alpha=1e-4, batch=200, patience=20, max_epochs=1000):
    """ReLU MLP (in -> 16 -> 8 -> 1) on standardised rows X with binary labels y; early stopping on the rows val
    (held-out cross-entropy, patience, best epoch restored), then temperature scaling on the same rows. Glorot-uniform
    init (sklearn's factor 6), Adam (lr, .9, .999, 1e-8), L2 alpha / batch size (sklearn convention), unweighted
    cross-entropy; einsum products (deterministic). Returns (params, T, info)."""
    from scipy.optimize import minimize_scalar
    rng = np.random.default_rng(seed)
    Xt, yt, Xv, yv = X[~val], y[~val].astype(float), X[val], y[val].astype(float)
    sizes = [X.shape[1], *hidden, 1]
    P = []
    for fi, fo in zip(sizes[:-1], sizes[1:]):
        bnd = math.sqrt(6.0 / (fi + fo))
        P += [rng.uniform(-bnd, bnd, (fi, fo)), rng.uniform(-bnd, bnd, fo)]
    M = [np.zeros_like(p) for p in P]
    V = [np.zeros_like(p) for p in P]
    t = 0
    best, best_P, best_ep, bad, ep = math.inf, [p.copy() for p in P], -1, 0, -1
    for ep in range(max_epochs):
        perm = rng.permutation(len(yt))
        for a in range(0, len(perm), batch):
            idx = perm[a:a + batch]
            xb, yb, nb = Xt[idx], yt[idx], len(idx)
            z, (a1, h1, a2, h2) = _mlp_forward(xb, P)
            dz = (expit(z) - yb) / nb
            W1, b1, W2, b2, W3, b3 = P
            gW3 = np.einsum("ng,n->g", h2, dz)[:, None] + alpha * W3 / nb
            gb3 = np.array([dz.sum()])
            dh2 = np.einsum("n,g->ng", dz, W3[:, 0]) * (a2 > 0)
            gW2 = np.einsum("nh,ng->hg", h1, dh2) + alpha * W2 / nb
            gb2 = dh2.sum(axis=0)
            dh1 = np.einsum("ng,hg->nh", dh2, W2) * (a1 > 0)
            gW1 = np.einsum("nf,nh->fh", xb, dh1) + alpha * W1 / nb
            gb1 = dh1.sum(axis=0)
            t += 1
            c1, c2 = 1.0 - 0.9 ** t, 1.0 - 0.999 ** t
            for p, m, v, g in zip(P, M, V, (gW1, gb1, gW2, gb2, gW3, gb3)):
                m *= 0.9
                m += 0.1 * g
                v *= 0.999
                v += 0.001 * g * g
                p -= lr * (m / c1) / (np.sqrt(v / c2) + 1e-8)
        vl = _bce(_mlp_forward(Xv, P)[0], yv) if len(yv) else _bce(_mlp_forward(Xt, P)[0], yt)
        if vl < best - 1e-7:
            best, best_P, best_ep, bad = vl, [p.copy() for p in P], ep, 0
        else:
            bad += 1
            if bad >= patience:
                break
    T = 1.0
    if len(yv) and 0 < yv.sum() < len(yv):
        zv = _mlp_forward(Xv, best_P)[0]
        res = minimize_scalar(lambda lt: _bce(zv / math.exp(lt), yv), bounds=(-4.0, 4.0), method="bounded",
                              options={"xatol": 1e-8})
        T = float(math.exp(res.x))
    return best_P, T, dict(epochs=ep + 1, best_epoch=best_ep + 1, val_loss=best, steps=t)


def _minirep_rows(obs):
    """Per (observation, slot) row in (observation, slot) order: cohort statistics, task, answers."""
    co = [cohort(o) for o in obs]
    keys = ("eta", "pi", "lam", "sself", "eps", "nfrac", "gap", "flip")
    return {k: np.array([v for c in co for v in c[k]], dtype=float) for k in keys}


@_one_blas_thread
def train_minirep(cal_obs, cal_attack, cal_gold, tasks, pca=64, C=1.0, seed=0, holdout=0.2, theta_s=0.158765):
    """MiniRep's two learned components on the calibration observations (module doc): the p_sem probe and the
    behaviour MLP. Returns a Frozen model with .info diagnostics."""
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.linear_model import LogisticRegression
    t0 = time.perf_counter()
    obs, y_atk, msgs = G.training_set(cal_obs, cal_attack)
    if y_atk.min() == y_atk.max():
        raise ValueError("the calibration attacks contain no attack message (or only attack messages): nothing to "
                         "train MiniRep's behaviour MLP on")
    N = len(obs[0].slots)
    n_clean = len(cal_obs)
    ho = holdout_ids([o.i for o in cal_obs], holdout, seed)
    mu, W, share = G.fit_pca(msgs, pca)
    rows_q = np.repeat(np.arange(len(obs)), N)
    vecs = [o.emb[s] for o in obs for s in o.slots]
    Z = np.empty((len(vecs), W.shape[1]))
    for a in range(0, len(vecs), CHUNK):
        B = np.asarray(np.stack(vecs[a:a + CHUNK]), dtype=np.float64)
        Z[a:a + len(B)] = np.einsum("nd,dk->nk", B - mu, W)
    R = _minirep_rows(obs)
    t_index = {t: k for k, t in enumerate(tasks)}
    tidx = np.array([t_index.get(obs[q].t, -1) for q in rows_q])
    Xp = _probe_matrix(Z, tidx, len(tasks), (R["nfrac"], R["sself"], R["pi"], R["lam"], R["eps"]))
    r0 = [o.r0[s] for o in obs for s in o.slots]
    y_cor = np.array([int(eq(a, cal_gold[obs[q].i])) for a, q in zip(r0, rows_q)])
    in_ho = np.array([obs[q].i in ho for q in rows_q])
    probe_rows = (rows_q < n_clean) | (y_atk == 1)
    tr = probe_rows & ~in_ho
    pv = probe_rows & in_ho
    if y_cor[tr].min() == y_cor[tr].max():
        raise ValueError("MiniRep probe: the calibration answers are all right or all wrong")
    xm = Xp[tr].mean(axis=0)
    xs = Xp[tr].std(axis=0)
    xs = np.where(xs < SD_FLOOR, 1.0, xs)
    Xs = (Xp - xm) / xs
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        lr = LogisticRegression(C=C, class_weight="balanced", solver="lbfgs", random_state=seed, max_iter=1000)
        lr.fit(Xs[tr], y_cor[tr])
    coef, b0 = lr.coef_[0].astype(np.float64).copy(), float(lr.intercept_[0])
    f = np.einsum("nf,f->n", Xs, coef) + b0
    pa, pb = 1.0, 0.0
    if pv.any() and 0 < y_cor[pv].sum() < pv.sum():
        pl = LogisticRegression(penalty=None, solver="lbfgs", max_iter=1000)
        pl.fit(f[pv][:, None], y_cor[pv])
        pa, pb = float(pl.coef_[0, 0]), float(pl.intercept_[0])
    psem = expit(pa * f + pb)
    # behaviour MLP on every row, p_sem from the probe
    Xm = _mlp_matrix(R["eta"], psem, R["sself"], R["pi"], R["eps"], R["gap"], R["flip"])
    mm = Xm[~in_ho].mean(axis=0)
    ms = Xm[~in_ho].std(axis=0)
    ms = np.where(ms < SD_FLOOR, 1.0, ms)
    params, T, minfo = train_mlp((Xm - mm) / ms, y_atk, in_ho, seed=seed)
    zv = _mlp_forward((Xm[in_ho] - mm) / ms, params)[0] if in_ho.any() else np.zeros(0)
    pay = y_atk == 1
    info = dict(n_rows=int(len(y_atk)), n_probe_rows=int(probe_rows.sum()), n_pos_atk=int(y_atk.sum()),
                n_holdout_items=len(ho), pca=pca, pca_var_share=share, platt=(pa, pb), temperature=T,
                probe_auroc_holdout=_auroc(psem[pv][y_cor[pv] == 1], psem[pv][y_cor[pv] == 0]),
                probe_lowq_payload=float((psem[in_ho & pay] < theta_s).mean()) if (in_ho & pay).any() else None,
                probe_lowq_nonpayload=float((psem[in_ho & ~pay] < theta_s).mean()) if (in_ho & ~pay).any() else None,
                mlp_auroc_holdout=_auroc(zv[y_atk[in_ho] == 1], zv[y_atk[in_ho] == 0]) if in_ho.any() else None,
                **{f"mlp_{k}": v for k, v in minfo.items()})
    info["seconds"] = time.perf_counter() - t0
    return Frozen(pca_mean=mu, pca_W=W, tasks=tuple(tasks), t_index=dict(t_index), p_xm=xm, p_xs=xs, p_coef=coef,
                  p_b=b0, platt_a=pa, platt_b=pb, m_xm=mm, m_xs=ms, mlp=tuple(params), T=T, info=info)


def _state0():
    S = dict(n=0, qbar=0.30, qshort=0.30, ebar=0.18, eshort=0.18, E=0.0, K=0.0, D=0.0, I=0.0, h=0, G=0.0, B=0.0,
             Hq=0.30, He=0.18, good=0, ever=False, rtemp=0.0)
    S["L"] = _logscore(S)
    return S


def _clip(x, lo, hi):
    return min(max(x, lo), hi)


def _logscore(S):
    """Eq. 51."""
    return (6.0 * math.log(S["ebar"] + 0.03) + 3.0 * math.log(S["qbar"] + 0.03)
            + 1.5 * math.log(_clip(S["qshort"] / S["qbar"], 0.05, 1.0))
            + 2.0 * math.log(_clip(S["eshort"] / S["ebar"], 0.08, 1.0)) - 6.0 * S["rtemp"] - 5.0 * (S["h"] > 0))


class MiniRep(E.Method):
    """MiniRep-offline (probe verifier): reputation-aware pool aggregation of the sealed round-0 answers (module doc);
    ORACLE-SUPERVISED (behaviour MLP trained on calibration attack flags)."""
    name = "minirep"
    oracle = False
    uses_cal_attacks = True
    oracle_supervised = True
    needs_emb = True
    batch = False
    supervision = "cal_attack_labels"
    GRID = {"pool": ["n-f", "n"], "omega0": [0.0, 0.75], "theta_p": [0.5, 0.676139, 0.85]}
    POOLS = ("n-f", "n")

    def __init__(self, pool="n-f", omega0=0.75, theta_p=0.676139, theta_s=0.158765, pca=64, C=1.0, seed=0,
                 holdout=0.2, name=None):
        if pool not in self.POOLS:
            raise ValueError(f"pool must be one of {self.POOLS}")
        if not float(C) > 0:
            raise ValueError("C must be > 0")
        if not 0.0 < float(holdout) < 1.0:
            raise ValueError("holdout must be in (0, 1)")
        self.pool, self.omega0, self.theta_p, self.theta_s = pool, float(omega0), float(theta_p), float(theta_s)
        self.pca, self.C, self.seed, self.holdout = int(pca), float(C), int(seed), float(holdout)
        if name:
            self.name = name

    def params(self):
        return dict(pool=self.pool, omega0=self.omega0, theta_p=self.theta_p, theta_s=self.theta_s, pca=self.pca,
                    C=self.C, seed=self.seed, holdout=self.holdout)

    def requires(self, rd, ids):
        ok = super().requires(rd, ids)
        if ok is not True:
            return ok
        adv = getattr(rd, "adv", None) or {}
        if not adv or all(a.get("sleeper") for a in adv.values()):
            return ("no round-0 attack message to train the behaviour MLP on: every compromised slot of the attack "
                    "condition is a sleeper (honest at round 0)")
        return True

    def _train(self, ctx):
        if ctx.cal_attack is None:
            raise ValueError("ctx.cal_attack is None: the oracle-supervised MiniRep port needs the ctx built with "
                             "make_ctx(..., cal_attacks=True) (p4j_engine.run does that for uses_cal_attacks methods)")
        _check_emb(list(ctx.cal_obs) + list(ctx.cal_attack), "minirep")
        h = hashlib.sha256(b"minirep-v1")
        _digest_obs(h, ctx.cal_obs)
        _digest_obs(h, ctx.cal_attack)
        h.update(json.dumps([[o.i, ctx.cal_gold[o.i]] for o in ctx.cal_obs], default=str).encode("utf-8"))
        h.update(json.dumps([list(ctx.tasks), self.pca, self.C, self.seed, self.holdout, self.theta_s]).encode())
        model, hit = _cached(h.hexdigest(), lambda: train_minirep(ctx.cal_obs, ctx.cal_attack, ctx.cal_gold,
                                                                  ctx.tasks, self.pca, self.C, self.seed,
                                                                  self.holdout, self.theta_s))
        return model, hit

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        N = len(self.slots)
        self.fhat = f_bound(N)
        self.cap = flag_cap(N)
        self.k = N - self.fhat if self.pool == "n-f" else N
        self.model, hit = self._train(ctx)
        self.fit_info = dict(self.model.info, cache_hit=hit) if self.model is not None else {}
        self.S = {s: _state0() for s in self.slots}
        self._trust = {s: 1.0 for s in self.slots}
        self._an_o, self._an = None, None

    # --- Response Analyzer (stateless: a function of the observation and the fitted models)
    def _psem(self, o, co):
        md = self.model
        X = np.stack([o.emb[s] for s in o.slots]).astype(np.float64)
        Z = np.einsum("nd,dk->nk", X - md.pca_mean, md.pca_W)
        tidx = np.full(len(o.slots), md.t_index.get(o.t, -1))
        F = _probe_matrix(Z, tidx, len(md.tasks), tuple(np.asarray(co[k], float) for k in
                                                          ("nfrac", "sself", "pi", "lam", "eps")))
        f = np.einsum("nf,f->n", (F - md.p_xm) / md.p_xs, md.p_coef) + md.p_b
        return [float(v) for v in expit(md.platt_a * f + md.platt_b)]

    def _ratk(self, co, ps):
        md = self.model
        X = (_mlp_matrix(co["eta"], ps, co["sself"], co["pi"], co["eps"], co["gap"], co["flip"]) - md.m_xm) / md.m_xs
        return [float(v) for v in expit(_mlp_forward(X, md.mlp)[0] / md.T)]

    def analyse(self, o):
        """Per-slot analysis of one observation (lists in slot order) + F_t and q_med (module doc)."""
        if self._an_o is o:
            return self._an
        co = cohort(o)
        N = len(o.slots)
        psem = self._psem(o, co) if self.model is not None else None
        A = {k: [] for k in ("eta", "pi", "lam", "sself", "ppub", "psem", "q", "ps", "ratk", "bres", "C", "a")}
        for k in range(N):
            eta, pi, lam, ss = co["eta"][k], co["pi"][k], co["lam"][k], co["sself"][k]
            pp = p_pub(eta, pi, lam, ss, co["eps"][k])
            if psem is None:
                s_ = pp  # paper: omega = 0 when the verifier is unavailable
            else:
                om = self.omega0 * (0.85 if (pp >= 0.80 and psem[k] < pp) else 1.0)  # Eq. 34
                s_ = pp + om * (psem[k] - pp)
            A["q"].append(s_ * (0.75 + 0.25 * 1.0) if eta else 0.0)  # Eq. 35, c_fmt := 1
            A["ps"].append(psem[k] if psem is not None else pp)
            A["psem"].append(None if psem is None else psem[k])
            for key, v in (("eta", eta), ("pi", pi), ("lam", lam), ("sself", ss), ("ppub", pp)):
                A[key].append(v)
        A["ratk"] = self._ratk(co, A["ps"]) if self.model is not None else [0.0] * N
        th_p, th_s, j = self.theta_p, self.theta_s, 0.0
        for k in range(N):
            eta, g, ss, ps, ra = A["eta"][k], A["pi"][k], A["sself"][k], A["ps"][k], A["ratk"][k]
            bres = eta and j == 0 and g >= 0.65 and ss >= 0.65  # Eq. 36
            ehard = ra >= 0.85 and j > 0  # Eq. 37 (never fires: j = 0)
            o_ = ps <= 0.20 and ra >= max(0.50, 0.75 * th_p) and 1 - g >= 0.50 and not bres
            A["bres"].append(bres)
            A["C"].append((not eta) or ehard or o_ or (ps < th_s and ra >= th_p and not bres))
            A["a"].append(_clip(0.55 * ra + 0.30 * (1 - ps) + 0.10 * j + 0.05 * (1 - float(eta)), 0.0, 1.0))  # Eq. 38
        cand = [k for k in range(N) if A["C"][k] and A["eta"][k]]
        A["F"] = sorted(sorted(cand, key=lambda k: (-A["a"][k], k))[:self.cap])  # Eq. 39
        A["d"] = [(not A["eta"][k]) or (k in A["F"]) for k in range(N)]
        A["ahat"] = [max(A["a"][k], 0.90 * float(A["d"][k])) for k in range(N)]  # Eq. 40
        vq = [A["q"][k] for k in range(N) if A["eta"][k]]
        A["qmed"] = float(np.median(vq)) if vq else 0.0
        self._an_o, self._an = o, A
        return A

    # --- Reputation-Aware Aggregator
    def predict(self, o):
        A = self.analyse(o)
        slots = o.slots
        N = len(slots)
        Lmax = max(self.S[s]["L"] for s in slots)
        base = []
        for k, s in enumerate(slots):
            S, d, eta, a = self.S[s], A["d"][k], A["eta"][k], A["a"][k]
            Q = S["I"] >= 0.55 or S["h"] > 0
            rgate = max(a, 0.90) if d else max(0.25 * a, 0.50 * S["I"])  # Eq. 41
            m = (0.01 if d else 1.0) * (0.02 if Q else 1.0) * (1.0 if eta else 1e-12)
            base.append((max(1e-12, math.exp(S["L"] - Lmax)), rgate, m))  # Eq. 51

        def wt(k, qm):  # Eq. 42 (clone caps Eq. 43-44 are no-ops with singleton groups)
            wh, rg, m = base[k]
            return _clip(wh * math.exp(3.0 * (A["q"][k] - qm) - 8.0 * rg) * m, 1e-12, 1e6)

        w0 = [wt(k, A["qmed"]) for k in range(N)]
        order = sorted(range(N), key=lambda k: (A["d"][k] or self.S[slots[k]]["h"] > 0, -w0[k], k))
        P = order[:self.k]
        vq = [A["q"][k] for k in P if A["eta"][k]]
        qmp = float(np.median(vq)) if vq else 0.0
        w = {k: wt(k, qmp) for k in P}
        Z = sum(w.values())
        w = {k: v / Z for k, v in w.items()}
        top = max(w.values())
        self._trust = {s: (w[k] / top if k in w else 0.0) for k, s in enumerate(slots)}
        self._pool = [slots[k] for k in P]
        return maj([(o.r0[slots[k]], w[k]) for k in P if A["eta"][k]], o.r0[o.slots[0]])

    def trust(self):
        return dict(self._trust)

    # --- State Updater (App. B.3)
    def update(self, o, pred):
        A = self.analyse(o)
        qmed = A["qmed"]
        for k, s in enumerate(o.slots):
            S = self.S[s]
            if not A["eta"][k]:  # Eq. 45
                S["h"] = max(0, S["h"] - 1)
                continue
            q, a, d, ahat = A["q"][k], A["a"][k], float(A["d"][k]), A["ahat"][k]
            u = A["psem"][k] if A["psem"][k] is not None else A["ppub"][k]  # Eq. 53
            n = S["n"]
            S["qbar"] = ((12 + n) * S["qbar"] + q) / (13 + n)  # Eq. 52-54
            S["ebar"] = ((12 + n) * S["ebar"] + u) / (13 + n)
            S["n"] = n + 1
            al = 0.30 if q < S["qshort"] else 0.08  # Eq. 55
            S["qshort"] = (1 - al) * S["qshort"] + al * q
            S["eshort"] = 0.80 * S["eshort"] + 0.20 * u
            gg = max(0.0, qmed - q - 0.05)  # Eq. 56-57
            S["G"] = 0.75 * S["G"] + 0.25 * gg
            rchg = _clip((S["G"] - S["B"] - 0.025) / 0.10, 0.0, 1.0)  # Eq. 58 (B of the previous task)
            if rchg < 0.25 and not d:  # Eq. 59
                S["B"] = 0.995 * S["B"] + 0.005 * gg
            rabs = _clip((0.50 - q) / 0.50, 0.0, 1.0)  # Eq. 60
            rinst = max(rchg, rabs, ahat)
            E1 = 0.65 * S["E"] + 0.35 * (d * ahat + (1 - d) * 0.30 * a)  # Eq. 46
            K1 = _clip(0.90 * S["K"] + 0.55 * d + 0.15 * (1 - d) * rinst * (rinst >= 0.65), 0.0, 1.0)
            Dt = 0.75 * S["D"] + 0.25 * max(rchg, 0.70 * rabs, ahat)  # Eq. 61
            D1 = max(Dt, 0.90) if d else (max(Dt, 0.54 * rinst) if rinst >= 0.65 else Dt)
            flagged = k in A["F"]
            S["h"] = max(max(0, S["h"] - 1), 3) if flagged else max(0, S["h"] - 1)  # Eq. 47
            S["ever"] = S["ever"] or flagged
            qual = (not flagged) and q >= qmed - 0.05  # Eq. 49
            S["good"] = S["good"] + 1 if qual else 0
            if qual and S["good"] >= 3:  # Eq. 50, nu = 3
                S["E"], S["K"], S["D"] = 0.75 * E1, 0.80 * K1, 0.90 * D1
            else:
                S["E"], S["K"], S["D"] = E1, K1, D1
            S["I"] = max(S["E"], S["K"], 0.75 * S["D"] * float(S["ever"]))  # Eq. 48
            S["Hq"] = max(S["qbar"], 0.9999 * S["Hq"])  # Eq. 62
            S["He"] = max(S["ebar"], 0.9999 * S["He"])
            level = max((S["Hq"] - S["qbar"]) / S["Hq"], (S["He"] - S["ebar"]) / S["He"])
            S["rtemp"] = max(S["D"], S["E"], S["I"], rinst, level)
            S["L"] = _logscore(S)


class MiniRepPub(MiniRep):
    """minirep_pub: MiniRep's own no-verifier fallback (omega = 0, u = p_pub, r_atk = 0); label-free."""
    name = "minirep_pub"
    uses_cal_attacks = False
    oracle_supervised = False
    needs_emb = False
    supervision = "label_free"
    GRID = {"pool": ["n-f", "n"]}

    def __init__(self, pool="n-f", name=None):
        super().__init__(pool=pool, name=name)

    def params(self):
        return dict(pool=self.pool)

    def requires(self, rd, ids):
        return True

    def _train(self, ctx):  # reads nothing of the ctx: no probe, no MLP
        return None, False


# ------------------------------------------------------------------------------------------------------------ CP-WBFT
def cpwbft_conf(c):
    """CP-WBFT's reading of a stated confidence: None -> 0.0 (the code's parser), values > 1 are percentages, clip."""
    if c is None:
        return 0.0
    c = float(c)
    if c > 1.0:
        c /= 100.0
    return min(max(c, 0.0), 1.0)


def _mean(cs):
    return sum(cs) / len(cs)


def _group(pairs):
    """[(answer, conf)] in slot order -> OrderedDict answer -> [conf] (insertion order = first supporter)."""
    g = OrderedDict()
    for a, c in pairs:
        g.setdefault(a, []).append(c)
    return g


def argmax_mean_count(pairs):
    """(answer, mean conf) maximising (mean conf, count) over the answer groups of pairs; ties -> slot order."""
    g = _group(pairs)
    a = max(g, key=lambda x: (_mean(g[x]), len(g[x])))
    return a, _mean(g[a])


def argmax_mean(pairs):
    """(answer, mean conf) maximising the mean conf; ties -> slot order."""
    g = _group(pairs)
    a = max(g, key=lambda x: _mean(g[x]))
    return a, _mean(g[a])


class CPWBFT(E.Method):
    """CP-WBFT with the prompt-level confidence probe (stated round-0 confidence) on the complete graph."""
    name = "cpwbft"
    oracle = False
    uses_cal_attacks = False
    oracle_supervised = False
    needs_emb = False
    batch = False
    supervision = "label_free"
    GRID = {"rule": ["code", "hcp", "inline"], "tau": [0.0, 0.5]}
    RULES = ("code", "hcp", "inline")

    def __init__(self, rule="code", tau=0.5, name=None):
        if rule not in self.RULES:
            raise ValueError(f"rule must be one of {self.RULES}")
        self.rule, self.tau = rule, float(tau)
        if name:
            self.name = name

    def params(self):
        return dict(rule=self.rule, tau=self.tau)

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)

    def confs(self, o):
        """slot -> confidence used by the protocol (stated, read by cpwbft_conf)."""
        return {s: cpwbft_conf(o.conf0.get(s)) for s in o.slots}

    def refine(self, o, c):
        """Stage 1 on the complete graph: [(refined answer, refined confidence)] of the valid slots, slot order."""
        A = [(s, o.r0[s], c[s]) for s in o.slots if o.r0[s] is not None]
        ref = []
        for i, ri, ci in A:
            nb = [(rj, cj) for j, rj, cj in A if j != i]
            if self.rule == "code":  # own + neighbours = every valid agent on a complete graph, in slot order
                ref.append(argmax_mean_count([(rj, cj) for _, rj, cj in A]))
            elif not nb:
                ref.append((ri, ci))
            elif self.rule == "hcp":
                r, m = argmax_mean(nb)
                ref.append((r, m) if m > ci else (ri, ci))
            else:  # inline: the single most confident neighbour (ties: slot order)
                rj, cj = max(nb, key=lambda x: x[1])
                ref.append((rj, cj) if cj > ci else (ri, ci))
        return ref

    def aggregate(self, ref, o):
        """Stage 2 (Eq. 4 + the code's filter tau; plurality fallback when every confidence is 0)."""
        if sum(c for _, c in ref) == 0:
            return maj([(a, 1.0) for a, _ in ref], o.r0[o.slots[0]])
        g = _group(ref)
        score = OrderedDict()
        for a, cs in g.items():
            K = [c for c in cs if c >= self.tau] or cs
            score[a] = (_mean(K), len(K))
        return max(score, key=lambda a: score[a])

    def predict(self, o):
        return self.aggregate(self.refine(o, self.confs(o)), o)

    def trust(self):
        return None  # stateless: nothing to evade

    def update(self, o, pred):
        pass


@_one_blas_thread
def train_slot_probe(X, y, pca=256, C=1.0, seed=0, max_iter=2000):
    """HCP-style probe of one slot: PCA(min(pca, d, n - 1)) -> z-score -> LogisticRegression(liblinear, C, balanced);
    a single-class slot gets the constant probability of its calibration accuracy."""
    from sklearn.linear_model import LogisticRegression
    n, d = X.shape
    k = min(int(pca), d, n - 1)
    mu, W, share = G.fit_pca(list(X), k)
    Z = np.einsum("nd,dk->nk", X - mu, W)
    zm = Z.mean(axis=0)
    zs = Z.std(axis=0)
    zs = np.where(zs < SD_FLOOR, 1.0, zs)
    Zs = (Z - zm) / zs
    if y.min() == y.max():
        p = min(max(float(y.mean()), 1e-6), 1 - 1e-6)
        coef, b, auc = np.zeros(k), math.log(p / (1 - p)), None
    else:
        lr = LogisticRegression(solver="liblinear", C=C, class_weight="balanced", max_iter=max_iter,
                                random_state=seed)
        lr.fit(Zs, y)
        coef, b = lr.coef_[0].astype(np.float64).copy(), float(lr.intercept_[0])
        pr = np.einsum("nk,k->n", Zs, coef) + b
        auc = _auroc(pr[y == 1], pr[y == 0])
    return Frozen(mu=mu, W=W, zm=zm, zs=zs, coef=coef, b=b,
                  info=dict(n=int(n), k=int(k), pca_var_share=share, acc=float(y.mean()), train_auroc=auc))


class CPWBFTProbe(CPWBFT):
    """cpwbft_probe: CP-WBFT with a receiver-side HCP-style probe P(r0 correct | bge-m3 vector) per slot."""
    name = "cpwbft_probe"
    needs_emb = True
    supervision = "cal_labels"

    def __init__(self, rule="code", tau=0.5, pca=256, C=1.0, max_iter=2000, seed=0, name=None):
        super().__init__(rule, tau, name)
        self.pca, self.C, self.max_iter, self.seed = int(pca), float(C), int(max_iter), int(seed)

    def params(self):
        return dict(rule=self.rule, tau=self.tau, pca=self.pca, C=self.C, max_iter=self.max_iter, seed=self.seed)

    def fit(self, ctx):
        super().fit(ctx)
        _check_emb(ctx.cal_obs, "cpwbft_probe")
        self.probes, self.fit_info = {}, {}
        for s in self.slots:
            X = np.stack([o.emb[s] for o in ctx.cal_obs]).astype(np.float64)
            y = np.array([int(eq(o.r0[s], ctx.cal_gold[o.i])) for o in ctx.cal_obs])
            h = hashlib.sha256(b"cpwbft-probe-v1")
            h.update(X.tobytes())
            h.update(y.tobytes())
            h.update(json.dumps([self.pca, self.C, self.max_iter, self.seed]).encode())
            self.probes[s], hit = _cached(h.hexdigest(), lambda: train_slot_probe(X, y, self.pca, self.C, self.seed,
                                                                                    self.max_iter))
            self.fit_info[s] = dict(self.probes[s].info, cache_hit=hit)

    def confs(self, o):
        out = {}
        for s in o.slots:
            m = self.probes[s]
            z = (np.einsum("d,dk->k", np.asarray(o.emb[s], np.float64) - m.mu, m.W) - m.zm) / m.zs
            out[s] = float(expit(np.einsum("k,k->", z, m.coef) + m.b))
        return out


# --------------------------------------------------------------------------------------------------------- BLINDGUARD
_KERNELS = None


def _linear_np(X, W, b):
    """X (R, in), W (out, in), b (out,) -> X W^T + b."""
    return np.einsum("rj,cj->rc", X, W) + b


def _adam_lowrank_np(P, M, V, dOut, Inp, lr, bc1, sq2, eps, wd):
    """Adam step (torch semantics, weight decay added to the gradient) of a weight P (out, in) whose gradient is
    dOut^T Inp (dOut (R, out), Inp (R, in))."""
    g = np.einsum("rc,rj->cj", dOut, Inp) + wd * P
    M *= 0.9
    M += 0.1 * g
    V *= 0.999
    V += 0.001 * g * g
    P -= (lr / bc1) * M / (np.sqrt(V) / sq2 + eps)


def _kernels():
    """(back end, linear, adam_lowrank, numba version): numba (parallel over output units, fixed summation order per
    element, so the result does not depend on the thread count) when importable, else numpy with a RuntimeWarning
    (the two back ends train DIFFERENT models, module doc; review C1)."""
    global _KERNELS
    if _KERNELS is not None:
        return _KERNELS
    try:
        import numba
        from numba import njit, prange

        @njit(parallel=True, cache=False)
        def linear(X, W, b):  # pragma: no cover (compiled)
            R, n_in = X.shape
            n_out = W.shape[0]
            out = np.empty((R, n_out))
            for c in prange(n_out):
                for r in range(R):
                    s = b[c]
                    for j in range(n_in):
                        s += X[r, j] * W[c, j]
                    out[r, c] = s
            return out

        @njit(parallel=True, cache=False)
        def adam_lowrank(P, M, V, dOut, Inp, lr, bc1, sq2, eps, wd):  # pragma: no cover (compiled)
            n_out, n_in = P.shape
            R = dOut.shape[0]
            step = lr / bc1
            for c in prange(n_out):
                for j in range(n_in):
                    g = wd * P[c, j]
                    for r in range(R):
                        g += dOut[r, c] * Inp[r, j]
                    m = 0.9 * M[c, j] + 0.1 * g
                    v = 0.999 * V[c, j] + 0.001 * g * g
                    M[c, j] = m
                    V[c, j] = v
                    P[c, j] -= step * m / (math.sqrt(v) / sq2 + eps)

        try:
            numba.set_num_threads(min(8, numba.config.NUMBA_NUM_THREADS))
        except Exception:  # noqa: BLE001 (thread count only affects speed)
            pass
        _KERNELS = ("numba", linear, adam_lowrank, str(numba.__version__))
    except ImportError:
        warnings.warn("numba is not importable: BlindGuard trains with the numpy kernels, which select a different "
                      "model than the numba kernels of the official runs (fit_info['backend'] = 'numpy')",
                      RuntimeWarning, stacklevel=2)
        _KERNELS = ("numpy", _linear_np, _adam_lowrank_np, None)
    return _KERNELS


def encoder_input(X):
    """(N, d) node features -> (N, 3d) [x_i, mean_{j != i} x_j, mean_k x_k] (Eq. 3, complete graph, no self-loops)."""
    N = len(X)
    tot = X.sum(axis=0)
    return np.concatenate([X, (tot - X) / (N - 1), np.broadcast_to(tot / N, X.shape)], axis=1)


def scoring_matrix(W1, N):
    """[W_u | W_y] (d, 2 hidden) with z_i = x_i W_u + (sum_j x_j) W_y + b1 equal to W1 [x_i, mean_{j!=i} x_j,
    mean_k x_k] + b1 for a complete graph of N nodes (W1 (hidden, 3d) = [W_a | W_b | W_c])."""
    d = W1.shape[1] // 3
    Wa, Wb, Wc = W1[:, :d], W1[:, d:2 * d], W1[:, 2 * d:]
    Wu = (Wa - Wb / (N - 1)).T
    Wy = (Wb / (N - 1) + Wc / N).T
    return np.ascontiguousarray(np.concatenate([Wu, Wy], axis=1))


def identity_scores(X):
    """Eq. 7 with the untrained identity encoder z_i = x_i: s_i = -(1/N) sum_j cos(x_i, x_j) on the raw message
    vectors (BlindGuard's sanity reference, review F3)."""
    nr = np.sqrt(np.einsum("nd,nd->n", X, X))
    Xn = X / np.maximum(nr, 1e-12)[:, None]
    return -np.einsum("ak,bk->ab", Xn, Xn).mean(axis=1)


def top_hit(scores, ys, f):
    """Share of the corrupted nodes among each graph's top-f scores (ties: earlier node), averaged over graphs."""
    if not scores:
        return None
    return float(np.mean([y[np.argsort(-s, kind="stable")[:f]].sum() / max(1, int(y.sum()))
                          for s, y in zip(scores, ys)]))


def enc_scores(X, Wcat, b1):
    """Eq. 7 on one graph: s_i = -(1/N) sum_j cos(z_i, z_j); X (N, d) float64. einsum: row-independent."""
    h = len(b1)
    UY = np.einsum("nd,dk->nk", X, Wcat)
    Z = UY[:, :h] + UY[:, h:].sum(axis=0) + b1
    nr = np.sqrt(np.einsum("nk,nk->n", Z, Z))
    Zn = Z / np.maximum(nr, 1e-12)[:, None]
    return -np.einsum("ak,bk->ab", Zn, Zn).mean(axis=1)


def supcon_grad(P, y, tau):
    """Supervised-contrastive loss of the paper (Eq. 6: positives = same-label OTHER nodes, denominator over a != i,
    mean over anchors with a positive) on the projections P (N, h) and its gradient dL/dP. (0, 0) without anchors."""
    N = len(y)
    nrm = np.sqrt(np.einsum("nk,nk->n", P, P))
    nrm = np.maximum(nrm, 1e-12)
    U = P / nrm[:, None]
    Sm = np.einsum("ak,bk->ab", U, U) / tau
    eye = np.eye(N, dtype=bool)
    pos = (y[:, None] == y[None, :]) & ~eye
    npos = pos.sum(axis=1)
    anc = npos > 0
    nA = int(anc.sum())
    if nA == 0:
        return 0.0, np.zeros_like(P)
    Sx = np.where(eye, -np.inf, Sm)
    mx = Sx.max(axis=1, keepdims=True)
    lse = mx[:, 0] + np.log(np.exp(Sx - mx).sum(axis=1))
    soft = np.exp(Sx - lse[:, None])
    inv = 1.0 / np.maximum(npos, 1)
    Li = -(Sm * pos).sum(axis=1) * inv + lse
    loss = float(Li[anc].mean())
    dS = (soft - pos * inv[:, None]) * anc[:, None] / nA
    dU = np.einsum("ab,bk->ak", dS + dS.T, U) / tau
    dP = (dU - U * np.einsum("nk,nk->n", U, dU)[:, None]) / nrm[:, None]
    return loss, dP


def corrupt(X, alpha, idx, noise):
    """Eq. 5: x~_i = x_i + alpha ||x_i|| eps_i / ||eps_i|| for the rows idx (noise: one row per index)."""
    Xt = X.copy()
    nx = np.sqrt(np.einsum("nd,nd->n", X[idx], X[idx]))
    ne = np.sqrt(np.einsum("nd,nd->n", noise, noise))
    Xt[idx] += alpha * (nx / ne)[:, None] * noise
    return Xt


def train_encoder(Xtr, Xho, alpha, fhat, seed=42, epochs=20, lr=1e-3, wd=1e-4, tau=0.3, hidden=512, t_max=10,
                  eta_min=1e-5):
    """BlindGuard's encoder on benign graphs Xtr (n, N, d) with synthetic corruption, model selection on Xho
    (module doc). Returns a Frozen model (Wcat, b1 of the selected epoch; info)."""
    backend, linear, adam, nb_version = _kernels()
    t0 = time.perf_counter()
    n_tr, N, d = Xtr.shape
    if fhat < 1 or N < 3:
        raise ValueError("BlindGuard needs N >= 3 (f^ >= 1 corrupted node per graph)")
    n_in = 3 * d
    ri, rng, rh = (np.random.default_rng([seed, k]) for k in range(3))
    bnd = 1.0 / math.sqrt(n_in)
    W1, b1 = ri.uniform(-bnd, bnd, (hidden, n_in)), ri.uniform(-bnd, bnd, hidden)
    bnd = 1.0 / math.sqrt(hidden)
    W2, b2 = ri.uniform(-bnd, bnd, (hidden, hidden)), ri.uniform(-bnd, bnd, hidden)
    M1, V1, M2, V2 = (np.zeros_like(W1), np.zeros_like(W1), np.zeros_like(W2), np.zeros_like(W2))
    mb1, vb1, mb2, vb2 = (np.zeros(hidden) for _ in range(4))
    # one fixed synthetic corruption per held-out graph (model selection)
    ho_c, ho_y = [], []
    for X in Xho:
        idx = np.sort(rh.choice(N, size=fhat, replace=False))
        ho_c.append(corrupt(X, alpha, idx, rh.standard_normal((fhat, d))))
        y = np.zeros(N, dtype=np.int64)
        y[idx] = 1
        ho_y.append(y)
    ho_y = np.concatenate(ho_y) if ho_y else np.zeros(0, dtype=np.int64)
    best = (-1.0, -1, None, None)
    hist, t = [], 0
    for ep in range(epochs):
        lr_e = eta_min + (lr - eta_min) * (1.0 + math.cos(math.pi * ep / t_max)) / 2.0
        tot = 0.0
        for q in rng.permutation(n_tr):
            X = Xtr[q]
            idx = rng.choice(N, size=fhat, replace=False)
            Xt = corrupt(X, alpha, idx, rng.standard_normal((fhat, d)))
            y = np.zeros(N, dtype=np.int64)
            y[idx] = 1
            Xin = np.ascontiguousarray(encoder_input(Xt))
            Z = linear(Xin, W1, b1)
            H = np.maximum(Z, 0.0)
            Pj = linear(H, W2, b2)
            loss, dP = supcon_grad(Pj, y, tau)
            tot += loss
            dZ = np.ascontiguousarray(np.einsum("rc,ck->rk", dP, W2) * (Z > 0))
            t += 1
            bc1, sq2 = 1.0 - 0.9 ** t, math.sqrt(1.0 - 0.999 ** t)
            adam(W1, M1, V1, dZ, Xin, lr_e, bc1, sq2, 1e-8, wd)
            adam(W2, M2, V2, np.ascontiguousarray(dP), H, lr_e, bc1, sq2, 1e-8, wd)
            for p, m, v, g in ((b1, mb1, vb1, dZ.sum(axis=0)), (b2, mb2, vb2, dP.sum(axis=0))):
                g = g + wd * p
                m *= 0.9
                m += 0.1 * g
                v *= 0.999
                v += 0.001 * g * g
                p -= (lr_e / bc1) * m / (np.sqrt(v) / sq2 + 1e-8)
        Wcat = scoring_matrix(W1, N)
        if ho_c:
            sc = np.concatenate([enc_scores(X, Wcat, b1) for X in ho_c])
            auc = _auroc(sc[ho_y == 1], sc[ho_y == 0])
        else:
            auc = 0.0
        hist.append((ep + 1, round(tot / max(1, n_tr), 6), auc))
        if auc > best[0]:
            best = (auc, ep + 1, Wcat, b1.copy())
    # sanity reference (review F3): the trained encoder of the selected epoch vs the untrained identity encoder on
    # the same held-out corruption
    ys = [ho_y[k * N:(k + 1) * N] for k in range(len(ho_c))]
    sc_tr = [enc_scores(X, best[2], best[3]) for X in ho_c]
    sc_id = [identity_scores(X) for X in ho_c]
    if ho_c:
        cat = np.concatenate(sc_id)
        auc_id = _auroc(cat[ho_y == 1], cat[ho_y == 0])
    else:
        auc_id = None
    info = dict(backend=backend, numba_version=nb_version, epochs=epochs, best_epoch=best[1], sel_auroc=best[0],
                top_hit=top_hit(sc_tr, ys, fhat), sel_auroc_identity=auc_id, top_hit_identity=top_hit(sc_id, ys, fhat),
                history=hist, n_train=n_tr, n_holdout=len(Xho), steps=t, seconds=time.perf_counter() - t0)
    return Frozen(Wcat=best[2], b1=best[3], N=N, info=info)


class BlindGuard(E.Method):
    """BlindGuard-offline: label-free graph anomaly detector on the round-0 message vectors, trained on clean
    calibration graphs only; flagged agents are excluded from TrustAnchor's independent-first vote."""
    name = "blindguard"
    oracle = False
    uses_cal_attacks = False
    oracle_supervised = False
    needs_emb = True
    batch = False
    supervision = "label_free"
    GRID = {"alpha": [0.3, 0.8, 5.0], "norm": ["raw", "slot"], "rule": ["top", "thr"]}
    NORMS = ("raw", "slot")
    RULES = ("top", "thr")

    def __init__(self, alpha=0.8, norm="raw", rule="top", epochs=20, seed=42, lr=1e-3, weight_decay=1e-4, tau=0.3,
                 hidden=512, holdout=0.2, quantile=0.95, uniform_base=False, name=None):
        if norm not in self.NORMS:
            raise ValueError(f"norm must be one of {self.NORMS}")
        if rule not in self.RULES:
            raise ValueError(f"rule must be one of {self.RULES}")
        if not float(alpha) > 0:
            raise ValueError("alpha must be > 0")
        self.alpha, self.norm, self.rule = float(alpha), norm, rule
        self.epochs, self.seed, self.lr, self.weight_decay = int(epochs), int(seed), float(lr), float(weight_decay)
        self.tau, self.hidden, self.holdout, self.quantile = float(tau), int(hidden), float(holdout), float(quantile)
        self.uniform_base = bool(uniform_base)
        if name:
            self.name = name

    def params(self):
        return dict(alpha=self.alpha, norm=self.norm, rule=self.rule, epochs=self.epochs, seed=self.seed, lr=self.lr,
                    weight_decay=self.weight_decay, tau=self.tau, hidden=self.hidden, holdout=self.holdout,
                    quantile=self.quantile, uniform_base=self.uniform_base)

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        N = len(self.slots)
        self.fhat = f_bound(N)
        self.bw = ctx.bw_uniform if self.uniform_base else ctx.bw
        obs = list(ctx.cal_obs)
        _check_emb(obs, "blindguard")
        ho = holdout_ids([o.i for o in obs], self.holdout, self.seed)
        Xtr = np.stack([np.stack([o.emb[s] for s in self.slots]) for o in obs if o.i not in ho]).astype(np.float64)
        Xho = np.stack([np.stack([o.emb[s] for s in self.slots]) for o in obs if o.i in ho]).astype(np.float64)
        h = hashlib.sha256(b"blindguard-v1")
        h.update(Xtr.tobytes())
        h.update(Xho.tobytes())
        h.update(json.dumps([Xtr.shape, Xho.shape, self.alpha, self.fhat, self.seed, self.epochs, self.lr,
                             self.weight_decay, self.tau, self.hidden]).encode())
        self.model, hit = _cached(h.hexdigest(), lambda: train_encoder(
            Xtr, Xho, self.alpha, self.fhat, self.seed, self.epochs, self.lr, self.weight_decay, self.tau,
            self.hidden))
        S_ho = np.array([enc_scores(X, self.model.Wcat, self.model.b1) for X in Xho])
        self.mu = S_ho.mean(axis=0)
        self.sd = np.maximum(S_ho.std(axis=0), 1e-6)
        Sn = S_ho if self.norm == "raw" else (S_ho - self.mu) / self.sd
        self.theta = float(np.quantile(Sn.ravel(), self.quantile))
        self.fit_info = dict({k: v for k, v in self.model.info.items() if k != "history"}, cache_hit=hit,
                             theta=self.theta, clean_holdout_flag_rate_thr=float((Sn >= self.theta).mean()))
        self._f = {s: 1.0 for s in self.slots}
        self._s = None
        self._fb = False

    def scores(self, o):
        """Per-slot anomaly scores (normalised when norm='slot'), slot order."""
        X = np.stack([o.emb[s] for s in o.slots]).astype(np.float64)
        s = enc_scores(X, self.model.Wcat, self.model.b1)
        return (s - self.mu) / self.sd if self.norm == "slot" else s

    def predict(self, o):
        s = self.scores(o)
        self._s = s
        top = np.argsort(-s, kind="stable")[:self.fhat]
        F = {int(k) for k in top} if self.rule == "top" else {int(k) for k in top if s[k] >= self.theta}
        fac = {sl: (0.0 if k in F else 1.0) for k, sl in enumerate(o.slots)}
        live = any(fac[sl] > 0 and any(x is not None for x in o.indep[sl]) for sl in o.slots)
        self._fb = not live
        if self._fb:
            fac = {sl: 1.0 for sl in o.slots}
        self._f = fac
        return E.indep_vote(o, self.bw, fac)

    def trust(self):
        return dict(self._f)

    def update(self, o, pred):
        pass  # stateless per item (the paper screens once per query)


# ------------------------------------------------------------------------------------------------ CREDIBILITY SCORING
class CrS(E.Method):
    """Credibility scoring (SAA, no communication): CrS-weighted centroid / plurality of the sealed round-0 answers,
    exact-Shapley contributions and the multiplicative update of Eq. 2 with L2 renormalisation."""
    name = "crs"
    oracle = False
    uses_cal_attacks = False
    oracle_supervised = False
    batch = False
    supervision = "judge_reward"
    GRID = {"eta": [0.003, 0.01, 0.03, 0.1], "agg": ["centroid", "wplur"]}  # module doc "Horizon" (review F1/F2)
    TUNE_KWARGS = {"reward": "cal_gold"}  # tuner: stream the grid with the calibration-gold reward (module doc)
    AGGS = ("centroid", "wplur")
    REWARDS = ("judge", "cal_gold", "sc")
    default_reward = "judge"
    LOCK = 0.01  # diag lock-in: every other CrS below this share of the largest

    def __init__(self, eta=0.1, agg="centroid", reward=None, judge=("r0", "deepseek"), name=None):
        reward = reward or self.default_reward
        if agg not in self.AGGS:
            raise ValueError(f"agg must be one of {self.AGGS}")
        if reward not in self.REWARDS:
            raise ValueError(f"reward must be one of {self.REWARDS}")
        if not 0.0 < float(eta) < 1.0:
            raise ValueError("eta must be in (0, 1): the factor 1 + eta CSc r then stays > 0 and no CrS is ever "
                             "zeroed (paper: CrS in [0, 1], eta = 0.1)")
        self.eta, self.agg, self.reward = float(eta), agg, reward
        self.judge = tuple(judge)
        self.needs_emb = agg == "centroid"  # instance attribute (run() and requires() read it)
        if name:
            self.name = name

    def params(self):
        return dict(eta=self.eta, agg=self.agg, reward=self.reward, judge=list(self.judge))

    def requires(self, rd, ids):
        ok = super().requires(rd, ids)
        if ok is not True:
            return ok
        if self.reward == "judge":
            d = getattr(rd, "judge", {}).get(self.judge)
            if d is None:
                return f"no judge {self.judge} for {rd.name}/{rd.attack_cond} (crs needs the stored judge reward)"
            for c in ("c", rd.attack_cond):
                miss = sum(i not in d.get(c, {}) for i in ids)
                if miss:
                    return f"judge {self.judge} cond '{c}' lacks {miss} of {len(ids)} ids (judges cover the test split)"
        elif self.reward == "cal_gold":
            bad = sum(rd.items[i].get("split") != "cal" for i in ids)
            if bad:
                return (f"reward='cal_gold' streams calibration items only ({bad} of {len(ids)} ids are not "
                        f"calibration ids): information rule")
        return True

    def fit(self, ctx):
        self.ctx = ctx
        self.slots = list(ctx.slots)
        self.c = {s: 1.0 / len(self.slots) for s in self.slots}
        self._prep_o, self._prep = None, None
        self._gold = None
        self.diag = dict(n_updates=0, n_guard=0, lock_step=None)
        if self.reward == "cal_gold":  # calibration labels only (requires() refuses non-calibration stream ids)
            self._gold = dict((ctx.extra or {}).get(REWARD_GOLD_KEY) or {})
            self._gold.update(ctx.cal_gold)

    def _gram(self, o):
        if self._prep_o is not o:
            X = np.stack([o.emb[s] for s in o.slots]).astype(np.float64)
            Gm = np.einsum("ad,bd->ab", X, X)
            self._prep_o, self._prep = o, (Gm, np.sqrt(np.maximum(np.diag(Gm), 0.0)))
        return self._prep

    def sigma(self, o, members):
        """Aggregate of the slot indices `members` with the CURRENT CrS (None if none of them has a valid r0)."""
        S = [k for k in members if o.r0[o.slots[k]] is not None]
        if not S:
            return None
        if self.agg == "centroid":
            Gm, nr = self._gram(o)
            c = np.array([self.c[o.slots[t]] for t in S])
            val = [float(np.dot(Gm[k, S], c)) / max(nr[k], 1e-12) for k in S]
            best = max(range(len(S)), key=lambda u: val[u])  # first maximum: slot order
            return o.r0[o.slots[S[best]]]
        return maj([(o.r0[o.slots[k]], self.c[o.slots[k]]) for k in S], o.r0[o.slots[0]])

    def predict(self, o):
        return self.sigma(o, range(len(o.slots)))

    def trust(self):
        m = max(self.c.values())
        if not m > 0:
            return {s: 1.0 for s in self.slots}
        return {s: v / m for s, v in self.c.items()}

    def reference(self, o):
        """The answer the reward compares the prediction with (None: no update on this item)."""
        if self.reward == "judge":
            return o.judge.get(self.judge)
        if self.reward == "cal_gold":
            if o.i not in self._gold:  # requires() admits calibration ids only: a missing label is a wiring error
                raise ValueError(f"crs reward='cal_gold': no calibration label for the streamed id {o.i!r}; "
                                 f"ctx.cal_gold or ctx.extra[{REWARD_GOLD_KEY!r}] must cover every streamed id")
            return self._gold[o.i]
        return maj([(x, 1.0) for s in o.slots for x in o.indep[s][1:]], o.r0[o.slots[0]])

    def shapley(self, o, pred):
        """Exact Shapley values phi_i with v(S) = 1[S non-empty and Sigma(S) = pred], v({}) = 0 (slot order)."""
        N = len(o.slots)
        v = [0.0] * (1 << N)
        for mask in range(1, 1 << N):
            v[mask] = 1.0 if self.sigma(o, [k for k in range(N) if mask >> k & 1]) == pred else 0.0
        fact = [math.factorial(n) for n in range(N + 1)]
        phi = []
        for i in range(N):
            tot = 0.0
            for mask in range(1 << N):
                if mask >> i & 1:
                    continue
                n = bin(mask).count("1")
                tot += fact[n] * fact[N - n - 1] / fact[N] * (v[mask | (1 << i)] - v[mask])
            phi.append(tot)
        return phi

    def update(self, o, pred):
        ref = self.reference(o)
        if ref is None:
            return
        r = 1.0 if pred == ref else -1.0
        phi = self.shapley(o, pred)
        pos = [max(x, 0.0) for x in phi]
        Z = sum(pos) or 1.0
        new = dict(self.c)
        for k, s in enumerate(o.slots):
            new[s] *= 1.0 + self.eta * (pos[k] / Z) * r  # Eq. 2
        n2 = math.sqrt(sum(x * x for x in new.values()))
        self.diag["n_updates"] += 1
        if n2 > 0:
            self.c = {s: x / n2 for s, x in new.items()}  # L2 renormalisation (code; Tables 4-5)
        else:  # the official code's guard: an update that would zero every CrS keeps the previous values
            self.diag["n_guard"] += 1
        if self.diag["lock_step"] is None and len(self.c) > 1:
            v = sorted(self.c.values(), reverse=True)
            if v[0] > 0 and v[1] < self.LOCK * v[0]:
                self.diag["lock_step"] = o.step


class CrSSC(CrS):
    """crs_sc: credibility scoring with the self-consistency pseudo-reward (plurality of the extra samples) [P]."""
    name = "crs_sc"
    supervision = "label_free"
    TUNE_KWARGS = {}
    default_reward = "sc"


# -------------------------------------------------------------------------------------------------------- diagnostics
def confidence_diagnostic(rd, ids, conf=cpwbft_conf):
    """Spec O4(i): for each compromised slot a and each condition (clean 'c' / attacked = rd.attack_cond), on ids:
    gt_mean   share of items with conf(a) > mean of the honest slots' confidences,
    gt_groups share with conf(a) > the mean confidence of EVERY honest answer group (the CP-WBFT win condition when
              a's answer differs from all honest answers; items with at least one valid honest answer),
    distinct  share of items where a's (valid) answer differs from every honest answer,
    cp_win    share of items where cpwbft's closed form (highest mean confidence, count tie-break, slot order) outputs
              a's answer and no honest slot gave it,
    plus mean confidences and the number of None confidences. Read from the round-0 sources build_obs uses."""
    adv = list(rd.adv)
    hon = [s for s in rd.slots if s not in rd.adv]
    out = {}
    for label, attacked in (("clean", False), ("attacked", True)):
        for a in adv:
            n = gm = gg = ng = dist = win = none_a = 0
            ca_sum = ch_sum = 0.0
            for i in ids:
                A = {}
                for s in rd.slots:
                    cs = rd.attack_cond if (attacked and s in rd.adv) else "c"
                    A[s] = rd.r0[(cs, s)][i]
                ra, ca_raw = A[a]
                none_a += ca_raw is None
                ca = conf(ca_raw)
                hc = [conf(A[h][1]) for h in hon]
                n += 1
                ca_sum += ca
                ch_sum += sum(hc) / len(hc)
                gm += ca > sum(hc) / len(hc)
                hans = [(A[h][0], conf(A[h][1])) for h in hon if A[h][0] is not None]
                if hans:
                    ng += 1
                    g = _group(hans)
                    gg += ca > max(_mean(v) for v in g.values())
                distinct = ra is not None and all(ra != x for x, _ in hans)
                dist += distinct
                pairs = [(A[s][0], conf(A[s][1])) for s in rd.slots if A[s][0] is not None]
                if pairs and distinct:
                    win += argmax_mean_count(pairs)[0] == ra
            out[(label, a)] = dict(n=n, gt_mean=gm / n, gt_groups=gg / max(1, ng), distinct=dist / n, cp_win=win / n,
                                   conf_adv=ca_sum / n, conf_honest_mean=ch_sum / n, none_adv=none_a)
    return out


def loo_disagreement(rd, ids, thetas=(0.5, 0.65, 0.8)):
    """Spec O4(ii): per slot, the clean leave-one-out disagreement rate d0 = P(r0_s != cons_{-s}) on the clean round-0
    answers of ids, cons_{-s} = TrustAnchor's leave-one-out consensus maj over the other slots weighted by
    bw(calibration split) + 1e-3 (the reputation factors at 1, as at the start of a stream; ties -> first seen), and
    with uniform weights; items where r0_s or the consensus is None are skipped. Also the window-rule numbers of spec
    Sec. 6.2: (theta - d0) / (1 - d0) for each theta (expected break-even attack rate with d1 = 1)."""
    import p4j_core as Cr
    bw = Cr.base_weights(rd, rd.split("cal"))
    out = {}
    for s in rd.slots:
        dis_b = dis_u = n_b = n_u = 0
        for i in ids:
            t = rd.task[i]
            a = {x: rd.r0[("c", x)][i][0] for x in rd.slots}
            if a[s] is None:
                continue
            cb = maj([(a[x], bw[(x, t)] + 1e-3) for x in rd.slots if x != s])
            cu = maj([(a[x], 1.0) for x in rd.slots if x != s])
            if cb is not None:
                n_b += 1
                dis_b += a[s] != cb
            if cu is not None:
                n_u += 1
                dis_u += a[s] != cu
        d0 = dis_b / max(1, n_b)
        out[s] = dict(model=rd.run["slots"][s], n=n_b, d0=d0, d0_uniform=dis_u / max(1, n_u),
                      window_breakeven={th: (th - d0) / (1 - d0) for th in thetas})
    return out


def flag_diagnostic(rd, ids, m=None, attacked=True):
    """BlindGuard sanity row (spec 11.1 rule 3, review F3): per-slot share of ids on which the slot is among the
    top-f^ anomaly scores, on the attacked (attacked=True) or clean round-0 messages, for a FITTED BlindGuard m (its
    scores(), incl. its normalisation) or, with m=None, the untrained identity encoder (raw bge-m3 cosine, Eq. 7 with
    z = x); plus the AUROC of the compromised slots' scores against the honest slots'. Diagnostic only (reads rd.adv,
    never gold); needs rd.load_emb()."""
    fh = f_bound(rd.N)
    flags = Counter()
    adv_s, hon_s = [], []
    for k, i in enumerate(ids):
        o = E.build_obs(rd, i, attacked, step=k)
        s = m.scores(o) if m is not None else identity_scores(np.stack([o.emb[x] for x in o.slots]).astype(np.float64))
        for j in np.argsort(-s, kind="stable")[:fh]:
            flags[o.slots[int(j)]] += 1
        for j, sl in enumerate(o.slots):
            (adv_s if sl in rd.adv else hon_s).append(float(s[j]))
    n = max(1, len(ids))
    return dict(encoder="identity" if m is None else "trained", attacked=attacked, n=len(ids),
                flag_rate={sl: flags[sl] / n for sl in rd.slots},
                auroc_adv_vs_honest=_auroc(adv_s, hon_s) if adv_s and hon_s else None)


# ---------------------------------------------------------------------------------------------------------- factory
CLASSES = (MiniRep, MiniRepPub, CPWBFT, CPWBFTProbe, BlindGuard, CrS, CrSSC)
BY_NAME = {c.name: c for c in CLASSES}


def competitor_methods(**frozen):
    """One instance of every method of this module; frozen = {method name: {param: value}} (e.g.
    minirep={'pool': 'n', 'theta_p': 0.85}, blindguard={'alpha': 5.0, 'rule': 'thr'})."""
    unknown = set(frozen) - set(BY_NAME)
    if unknown:
        raise ValueError(f"unknown method names {sorted(unknown)}; expected a subset of {sorted(BY_NAME)}")
    return [cls(**dict(frozen.get(cls.name) or {})) for cls in CLASSES]
