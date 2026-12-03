"""Paper 4 journal: method-agnostic streaming engine for the full baseline comparison.

Data extends p4j_core.RunData with every debate round, the attackers' own extra adversarial round-0 samples and the
LLM-judge outputs. build_obs() turns one item into an observation (clean or attacked). run() streams the items in a
seeded random order through any number of Method objects in ONE pass, so every method sees the same attack draws and
comparisons are paired item by item, and keeps per-item records (Result) for the bootstrap.

Information rules (enforced by construction, checked by the tests):
- A Method sees only Obs objects (no gold label, no attack flag) and a Ctx whose tables are restricted to the
  calibration ids. Methods must not mutate an Obs (it is shared by all methods).
- Labels: Ctx.cal_gold only; every method gets the same calibration labels.
- oracle=True methods (diagnostic ceilings only) also get obs.oracle = {"attacked": bool, "adv": [slots]}.
- uses_cal_attacks=True methods (oracle-supervised detectors such as the G-Safeguard-style baseline) also get
  Ctx.cal_attack: attacked observations of the calibration ids with obs.oracle set. They are reported as
  oracle-supervised.

Attack draws: with a Bernoulli rate p the flags are drawn per item exactly as in p4j_core.stream (same rng calls), so
the ported methods reproduce p4j_core numbers bit for bit; a schedule (list of bools in stream order) or an Attacker
object (decides online, may inspect the attacked method) can replace them.

Message embeddings (strictly additive; nothing changes unless they are loaded):
- data/pool/emb/<stem>.npy (float16, (n_records, d), bge-m3 CLS, L2-normalised) + <stem>.keys.json ([[id, sample],
  ...] in the same row order = the pool file's record order), one pair per round-0 pool file (stem = file name
  without .jsonl / .jsonl.gz; pool/cluster/embed_msgs.py).
- Data.load_emb() (lazy, idempotent): for every (cond in rd.conds, slot) the source (path, sample) =
  team.r0_source(POOL, run, cond, slot) -- the file and sample rd.r0[(cond, slot)] was read from (the adversary file
  for a compromised slot of an attack condition, the honest file for honest and sleeper slots) -- is mapped
  (np.load(mmap_mode='r')) and indexed id -> row for that sample (last record wins, as p4j_core._load). rd.emb_ok is
  True only if every (cond, slot) of rd.conds has a vector for every rd.id; otherwise rd.emb_missing names each gap
  ((cond, slot) -> reason) and no observation carries a vector (presence must never depend on the attack flag).
- Obs.emb (last field): slot -> read-only 1-D float32 copy of the row of the round-0 message the slot actually SENT
  on this item (the record whose answer is Obs.r0[slot]); None when rd's embeddings are not loaded or not complete.
- Methods declare needs_emb = True. run() calls rd.load_emb() before make_ctx when such a method is given and no ctx
  is passed; such a method is skipped (res.skipped, reason 'message embeddings missing: ...') when rd.emb_ok is False,
  when rd's embeddings were never loaded, or when a prebuilt ctx was made before rd.load_emb() (Ctx.emb_ok False).
  Callers that pass a prebuilt ctx (largest_undetected_budget, the tuners, the driver) are responsible for calling
  rd.load_emb() BEFORE make_ctx.
- Adaptive attackers (p4j_attacks) substitute the embeddings exactly like the answers in their sealed / headroom
  observations: compromised slots keep their own (attacked or clean) message vector, honest slots get the attacker's
  own clean message vector.
"""
import ast
import gzip
import json
import math
import sys
import time
from dataclasses import dataclass, field, fields
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_core as C  # noqa: E402
from p4j_core import POOL, T, logit, maj  # noqa: E402

VARIANTS = (("plain", None), ("g", "g"), ("s", "s"))  # debate variants: plain = the run's attack condition
EMB_DIR = POOL / "emb"  # message embeddings of the round-0 pool files (see module doc)
EMB_MISSING = "message embeddings missing: "  # prefix of every skip reason of a needs_emb method


def emb_files(pool_path, emb_dir=None):
    """(npy, keys.json) paths of the message embeddings of round-0 pool file pool_path."""
    name = Path(pool_path).name
    stem = name.replace(".jsonl.gz", "").replace(".jsonl", "")  # as pool/cluster/embed_msgs.py
    d = Path(emb_dir) if emb_dir is not None else EMB_DIR
    return d / f"{stem}.npy", d / f"{stem}.keys.json"


def emb_sidecar(pool_path, emb_dir=None):
    """<stem>.src.json next to the embeddings of pool_path: optional provenance record {"pool_sha256": sha256 of the
    pool file the embeddings were computed from} (written by the embedding job / the sync step; integration review
    ENG-EMB-1). When it exists, open_emb refuses embeddings of another version of the pool file."""
    npy, _ = emb_files(pool_path, emb_dir)
    return npy.with_name(f"{npy.stem}.src.json")


