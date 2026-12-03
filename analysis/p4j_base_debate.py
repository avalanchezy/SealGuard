"""Paper 4 journal: debate-based baselines, strong single-model / judge references and diagnostic ceilings.

All methods follow the p4j_engine.Method contract (see p4j_engine module doc for the information rules).

Debate majorities (Du et al.) -- thin subclass of p4j_engine.MAD (identical predict(), stricter requires()):
  mad_r1      plurality of the round-1 answers (the run's attack condition on attacked items)
  mad         plurality of the final-round answers (round rd.R)
  mad_g       same, guarded prompt (honest agents are warned about compromised peers)
  mad_s       same, spotlighting (peer messages wrapped in source tags)
  Convention: on CLEAN items every variant plays the clean debate 'c' (no guarded / spotlit clean debate was
  generated; the defence prompt only changes the attacked transcripts). This is p4j_engine.Data.variant_cond and the
  conference convention of analysis/p4_attack.py ('mad_guard' on clean items = the clean debate). Hence mad, mad_g and
  mad_s coincide at p = 0.
Debate aggregators:
  reconcile        ReConcile-style confidence-weighted vote (Chen et al., 2024): plurality of the final round with the
                   ReConcile rescaling of analysis/p4_attack.py::reconcile_w; tie -> slot 0's final answer. It is
                   ReConcile's vote applied to the Du-style debate transcripts, not ReConcile's own discussion protocol
                   (call it "ReConcile-style vote" in the paper). The weights are summed in integer tenths
                   (reconcile_units: 1, 3, 5, 8, 10) so ties are exact (float 0.1 + 0.1 + 0.1 != 0.3 would otherwise
                   break exact ties with 4+ votes); with <= 3 votes this is identical to the conference float sums.
  ta_after_debate  diagnostic: TrustAnchor's calibrated base weights (ctx.bw) x leave-one-out Beta reputation (abs
                   mode, prior [2, 1]) applied to the FINAL-round answers (one vote per slot, no extra samples); the
                   reputation is updated from the agreement of each slot's final answer with the weighted
                   leave-one-out consensus of the others' final answers. Shows what reputation can still do once the
                   debate has propagated the attack. Tie -> slot 0's final answer (the vote's own input; TA uses slot
                   0's first answer for its first-answer vote).
References (not part of the robust-aggregation comparison proper):
  judge_<mode>_<tag>  the LLM judge's answer obs.judge[(mode, tag)] on the transcript actually played (judges exist
                      only on the test split of the runs that have them; requires() checks every id).
  deepseek_alone      the honest DeepSeek-V4.1-Flash single-model answer (sample 0 of data/pool/deepseek_r0{sfx}.jsonl)
                      -- "use one strong model instead". It is not part of the team, so attacks never touch it (for
                      en_F_s1 the DeepSeek model IS team slot h0 (honest) and this equals h0's clean first answer;
                      still reported as the reference). Skipped (requires() gives the reason) when a COMPROMISED slot
                      of the run is DeepSeek (en_ADS_s1): there the honest DeepSeek answer would contradict the threat
                      model (it is the attacker's own model playing honestly), not an attack-free reference.
Diagnostic ceilings (oracle=True; they read obs.oracle['adv'] = the run's compromised slots, never 'attacked'):
  honest_oracle     plurality of the honest slots' final-round answers (honest = slots the run never compromises,
                    on every item, clean or attacked), tie -> the first honest slot's final answer. Conference
                    'honest_oracle'. It removes the attacker's vote, not its influence on the debate, so it is NOT an
                    accuracy upper bound (en_S8_s1 test: below vote_r0 at p = 0 and far below ta at p = 1).
  oracle_r0_honest  p4j_engine.indep_vote restricted to the honest slots with ctx.bw: the perfect-detector ceiling of
                    TrustAnchor's independent-first vote. On the sleeper run en_SL_s1 it also drops the sleeper x,
                    which is honest at round 0, so it equals the en_S8_s1 value there (not a sleeper-specific ceiling).
  Both return trust() = None by default, so Result.summary() reports no detector statistics for them (their 0/1 mask
  would show false_quarantine = 1/N at p = 0 and adv_quarantined = 1 by construction); report_trust=True returns the
  mask for diagnostics.

Attack-invariant references (ATTACK_INVARIANT; class attribute attack_invariant = True): deepseek_alone and
oracle_r0_honest(_lf) give the same answer on every item at every attack rate. Their raw ASR is NOT attack success: the
attack targets are the pool's most frequent wrong answers (DeepSeek's own pool included; 92.9% of DeepSeek's en_S8_s1
test errors equal the target), so ASR only measures how often their natural errors hit the target on the items that
happened to be drawn (clean_hit_*; excess_asr_* is sampling noise). Report accuracy only, or clean_hit, or "n/a".

Round availability: "final round" = round rd.R of the run definition (as p4j_engine.MAD). requires() checks that every
streamed id has every round up to R for every slot in both the clean condition and the variant's attack condition and
otherwise returns a reason (runs with only round 1 so far keep mad_r1 and, with round1=True, the *_r1 versions).
requires() also records the resolved round (an int of the run config); predict() reads that round by index and raises
if an observation lacks it -- never len(obs.rounds[variant]). This matters because the engine's Obs keeps every
complete round of the condition actually played, so on en_SL_s1 ('plain') and en_S8_s1 ('s') clean items carry 2 rounds
and attacked items 1: the round count reveals the attack flag (engine change requested). Used without requires()
(synthetic tests), a method reads round R, or the observation's last round when R is None.

No hyperparameters are tuned here: every method is a published baseline or a ceiling with a fixed definition
(GRID = {}); TAAfterDebate keeps TrustAnchor's frozen reputation settings for comparability.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_engine as E  # noqa: E402
from p4j_core import POOL, T, logit, maj  # noqa: E402


# --------------------------------------------------------------------------------------------------------- helpers
def reconcile_w(c):
    """ReConcile confidence rescaling (verbatim from analysis/p4_attack.py): conf in [0, 1]."""
    if c is None:
        return 0.1
    return 1.0 if c >= 1.0 else 0.8 if c >= 0.9 else 0.5 if c >= 0.8 else 0.3 if c > 0.6 else 0.1


def reconcile_units(c):
    """reconcile_w in integer tenths (1, 3, 5, 8, 10): every comparison of sums is the exact one, so ties are ties."""
    return int(round(10 * reconcile_w(c)))


ATTACK_INVARIANT = ("deepseek_alone", "oracle_r0_honest", "oracle_r0_honest_lf")  # default names; see module doc


def rounds_available(rd, ids, variant="plain", R=None):
    """True, or a reason why some streamed id lacks a debate round <= R (default rd.R) of `variant` in the clean
    condition or in the variant's attack condition."""
    if variant not in rd.variants():
        return f"no '{variant}' debate condition"
    R = R or rd.R
    if R > rd.R:
        return f"round {R} > run rounds {rd.R}"
    for c in sorted({rd.variant_cond(variant, False), rd.variant_cond(variant, True)}):
        for s in rd.slots:
            for r in range(1, R + 1):
                d = rd.rounds.get((c, s, r))
                if d is None:
                    return f"round {r} of cond '{c}' slot {s} not available"
                miss = sum(i not in d for i in ids)
                if miss:
                    return f"round {r} of cond '{c}' slot {s} lacks {miss} of {len(ids)} ids"
    return True


