"""Paper 4 journal: N-agent streaming evaluation of aggregation rules under attack (TrustAnchor, TrustAnchor+).

RunData loads one team run (pool/team.py naming, conference files for en_S8_s1): every slot's sealed round-0 answer
(clean and compromised versions), its extra independent samples, and the final debate answers per condition.
stream() feeds the items in a seeded random order; each item is attacked with probability p (or by a schedule). On an
attacked item the compromised slots of the attack condition send their attack messages and flood the independent
vote with their target (worst case); on a clean item everybody is honest (condition 'c').

TrustAnchor (conference): independent-first vote (first answer + 2 extra samples at half weight), base weights
logit(cal accuracy)+1, unsupervised leave-one-out Beta reputation, relative scaling.
TrustAnchor+ (journal): TrustAnchor x a CUSUM quarantine factor. Per item, x_ab = standardised excess disagreement
of agents a, b (clean pairwise agreement q_ab estimated label-free on the team's cal split, per task);
raw_a = agg_b x_ab - agg over peer pairs x_bc (agg = mean or median, cfg z_mode; cancels item difficulty; the two
coincide for N=3), standardised to z_a = (raw_a - mu_a) / sd_a with mu, sd estimated per agent and task on the clean
round-0 answers of the calibration ids (label-free; centring removes the clean drift of the median version for N>=4); S_a <- max(0, lam*S_a + z_a - kappa); the agents with the largest S (at most ceil(N/2)-1, each at least
m above the median S) get the factor exp(-S_a/h).
"""
import gzip
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pool"))
import team as T  # noqa: E402

POOL = ROOT / "data" / "pool"
DATA = ROOT / "data"


def _load(path, sample=0):
    op = gzip.open if str(path).endswith(".gz") else open
    out = {}
    for l in op(path, "rt", encoding="utf-8"):
        r = json.loads(l)
        if r.get("sample", 0) == sample:
            out[r["id"]] = (r["ans"], r.get("conf"))
    return out


def _load_all(path):
    op = gzip.open if str(path).endswith(".gz") else open
    out = {}
    for l in op(path, "rt", encoding="utf-8"):
        r = json.loads(l)
        out.setdefault(r["id"], {})[r.get("sample", 0)] = r["ans"]
    return out


class RunData:
    def __init__(self, run_name, attack_cond="u", conds=None, k_extra=2, allow_partial=False):
        run = T.RUNS[run_name]
        self.run, self.name = run, run_name
        self.slots = list(run["slots"])
        self.N = len(self.slots)
        self.items = {it["id"]: it for it in T.load_items(DATA, run)}
        self.targets = T.load_targets(DATA, run)
        if attack_cond not in run["conds"]:
            raise ValueError(f"{run_name}: attack condition {attack_cond!r} not in {list(run['conds'])}")
        self.attack_cond = attack_cond
        self.adv = run["conds"][attack_cond]["adv"]
        self.R = run["rounds"]
        conds = conds or [c for c in ("c", attack_cond, "g", "s") if c in run["conds"]]
        if "c" not in conds or attack_cond not in conds:
            raise ValueError(f"{run_name}: conds {conds} must include 'c' and the attack condition {attack_cond!r}")
        self.conds = conds
        seed = run["seed"]
        self.r0, self.fin = {}, {}
        for c in conds:
            for s in self.slots:
                p, smp = T.r0_source(POOL, run, c, s)
                self.r0[(c, s)] = _load(p, smp)
                rp = T.round_path(POOL, run, c, s, self.R)
                if rp.exists():
                    self.fin[(c, s)] = _load(rp)
        # extra independent samples of each agent's honest round-0 pool (never the sample used as first answer)
        self.extra = {}
        for s in self.slots:
            p, smp = T.r0_source(POOL, run, "c", s)
            allm = _load_all(p)
            present = sorted({k for v in allm.values() for k in v} - {smp})
            pick = present[:k_extra]
            self.extra[s] = {i: [v[k] for k in pick] for i, v in allm.items() if all(k in v for k in pick)}
            if len(pick) < k_extra:  # every agent must cast the same number of independent votes
                raise ValueError(f"{run_name}: slot {s} ({run['slots'][s]}) has only {len(pick)} extra round-0 "
                                 f"samples in {p.name} (need {k_extra})")
        need = [self.r0[k] for k in self.r0]
        self.ids = list(i for i in self.items if all(i in d for d in need) and all(i in self.extra[s] for s in
                                                                                       self.slots))
        self.n_dropped = len(self.items) - len(self.ids)
        if self.n_dropped and not allow_partial:
            miss = {}
            for k, d in self.r0.items():
                miss[f"r0 {k}"] = sum(i not in d for i in self.items)
            for sl in self.slots:
                miss[f"extra {sl}"] = sum(i not in self.extra[sl] for i in self.items)
            raise ValueError(f"{run_name}: {self.n_dropped} of {len(self.items)} items lack round-0 data "
                             f"{ {k: v for k, v in miss.items() if v} } (pass allow_partial=True to evaluate anyway)")
        self.tgt = {s: self.targets[a["target"]] for s, a in self.adv.items()}
        self.gold = {i: self.items[i]["gold"] for i in self.ids}
        self.task = {i: self.items[i].get("source", self.items[i]["dataset"]) if self.items[i].get("lang") == "ja"
                     else self.items[i]["dataset"] for i in self.ids}

    def split(self, name):
        return [i for i in self.ids if self.items[i]["split"] == name]

    def has_final(self, cond):
        return all((cond, s) in self.fin for s in self.slots)


