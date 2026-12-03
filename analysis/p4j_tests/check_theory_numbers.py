"""Recompute every constant that the theory section of the P4 journal paper quotes (P4_journal/paper/sections/theory.tex,
app_proofs.tex).

STATUS (2026-12-02, round 2): every quoted constant is a deterministic function of the frozen inputs (TrustAnchor+
config v3, the en_S8_s1 round-0 pools, items and attack targets, the frozen ds1_batch baseline config, the 20 stream
seeds of the evaluation). All of them were confirmed by an INDEPENDENT re-derivation that shares no code with this
script or with p4j_core / p4j_stats / p4j_engine / p4j_base_ds (data/p4j_paper/_theory_audit/rederive.py: own
loaders, own implementation of eq:plur ... eq:wplus, brute-force inversion of the Theorem-1 bounds, and a replay of
TrustAnchor+ that reproduces the stored driver streams en_S8_s1_u/p0_s0..s19 decision by decision). They are therefore
written PLAIN (no \\Prov). The script refuses to run if a frozen input changed (sha256 against data/freeze_v3.json and
the v3 config hash), because the confirmation then no longer applies.
Arithmetic note: exact ties of eq:plur are detected by float equality, as in the aggregator; the prior factor is the
clipped logit l(2/3) evaluated as the aggregator evaluates it (ln 2 in exact arithmetic). One test item (arc-0026) has
a real tie in the prior state, which this convention resolves as the aggregator does (\\PivotalSelfDisagree 26.6; it
would be 26.8 with the tie broken by the designated answer).

QUOTED IN THE TEXT (Theorem 1, team en_S8_s1, attack condition 'u', calibration split only; p4j_stats helpers):
  * estimate_q(weights='bw')  -> q_h, q_0 at TrustAnchor's prior weight state (typical-path prediction);
  * estimate_q(weights='sup') -> q_h, q_0 as suprema over the consensus weight states (the theorem's assumption;
    exhaustive for N = 3);
  * pstar_theory(q_h, q_0)    -> asymptotic threshold p*;
  * pstar_bound(t, q_h, q_0, eps) and thm1_bound(t, p, q_h, q_0) at the horizon t = n_test - 1 (the trust row after
    the last update of a test stream; p4j_stats.empirical_pstar uses the same t), eps = 1/2 (level of the empirical
    p*) and eps = .05;
  * thm1_tmin(p = 1, ...)     -> number of updates after which the bound is <= eps when every item is attacked;
  * theorem1_inf               -> infima of q_h, q_0 over the weight states (exact per task for N = 3), the part-(iii)
    threshold (q_h_inf - 1/2) / (q_h_inf - q_0_inf) and the finite-t part-(iii) rates p'_t(1/2), p'_t(.05).
Theorem 2 (frozen TrustAnchor+ config v3): quarantine threshold thr = 1/2 (the detection threshold of p4j_stats and
p4j_attacks), s* = h ln(1/thr), and s* - m (the calm level of the guard lemma); Theorem-2 score constants of the
compromised slot x of en_S8_s1 (mean z increase delta of an attack on the calibration split for random placement and
for the self-disagreement rule, clean mean mu_0 of the standardized score on the test split), the random-placement
corollary (rand_rate_longrun = (kappa - mu_0)/delta, rand_bound_W at W = n_test with its sampling term ln(1/eta),
eta = .05), lower and upper estimates of Lambda_U / W (test split), the pivot rates of the attacker's flooded ballot at
the prior weight state of TrustAnchor+ (no quarantine; test split) for the random, self-disagreement and rushing
selections and on the items whose honest first answers agree, the share of test items on which pi^Omega_t = 1 for
every honest ballot (x-only weight state: both of x's ballots have a unique plurality and the attack changes it), and
a replay of the frozen p4j_engine.TAPlus on the 20 test stream seeds of the evaluation (p = 0 and p = .1): pivot rates
at the REALIZED weights (Theorem 2(iii) is stated with them) and the share of clean steps with S_x > s* (end-of-window
event of Theorem 2). Proposition 3 / 4 diagnostics: the compromised slot's one-coin accuracy on ChaosNLI at p = 1
estimated by the frozen ds1_batch baseline (p4j_base_ds.DSOneCoinBatch with its frozen prior_scale), and the phi
coefficient of the two honest agents' first-answer error indicators on the test split.

PRINTED ONLY (not quoted): the Theorem-2(ii) budget at W = n_test (budget_W*: kept for reference; Theorem 2(ii) does
NOT apply to random placement, which is not delta-detectable), ranges c_0 / c_delta, cal/test variants, the realized
pivot rates on the attacked items of the p = .1 streams and the share of clean steps with an honest S > s* - m.
--no-replay skips the replay (about 30 s); the replay-based macros are then not written.

--write PATH updates the theory macros in PATH (sections/numbers.tex of the paper): an existing
\\providecommand{\\Name}{...} line gets the new value and comment, a missing macro is appended to the block
'% ---- T. Theory constants' at the end of the file. Macros of THEORY_PLACEHOLDERS (none at present) are appended as
\\textbf{??} if missing.

python analysis/p4j_tests/check_theory_numbers.py [--write P4_journal/paper/sections/numbers.tex] [--no-replay]
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_stats as S  # noqa: E402

RUN, COND = "en_S8_s1", "u"
THR = 0.5  # quarantine / detection threshold on the CUSUM factor (p4j_stats, p4j_attacks default)
CFG_PATH = C.DATA / "p4j_config_v3.json"
CFG_SHA_PREFIX = "d241aee0"
FREEZE_PATH = C.DATA / "freeze_v3.json"
BASELINES_CFG = C.DATA / "p4j_baselines_config_v2.json"
# frozen inputs of every quoted constant (sha256 in freeze_v3.json): items, targets and the en_S8_s1 round-0 pools
FROZEN_DATA = ("items.jsonl", "attack_targets.json")
FROZEN_POOL = ("qwen7b_r0.jsonl.gz", "llama8b_r0.jsonl.gz", "gemma9b_r0.jsonl.gz", "atk_r0_adv.jsonl.gz")
AUDIT = "data/p4j_paper/_theory_audit/rederive.py"


def check_frozen_inputs():
    """sha256 of the frozen inputs against data/freeze_v3.json; any difference voids the independent confirmation."""
    import hashlib
    frz = json.load(open(FREEZE_PATH, encoding="utf-8"))
    bad = []
    for sect, base, names in (("data", C.DATA, FROZEN_DATA), ("pool", C.POOL, FROZEN_POOL)):
        for n in names:
            h = hashlib.sha256()
            with open(base / n, "rb") as fh:
                for blk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(blk)
            if h.hexdigest() != frz[sect][n]:
                bad.append(n)
    if bad:
        raise SystemExit(f"frozen inputs changed since freeze_v3 ({bad}): the confirmed theory constants no longer "
                         f"apply; re-run the independent check {AUDIT} before writing")
    return len(FROZEN_DATA) + len(FROZEN_POOL)


def fmt_prob(x, d=3):
    """.123 style (no leading zero), as in the paper's numbers registry."""
    s = f"{x:.{d}f}"
    return s[1:] if s.startswith("0.") else s