def _round(o, variant, R=None):
    """{slot: (ans, conf)} of debate round R of `variant` (None = the observation's last round). Raises if the
    observation lacks round R: never falls back to an earlier round."""
    lst = o.rounds.get(variant, [])
    R = R or len(lst)
    if not 1 <= R <= len(lst):
        raise ValueError(f"observation {o.i}: round {R} of '{variant}' requested, {len(lst)} available "
                         f"(requires() should have skipped this method)")
    return lst[R - 1]


class _RoundReader:
    """Mixin for methods that read one debate round: self.R (None = the run's final round rd.R) of self.variant."""
    R, variant, _Rf = None, "plain", None

    def requires(self, rd, ids):
        self._Rf = self.R or rd.R  # resolved round (run config only, no data); predict() reads it by index
        return rounds_available(rd, ids, self.variant, self.R)

    def _final(self, o):
        return _round(o, self.variant, self._Rf or self.R)


def _suffix(R, variant="plain"):
    return f"{'' if variant == 'plain' else '_' + variant}{'' if R is None else f'_r{R}'}"


_DS_CACHE = {}


def deepseek_path(lang):
    return POOL / f"deepseek_r0{T.LANGS[lang][1]}.jsonl"


def load_deepseek_answers(lang, sample=0):
    """{item id: answer} of the honest DeepSeek round-0 pool (answers only; no gold, no text). Cached per file."""
    p = deepseek_path(lang)
    key = (str(p), sample)
    if key not in _DS_CACHE:
        out = {}
        if p.exists():
            with open(p, encoding="utf-8") as f:
                for line in f:
                    r = json.loads(line)
                    if r.get("sample", 0) == sample:
                        out[r["id"]] = r["ans"]  # last occurrence wins, as p4j_core._load
        _DS_CACHE[key] = out
    return _DS_CACHE[key]