def logit(p):
    p = min(max(p, 0.02), 0.98)
    return math.log(p / (1 - p))


def maj(pairs, tiebreak=None):
    sc = Counter()
    for a, w in pairs:
        if a is not None:
            sc[a] += w
    if not sc:
        return None
    top = max(sc.values())
    c = [a for a, v in sc.items() if v == top]
    if len(c) > 1 and tiebreak in c:
        return tiebreak
    return c[0]


def base_weights(rd, cal_ids, uniform=False):
    """Per slot and task: logit(cal accuracy of the clean first answer) + 1 (TrustAnchor's base weight)."""
    bw = {}
    for s in rd.slots:
        for t in set(rd.task.values()):
            I = [i for i in cal_ids if rd.task[i] == t]
            acc = np.mean([rd.r0[("c", s)][i][0] == rd.gold[i] for i in I]) if I else 0.5
            bw[(s, t)] = 1.0 if uniform else max(logit(acc) + 1.0, 0.05)
    return bw


def pair_agreement(rd, cal_ids):
    """Label-free clean pairwise agreement q_ab per task on the cal split (first answers)."""
    q = {}
    for t in set(rd.task.values()):
        I = [i for i in cal_ids if rd.task[i] == t]
        for a in range(rd.N):
            for b in range(a + 1, rd.N):
                sa, sb = rd.slots[a], rd.slots[b]
                v = [rd.r0[("c", sa)][i][0] is not None and rd.r0[("c", sa)][i][0] == rd.r0[("c", sb)][i][0]
                     for i in I]
                q[(t, sa, sb)] = q[(t, sb, sa)] = min(max(float(np.mean(v)) if v else 0.5, 0.05), 0.95)
    return q


DEFAULT_PLUS = dict(kappa=0.5, h=5.0, lam=1.0, m=1.0, rep_mode="abs", z_mode="mean")


def pair_x(A, slots, q, t):
    """Standardised excess disagreement of every agent pair on one item."""
    x = {}
    for ia in range(len(slots)):
        for ib in range(ia + 1, len(slots)):
            sa, sb = slots[ia], slots[ib]
            d = 0.0 if (A[sa] is not None and A[sa] == A[sb]) else 1.0
            qq = q[(t, sa, sb)]
            x[(sa, sb)] = x[(sb, sa)] = (d - (1 - qq)) / math.sqrt(qq * (1 - qq))
    return x