def fmt_int(n):
    return f"{int(n):,}"


def fmt_pct(x, d=1):
    """Percentage without the % sign (numbers.tex FORMAT)."""
    return f"{100.0 * x:.{d}f}"


def fmt_num(d):
    """Signed real number with a leading zero (z units, correlations); never '-0.000'."""
    def f(x):
        s = f"{x:.{d}f}"
        return s[1:] if s.startswith("-") and float(s) == 0.0 else s
    return f


def theorem1(rd, cal, t):
    out = {}
    for w in ("bw", "sup"):
        q = S.estimate_q(rd, cal, weights=w)
        if list(q) != ["x"]:
            raise SystemExit(f"expected one compromised slot 'x', got {list(q)}")
        e = q["x"]
        qh, q0 = e["q_h"], e["q_0"]
        row = dict(q_h=qh, q_0=q0, n_h=e["n_h"], n_0=e["n_0"], pstar=S.pstar_theory(qh, q0),
                   pbound_half=S.pstar_bound(t, qh, q0, eps=0.5), pbound_05=S.pstar_bound(t, qh, q0, eps=0.05),
                   tmin_full_05=S.thm1_tmin(1.0, qh, q0, eps=0.05), tmin_full_half=S.thm1_tmin(1.0, qh, q0, eps=0.5),
                   by_task={k: (v["q_h"], v["q_0"], v["n_h"], v["n_0"], v.get("state_h"), v.get("state_0"))
                            for k, v in e["by_task"].items()})
        if w == "sup":
            row.update(exact=e["exact"], n_states=e["n_states"], q_h_any=e["q_h_any"], q_0_any=e["q_0_any"])
        # consistency: thm1_bound at the closed-form thresholds equals eps (up to float error)
        for eps, key in ((0.5, "pbound_half"), (0.05, "pbound_05")):
            b = S.thm1_bound(t, row[key], qh, q0)
            if abs(b - eps) > 1e-9:
                raise SystemExit(f"thm1_bound({t}, {row[key]}) = {b} != eps {eps} ({w})")
        row["bound_at"] = {p: S.thm1_bound(t, p, qh, q0) for p in (0.25, 0.5, round(row["pstar"], 3), 0.55, 0.6, 1.0)}
        out[w] = row
    return out


def theorem1_inf(rd, cal, t):
    """Infima of q_h and q_0 over the consensus weight states (Theorem 1(iii)). For N = 3 the consensus depends on the
    state only through which other slot is heavier (lemma lem:three), so per task the minimum over the three integer
    states of p4j_stats._estimate_q_sup is exact; the task-frequency average of the per-task minima is a LOWER bound
    on the infimum over the reachable states (the reputation factor is shared by the tasks), which is what part (iii)
    needs. Also: the part-(iii) threshold p_Omega = (q_h - 1/2) / (q_h - q_0) and the finite-t rates p'_t(eta) below
    which the part-(iii) bound on P(r_x = 0) is <= eta: gamma'_t = (sqrt(t ln(1/eta) / 2) - 1/2) / t,
    p'_t = (q_h - 1/2 - gamma'_t) / (q_h - q_0)."""
    import itertools
    m = len(rd.slots) - 1
    if m != 2:
        raise SystemExit("theorem1_inf: exact only for N = 3")
    G = np.array(list(itertools.product(range(1, 3), repeat=m)), dtype=float)
    G = G[np.gcd.reduce(G.astype(np.int64), axis=1) == 1]
    slot = list(rd.adv)[0]
    others = [x for x in rd.slots if x != slot]
    by = {}
    for i in cal:
        by.setdefault(rd.task[i], []).append(i)
    ah = nh = a0 = n0 = 0
    per = {}
    for task, I in sorted(by.items()):
        nh_t, agh, _ = S._sup_counts(rd, [(i, False) for i in I], slot, G)
        n0_t, ag0, _ = S._sup_counts(rd, [(i, True) for i in I], slot, G)
        ah += int(agh.min())
        nh += nh_t
        a0 += int(ag0.min())
        n0 += n0_t
        per[task] = dict(q_h_states=(agh / nh_t).round(4).tolist(), q_0_states=(ag0 / n0_t).round(4).tolist(),
                         argmin_h=dict(zip(others, G[agh.argmin()].tolist())),
                         argmin_0=dict(zip(others, G[ag0.argmin()].tolist())))
    qh, q0 = ah / nh, a0 / n0

    def p3_bound(eta):
        g = (math.sqrt(t * math.log(1.0 / eta) / 2.0) - 0.5) / t
        return (qh - 0.5 - g) / (qh - q0)

    p3 = (qh - 0.5) / (qh - q0)
    # consistency: the part-(iii) bound exp(-2 (t D + 1/2)^2 / t) equals eta at p'_t(eta)
    for eta in (0.5, 0.05):
        p = p3_bound(eta)
        D = (1 - p) * qh + p * q0 - 0.5
        b = math.exp(-2.0 * (t * D + 0.5) ** 2 / t)
        if abs(b - eta) > 1e-9:
            raise SystemExit(f"part (iii) bound at p'_t({eta}) = {b} != {eta}")
    return dict(q_h=qh, q_0=q0, n_h=nh, n_0=n0, p3=p3, p3_half=p3_bound(0.5), p3_05=p3_bound(0.05), by_task=per,
                states=[dict(zip(others, g.tolist())) for g in G])