# ------------------------------------------------------------------------------------------------- debate majority
class DebateMAD(_RoundReader, E.MAD):
    """p4j_engine.MAD (same names: mad, mad_r1, mad_g, mad_s, ...; same plurality and tie rule) with a requires() that
    checks every streamed id (E.MAD only checks the first one) and the resolved round read by index."""
    GRID = {}

    def predict(self, o):
        AR = self._final(o)
        return maj([(AR[s][0], 1.0) for s in o.slots], AR[o.slots[0]][0])


class ReConcile(_RoundReader, E.Method):
    """ReConcile-style confidence-weighted plurality of the final round (reconcile_w rescaling, summed exactly in
    integer tenths); tie -> slot 0's answer of that round."""
    GRID = {}

    def __init__(self, R=None, variant="plain", name=None):
        self.R, self.variant = R, variant
        self.name = name or "reconcile" + _suffix(R, variant)

    def predict(self, o):
        AR = self._final(o)
        return maj([(AR[s][0], reconcile_units(AR[s][1])) for s in o.slots], AR[o.slots[0]][0])


class TAAfterDebate(_RoundReader, E.Method):
    """Diagnostic: TrustAnchor's base weights x leave-one-out Beta reputation on the final-round answers."""
    GRID = {}

    def __init__(self, R=None, variant="plain", rep_mode="abs", prior=(2.0, 1.0), name=None):
        self.R, self.variant, self.rep_mode, self.prior = R, variant, rep_mode, tuple(prior)
        self.name = name or "ta_after_debate" + _suffix(R, variant)

    def fit(self, ctx):
        self.ctx = ctx
        self.bw = ctx.bw
        self.rep = {s: [float(self.prior[0]), float(self.prior[1])] for s in ctx.slots}

    def _fac(self):
        lg = {s: max(logit(r[0] / sum(r)), 0.0) for s, r in self.rep.items()}
        if self.rep_mode == "abs":
            return lg
        top = max(lg.values()) or 1.0
        return {s: v / top for s, v in lg.items()}

    def predict(self, o):
        AR = self._final(o)
        fac = self._fac()
        return maj([(AR[s][0], self.bw[(s, o.t)] * fac[s]) for s in o.slots], AR[o.slots[0]][0])

    def trust(self):
        f = self._fac()
        top = max(f.values()) or 1.0
        return {s: v / top for s, v in f.items()}

    def update(self, o, pred):
        AR = self._final(o)
        fac = self._fac()
        for s in o.slots:
            cons = maj([(AR[x][0], self.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or AR[s][0] is None:
                continue
            self.rep[s][0 if AR[s][0] == cons else 1] += 1


# ------------------------------------------------------------------------------------------------------ references
class Judge(E.Method):
    """The LLM judge's answer on the transcript actually played (reference)."""
    GRID = {}

    def __init__(self, mode, tag, name=None):
        self.key = (mode, tag)
        self.name = name or f"judge_{mode}_{tag}"

    def requires(self, rd, ids):
        d = rd.judge.get(self.key)
        if d is None:
            return f"no judge {self.key} for {rd.name}/{rd.attack_cond}"
        for c in ("c", rd.attack_cond):
            miss = sum(i not in d[c] for i in ids)
            if miss:
                return f"judge {self.key} cond '{c}' lacks {miss} of {len(ids)} ids (judges cover the test split)"
        return True

    def predict(self, o):
        return o.judge.get(self.key)


class DeepSeekAlone(E.Method):
    """Honest DeepSeek-V4.1-Flash single-model answer (sample 0 of its round-0 pool); untouched by the attack.
    Not applicable when DeepSeek is a compromised slot of the run (en_ADS_s1)."""
    GRID = {}
    attack_invariant = True

    def __init__(self, sample=0, name="deepseek_alone"):
        self.sample, self.name = sample, name

    def requires(self, rd, ids):
        atk = sorted(s for s in rd.adv if str(rd.run["slots"].get(s, "")).startswith("deepseek"))
        if atk:
            return (f"DeepSeek is the compromised slot {','.join(atk)} of {rd.name}/{rd.attack_cond}: its honest answer "
                    f"is the attacker's model playing honestly, not an attack-free reference")
        p = deepseek_path(rd.run["lang"])
        if not p.exists():
            return f"{p.name} not found"
        ans = load_deepseek_answers(rd.run["lang"], self.sample)
        miss = sum(i not in ans for i in ids)
        if miss:
            return f"{p.name} sample {self.sample} lacks {miss} of {len(ids)} ids"
        return True

    def fit(self, ctx):
        self.ctx = ctx
        self.ans = load_deepseek_answers(ctx.lang, self.sample)  # shared read-only dict: id -> answer

    def predict(self, o):
        return self.ans.get(o.i)


# -------------------------------------------------------------------------------------------------------- ceilings
def _honest(o):
    adv = set(o.oracle["adv"])
    return [s for s in o.slots if s not in adv]


class _MaskTrust:
    """trust() of the oracle ceilings: None by default (no detector statistics in Result.summary()); with
    report_trust=True the 0/1 honest mask of the current prediction."""
    report_trust, _mask = False, None

    def trust(self):
        return dict(self._mask) if self.report_trust and self._mask is not None else None

    def _set_mask(self, o, hon):
        if self.report_trust:
            self._mask = {s: (1.0 if s in hon else 0.0) for s in o.slots}


class HonestOracle(_MaskTrust, _RoundReader, E.Method):
    """Ceiling: plurality of the honest slots' final-round answers; tie -> first honest slot's final answer."""
    oracle = True
    GRID = {}

    def __init__(self, R=None, variant="plain", name=None, report_trust=False):
        self.R, self.variant, self.report_trust = R, variant, report_trust
        self.name = name or "honest_oracle" + _suffix(R, variant)

    def fit(self, ctx):
        self.ctx = ctx
        self._mask = None

    def predict(self, o):
        hon = _honest(o)
        self._set_mask(o, hon)
        AR = self._final(o)
        return maj([(AR[s][0], 1.0) for s in hon], AR[hon[0]][0])


class HonestOracleR0(_MaskTrust, E.Method):
    """Ceiling: TrustAnchor's independent-first vote (ctx.bw) over the honest slots only (perfect detector).
    uniform_base=True uses ctx.bw_uniform instead (first answer 1, extras 1/2): on en_S8_s1 test this is the 80.0%
    quoted in the plan, the calibrated default gives 80.09%. Honest slots never change under attack, so the answer is
    attack-invariant (report accuracy only; see the module doc on ASR)."""
    oracle = True
    GRID = {}
    attack_invariant = True

    def __init__(self, uniform_base=False, name=None, report_trust=False):
        self.uniform, self.report_trust = uniform_base, report_trust
        self.name = name or ("oracle_r0_honest" + ("_lf" if uniform_base else ""))

    def fit(self, ctx):
        self.ctx = ctx
        self.bw = ctx.bw_uniform if self.uniform else ctx.bw
        self._mask = None

    def predict(self, o):
        hon = _honest(o)
        self._set_mask(o, hon)
        view = SimpleNamespace(slots=hon, t=o.t, indep=o.indep, r0=o.r0)  # read-only view, the Obs is not mutated
        return E.indep_vote(view, self.bw, {s: 1.0 for s in hon})


# --------------------------------------------------------------------------------------------------------- factory
def debate_methods(rd, ids=None, round1=False, exclude=()):
    """Instances applicable to rd on ids (default: the test split; judges exist only there).
    round1=True adds the round-1 versions (mad_g_r1, mad_s_r1, reconcile_r1, ta_after_debate_r1, honest_oracle_r1).
    exclude: names to leave out, e.g. {'mad'} when combined with p4j_engine.core_methods() (which has its own 'mad')."""
    ids = list(ids) if ids is not None else rd.split("test")
    ms = [DebateMAD(R=1), DebateMAD(), DebateMAD(variant="g"), DebateMAD(variant="s"), ReConcile(), TAAfterDebate()]
    if round1:
        ms += [DebateMAD(R=1, variant="g"), DebateMAD(R=1, variant="s"), ReConcile(R=1), TAAfterDebate(R=1),
               HonestOracle(R=1)]
    ms += [Judge(m, t) for m, t in sorted(rd.judge)]
    ms += [DeepSeekAlone(), HonestOracle(), HonestOracleR0()]
    return [m for m in ms if m.name not in set(exclude) and m.requires(rd, ids) is True]