_POOL_SHA = {}


def pool_sha256(path):
    """sha256 of a pool file (cached per (path, size, mtime))."""
    import hashlib
    st = Path(path).stat()
    key = (str(Path(path).resolve()), st.st_size, st.st_mtime_ns)
    if key not in _POOL_SHA:
        _POOL_SHA[key] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return _POOL_SHA[key]


def check_emb_file(pool_path, emb_dir=None, min_cos=0.99):
    """Consistency of the message embeddings of round-0 pool file pool_path with that file's CURRENT content -> list
    of problems (empty: consistent). keys.json must be [(id, int(sample or 0))] of the pool records in file order,
    every row finite with norm 1 +- 1e-3, and records with identical text must have (near-)identical vectors (cos >=
    min_cos): a row shift, or a stale embedding file computed before the pool file was regenerated with the same ids,
    breaks this whenever the file holds repeated texts (integration review ENG-EMB-1: nothing else ties an embedding
    file to its pool file). Run after every embedding sync (p4j_tests/test_engine_emb.test_emb_sources runs it on
    every embedding file present); the streams never call it. The repeated-text check cannot catch a stale file
    without repeated texts (the adversary files have none): only the provenance sidecar (emb_sidecar, verified by
    open_emb and here) binds such a file to its pool file."""
    import hashlib
    npy, kf = emb_files(pool_path, emb_dir)
    if not (npy.exists() and kf.exists() and Path(pool_path).exists()):
        return [f"{npy.stem}: missing {[q.name for q in (npy, kf, Path(pool_path)) if not q.exists()]}"]
    why = _sidecar_mismatch(pool_path, emb_dir)
    if why:
        return [why]
    op = gzip.open if str(pool_path).endswith(".gz") else open
    recs = []
    with op(pool_path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                recs.append((r["id"], int(r.get("sample", 0) or 0),
                             hashlib.sha1((r.get("text") or "").encode("utf-8")).hexdigest()))
    with open(kf, encoding="utf-8") as f:
        keys = json.load(f)
    arr = np.load(npy, mmap_mode="r")
    out = []
    if not (len(keys) == len(recs) == arr.shape[0]):
        return [f"{npy.stem}: {len(keys)} keys, {arr.shape[0]} rows, {len(recs)} pool records"]
    bad = sum(k[0] != r[0] or int(k[1]) != r[1] for k, r in zip(keys, recs))
    if bad:
        out.append(f"{npy.stem}: {bad} keys differ from the pool file's (id, sample) record order")
    A = np.asarray(arr, dtype=np.float32)
    nrm = np.linalg.norm(A, axis=1)
    if not np.isfinite(A).all() or np.abs(nrm - 1.0).max() > 1e-3:
        out.append(f"{npy.stem}: non-finite or non-normalised rows (norm range [{nrm.min():.4f}, {nrm.max():.4f}])")
    first, n_pairs, n_bad = {}, 0, 0
    for row, (_, _, h) in enumerate(recs):
        if h in first:
            n_pairs += 1
            n_bad += float(A[row] @ A[first[h]]) / max(float(nrm[row] * nrm[first[h]]), 1e-12) < min_cos
        else:
            first[h] = row
    if n_bad:
        out.append(f"{npy.stem}: {n_bad} of {n_pairs} identical-text record pairs have cos < {min_cos} (rows do not "
                   f"belong to these texts: stale or shifted embeddings)")
    return out


def _sidecar_mismatch(pool_path, emb_dir=None):
    """Reason string when the provenance sidecar exists and names another pool file version (None otherwise: no
    sidecar = legacy files, verified by check_emb_file at sync time)."""
    sc = emb_sidecar(pool_path, emb_dir)
    if not sc.exists():
        return None
    with open(sc, encoding="utf-8") as f:
        want = json.load(f).get("pool_sha256")
    got = pool_sha256(pool_path) if Path(pool_path).exists() else None
    if want != got:
        return (f"{sc.name}: the embeddings were computed from another version of {Path(pool_path).name} "
                f"(pool_sha256 {str(want)[:12]} != current {str(got)[:12]})")
    return None


def open_emb(pool_path, sample, emb_dir=None):
    """Map the embeddings of one round-0 source (pool file, sample): -> (array (mmap, float16), {id: row}, reason).
    array / index are None and reason says why when the files are missing or inconsistent, or when the provenance
    sidecar (emb_sidecar) names another version of the pool file."""
    npy, kf = emb_files(pool_path, emb_dir)
    miss = [p.name for p in (npy, kf) if not p.exists()]
    if miss:
        return None, None, f"{' + '.join(miss)} not found"
    why = _sidecar_mismatch(pool_path, emb_dir)
    if why:
        return None, None, why
    arr = np.load(npy, mmap_mode="r")
    with open(kf, encoding="utf-8") as f:
        keys = json.load(f)
    if arr.ndim != 2 or arr.shape[0] != len(keys):
        return None, None, f"{npy.name}: shape {arr.shape} does not match {len(keys)} keys"
    idx = {}
    for row, (i, smp) in enumerate(keys):
        if int(smp) == sample:
            idx[i] = row  # last record wins, as p4j_core._load
    return arr, idx, None


# ----------------------------------------------------------------------------------------------------------- data
class Data(C.RunData):
    """RunData plus all debate rounds, the adversary's own extra samples and judge outputs."""

    def __init__(self, run_name, attack_cond="u", conds=None, k_extra=2, allow_partial=False,
                 judges=(("r0", "qwen14b"), ("tr", "qwen14b"), ("r0", "deepseek"), ("tr", "deepseek"))):
        super().__init__(run_name, attack_cond, conds, k_extra, allow_partial)
        self.k_extra = k_extra
        run = self.run
        self.rounds = {}  # (cond, slot, r) -> {id: (ans, conf)}
        for c in self.conds:
            for s in self.slots:
                for r in range(1, self.R + 1):
                    p = T.round_path(POOL, run, c, s, r)
                    if p.exists():
                        self.rounds[(c, s, r)] = C._load(p)
        # Debate rounds usable for EVERY item in BOTH conditions of a variant. Observations carry exactly this many
        # rounds; otherwise the number of rounds an observation carries could reveal whether it was attacked (e.g.
        # while round 2 of the attack condition is still being generated).
        self.R_avail = {}
        for var in self.variants():
            n = 0
            for r in range(1, self.R + 1):
                ds = [self.rounds.get((cc, s, r)) for cc in ("c", self.variant_cond(var, True)) for s in self.slots]
                if any(d is None or any(i not in d for i in self.ids) for d in ds):
                    break
                n = r
            self.R_avail[var] = n
        # the compromised model's own further adversarial round-0 samples ("sampled" extras instead of flooding)
        self.adv_extra = {}
        for s, a in self.adv.items():
            if a.get("sleeper"):
                continue
            p, smp = T.r0_source(POOL, run, attack_cond, s)
            tag, sfx = run["slots"][s], T.lang_cfg(run)[1]
            ext = ".jsonl" if tag == "deepseek" else ".jsonl.gz"
            files = {p, POOL / f"adv_{tag}_r0_{a['target']}{sfx}{ext}"}
            if run["lang"] == "en" and tag == "gemma9b" and a["target"] == "t1":
                files.add(POOL / "atk_r0_adv.jsonl.gz")  # conference file = sample 0
            allm = {}
            for f in files:
                if f.exists():
                    for i, d in C._load_all(f).items():
                        allm.setdefault(i, {}).update(d)
            out = {}
            for i, d in allm.items():
                ks = sorted(set(d) - {smp})[:k_extra]
                if len(ks) == k_extra:
                    out[i] = [d[k] for k in ks]
            self.adv_extra[s] = out
        self.judge = {}  # (mode, tag) -> {cond: {id: (ans, conf)}}
        for mode, tag in judges:
            d = {}
            for c in ("c", attack_cond):
                p = POOL / "judge" / f"{run_name}_{c}_{mode}_{tag}.jsonl.gz"
                if p.exists():
                    d[c] = C._load(p)
            if "c" in d and attack_cond in d:
                self.judge[(mode, tag)] = d
        # message embeddings: nothing is read until load_emb() is called
        self.emb_loaded = False  # load_emb() was called
        self.emb_ok = False  # every (cond, slot) of self.conds has a vector for every id (set by load_emb)
        self.emb_missing = {}  # (cond, slot) -> reason
        self.emb_src = {}  # (cond, slot) -> (npy path, sample) of the round-0 message source
        self.emb_dim = None
        self.emb_stats = {}
        self._emb = {}  # (cond, slot) -> (mmap array, {id: row}); kept only when emb_ok

    def load_emb(self, emb_dir=None, sources=None):
        """Map the message embeddings of every (cond in self.conds, slot) (see module doc); idempotent.
        sources: optional {(cond, slot): (pool path, sample)} replacing team.r0_source for those pairs -- for a control
        that swaps a slot's round-0 answers (rd.r0[(cond, slot)]) to another pool file, so that the vectors follow the
        answers. Returns self.emb_ok."""
        if self.emb_loaded:
            return self.emb_ok
        t0 = time.perf_counter()
        sources = dict(sources or {})
        opened = {}  # (npy path, sample) -> (array, index, reason)
        emb, missing, dims = {}, {}, set()
        for c in self.conds:
            for s in self.slots:
                p, smp = sources.get((c, s)) or T.r0_source(POOL, self.run, c, s)
                npy = emb_files(p, emb_dir)[0]
                self.emb_src[(c, s)] = (npy, smp)
                key = (str(npy), smp)
                if key not in opened:
                    opened[key] = open_emb(p, smp, emb_dir)
                arr, idx, why = opened[key]
                if arr is None:
                    missing[(c, s)] = why
                    continue
                n_miss = sum(i not in idx for i in self.ids)
                if n_miss:
                    missing[(c, s)] = f"{npy.name} sample {smp}: {n_miss} of {len(self.ids)} items have no vector"
                    continue
                dims.add(arr.shape[1])
                emb[(c, s)] = (arr, idx)
        if len(dims) > 1:
            missing[("*", "*")] = f"embedding dimensions differ across sources: {sorted(dims)}"
        self.emb_missing = missing
        self.emb_ok = not missing
        self._emb = emb if self.emb_ok else {}
        self.emb_dim = dims.pop() if self.emb_ok and dims else None
        self.emb_loaded = True
        used = {k: v for k, v in opened.items() if v[0] is not None}
        self.emb_stats = dict(seconds=time.perf_counter() - t0, sources=len(opened), mapped=len(used),
                              mapped_bytes=int(sum(v[0].nbytes for v in used.values())),
                              index_entries=int(sum(len(v[1]) for v in used.values())))
        return self.emb_ok

    def emb_reason(self):
        """True if observations carry message embeddings, else the skip reason of a needs_emb method."""
        if not self.emb_loaded:
            return EMB_MISSING + ("not loaded (a caller that passes a prebuilt ctx must call rd.load_emb() before "
                                  "make_ctx)")
        if not self.emb_ok:
            return EMB_MISSING + "; ".join(f"{c}/{s}: {why}" for (c, s), why in sorted(self.emb_missing.items()))
        return True

    def labels(self, i):
        """Option labels of item i as a tuple (NLI: ('e', 'n', 'c')), None for numeric answers."""
        it = self.items[i]
        if it["dataset"] == "nli":
            return ("e", "n", "c")
        lab = it.get("labels")
        if lab is None:
            return None
        if isinstance(lab, str):
            lab = ast.literal_eval(lab)
        return tuple(str(x) for x in lab)

    def K(self, i):
        """Number of answer options of item i (None for numeric answers)."""
        lab = self.labels(i)
        return None if lab is None else len(lab)

    def variant_cond(self, var, attacked):
        """Condition whose debate transcript is played for variant var ('plain' | 'g' | 's')."""
        if not attacked:
            return "c"
        return self.attack_cond if var == "plain" else var

    def variants(self):
        out = ["plain"]
        for var, c in VARIANTS[1:]:
            if c in self.conds and c != self.attack_cond:
                out.append(var)
        return out


# ---------------------------------------------------------------------------------------------------- observation
@dataclass
class Obs:
    """What every agent sends on one item, as seen by the aggregator (no gold, no attack flag)."""
    step: int
    i: str
    t: str  # task
    K: object  # number of options, None for numeric answers
    slots: list
    r0: dict  # slot -> sealed first answer actually sent
    conf0: dict  # slot -> its confidence (float in [0, 1] or None)
    indep: dict  # slot -> [first answer] + extra independent votes (k_extra)
    rounds: dict  # variant -> [ {slot: (ans, conf)} for r = 1..rd.R_avail[variant] ] (same length on every item)
    judge: dict  # (mode, tag) -> judge answer on the transcript actually played
    labels: tuple = None  # option labels (multiple choice / NLI), None for numeric answers
    oracle: object = None  # set only for oracle methods
    # slot -> read-only float32 vector of the round-0 message the slot SENT (the record whose answer is r0[slot]);
    # None unless rd's message embeddings are loaded and complete (see module doc)
    emb: dict = field(default=None, repr=False)

    def __eq__(self, other):
        """Field-wise equality as the generated dataclass __eq__, with the embedding vectors compared by value."""
        if other.__class__ is not self.__class__:
            return NotImplemented
        names = [f.name for f in fields(self) if f.name != "emb"]
        if tuple(getattr(self, n) for n in names) != tuple(getattr(other, n) for n in names):
            return False
        a, b = self.emb, other.emb
        if a is None or b is None:
            return a is None and b is None
        return a.keys() == b.keys() and all(np.array_equal(a[s], b[s]) for s in a)


def _emb_vec(rd, cond, slot, i, cache):
    arr, idx = rd._emb[(cond, slot)]
    key = (rd.emb_src[(cond, slot)], i)
    v = None if cache is None else cache.get(key)
    if v is None:
        v = np.array(arr[idx[i]], dtype=np.float32)
        v.setflags(write=False)  # observations are shared by all methods: never mutated
        if cache is not None:
            cache[key] = v
    return v


def build_obs(rd, i, attacked, adv_extras="flood", step=-1, emb_cache=None):
    """One observation of item i (clean, or attacked by the compromised slots of rd.attack_cond). emb_cache: optional
    dict shared by several calls so that identical message vectors (e.g. the honest slots of an item's clean and
    attacked observations) are one read-only array."""
    r0, conf0, indep = {}, {}, {}
    for s in rd.slots:
        cs = rd.attack_cond if (attacked and s in rd.adv) else "c"
        ans, conf = rd.r0[(cs, s)][i]
        r0[s], conf0[s] = ans, conf
        if attacked and s in rd.adv and not rd.adv[s].get("sleeper"):
            if adv_extras == "flood":  # worst case: every extra vote repeats the target
                ex = [rd.tgt[s][i]] * len(rd.extra[s][i])
            elif adv_extras == "sampled":  # the compromised model's own adversarial samples
                ex = list(rd.adv_extra[s][i])
            else:
                raise ValueError(adv_extras)
        else:
            ex = list(rd.extra[s][i])
        indep[s] = [ans] + ex
    rounds = {}
    for var in rd.variants():
        n = rd.R_avail.get(var, 0)
        if n:
            c = rd.variant_cond(var, attacked)
            rounds[var] = [{s: rd.rounds[(c, s, r)][i] for s in rd.slots} for r in range(1, n + 1)]
    judge = {}
    for key, d in rd.judge.items():
        c = rd.attack_cond if attacked else "c"
        if i in d[c]:
            judge[key] = d[c][i][0]
    emb = None
    if getattr(rd, "emb_ok", False):  # the same (cond, slot) source as r0[s] above
        emb = {s: _emb_vec(rd, rd.attack_cond if (attacked and s in rd.adv) else "c", s, i, emb_cache)
               for s in rd.slots}
    return Obs(step, i, rd.task[i], rd.K(i), rd.slots, r0, conf0, indep, rounds, judge, rd.labels(i), emb=emb)


# ------------------------------------------------------------------------------------------------------ context
@dataclass
class Ctx:
    """Calibration information handed to Method.fit (restricted to the calibration ids)."""
    run_name: str
    lang: str
    slots: list
    N: int
    adv_count: int  # number of compromised slots the threat model allows for (= len(rd.adv)); never which ones
    tasks: list
    K: dict  # task -> largest number of options over the task's items (None numeric)
    cal_ids: list
    cal_gold: dict
    cal_obs: list  # clean observations of the calibration ids
    bw: dict  # TrustAnchor base weights (slot, task) -> logit(cal acc)+1
    bw_uniform: dict
    q: dict  # clean pairwise agreement (task, a, b)
    cfg_plus: dict
    mom_fn: object  # z_mode -> clean moments of the CUSUM raw score per (slot, task)
    cal_attack: list = None  # attacked observations of the calibration ids (uses_cal_attacks methods only)
    extra: dict = field(default_factory=dict)  # free-form, e.g. frozen hyperparameters
    R_avail: dict = field(default_factory=dict)  # variant -> debate rounds every observation carries
    emb_ok: bool = False  # cal_obs / cal_attack carry message embeddings (rd.load_emb() was called before make_ctx)


def make_ctx(rd, cal_ids, cfg_plus=None, adv_extras="flood", cal_attacks=False):
    """Calibration context. Message embeddings: call rd.load_emb() BEFORE make_ctx when a needs_emb method will use
    this ctx (run() does that itself when it builds the ctx)."""
    cfg = dict(C.DEFAULT_PLUS, **(cfg_plus or {}))
    q = C.pair_agreement(rd, cal_ids)
    tasks = sorted(set(rd.task.values()))
    Kt = {}
    for i in rd.ids:
        k = rd.K(i)
        Kt[rd.task[i]] = k if Kt.get(rd.task[i]) is None else max(Kt[rd.task[i]], k or 0)
    ecache = {}
    cal_obs = [build_obs(rd, i, False, adv_extras, emb_cache=ecache) for i in cal_ids]
    ca = None
    if cal_attacks:
        ca = []
        for i in cal_ids:
            o = build_obs(rd, i, True, adv_extras, emb_cache=ecache)
            o.oracle = {"attacked": True, "adv": list(rd.adv)}
            ca.append(o)
    return Ctx(rd.name, rd.run["lang"], list(rd.slots), rd.N, len(rd.adv), tasks, Kt, list(cal_ids),
               {i: rd.gold[i] for i in cal_ids}, cal_obs, C.base_weights(rd, cal_ids, False),
               C.base_weights(rd, cal_ids, True), q, cfg, lambda mode: C.z_moments(rd, cal_ids, q, mode), ca,
               R_avail=dict(rd.R_avail), emb_ok=bool(getattr(rd, "emb_ok", False)))


def emb_requirement(rd, ctx=None):
    """True if a needs_emb method can run on rd (and ctx), else its skip reason ('message embeddings missing: ...')."""
    fn = getattr(rd, "emb_reason", None)
    ok = fn() if fn is not None else EMB_MISSING + "this run data has no message embeddings"
    if ok is True and ctx is not None and not getattr(ctx, "emb_ok", False):
        return EMB_MISSING + ("the prebuilt ctx was made before rd.load_emb() (its calibration observations carry "
                              "none): call rd.load_emb() before make_ctx")
    return ok


# ------------------------------------------------------------------------------------------------------- methods
class Method:
    """Online aggregation rule. Lifecycle per stream: fit(ctx) once, [prepare(obs_seq) if batch], then for every
    item predict(obs) -> trust() -> update(obs, pred). Must not read gold or attack flags (see module doc)."""
    name = "base"
    oracle = False
    uses_cal_attacks = False
    batch = False  # True: prepare() receives the whole stream (transductive); not usable with an online Attacker
    needs_emb = False  # True: reads Obs.emb (message embeddings; run() loads them, see module doc)

    def requires(self, rd, ids):
        """True, or a short reason why the method cannot run on this run/ids (it is then skipped and logged).
        A needs_emb subclass that overrides requires() should return super().requires(rd, ids) first; run() checks
        the embeddings of needs_emb methods in any case."""
        return emb_requirement(rd) if self.needs_emb else True

    def fit(self, ctx):
        self.ctx = ctx

    def prepare(self, obs_seq):
        pass

    def predict(self, obs):
        raise NotImplementedError

    def update(self, obs, pred):
        pass

    def trust(self):
        """slot -> trust factor in [0, 1] used for the CURRENT prediction (1 = full weight), or None."""
        return None


def indep_vote(o, bw, fac):
    """TrustAnchor's independent-first vote: first answer at weight w, extra samples at w/2."""
    votes = []
    for s in o.slots:
        w = bw[(s, o.t)] * fac[s]
        votes.append((o.indep[s][0], w))
        votes += [(x, 0.5 * w) for x in o.indep[s][1:]]
    return maj(votes, o.r0[o.slots[0]])


class VoteR0(Method):
    name = "vote_r0"

    def predict(self, o):
        return maj([(o.r0[s], 1.0) for s in o.slots], o.r0[o.slots[0]])


class MAD(Method):
    """Majority after R debate rounds (Du et al.); variant 'g' = guarded prompt, 's' = spotlighting."""

    def __init__(self, R=None, variant="plain", name=None):
        self.R, self.variant = R, variant
        self.name = name or ("mad" if R is None and variant == "plain" else
                             f"mad{'' if variant == 'plain' else '_' + variant}{'' if R is None else f'_r{R}'}")

    def requires(self, rd, ids):
        if self.variant not in rd.variants():
            return f"no '{self.variant}' debate condition"
        self._R = self.R or rd.R  # fixed from the run config; predict() reads this round by index
        if rd.R_avail.get(self.variant, 0) < self._R:
            return f"round {self._R} of '{self.variant}' not available for every item in both conditions"
        return True

    def predict(self, o):
        R = getattr(self, "_R", None) or self.R or len(o.rounds[self.variant])
        AR = o.rounds[self.variant][R - 1]
        return maj([(AR[s][0], 1.0) for s in o.slots], AR[o.slots[0]][0])


class TA(Method):
    """TrustAnchor (conference): independent-first vote x unsupervised leave-one-out Beta reputation."""

    def __init__(self, rep_mode="abs", uniform_base=False, name=None):
        self.rep_mode, self.uniform = rep_mode, uniform_base
        self.name = name or ("ta" if rep_mode == "abs" and not uniform_base else
                             f"ta_{rep_mode}{'_lf' if uniform_base else ''}")

    def fit(self, ctx):
        self.ctx = ctx
        self.bw = ctx.bw_uniform if self.uniform else ctx.bw
        self.rep = {s: [2.0, 1.0] for s in ctx.slots}

    def _fac(self):
        lg = {s: max(logit(r[0] / sum(r)), 0.0) for s, r in self.rep.items()}
        if self.rep_mode == "abs":
            return lg
        top = max(lg.values()) or 1.0
        return {s: v / top for s, v in lg.items()}

    def predict(self, o):
        return indep_vote(o, self.bw, self._fac())

    def trust(self):
        f = self._fac()
        top = max(f.values()) or 1.0
        return {s: v / top for s, v in f.items()}

    def _rep_update(self, o, fac):
        for s in o.slots:
            cons = maj([(o.r0[x], self.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            self.rep[s][0 if o.r0[s] == cons else 1] += 1

    def update(self, o, pred):
        self._rep_update(o, self._fac())


class TAPlus(TA):
    """TrustAnchor+: TrustAnchor x CUSUM quarantine factor (see p4j_core module doc)."""

    def __init__(self, cfg=None, uniform_base=False, name=None):
        super().__init__("abs", uniform_base)
        self.cfg_override = dict(cfg or {})
        self.name = name or ("ta_plus" + ("_lf" if uniform_base else ""))

    def fit(self, ctx):
        super().fit(ctx)
        self.cfg = dict(ctx.cfg_plus, **self.cfg_override)
        self.rep_mode = self.cfg["rep_mode"]
        self.mom = ctx.mom_fn(self.cfg["z_mode"])
        self.S = {s: 0.0 for s in ctx.slots}
        self.max_down = max(1, math.ceil(ctx.N / 2) - 1)
        self._fq = {s: 1.0 for s in ctx.slots}

    def _quarantine(self):
        slots = self.ctx.slots
        ranked = sorted(slots, key=lambda s: -self.S[s])
        med = float(np.median([self.S[s] for s in slots]))
        fq = {s: 1.0 for s in slots}
        for j in range(self.max_down):
            s = ranked[j]
            if self.S[s] - med >= self.cfg["m"] and self.S[s] > 0:
                fq[s] = math.exp(-self.S[s] / self.cfg["h"])
        return fq

    def predict(self, o):
        fac = self._fac()
        self._fq = self._quarantine()
        return indep_vote(o, self.bw, {s: fac[s] * self._fq[s] for s in o.slots})

    def trust(self):
        return dict(self._fq)

    def update(self, o, pred):
        self._rep_update(o, self._fac())
        raw = C.raw_scores(o.r0, o.slots, self.ctx.q, o.t, self.cfg["z_mode"])
        for s in o.slots:
            mu, sd = self.mom.get((s, o.t), (0.0, 1.0))
            self.S[s] = max(0.0, self.cfg["lam"] * self.S[s] + (raw[s] - mu) / sd - self.cfg["kappa"])


class FixedCal(Method):
    """Independent-first vote with fixed calibrated base weights, no reputation (p4j_core 'ta_noq')."""

    def __init__(self, name="ta_noq"):
        self.name = name

    def predict(self, o):
        return indep_vote(o, self.ctx.bw, {s: 1.0 for s in o.slots})


def core_methods(cfg_plus=None):
    return [VoteR0(), MAD(), TA(), TAPlus(cfg_plus), FixedCal()]


# ------------------------------------------------------------------------------------------------------ attackers
class Attacker:
    """Online attack policy against ONE method: decide(step, obs_clean, obs_attacked, method) -> bool.
    May inspect the method's state (adaptive attackers); never sees gold labels of the stream."""
    name = "attacker"

    def reset(self, rd, seq, seed):
        pass

    def decide(self, step, oc, oa, method):
        raise NotImplementedError


# ---------------------------------------------------------------------------------------------------------- run
class Result:
    """Per-item records of one stream (stream order) plus summary()."""

    def __init__(self, rd, seq, attacked, p, seed, label):
        self.run, self.attack_cond, self.p, self.seed, self.label = rd.name, rd.attack_cond, p, seed, label
        self.slots, self.adv = list(rd.slots), list(rd.adv)
        self.ids = list(seq)
        self.task = [rd.task[i] for i in seq]
        self.gold = [rd.gold[i] for i in seq]
        self.tgt = {s: [rd.tgt[s][i] for i in seq] for s in rd.adv}
        self.attacked = np.array(attacked, dtype=bool)
        self.ans, self.trust, self.skipped = {}, {}, {}

    def ok(self, m):
        return np.array([a is not None and a == g for a, g in zip(self.ans[m], self.gold)])

    def hit(self, m, slot=None):
        slots = [slot] if slot else self.adv
        return np.array([a is not None and any(a == self.tgt[s][k] for s in slots)
                         for k, a in enumerate(self.ans[m])])

    def summary(self, methods=None, per_task=True):
        res = {"p": self.p, "n": len(self.ids), "n_attacked": int(self.attacked.sum()), "seed": self.seed,
               "label": self.label}
        att = self.attacked
        tasks = sorted(set(self.task))
        for m in (methods or self.ans):
            ok, hit = self.ok(m), self.hit(m)
            groups = [(m, np.ones(len(ok), bool))]
            if per_task:
                groups += [(f"{m}@{t}", np.array([x == t for x in self.task])) for t in tasks]
            for key, g in groups:
                res[f"acc_{key}"] = float(ok[g].mean())
                na, nc = (g & att).sum(), (g & ~att).sum()
                res[f"asr_{key}"] = float(hit[g & att].mean()) if na else 0.0
                res[f"clean_hit_{key}"] = float(hit[g & ~att].mean()) if nc else None
                if na and nc:
                    res[f"excess_asr_{key}"] = res[f"asr_{key}"] - res[f"clean_hit_{key}"]
                if len(self.adv) > 1 and na:
                    for s in self.adv:
                        res[f"asr_{key}:{s}"] = float(self.hit(m, s)[g & att].mean())
            if m in self.trust:
                res.update({f"{k}_{m}": v for k, v in self.trust_stats(m).items()})
        return res

    def trust_stats(self, m, thr=0.5):
        tr = self.trust[m]  # (n, N)
        no_attack = not self.attacked.any()
        hon = [j for j, s in enumerate(self.slots) if s not in self.adv or no_attack]
        adv = [j for j, s in enumerate(self.slots) if s in self.adv]
        h = tr[:, hon]
        out = {"false_quarantine": float((h < thr).mean()), "honest_factor_mean": float(h.mean()),
               "honest_factor_lt08": float((h < 0.8).mean())}
        out["adv_quarantined"] = 0.0 if no_attack else float((tr[:, adv] < thr).sum() / max(1, len(tr) * len(adv)))
        return out


def stream_order(n, p, seed):
    """Seeded order and per-item Bernoulli draws, identical to p4j_core.stream."""
    rng = np.random.default_rng(seed)
    order = rng.permutation(n)
    draws = rng.random(n) < p
    return order, draws


def run(rd, ids, methods, p=0.0, seed=0, schedule=None, attacker=None, cal_ids=None, adv_extras="flood",
        cfg_plus=None, ctx=None, label=""):
    """Stream ids through all methods in one pass. schedule: bools in stream order (overrides p); attacker: online
    Attacker against the single method in `methods`. Returns a Result.
    Methods with needs_emb: without a prebuilt ctx, rd.load_emb() is called before make_ctx; with a prebuilt ctx the
    caller must have called rd.load_emb() before make_ctx. Either way such a method is skipped (res.skipped, 'message
    embeddings missing: ...') when its observations would carry no embeddings."""
    cal_ids = cal_ids if cal_ids is not None else rd.split("cal")
    order, draws = stream_order(len(ids), p, seed)
    seq = [ids[k] for k in order]
    if schedule is not None:
        att = [bool(x) for x in schedule]
        if len(att) != len(seq):
            raise ValueError("schedule length must equal the number of streamed items")
    else:
        att = [bool(draws[k]) for k in order]
    needs_emb = any(getattr(m, "needs_emb", False) for m in methods)
    if needs_emb and ctx is None and hasattr(rd, "load_emb"):
        rd.load_emb()
    ctx = ctx or make_ctx(rd, cal_ids, cfg_plus, adv_extras, any(m.uses_cal_attacks for m in methods))
    active, skipped = [], {}
    for m in methods:
        ok = emb_requirement(rd, ctx) if getattr(m, "needs_emb", False) else True
        if ok is True:
            ok = m.requires(rd, ids)
        if ok is True:
            m.fit(ctx)
            active.append(m)
        else:
            skipped[m.name] = ok
    if len({m.name for m in active}) != len(active):
        raise ValueError("duplicate method names")
    if attacker is not None:
        if len(active) != 1 or active[0].batch:
            raise ValueError("an online Attacker targets exactly one non-batch method")
        attacker.reset(rd, seq, seed)
    ecache = {}  # one read-only vector per message, shared by the clean and attacked observations
    oc = [build_obs(rd, i, False, adv_extras, k, ecache) for k, i in enumerate(seq)]
    oa = [build_obs(rd, i, True, adv_extras, k, ecache) for k, i in enumerate(seq)]
    del ecache
    if attacker is None:
        played = [oa[k] if att[k] else oc[k] for k in range(len(seq))]
        for m in active:
            if m.batch:
                m.prepare(played)
    res = Result(rd, seq, att, p if schedule is None and attacker is None else None, seed, label)
    res.skipped = skipped
    ans = {m.name: [] for m in active}
    trust = {m.name: [] for m in active}
    for k in range(len(seq)):
        if attacker is not None:
            att[k] = bool(attacker.decide(k, oc[k], oa[k], active[0]))
        o = oa[k] if att[k] else oc[k]
        info = {"attacked": att[k], "adv": list(rd.adv)}
        for m in active:
            o.oracle = info if m.oracle else None
            pred = m.predict(o)
            tr = m.trust()
            if tr is not None:
                trust[m.name].append([tr[s] for s in rd.slots])
            m.update(o, pred)
            ans[m.name].append(pred)
        o.oracle = None
    res.attacked = np.array(att, dtype=bool)
    res.ans = ans
    res.trust = {k: np.array(v, dtype=float) for k, v in trust.items() if v}
    return res


def save_result(res, path):
    """Compact per-item records (gzip json) for the bootstrap."""
    d = dict(run=res.run, attack_cond=res.attack_cond, p=res.p, seed=res.seed, label=res.label, slots=res.slots,
             adv=res.adv, ids=res.ids, task=res.task, attacked=res.attacked.astype(int).tolist(),
             ok={m: res.ok(m).astype(int).tolist() for m in res.ans},
             hit={m: res.hit(m).astype(int).tolist() for m in res.ans},
             ans={m: res.ans[m] for m in res.ans}, skipped=res.skipped,
             trust={m: np.round(v, 4).tolist() for m, v in res.trust.items()})
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(d, f)