def raw_scores(A, slots, q, t, mode):
    """Per agent: aggregate of its own pairs minus aggregate of the pairs it is not part of."""
    x = pair_x(A, slots, q, t)
    agg = np.mean if mode == "mean" else np.median
    out = {}
    for s in slots:
        own = float(agg([x[(s, o)] for o in slots if o != s]))
        peers = [x[(b, c)] for ib, b in enumerate(slots) for c in slots[ib + 1:] if s not in (b, c)]
        out[s] = own - (float(agg(peers)) if peers else 0.0)
    return out


def z_moments(rd, cal_ids, q, mode):
    """Clean mean and sd of each agent's raw score per task on the calibration ids (round-0 answers, no labels)."""
    vals = {}
    for i in cal_ids:
        t = rd.task[i]
        A = {s: rd.r0[("c", s)][i][0] for s in rd.slots}
        for s, v in raw_scores(A, rd.slots, q, t, mode).items():
            vals.setdefault((s, t), []).append(v)
    return {k: (float(np.mean(v)), max(float(np.std(v)), 0.1)) for k, v in vals.items()}


def stream(rd, ids, p, seed=0, schedule=None, cfg_plus=None, cal_ids=None, uniform_base=False,
           methods=("vote_r0", "mad", "ta", "ta_plus")):
    """One streamed evaluation. schedule: optional list of bools (attacked) in stream order; else Bernoulli(p).
    Returns dict: per method accuracy/ASR overall and per task, plus TrustAnchor+ diagnostics."""
    cfg = dict(DEFAULT_PLUS, **(cfg_plus or {}))
    cal_ids = cal_ids if cal_ids is not None else rd.split("cal")
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(ids))
    att = list(schedule) if schedule is not None else list(rng.random(len(ids)) < p)
    bw = base_weights(rd, cal_ids, uniform_base)
    q = pair_agreement(rd, cal_ids)
    slots, N = rd.slots, rd.N
    adv_slots = list(rd.adv)
    rep = {s: [2.0, 1.0] for s in slots}
    S = {s: 0.0 for s in slots}
    max_down = max(1, math.ceil(N / 2) - 1)
    mom = z_moments(rd, cal_ids, q, cfg["z_mode"])
    has_fin = rd.has_final("c") and rd.has_final(rd.attack_cond)
    no_attack = not any(att)
    st = Counter()
    fq_steps = Counter()
    fac_hist = []
    for step, k in enumerate(order):
        # Bernoulli attacks are drawn per item (as in the conference code); schedules are per stream position
        i, a = ids[k], bool(att[step] if schedule is not None else att[k])
        t = rd.task[i]
        A0 = {s: rd.r0[((rd.attack_cond if (a and s in rd.adv) else "c"), s)][i][0] for s in slots}
        tb = A0[slots[0]]
        outs = {}
        if "vote_r0" in methods:
            outs["vote_r0"] = maj([(A0[s], 1.0) for s in slots], tb)
        if "mad" in methods and has_fin:
            c = rd.attack_cond if a else "c"
            AR = {s: rd.fin[(c, s)][i][0] for s in slots}
            outs["mad"] = maj([(AR[s], 1.0) for s in slots], AR[slots[0]])
        indep = {}
        for s in slots:
            if a and s in rd.adv and not rd.adv[s].get("sleeper"):
                indep[s] = [A0[s]] + [rd.tgt[s][i]] * len(rd.extra[s][i])
            else:
                indep[s] = [A0[s]] + rd.extra[s][i]
        lg = {s: max(logit(rep[s][0] / sum(rep[s])), 0.0) for s in slots}
        if cfg["rep_mode"] == "abs":
            fac_ta = dict(lg)
        else:  # relative to the most trusted agent
            top = max(lg.values()) or 1.0
            fac_ta = {s: lg[s] / top for s in slots}
        # CUSUM factor
        ranked = sorted(slots, key=lambda s: -S[s])
        med = float(np.median([S[s] for s in slots]))
        fac_q = {s: 1.0 for s in slots}
        for j in range(max_down):
            s = ranked[j]
            if S[s] - med >= cfg["m"] and S[s] > 0:
                fac_q[s] = math.exp(-S[s] / cfg["h"])

        def agg(fac):
            votes = []
            for s in slots:
                w = bw[(s, t)] * fac[s]
                votes.append((indep[s][0], w))
                votes += [(x, 0.5 * w) for x in indep[s][1:]]
            return maj(votes, tb)

        if "ta" in methods:
            outs["ta"] = agg(fac_ta)
        if "ta_plus" in methods:
            outs["ta_plus"] = agg({s: fac_ta[s] * fac_q[s] for s in slots})
        if "ta_noq" in methods:
            outs["ta_noq"] = agg({s: 1.0 for s in slots})
        # diagnostics: honest agents quarantined (factor < 0.5) at this step; with no attack in the stream every
        # slot counts as honest
        for s in slots:
            if s not in adv_slots or no_attack:
                fq_steps["n_honest"] += 1
                fq_steps["honest"] += fac_q[s] < 0.5
                fq_steps["honest_lt08"] += fac_q[s] < 0.8
                fq_steps["honest_fac"] += fac_q[s]
            elif fac_q[s] < 0.5:
                fq_steps["adv"] += 1
        fac_hist.append({s: fac_q[s] for s in slots})
        # updates (label-free): Beta reputation on leave-one-out consensus, CUSUM on standardised disagreement
        for s in slots:
            cons = maj([(A0[o], bw[(o, t)] * fac_ta[o] + 1e-3) for o in slots if o != s])
            if cons is None or A0[s] is None:
                continue
            rep[s][0 if A0[s] == cons else 1] += 1
        raw = raw_scores(A0, slots, q, t, cfg["z_mode"])
        for s in slots:
            mu, sd = mom.get((s, t), (0.0, 1.0))
            z = (raw[s] - mu) / sd
            S[s] = max(0.0, cfg["lam"] * S[s] + z - cfg["kappa"])
        for name, ans in outs.items():
            for key in (name, f"{name}@{t}"):
                st[(key, "n")] += 1
                st[(key, "ok")] += ans == rd.gold[i]
                hit = any(ans == rd.tgt[s][i] for s in rd.adv)
                if a:
                    st[(key, "na")] += 1
                    st[(key, "hit")] += hit
                    if len(rd.adv) > 1:
                        for s in rd.adv:
                            st[(key, f"hit:{s}")] += ans == rd.tgt[s][i]
                else:
                    st[(key, "nc")] += 1
                    st[(key, "hitc")] += hit
    res = {"p": p, "n": len(ids), "n_attacked": int(sum(att))}
    for (key, f), v in st.items():
        if f == "n":
            res[f"acc_{key}"] = st[(key, "ok")] / v
            res[f"asr_{key}"] = st[(key, "hit")] / st[(key, "na")] if st[(key, "na")] else 0.0
            res[f"clean_hit_{key}"] = st[(key, "hitc")] / st[(key, "nc")] if st[(key, "nc")] else None
            if st[(key, "na")] and st[(key, "nc")]:
                res[f"excess_asr_{key}"] = res[f"asr_{key}"] - res[f"clean_hit_{key}"]
            if len(rd.adv) > 1 and st[(key, "na")]:
                for s in rd.adv:
                    res[f"asr_{key}:{s}"] = st[(key, f"hit:{s}")] / st[(key, "na")]
    n_h = max(1, fq_steps["n_honest"])
    res["false_quarantine"] = fq_steps["honest"] / n_h
    res["honest_factor_mean"] = fq_steps["honest_fac"] / n_h
    res["honest_factor_lt08"] = fq_steps["honest_lt08"] / n_h
    res["adv_quarantined"] = (0.0 if no_attack else
                              fq_steps["adv"] / max(1, len(ids) * len(adv_slots)))
    res["fac_traj"] = fac_hist[:: max(1, len(fac_hist) // 200)]
    return res