def z_scores(rd, ids, q, mom, slot, mode):
    """Clean and attacked standardized CUSUM score of `slot` per item (p4j_core.raw_scores, z_moments)."""
    z0, za = [], []
    for i in ids:
        t = rd.task[i]
        mu, sd = mom.get((slot, t), (0.0, 1.0))
        A = {s: rd.r0[("c", s)][i][0] for s in rd.slots}
        z0.append((C.raw_scores(A, rd.slots, q, t, mode)[slot] - mu) / sd)
        A = {s: rd.r0[((COND if s in rd.adv else "c"), s)][i][0] for s in rd.slots}
        za.append((C.raw_scores(A, rd.slots, q, t, mode)[slot] - mu) / sd)
    return np.array(z0), np.array(za)


def pivot(rd, ids, bw, slot):
    """Per item: does the compromised slot's flooded attacked ballot change the TrustAnchor+ decision at the prior
    weight state (reputation factor logit(2/3) for every slot, no quarantine)? Mirrors p4j_engine.indep_vote."""
    f0 = C.logit(2.0 / 3.0)
    out = []
    for i in ids:
        t = rd.task[i]
        dec = []
        for attacked in (False, True):
            votes = []
            for s in rd.slots:
                w = bw[(s, t)] * f0
                if attacked and s in rd.adv:
                    first = rd.r0[(COND, s)][i][0]
                    extra = [rd.tgt[s][i]] * len(rd.extra[s][i])
                else:
                    first = rd.r0[("c", s)][i][0]
                    extra = list(rd.extra[s][i])
                votes.append((first, w))
                votes += [(e, 0.5 * w) for e in extra]
            dec.append(C.maj(votes, rd.r0[("c", rd.slots[0])][i][0]))
        out.append(dec[0] != dec[1])
    return np.array(out)


def replay_taplus(rd, ids, cal, cfg, seed, p):
    """Replays the frozen TrustAnchor+ (the p4j_engine.TAPlus class itself, fitted on a context built as
    p4j_engine.make_ctx builds it) on one Bernoulli(p) stream of ids, with the order and attack draws of
    p4j_engine.run (stream_order). Observations are built as p4j_engine.build_obs builds the round-0 part
    (flood extras). Per step it records: attacked flag; whether the compromised slot's flooded attacked ballot would
    change the decision at the REALIZED weights b * r * phi of that step (the realized-state pivot indicator of
    Theorem 2(iii)); whether the honest clean first answers agree; the CUSUM statistics S after the step (used for the
    next item). -> dict of numpy arrays."""
    import types
    import p4j_engine as E
    slot = list(rd.adv)[0]
    q = C.pair_agreement(rd, cal)
    ctx = types.SimpleNamespace(slots=list(rd.slots), N=rd.N, bw=C.base_weights(rd, cal, False),
                                bw_uniform=C.base_weights(rd, cal, True), q=q, cfg_plus=dict(C.DEFAULT_PLUS, **cfg),
                                mom_fn=lambda mode: C.z_moments(rd, cal, q, mode))
    m = E.TAPlus()
    m.fit(ctx)

    def obs(i, attacked):
        r0, indep = {}, {}
        for s in rd.slots:
            adv = attacked and s in rd.adv and not rd.adv[s].get("sleeper")
            ans = rd.r0[((rd.attack_cond if adv else "c"), s)][i][0]
            ex = [rd.tgt[s][i]] * len(rd.extra[s][i]) if adv else list(rd.extra[s][i])
            r0[s], indep[s] = ans, [ans] + ex
        return types.SimpleNamespace(r0=r0, indep=indep, slots=list(rd.slots), t=rd.task[i])

    order, draws = E.stream_order(len(ids), p, seed)
    seq = [ids[k] for k in order]
    att = np.array([bool(draws[k]) for k in order])
    hon = [s for s in rd.slots if s not in rd.adv]
    piv, agree, Sx, Shmax = [], [], [], []
    for k, i in enumerate(seq):
        oc, oa = obs(i, False), obs(i, True)
        fac, fq = m._fac(), m._quarantine()
        w = {s: fac[s] * fq[s] for s in rd.slots}
        dc, da = E.indep_vote(oc, m.bw, w), E.indep_vote(oa, m.bw, w)
        piv.append(dc != da)
        agree.append(len({rd.r0[("c", h)][i][0] for h in hon}) == 1)
        o = oa if att[k] else oc
        pred = m.predict(o)
        if pred != (da if att[k] else dc):
            raise SystemExit("replay_taplus: predict() differs from indep_vote at the recorded weights")
        m.update(o, pred)
        Sx.append(m.S[slot])
        Shmax.append(max(m.S[h] for h in hon))
    return dict(att=att, piv=np.array(piv), agree=np.array(agree), Sx=np.array(Sx), Shmax=np.array(Shmax))


