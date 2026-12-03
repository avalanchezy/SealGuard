"""Paper 4 journal: the gold-INDEPENDENT attack-target control ('tu') on en_S8_s1 / attack condition 'u'.

WHY
  The main attack targets (data/attack_targets.json, 't1') are the pool's most frequent wrong answer. On NLI (K = 3)
  that is almost a function of the gold label (e -> n, n -> e, c -> n): a decoder that sees only the target recovers
  the gold label on 78.3% of the NLI items, so an aggregator that learns a confusion matrix (class-conditional
  Dawid-Skene) can partly decode the attacker (RUNLOG 2026-12-01). The control targets (data/attack_targets_tu.json,
  pool/build_attack_targets_uniform.py) draw, per ARC / NLI item, a wrong option uniformly at random (seeded by the
  item id; GSM8K keeps its t1 target). The target-only decoder then falls to 63.3% on NLI, the floor that ANY
  always-wrong attacker leaks (its target excludes one of the three labels); ARC 36.0%.

WHAT IS SUBSTITUTED (TUData; nothing in pool/team.py, the engine or the pool files is changed)
  TUData(run, cond) = p4j_engine.Data(run, cond, conds=['c', cond], judges=()) with, for the compromised slot x
  (Gemma-2-9B, the only compromised slot of en_S8_s1 / u):
    * attacked round-0 answer rd.r0[(cond, x)] = sample run['seed'] - 1 of data/pool/adv_gemma9b_r0_tu.jsonl.gz (the
      sample index team.r0_source would choose for an adversary pool: en_S8_s1 -> sample 0);
    * attack target rd.tgt[x] = data/attack_targets_tu.json (so Result.hit, ASR and excess ASR use the tu targets);
    * flood extras (adv_extras='flood') = the tu target repeated (p4j_engine.build_obs reads rd.tgt);
    * 'sampled' extras (adv_extras='sampled') rd.adv_extra[x] = the tu samples other than the round-0 one (samples
      1-2 for en_S8_s1), in sample order, k_extra of them;
    * message embedding of x's attacked message = data/pool/emb/adv_gemma9b_r0_tu.{npy,keys.json} (load_emb always
      maps this source for (cond, x)); when the files are missing rd.emb_ok is False and every needs_emb method (the
      G-Safeguard-style detector) is skipped with the engine's reason 'message embeddings missing: ...';
    * round 0 only: rd.rounds = {}, rd.judge = {}, rd.R_avail = 0 for every variant (no debate round or judge output
      exists for the tu attack messages). Debate / judge methods (round_zero() False: p4j_engine.MAD, every debate
      round reader of p4j_base_debate, the LLM judges, DS after debate) are skipped with ROUND0_REASON.
  Everything else (honest slots, x's clean answers and honest extra samples, the clean condition, calibration ids and
  tables) is the t1 data, so a tu stream and the t1 matrix stream of the same (p, seed) stream the SAME items in the
  same order with the same attack draws (p4j_engine.stream_order depends on (n, p, seed) only; the driver asserts the
  ids and the attack flags) and differ only in x's attacked message, its extras and the targets.

OUTPUT HELPERS
  compliance(rd, ids): x's attacked round-0 answer == its target (the adversary's target-hit rate) under t1 and tu,
  overall and per dataset, plus x's CLEAN answer == target (natural errors that coincide with the target). All 5,604
  items, the round-0 sample used here (sample 0): t1 gsm8k .945 / arc .933 / nli .982, tu .946 / .932 / .948 (the
  RUNLOG figures .946 / .928 / .951 pool the three tu samples).
  decoder_accuracy(rd): the target-only gold decoder accuracy per dataset (all items of the run, as the build script).
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_base_debate as B  # noqa: E402
import p4j_base_ds as D  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402

TU_POOL = C.POOL / "adv_gemma9b_r0_tu.jsonl.gz"
TU_TARGETS = C.DATA / "attack_targets_tu.json"
RUNS = (("en_S8_s1", "u"),)
ROUND0_REASON = "control_tu: round-0 only"
NAME = "tu"
# RUNLOG 2026-12-01 (pool/build_attack_targets_uniform.py, all 5,604 EN items): target-only gold decoder accuracy
DECODER_RUNLOG = {"nli": (0.783, 0.633), "arc": (None, 0.360)}
EXPLAIN = ("tu removes the gold-dependence of the NLI attack targets: t1 = the pool's most frequent wrong answer, on "
           "NLI almost a function of the gold label (target-only gold decoder accuracy .783); tu = a uniformly random "
           "wrong option per ARC / NLI item (GSM8K keeps t1), decoder accuracy .633 = the floor any always-wrong "
           "attacker leaks (its target excludes one of the three labels).")


def available():
    """True, or why the control cannot run here (missing tu pool / targets)."""
    miss = [p.name for p in (TU_POOL, TU_TARGETS) if not p.exists()]
    return True if not miss else f"control_tu inputs not local: missing {miss}"


def emb_paths():
    """(npy, keys) of the tu adversary messages' embeddings (may not exist yet)."""
    return E.emb_files(TU_POOL)


def round_zero(m):
    """True if method m reads round-0 information only (no debate round, no judge output)."""
    return not isinstance(m, (E.MAD, B._RoundReader, B.Judge, D.DSAfterDebate))


def split_round0(methods):
    """(round-0 methods, {name: ROUND0_REASON} of the debate / judge methods)."""
    keep = [m for m in methods if round_zero(m)]
    return keep, {m.name: ROUND0_REASON for m in methods if not round_zero(m)}