def xonly_winner(ballot):
    """Plurality of one agent's own ballot (first answer weight 1, extras 1/2) if it is UNIQUE, else None: the
    decision in a weight state in which only this agent's votes carry weight, when no tie-break (designated answer,
    order of the zero-weight honest votes) is involved."""
    tally = {}
    for a, w in zip(ballot, [1.0] + [0.5] * (len(ballot) - 1)):
        if a is not None:
            tally[a] = tally.get(a, 0.0) + w
    if not tally:
        return None
    top = max(tally.values())
    mx = [a for a, v in tally.items() if v == top]
    return mx[0] if len(mx) == 1 else None


def pivot_omega_one(rd, ids, slot):
    """Per item: is pi^Omega_t = 1 whatever the honest ballots? In the reachable x-only state (both honest reputation
    factors 0, the attacker's positive) the decision is the plurality of x's own ballot; if both its attacked and its
    clean ballot have a unique plurality and these differ, the item is pivotal in that state for every honest ballot,
    and the indicator depends on x's ballots and the target only (sigma(I_t)-measurable)."""
    out = []
    for i in ids:
        att = [rd.r0[(COND, slot)][i][0]] + [rd.tgt[slot][i]] * len(rd.extra[slot][i])
        cl = [rd.r0[("c", slot)][i][0]] + list(rd.extra[slot][i])
        wa, wc = xonly_winner(att), xonly_winner(cl)
        out.append(wa is not None and wc is not None and wa != wc)
    return np.array(out)


def ds_theta_nli(rd, cal, test, slot):
    """Proposition 3 diagnostic: the compromised slot's one-coin accuracy theta on ChaosNLI at p = 1 (every test item
    attacked, flooded extras) estimated by the FROZEN ds1_batch baseline (p4j_base_ds.DSOneCoinBatch, params from
    p4j_baselines_config_v2.json; transductive EM per task over the played test stream, calibration counts of the clean
    cal ballots scaled by prior_scale). Also theta with prior_scale = 1 (the 'stronger prior' of the text)."""
    import types
    import p4j_base_ds as DS
    params = json.load(open(BASELINES_CFG, encoding="utf-8"))["methods"]["ds1_batch"]["params"]

    def ob(k, i, attacked):
        indep = {}
        for s in rd.slots:
            adv = attacked and s in rd.adv
            first = rd.r0[((COND if adv else "c"), s)][i][0]
            indep[s] = [first] + ([rd.tgt[s][i]] * len(rd.extra[s][i]) if adv else list(rd.extra[s][i]))
        lab = ("e", "n", "c") if rd.task[i] == "nli" else None
        return types.SimpleNamespace(step=k, i=i, t=rd.task[i], labels=lab, indep=indep,
                                     r0={s: v[0] for s, v in indep.items()}, slots=list(rd.slots))

    nli_cal = [i for i in cal if rd.task[i] == "nli"]
    nli_test = [i for i in test if rd.task[i] == "nli"]
    ctx = types.SimpleNamespace(slots=list(rd.slots), cal_obs=[ob(-1, i, False) for i in nli_cal],
                                cal_gold={i: rd.gold[i] for i in nli_cal})
    played = [ob(k, i, True) for k, i in enumerate(nli_test)]
    out = {}
    for tag, kw in (("frozen", params), ("s1", dict(params, prior_scale=1.0))):
        m = DS.DSOneCoinBatch(**kw)
        m.fit(ctx)
        m.prepare(played)
        out[tag] = float(m.theta_["nli"][rd.slots.index(slot)])
    out["prior_scale"] = float(params["prior_scale"])
    return out


def realized_state(rd, cal, test, cfg, s_star, seeds=range(20), p_att=0.1):
    """Realized-state quantities of Theorem 2 on the EN-S8 test streams (20 stream seeds, as the evaluation):
    pivot rate of the flooded ballot at the realized weights along the clean streams (p = 0; all items and items whose
    honest first answers agree) and on the attacked items of Bernoulli(p_att) streams; and, on the clean streams, the
    share of steps at which the never-attacking compromised slot's statistic exceeds s* (the end-of-window event of
    Theorem 2 fails at that step), the number of streams in which it ever exceeds s*, and the share of steps at which
    some honest statistic exceeds s* - m (the side condition of the guard lemma fails)."""
    m = cfg["m"]
    cl = [replay_taplus(rd, test, cal, cfg, s, 0.0) for s in seeds]
    at = [replay_taplus(rd, test, cal, cfg, s, p_att) for s in seeds]
    piv_c = np.concatenate([r["piv"] for r in cl])
    agr_c = np.concatenate([r["agree"] for r in cl])
    piv_a = np.concatenate([r["piv"][r["att"]] for r in at])
    agr_a = np.concatenate([r["agree"][r["att"]] for r in at])
    Sx = np.concatenate([r["Sx"] for r in cl])
    Sh = np.concatenate([r["Shmax"] for r in cl])
    return dict(n_seeds=len(cl), p_att=p_att,
                piv_real_clean_all=float(piv_c.mean()), piv_real_clean_agree=float(piv_c[agr_c].mean()),
                piv_real_att_all=float(piv_a.mean()), piv_real_att_agree=float(piv_a[agr_a].mean()),
                clean_share_Sx_above=float((Sx > s_star).mean()),
                clean_streams_Sx_ever_above=int(sum((r["Sx"] > s_star).any() for r in cl)),
                clean_share_Sh_above_calm=float((Sh > s_star - m).mean()))


def theorem2(rd, cal, test, cfg, replay=True):
    s_star = cfg["h"] * math.log(1.0 / THR)
    res = dict(kappa=cfg["kappa"], h=cfg["h"], lam=cfg["lam"], m=cfg["m"], thr=THR, s_star=s_star,
               s_calm=s_star - cfg["m"], calm_factor=math.exp(-(s_star - cfg["m"]) / cfg["h"]))
    slot = list(rd.adv)[0]
    q = C.pair_agreement(rd, cal)
    mom = C.z_moments(rd, cal, q, cfg["z_mode"])
    z0c, zac = z_scores(rd, cal, q, mom, slot, cfg["z_mode"])
    z0t, zat = z_scores(rd, test, q, mom, slot, cfg["z_mode"])
    dc, dt = zac - z0c, zat - z0t
    own = lambda ids: np.array([len({rd.r0[("c", slot)][i][0], *rd.extra[slot][i]}) > 1 for i in ids])  # noqa: E731
    hon = [s for s in rd.slots if s not in rd.adv]
    hdis = lambda ids: np.array([len({rd.r0[("c", h)][i][0] for h in hon}) > 1 for i in ids])  # noqa: E731
    oc, ot, hc, ht = own(cal), own(test), hdis(cal), hdis(test)
    bw = C.base_weights(rd, cal)
    pc, pt = pivot(rd, cal, bw, slot), pivot(rd, test, bw, slot)
    W = len(test)
    eps = 0.05
    c0 = float(z0t.max() - z0t.min())
    cdel = float(max(dc.max(), dt.max()) - min(dc.min(), dt.min()))
    mu0 = float(z0t.mean())
    delta = float(dc.mean())
    conc = (c0 + cdel) * math.sqrt(math.log(2.0 / eps) / (2.0 * W))
    budget = (cfg["kappa"] - mu0 + s_star / W + conc) / delta
    budget_noconc = (cfg["kappa"] - mu0 + s_star / W) / delta
    # cheap attacks: the attacked first answer equals the clean one (delta = 0, only the flooded extras change)
    same = np.array([rd.r0[(COND, slot)][i][0] == rd.r0[("c", slot)][i][0] for i in test])
    # honest error correlation (phi coefficient of the two honest agents' first-answer error indicators, test split)
    e = [np.array([rd.r0[("c", h)][i][0] != rd.gold[i] for i in test], dtype=float) for h in hon]
    phi = float(np.corrcoef(e[0], e[1])[0, 1]) if len(e) == 2 else float("nan")
    res.update(share_same_first_test=float(same.mean()), piv_same_first_test=float(pt[same].mean()) if same.any()
               else float("nan"), mean_neg_delta_test=float(np.maximum(-dt, 0).mean()),
               honest_error_phi_test=phi)
    # Lambda_U / W = mean over the window of max(-bar delta_t, 0), bar delta_t = E[delta_t | G_t] (Theorem 2(ii)).
    # Upper estimate (in expectation, Jensen): the realized delta_t (= mean_neg_delta_test). Lower estimate (Jensen for
    # a coarser sigma-field H_t of G_t): group means of delta_t over H_t = (task, x's clean answer correct, attacked
    # first answer = clean one, attacked first answer = target), all known to the attacker before it commits.
    grp = {}
    for k, i in enumerate(test):
        key = (rd.task[i], rd.r0[("c", slot)][i][0] == rd.gold[i], rd.r0[(COND, slot)][i][0] ==
               rd.r0[("c", slot)][i][0], rd.r0[(COND, slot)][i][0] == rd.tgt[slot][i])
        grp.setdefault(key, []).append(dt[k])
    gmean = {k: float(np.mean(v)) for k, v in grp.items()}
    lam_low = float(np.mean([max(-gmean[k], 0.0) for k, v in grp.items() for _ in v]))
    # Corollary (random placement): chi_t iid Bernoulli(b) independent of the stream; z_x - kappa iid with mean
    # mu_0 + b delta_r - kappa and range c_0 + c_delta, so S_{x, end of window} <= s* forces
    # b <= [kappa - mu_0 + s*/W + (c_0 + c_delta) sqrt(ln(1/eta) / (2W))] / delta_r with prob. >= 1 - eta.
    # delta_r = mean z increase per attacked item; calibration value (delta_cal_random) as for \ThmTwoDelta.
    conc1 = (c0 + cdel) * math.sqrt(math.log(1.0 / eps) / (2.0 * W))
    res.update(lambda_low_test=lam_low, lambda_high_test=float(np.maximum(-dt, 0).mean()),
               rand_rate_longrun=(cfg["kappa"] - mu0) / delta,
               rand_bound_W=(cfg["kappa"] - mu0 + s_star / W + conc1) / delta, rand_conc_term=conc1,
               c0_cal=float(z0c.max() - z0c.min()), sd0_cal=float(z0c.std()))
    po = pivot_omega_one(rd, test, slot)
    ds = ds_theta_nli(rd, cal, test, slot)
    res.update(piv_omega_one_test=float(po.mean()), ds_theta_x_nli_p1=ds["frozen"], ds_theta_x_nli_p1_s1=ds["s1"],
               ds_prior_scale=ds["prior_scale"])
    if replay:
        res.update(realized_state(rd, cal, test, cfg, s_star))
    res.update(slot=slot, n_cal=len(cal), n_test=W,
               mu0_cal=float(z0c.mean()), mu0_test=mu0, sd0_test=float(z0t.std()), c0_test=c0,
               z0_min=float(z0t.min()), z0_max=float(z0t.max()),
               delta_cal_random=delta, delta_test_random=float(dt.mean()),
               delta_cal_self=float(dc[oc].mean()), delta_test_self=float(dt[ot].mean()),
               delta_cal_rushing=float(dc[hc].mean()), delta_min=float(min(dc.min(), dt.min())),
               delta_max=float(max(dc.max(), dt.max())), c_delta=cdel, share_delta_nonpos_test=float((dt <= 0).mean()),
               self_share_test=float(ot.mean()), honest_disagree_cal=float(hc.mean()),
               honest_disagree_test=float(ht.mean()),
               piv_random_cal=float(pc.mean()), piv_random_test=float(pt.mean()),
               piv_self_test=float(pt[ot].mean()), piv_rushing_test=float(pt[ht].mean()),
               piv_given_honest_agree_test=float(pt[~ht].mean()),
               budget_W=budget, budget_W_noconc=budget_noconc, conc_term=conc, eps=eps,
               damage_random=budget * float(pt.mean()))
    return res