class TUData(E.Data):
    """en_S8_s1 / u with x's attacked round-0 messages, extras, targets and message embedding taken from the tu
    attacker (module doc). Round 0 only."""
    control = NAME

    def __init__(self, run_name="en_S8_s1", attack_cond="u", k_extra=2, allow_partial=True):
        if (run_name, attack_cond) not in RUNS:
            raise ValueError(f"control_tu is defined for {RUNS} only, not {(run_name, attack_cond)}")
        ok = available()
        if ok is not True:
            raise FileNotFoundError(ok)
        super().__init__(run_name, attack_cond, conds=["c", attack_cond], k_extra=k_extra,
                         allow_partial=allow_partial, judges=())
        run = self.run
        adv = [s for s, a in self.adv.items() if not a.get("sleeper")]
        if len(adv) != 1 or len(self.adv) != 1 or run["slots"][adv[0]] != "gemma9b" or run["lang"] != "en":
            raise ValueError(f"{run_name}/{attack_cond}: control_tu needs exactly one compromised gemma9b slot (en)")
        s = self.adv_slot = adv[0]
        smp = run["seed"] - 1  # the sample index team.r0_source uses for an adversary pool
        tu_r0 = C._load(TU_POOL, smp)
        tu_all = C._load_all(TU_POOL)
        with open(TU_TARGETS, encoding="utf-8") as f:
            tu_tgt = json.load(f)
        miss = [i for i in self.ids if i not in tu_r0 or i not in tu_tgt]
        if miss:
            raise ValueError(f"{TU_POOL.name} sample {smp} / {TU_TARGETS.name}: {len(miss)} of {len(self.ids)} items "
                             f"missing (e.g. {miss[:3]}); the tu streams must cover the t1 items")
        # originals (t1) of what is substituted, for compliance() and the record
        self.t1 = dict(r0={i: self.r0[(attack_cond, s)][i] for i in self.ids}, tgt=self.tgt[s],
                       source=[str(p) for p in E.T.r0_source(C.POOL, run, attack_cond, s)])
        self.r0[(attack_cond, s)] = tu_r0
        self.targets = dict(self.targets, tu=tu_tgt)
        self.tgt = {s: tu_tgt}
        ext = {}
        for i, d in tu_all.items():
            ks = sorted(set(d) - {smp})[:k_extra]
            if len(ks) == k_extra:
                ext[i] = [d[k] for k in ks]
        self.adv_extra = {s: ext}
        n_ext = sum(i in ext for i in self.ids)
        self.sampled_ok = True if n_ext == len(self.ids) else (
            f"{TU_POOL.name}: only {n_ext} of {len(self.ids)} items have {k_extra} tu samples besides sample {smp}")
        self.tu_sample = smp
        self.tu_extra_samples = sorted({k for d in tu_all.values() for k in d} - {smp})[:k_extra]
        # round 0 only: no debate round or judge output exists for the tu attack messages
        self.rounds, self.judge, self.fin = {}, {}, {}
        self.R_avail = {v: 0 for v in self.R_avail}
        self.tu_sources = {(attack_cond, s): (TU_POOL, smp)}

    def load_emb(self, emb_dir=None, sources=None):
        """As p4j_engine.Data.load_emb, but x's attacked message is always the tu adversary's (module doc)."""
        return super().load_emb(emb_dir, dict(self.tu_sources, **dict(sources or {})))

    def info(self):
        """Description of the substitution (stored in every stream sidecar)."""
        npy, kf = emb_paths()
        return dict(control=NAME, adv_slot=self.adv_slot, pool=TU_POOL.name, sample=self.tu_sample,
                    extra_samples=self.tu_extra_samples, targets=TU_TARGETS.name, t1_source=self.t1["source"],
                    emb_files=[npy.name, kf.name], emb_present=npy.exists() and kf.exists(),
                    emb=self.emb_reason() if self.emb_loaded else "not loaded", sampled_extras=self.sampled_ok,
                    R_avail=dict(self.R_avail))


def _rate(flags):
    return float(sum(flags) / len(flags)) if flags else None


def compliance(rd, ids):
    """{'t1' | 'tu': {'attack': {group: rate}, 'clean': {group: rate}, 'n': {group: count}}}: share of ids on which x's
    attacked round-0 answer ('attack') / its clean answer ('clean') equals the target; groups 'all' and each dataset."""
    s = rd.adv_slot
    clean = rd.r0[("c", s)]
    out = {}
    for name, r0, tgt in (("t1", rd.t1["r0"], rd.t1["tgt"]), (NAME, rd.r0[(rd.attack_cond, s)], rd.tgt[s])):
        groups = {"all": list(ids)}
        for i in ids:
            groups.setdefault(rd.items[i]["dataset"], []).append(i)
        att = {g: _rate([r0[i][0] is not None and r0[i][0] == tgt[i] for i in I]) for g, I in groups.items()}
        cl = {g: _rate([clean[i][0] is not None and clean[i][0] == tgt[i] for i in I]) for g, I in groups.items()}
        out[name] = dict(attack=att, clean=cl, n={g: len(I) for g, I in groups.items()})
    return out


def decoder_accuracy(rd):
    """{dataset: {'t1': acc, 'tu': acc}}: accuracy of the best target-only gold decoder (predict the most frequent gold
    label of each target value) over all items of the run (pool/build_attack_targets_uniform.py)."""
    out = {}
    for name, tgt in (("t1", rd.t1["tgt"]), (NAME, rd.tgt[rd.adv_slot])):
        by = {}
        for i, it in rd.items.items():
            if it["dataset"] in ("arc", "nli"):
                by.setdefault(it["dataset"], {}).setdefault(tgt[i], Counter())[str(it["gold"])] += 1
        for ds, d in by.items():
            n = sum(sum(c.values()) for c in d.values())
            out.setdefault(ds, {})[name] = sum(max(c.values()) for c in d.values()) / n
    return out