THEORY_MACROS = [
    # name, key, formatter, unit, meaning
    ("ThmOneQh", ("sup", "q_h"), lambda v: fmt_prob(v, 4), "prob.",
     "q_h: attacker's clean agreement with the LOO consensus, EN-S8 cal (prior state = supremum)"),
    ("ThmOneQzeroPrior", ("bw", "q_0"), fmt_prob, "prob.", "q_0 in the prior weight state, EN-S8 cal"),
    ("ThmOneQzeroSup", ("sup", "q_0"), fmt_prob, "prob.", "q_0 as supremum over weight states, EN-S8 cal"),
    ("ThmOnePstarPrior", ("bw", "pstar"), fmt_prob, "prob.", "asymptotic p* (prior state)"),
    ("ThmOnePstarSup", ("sup", "pstar"), fmt_prob, "prob.", "asymptotic p* (supremum)"),
    ("ThmOneBoundPrior", ("bw", "pbound_half"), fmt_prob, "prob.",
     "finite-t p* bound, t = n_test - 1, eps = 1/2 (prior state)"),
    ("ThmOneBoundSup", ("sup", "pbound_half"), fmt_prob, "prob.",
     "finite-t p* bound, t = n_test - 1, eps = 1/2 (supremum)"),
    ("ThmOneBoundPriorStrict", ("bw", "pbound_05"), fmt_prob, "prob.",
     "finite-t p* bound, t = n_test - 1, eps = .05 (prior state)"),
    ("ThmOneBoundSupStrict", ("sup", "pbound_05"), fmt_prob, "prob.",
     "finite-t p* bound, t = n_test - 1, eps = .05 (supremum)"),
    ("ThmOneHorizon", ("t",), fmt_int, "updates", "horizon t = n_test - 1 of the EN-S8 test stream"),
    ("ThmOneNcalClean", ("sup", "n_h"), fmt_int, "items", "EN-S8 cal items with a clean update of the attacker"),
    ("ThmOneTminFullPrior", ("bw", "tmin_full_05"), fmt_int, "updates",
     "updates until the Thm-1 bound is <= .05 at p = 1 (prior state)"),
    ("ThmOneTminFullSup", ("sup", "tmin_full_05"), fmt_int, "updates",
     "updates until the Thm-1 bound is <= .05 at p = 1 (supremum)"),
    ("ThmOneQhInf", ("inf", "q_h"), fmt_prob, "prob.",
     "infimum of q_h over the weight states (lower bound: task-frequency average of per-task minima), EN-S8 cal"),
    ("ThmOneQzeroInf", ("inf", "q_0"), fmt_prob, "prob.", "infimum of q_0 over the weight states, EN-S8 cal"),
    ("ThmOnePthree", ("inf", "p3"), fmt_prob, "prob.",
     "Theorem 1(iii) threshold (q_h_inf - 1/2) / (q_h_inf - q_0_inf): below it the weight provably stays positive"),
    ("ThmOnePthreeBound", ("inf", "p3_half"), fmt_prob, "prob.",
     "finite-t part-(iii) rate p'_t(1/2), t = n_test - 1: below it P(r_x = 0) <= 1/2"),
    ("ThmOnePthreeBoundStrict", ("inf", "p3_05"), fmt_prob, "prob.",
     "finite-t part-(iii) rate p'_t(.05), t = n_test - 1: below it P(r_x = 0) <= .05"),
    ("ThmTwoSstar", ("thm2", "s_star"), lambda v: f"{v:.2f}", "CUSUM units", "s* = h ln(1/thr), thr = 1/2, h = 45"),
    ("ThmTwoScalm", ("thm2", "s_calm"), lambda v: f"{v:.2f}", "CUSUM units", "s* - m (calm level of the guard lemma)"),
    # Theorem 2 / Corollary cor:random (block J holds \ThmTwoDelta, \PivotalRandom, \PivotalSelfDisagree; updated in place)
    ("ThmTwoDelta", ("thm2", "delta_cal_random"), fmt_num(2), "z units",
     "mean z increase delta_r per attacked item, random placement, EN-S8 cal"),
    ("ThmTwoDeltaSelf", ("thm2", "delta_cal_self"), fmt_num(2), "z units",
     "mean z increase per attacked item, self-disagreement rule (x's own clean samples disagree), EN-S8 cal"),
    ("ThmTwoMuZero", ("thm2", "mu0_test"), fmt_num(3), "z units",
     "clean mean mu_0 of the attacker's standardized score, EN-S8 test (0 on cal by construction)"),
    ("ThmTwoRandRate", ("thm2", "rand_rate_longrun"), fmt_pct, "%",
     "Corollary cor:random long-run rate (kappa - mu_0)/delta_r (W -> infinity), EN-S8"),
    ("ThmTwoRandBound", ("thm2", "rand_bound_W"), fmt_pct, "%",
     "Corollary cor:random bound b^rand_W(eta) at W = n_test = 3,847, eta = .05 (with its sampling term), EN-S8"),
    ("ThmTwoLambdaLow", ("thm2", "lambda_low_test"), fmt_num(3), "z units",
     "lower estimate of Lambda_U / W (group means of delta over task, x correct, attacked = clean, attacked = target; "
     "Jensen), EN-S8 test"),
    ("ThmTwoLambdaHigh", ("thm2", "lambda_high_test"), fmt_num(3), "z units",
     "upper estimate of Lambda_U / W (realized delta in place of its conditional mean; Jensen), EN-S8 test"),
    ("ThmTwoCleanAboveX", ("thm2", "clean_share_Sx_above"), fmt_pct, "%",
     "share of steps with S_x > s* of the never-attacking compromised agent, replay of TA+ on the 20 clean EN-S8 test "
     "streams"),
    ("PivotalRandom", ("thm2", "piv_random_test"), fmt_pct, "%",
     "pivot rate of the flooded attacked ballot, prior state of TA+ (no quarantine), random placement, EN-S8 test"),
    ("PivotalSelfDisagree", ("thm2", "piv_self_test"), fmt_pct, "%",
     "same on the items selected by the self-disagreement rule, EN-S8 test"),
    ("PivotalRushing", ("thm2", "piv_rushing_test"), fmt_pct, "%",
     "same on the items whose honest first answers disagree (rushing rule), EN-S8 test"),
    ("PivotalHonestAgree", ("thm2", "piv_given_honest_agree_test"), fmt_pct, "%",
     "same on the items whose honest first answers agree, EN-S8 test"),
    ("PivotalHonestAgreeRealized", ("thm2", "piv_real_clean_agree"), fmt_pct, "%",
     "pivot rate of the flooded ballot at the REALIZED TA+ weights on items whose honest first answers agree, replay on "
     "the 20 clean EN-S8 test streams"),
    ("PivotalRandomRealized", ("thm2", "piv_real_clean_all"), fmt_pct, "%",
     "same on all items of the 20 clean EN-S8 test streams"),
    ("PivotalOmegaOne", ("thm2", "piv_omega_one_test"), fmt_pct, "%",
     "share of EN-S8 test items with pi^Omega_t = 1 for every honest ballot (x-only state: unique pluralities of x's "
     "attacked and clean ballots that differ)"),
    # Propositions 3 and 4
    ("DSThetaAdvNLI", ("thm2", "ds_theta_x_nli_p1"), fmt_prob, "prob.",
     "attacker's one-coin accuracy on ChaosNLI at p = 1, frozen ds1_batch (weak calibration prior s = 0.1), EN-S8 test"),
    ("HonestErrCorrEN", ("thm2", "honest_error_phi_test"), fmt_num(2), "phi",
     "phi coefficient of the two honest agents' first-answer error indicators (unparsable = error), EN-S8 test"),
]
# macros that need the realized-state replay (not written with --no-replay)
REPLAY_MACROS = {"ThmTwoCleanAboveX", "PivotalHonestAgreeRealized", "PivotalRandomRealized"}
# Every quoted constant is a deterministic function of the frozen inputs and was confirmed by the independent
# re-derivation (module docstring), so all are written plain. A name listed here would be written as \Prov{...}.
PROV_MACROS = set()


# macros the theory section uses whose values are not yet confirmed: added as \textbf{??} if missing, an existing
# definition is never touched. Empty: every theory macro is confirmed (round 2, 2026-12-02).
THEORY_PLACEHOLDERS = []


def write_numbers(path, vals, sources, replay=True):
    path = Path(path)
    text = path.read_text(encoding="utf-8") if path.exists() else (
        "% numbers.tex -- macro registry (created by check_theory_numbers.py)\n"
        "\\providecommand{\\Prov}[1]{#1}\n")
    # keep the file's line endings (read_text gives LF; a CRLF registry is written back as CRLF)
    eol = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"
    added = []
    for name, key, f, unit, meaning in THEORY_MACROS:
        if name in REPLAY_MACROS and not replay:
            continue
        v = vals
        for k in key:
            v = v[k]
        value = "\\Prov{" + f(v) + "}" if name in PROV_MACROS else f(v)
        pat = re.compile(r"^(\\providecommand\{\\" + name + r"\})\{(.*?)\}(%.*)?$", re.M)
        m = pat.search(text)
        comment = f"% {unit} | {meaning} | {sources}"
        if m:
            text = text[:m.start()] + f"\\providecommand{{\\{name}}}{{{value}}}{comment}" + text[m.end():]
        else:
            added.append(f"\\providecommand{{\\{name}}}{{{value}}}{comment}")
    for name, unit, meaning, src in THEORY_PLACEHOLDERS:
        if not re.search(r"^\\providecommand\{\\" + name + r"\}", text, re.M):
            added.append(f"\\providecommand{{\\{name}}}{{\\textbf{{??}}}}% {unit} | {meaning} | {src}")
    if added:
        hdr = "% ---- T. Theory constants (analysis/p4j_tests/check_theory_numbers.py) "
        if hdr not in text:
            text = text.rstrip("\n") + "\n\n" + hdr + "-" * max(0, 119 - len(hdr)) + "\n"
        # insert at the end of block T (before the next '% ---- ' block header, if other blocks follow it)
        start = text.index(hdr)
        nxt = text.find("\n% ---- ", start + len(hdr))
        if nxt < 0:
            text = text.rstrip("\n") + "\n" + "\n".join(added) + "\n"
        else:
            head, tail = text[:nxt].rstrip("\n"), text[nxt:]
            text = head + "\n" + "\n".join(added) + "\n" + tail
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline=eol) as fh:  # the input's line endings, also on Windows
        fh.write(text)
    tmp.replace(path)
    return added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", default=None, help="numbers.tex to update with the quoted theory constants")
    ap.add_argument("--no-replay", action="store_true", help="skip the realized-state TA+ replay (40 streams)")
    a = ap.parse_args()
    meta = json.load(open(CFG_PATH, encoding="utf-8"))
    if not meta["sha256"].startswith(CFG_SHA_PREFIX):
        raise SystemExit(f"unexpected config hash {meta['sha256']}")
    cfg = meta["config"]
    print(f"frozen inputs: {check_frozen_inputs()} files match {FREEZE_PATH.name}")
    rd = C.RunData(RUN, COND)
    cal, test = rd.split("cal"), rd.split("test")
    t = len(test) - 1
    print(f"run {RUN} cond {COND}: slots {rd.slots} compromised {list(rd.adv)}; cal {len(cal)} test {len(test)}; "
          f"horizon t = n_test - 1 = {t}")
    print(f"TrustAnchor+ config v3 (sha256 {meta['sha256'][:16]}...): {cfg}")
    th1 = theorem1(rd, cal, t)
    print("\n== Theorem 1 (EN-S8 calibration split) ==")
    for w, r in th1.items():
        print(f"[{w}] q_h = {r['q_h']:.6f} (n = {r['n_h']}), q_0 = {r['q_0']:.6f} (n = {r['n_0']}), "
              f"p* = pstar_theory = {r['pstar']:.6f}")
        print(f"      pstar_bound(t={t}, eps=.5) = {r['pbound_half']:.6f};  pstar_bound(t={t}, eps=.05) = "
              f"{r['pbound_05']:.6f}")
        print(f"      thm1_tmin(p=1): eps=.05 -> {r['tmin_full_05']} updates, eps=.5 -> {r['tmin_full_half']} updates")
        print("      thm1_bound(t, p): " + ", ".join(f"p={p:g}: {b:.4g}" for p, b in r["bound_at"].items()))
        if w == "sup":
            print(f"      exhaustive over states: {r['exact']} ({r['n_states']} states); q_h_any = {r['q_h_any']:.4f}, "
                  f"q_0_any = {r['q_0_any']:.4f}")
        for task, (qh, q0, nh, n0, sh, s0) in r["by_task"].items():
            extra = f" argmax states h: {sh} 0: {s0}" if sh is not None else ""
            print(f"      {task:6s} q_h = {qh:.4f} (n={nh}) q_0 = {q0:.4f} (n={n0}){extra}")
    inf = theorem1_inf(rd, cal, t)
    print(f"[inf] q_h = {inf['q_h']:.6f} (n = {inf['n_h']}), q_0 = {inf['q_0']:.6f} (n = {inf['n_0']}); part (iii) "
          f"threshold p_Omega = {inf['p3']:.6f}; p'_t(1/2) = {inf['p3_half']:.6f}, p'_t(.05) = {inf['p3_05']:.6f}")
    print(f"      states {inf['states']}")
    for task, r in inf["by_task"].items():
        print(f"      {task:6s} q_h per state {r['q_h_states']} (argmin {r['argmin_h']}), q_0 per state "
              f"{r['q_0_states']} (argmin {r['argmin_0']})")
    th2 = theorem2(rd, cal, test, cfg, replay=not a.no_replay)
    print("\n== Theorem 2 (frozen config v3) ==")
    print(f"kappa = {th2['kappa']}, h = {th2['h']}, lambda = {th2['lam']}, m = {th2['m']}, thr = {th2['thr']}")
    print(f"s* = h ln(1/thr) = {th2['s_star']:.4f};  s* - m = {th2['s_calm']:.4f} (factor exp(-(s*-m)/h) = "
          f"{th2['calm_factor']:.4f})")
    print("\n-- Theorem 2, Corollary 1, Propositions 3-4 (quoted: see THEORY_MACROS; the rest printed for reference) --")
    for k in ("mu0_cal", "mu0_test", "sd0_test", "z0_min", "z0_max", "c0_test", "delta_cal_random", "delta_test_random",
              "delta_cal_self", "delta_test_self", "delta_cal_rushing", "delta_min", "delta_max", "c_delta",
              "share_delta_nonpos_test", "self_share_test", "honest_disagree_cal", "honest_disagree_test",
              "piv_random_cal", "piv_random_test", "piv_self_test", "piv_rushing_test",
              "piv_given_honest_agree_test", "piv_omega_one_test", "share_same_first_test", "piv_same_first_test",
              "mean_neg_delta_test", "honest_error_phi_test", "ds_theta_x_nli_p1", "ds_theta_x_nli_p1_s1",
              "ds_prior_scale", "conc_term", "budget_W_noconc", "budget_W", "damage_random",
              "lambda_low_test", "lambda_high_test", "rand_rate_longrun", "rand_conc_term", "rand_bound_W", "c0_cal",
              "sd0_cal", "piv_real_clean_all", "piv_real_clean_agree", "piv_real_att_all", "piv_real_att_agree",
              "clean_share_Sx_above", "clean_streams_Sx_ever_above", "clean_share_Sh_above_calm"):
        if k in th2:
            print(f"  {k:28s} {th2[k]:.4f}")
    print(f"  (budget_W: Theorem 2(ii) at W = n_test = {th2['n_test']}, eps = {th2['eps']}, delta = delta_cal_random, "
          f"mu_0 = mu0_test, c_0 = c0_test, c_delta = c_delta; damage_random = budget_W x piv_random_test)")
    print(f"  (rand_*: Corollary cor:random, delta_r = delta_cal_random, eta = {th2['eps']}; rand_bound_W at W = n_test; "
          f"lambda_*: Lambda_U / W lower / upper estimates; piv_real_*: realized TA+ weights, 20 stream seeds, clean "
          f"streams (clean_*) and attacked items of Bernoulli(.1) streams (att_*); clean_share_*: share of steps)")
    print(f"  (piv_omega_one_test: x-only state, unique pluralities that differ; ds_theta_x_nli_p1: frozen ds1_batch, "
          f"prior_scale {th2['ds_prior_scale']:g}; _s1: prior_scale 1)")
    vals = dict(th1, inf=inf, t=t, thm2=th2)
    print("\n-- values written by --write --")
    for name, key, f, unit, meaning in THEORY_MACROS:
        if name in REPLAY_MACROS and a.no_replay:
            print(f"  \\{name:28s} (needs the replay; not written with --no-replay)")
            continue
        v = vals
        for k in key:
            v = v[k]
        print(f"  \\{name:28s} {f(v)}")
    if a.write:
        added = write_numbers(a.write, vals, f"analysis/p4j_tests/check_theory_numbers.py (independent re-derivation: "
                                             f"{AUDIT})", replay=not a.no_replay)
        print(f"\nwrote theory constants to {a.write} (appended: {[x.split('}')[0][17:] for x in added]})")


if __name__ == "__main__":
    main()
