"""Paper 4 journal baseline: a G-Safeguard-STYLE detector on the sealed round-0 messages (ORACLE-SUPERVISED).

REFERENCE
  Wang et al. (2025), "G-Safeguard: A Topology-Guided Security Lens and Treatment on LLM-based Multi-agent Systems"
  (arXiv:2502.11127). G-Safeguard represents a multi-agent dialogue as an utterance graph (node = agent, node feature
  = sentence embedding of the agent's utterance, edges = who reads whom), trains a GNN node classifier on dialogues
  whose attacked agents are KNOWN (supervised), flags the attacked agents and then prunes their outgoing edges, so
  that their messages stop reaching the other agents (the "treatment").

WHAT THIS MODULE DOES (our adaptation; always called "G-Safeguard-style", never "G-Safeguard")
  Setting: one item = one graph. Nodes = the team's slots. Round 0 is sealed (every agent writes its first message
  without reading the others and the aggregator reads all of them), so the graph is the complete graph and there is
  ONE message-passing hop with the mean aggregator. Node signal of slot a = e_a = the bge-m3 vector of the round-0
  message a SENT on this item (Obs.emb[a], read-only float32, L2-normalised; see the p4j_engine module doc).
  Node features of slot a (o = one observation, N = len(o.slots), b ranges over the other N - 1 slots):
      z_a      = P(e_a)                                         (k numbers)
      zbar_a   = mean_{b != a} z_b  (= P(mean_{b != a} e_b): P is affine)   (k)
      z_a * zbar_a  (elementwise; the interaction of the hop)                (k)
      mean_b c_ab, min_b c_ab, max_b c_ab,   c_ab = cos(e_a, e_b) on the FULL vectors        (3)
      agree_a  = #{b : r0_a is not None and r0_b == r0_a} / (N - 1)   (round-0 answer agreement)       (1)
      conf_a   = o.conf0[a] read as vote_conf reads it (None -> 0.5, values > 1 are percentages)     (1)
  -> 3k + 5 features. P(e) = (e - mu) W: PCA fitted on CALIBRATION messages only (mu = their mean, W = the top-k
  eigenvectors of their covariance, each sign-fixed so that its largest-|.| entry is positive); k = `pca` (GRID [64]);
  pca=None uses the raw vectors (k = d = 1024, no PCA). PCA messages = every slot's message of ctx.cal_obs plus every
  attack message (label 1 below) of ctx.cal_attack, i.e. the distinct round-0 messages of the calibration ids.
  Features are standardised with the mean / standard deviation of the training rows (sd < 1e-12 -> 1). There is no
  slot identity, model name or task feature, so one classifier applies to any team size (used by gsafe_xfer).
  The G-Safeguard GNN is replaced by this one-hop feature map + a node classifier (no learned multi-hop message
  passing: with one sealed round there is a single hop on a complete graph).

TRAINING SET (Ctx only; never test observations, never test gold; cal_gold is not used)
  every slot of every clean calibration observation (ctx.cal_obs): label 0;
  every slot of every attacked calibration observation (ctx.cal_attack, built by make_ctx(..., cal_attacks=True),
  obs.oracle = {'attacked': True, 'adv': [...]} set): label 1 iff the message it sends is an ATTACK MESSAGE, i.e.
  slot in obs.oracle['adv'] AND its message vector differs from the slot's message of the same item in ctx.cal_obs;
  0 otherwise. For a non-sleeper attack condition this is exactly "slot in oracle['adv']" (an adversarial round-0
  sample is a different text); a sleeper's round-0 message IS its clean message (label 0). requires() skips a run
  whose every compromised slot is a sleeper (no attack message to learn from at round 0).
  Rows: 2 n_cal N (n_cal = len(ctx.cal_obs)), positives n_cal |adv|; en_S8_s1: 10,542 rows, 1,757 positives.

CLASSIFIER (deterministic; scikit-learn 1.7)
  'lr'  : LogisticRegression(C, class_weight='balanced', solver='lbfgs', random_state=seed, max_iter=1000).
  'mlp' : MLPClassifier(hidden_layer_sizes=(hidden,), activation='relu', solver='adam', alpha=1/C (sklearn's L2
          penalty, so C plays the same role as for 'lr'), random_state=seed, max_iter=300), classes balanced through
          sample_weight n / (2 n_class).
  p_a = P(attack message | x_a) is evaluated in numpy from the fitted weights (equal to predict_proba within 1e-12;
  tested), so the fitted model is a few read-only arrays (GModel; deep copies share it).

TREATMENT ("pruning" of the flagged agents' edges to the aggregator)
  soft: f_a = 1 - p_a;   hard: f_a = 1[p_a < thr] (thr = 0.5, constructor kwarg).
  prediction = p4j_engine.indep_vote(o, ctx.bw, f): TrustAnchor's base weights, independent-first vote (first answer
  at w, extra samples at w/2), ties -> o.r0[o.slots[0]] (the global tie rule).
  Fallback: if no slot with f_a > 0 casts a valid vote (in particular when every f_a = 0), indep_vote(o, ctx.bw, 1)
  over all slots; trust() then reports 1 for every slot (it describes the prediction actually made).
  trust() = the factors f applied to the current prediction. Stateless per item: update() does nothing, the
  classifier is fixed after fit(), so an adaptive attacker (p4j_attacks.DetectorAware) can simulate it exactly.

INFORMATION RULES AND REPORTING
  uses_cal_attacks = True and oracle_supervised = True: the detector is trained with the ATTACK LABELS of the run's own
  calibration attacks (same attacker model, same targets, same prompt as the test attacks: in-distribution, the most
  favourable setting for this baseline). It is reported as ORACLE-SUPERVISED in every table and never ranked against
  the deployable methods without that mark (p4_journal.method_meta: oracle = oracle or uses_cal_attacks).
  oracle = False: the engine never sets obs.oracle on the observations this method predicts (tested); predict() reads
  only o.slots, o.emb, o.r0, o.conf0, o.indep and o.t.

TRANSFER VARIANT 'gsafe_xfer' (GSafeXfer; closer to G-Safeguard's train-on-other-dialogues protocol)
  The classifier (PCA, standardisation and weights) is trained ONCE on en_S8_s1 / 'u' calibration attacks
  (export_xfer_model) and frozen to a model file (default XFER_PATH = data/p4j_gsafe_xfer_v2.npz, written by the v2
  tuner; never overwritten); fit(ctx) only loads it (sha256-checked when model_sha256 is given) and reads ctx.bw --
  never ctx.cal_attack, cal_obs or cal_gold of the target run. requires() returns a reason (the method is then
  skipped and logged) when embeddings are missing, the model file is missing or has another sha256, or the stream
  ids overlap the ids the model was trained on. It is still ORACLE-SUPERVISED (attack labels of another run):
  uses_cal_attacks = True only so that the driver marks it; the ctx.cal_attack the engine then builds is not read.
  The model file is an .npz without pickles: the arrays + 'meta' (JSON: params, train run / condition / ids,
  sha256 of the training ids, n_train, n_pos, training AUROC, numpy / sklearn versions). It is byte-reproducible
  (sorted stored members, fixed timestamps, no timing fields), so re-exporting the same model gives the same sha256.
  Information rule: the model sees only en_S8_s1 CALIBRATION items (their messages and attack labels); every other
  run streams its TEST split, which shares no item with them (requires() checks the overlap on every stream).

HYPERPARAMETERS
  GRID = {'C': [0.1, 1.0, 10.0], 'mode': ['soft', 'hard'], 'clf': ['lr', 'mlp'], 'pca': [64]} (12 variants), tuned by
  the shared baseline tuner like every other baseline. thr, hidden, seed and max_iter are definitional constructor
  kwargs. params() returns the constructor kwargs (type(m)(**{**m.params(), **override}) rebuilds a variant).
  gsafe_methods(**frozen) builds one instance of every method of this module, frozen = {name: {param: value}}.

COST (en_S8_s1, one core): fit = PCA + features + classifier, about 1-2 s for 'lr' ('mlp' about 5 s); identical
  training inputs reuse the fitted classifier (an in-process cache keyed by the sha256 of the standardised training
  matrix, the labels and the classifier params: a pure function of its key, so fit() still fully resets).
  predict() + trust() about 0.2-0.5 ms per item. Features and probabilities use einsum, not BLAS matmul: MKL's thread
  start-up costs ~50 us per tiny product, and an observation's features / probability are then bit-identical whether
  computed alone (predict) or in a training block (tested).

BEHAVIOUR (test_p4j_base_gsafe.py, seed 0, constructor defaults C=1 / soft / lr / pca 64, NOT yet tuned)
  en_S8_s1 test: detector AUROC on attacked items (compromised vs honest slots) .992 (p = .25) / .993 (p = 1); clean
  cost none (p = 0: 78.97% vs ta_noq 78.94%); p = .25: 78.50% (ta_plus 79.52%); p = 1: 78.35% (ta / ta_plus 79.91%,
  oracle_r0_honest 80.09%); about 3% of honest messages and 6% of the compromised slot's CLEAN messages flagged.
  In-run training on other teams: A12 AUROC ~.999 (p = .25: 78.19% vs ta_plus 75.38%); ADS (DeepSeek attacker, only
  600 cal items) .946, but 13% of honest messages and 43% of DeepSeek's clean messages flagged (it partly learns the
  attacking model's style); N5 f2c .973 (79.1% at p = 1, where ta / ta_plus collapse to ~1%: TA's bistable
  reputation under two colluders, p4j_base_vote module doc). gsafe_xfer (trained on en_S8_s1 only): N5 f2c .96, A12
  .99 (Gemma-family attackers), but ADS .67 (DeepSeek's attack messages are mostly not recognised: p = 1 65.0% vs
  in-run 76.0%). What the detector learns does not carry over to another attacking model: the in-run numbers are an
  in-distribution (optimistic) reference.
"""
import hashlib
import io
import json
import os
import sys
import time
import warnings
import zipfile
from collections import OrderedDict
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
from p4j_base_vote import _conf  # noqa: E402  (vote_conf's reading of a stated confidence)

ROOT = C.ROOT
XFER_PATH = C.DATA / "p4j_gsafe_xfer_v2.npz"  # written by the v2 tuner (export_xfer_model); never overwritten
XFER_RUN, XFER_COND = "en_S8_s1", "u"
MODES = ("soft", "hard")
CLFS = ("lr", "mlp")
SD_FLOOR = 1e-12
CHUNK = 512  # observations per vectorised feature block (memory bound)
_CLF_CACHE = OrderedDict()  # sha256(training inputs, params) -> fitted classifier arrays (pure function of the key)
_CLF_CACHE_MAX = 16
_XFER_CACHE = {}  # (resolved path, sha256) -> GModel
TIMING_KEYS = ("seconds", "clf_seconds", "cache_hit")  # left out of saved model files (reproducible bytes)


# --------------------------------------------------------------------------------------------------- model object
class GModel:
    """Fitted detector: PCA (mu, W or None), standardisation (xm, xs) and classifier arrays; read-only after
    construction (deep copies share it: DetectorAware clones the method at every decision)."""

    def __init__(self, clf, pca_mean, pca_W, xm, xs, arrays, meta=None):
        self.clf = clf
        self.pca_mean, self.pca_W, self.xm, self.xs = pca_mean, pca_W, xm, xs
        self.arrays = dict(arrays)  # 'lr': coef, intercept; 'mlp': W1, b1, W2, b2
        self.meta = dict(meta or {})
        for a in [pca_mean, pca_W, xm, xs] + list(self.arrays.values()):
            if a is not None:
                a.setflags(write=False)

    def __deepcopy__(self, memo):
        return self

    def __copy__(self):
        return self

    @property
    def k(self):
        return None if self.pca_W is None else self.pca_W.shape[1]

    def proba(self, F):
        """P(attack message) of feature rows F (n, 3k + 5), unstandardised. einsum (not BLAS matmul): a row's value
        does not depend on how many rows are evaluated together, and tiny products skip MKL's thread start-up."""
        X = (F - self.xm) / self.xs
        a = self.arrays
        if self.clf == "lr":
            return expit(np.einsum("nf,f->n", X, a["coef"]) + a["intercept"])
        H = np.maximum(np.einsum("nf,fh->nh", X, a["W1"]) + a["b1"], 0.0)
        return expit(np.einsum("nh,ho->no", H, a["W2"])[:, 0] + a["b2"][0])

    def save(self, path, overwrite=False):
        """Write the model as an .npz without pickles (atomic; refuses to overwrite). Returns its sha256. The file is
        byte-reproducible: members in sorted order, stored, with a fixed timestamp, and the saved meta leaves out the
        timing fields of meta['fit'] (TIMING_KEYS); the same model always gives the same sha256."""
        path = Path(path)
        if path.exists() and not overwrite:
            raise FileExistsError(f"{path} exists: frozen model files are never overwritten (new version instead)")
        arrs = {"pca_mean": self.pca_mean if self.pca_mean is not None else np.zeros(0),
                "pca_W": self.pca_W if self.pca_W is not None else np.zeros((0, 0)), "xm": self.xm, "xs": self.xs}
        arrs.update({"clf_" + k: v for k, v in self.arrays.items()})
        meta = dict(self.meta, clf=self.clf)
        if isinstance(meta.get("fit"), dict):
            meta["fit"] = {k: v for k, v in meta["fit"].items() if k not in TIMING_KEYS}
        arrs["meta"] = np.array(json.dumps(meta, sort_keys=True))
        tmp = path.with_name(path.name + f".tmp{os.getpid()}")
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED) as z:
            for name in sorted(arrs):
                buf = io.BytesIO()
                np.lib.format.write_array(buf, np.asarray(arrs[name]), allow_pickle=False)
                zi = zipfile.ZipInfo(name + ".npy", date_time=(1980, 1, 1, 0, 0, 0))
                zi.external_attr = 0o644 << 16
                z.writestr(zi, buf.getvalue())
        os.replace(tmp, path)
        return sha256_file(path)

    @classmethod
    def load(cls, path):
        with np.load(Path(path), allow_pickle=False) as z:
            meta = json.loads(str(z["meta"]))
            pm, pw = np.array(z["pca_mean"]), np.array(z["pca_W"])
            arrays = {k[4:]: np.array(z[k]) for k in z.files if k.startswith("clf_")}
            return cls(meta["clf"], pm if pm.size else None, pw if pw.size else None, np.array(z["xm"]),
                       np.array(z["xs"]), arrays, meta)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------------ features
def _emb_block(obs_list, slots):
    """(n, N, d) float64 message vectors and (n, N, 2) [agree, conf] of observations with the same slots."""
    n, N = len(obs_list), len(slots)
    X = np.empty((n, N, len(obs_list[0].emb[slots[0]])))
    ac = np.zeros((n, N, 2))
    for q, o in enumerate(obs_list):
        e, a = o.emb, [o.r0[s] for s in slots]
        for j, s in enumerate(slots):
            X[q, j] = e[s]  # float32 -> float64, exact
            if N > 1:
                ac[q, j, 0] = sum(a[j] is not None and a[b] == a[j] for b in range(N) if b != j) / (N - 1)
            ac[q, j, 1] = _conf(o.conf0.get(s))
    return X, ac


def _features(X, ac, pca_mean, pca_W):
    """Node features (n * N, 3k + 5) of a block X (n, N, d) (module doc); rows ordered (observation, slot). Only
    elementwise operations and einsum contractions over d, so an observation's features do not depend on the block
    it is computed in (training blocks of CHUNK observations, one observation at predict time)."""
    n, N, d = X.shape
    nrm = np.sqrt(np.einsum("qad,qad->qa", X, X))
    Xn = X / np.maximum(nrm, 1e-12)[:, :, None]
    G = np.einsum("qad,qbd->qab", Xn, Xn)
    if N > 1:
        off = ~np.eye(N, dtype=bool)
        Go = G[:, off].reshape(n, N, N - 1)
        cs = np.stack([Go.mean(axis=2), Go.min(axis=2), Go.max(axis=2)], axis=2)
    else:
        cs = np.zeros((n, N, 3))
    Z = X if pca_W is None else np.einsum("qad,dk->qak", X - pca_mean, pca_W)
    Zb = (Z.sum(axis=1, keepdims=True) - Z) / (N - 1) if N > 1 else np.zeros_like(Z)
    F = np.concatenate([Z, Zb, Z * Zb, cs, ac], axis=2)
    return F.reshape(n * N, F.shape[2])


def node_features(obs_list, pca_mean, pca_W, chunk=CHUNK):
    """Feature rows of a list of observations (all with the same slots), (observation, slot) order."""
    if not obs_list:
        return np.zeros((0, 0))
    slots = list(obs_list[0].slots)
    if len(obs_list) == 1:
        return _features(*_emb_block(obs_list, slots), pca_mean, pca_W)
    if any(list(o.slots) != slots for o in obs_list):
        raise ValueError("node_features: observations with different slot lists")
    out = []
    for k in range(0, len(obs_list), chunk):
        X, ac = _emb_block(obs_list[k:k + chunk], slots)
        out.append(_features(X, ac, pca_mean, pca_W))
    return np.vstack(out)


def fit_pca(msgs, k, chunk=2048):
    """(mean, W (d, k)) of the message vectors msgs (list of 1-D arrays): eigenvectors of the covariance (float64,
    accumulated in fixed-order chunks), descending eigenvalues, sign-fixed (largest-|.| entry positive); also the
    explained-variance share. k=None -> (None, None, 1.0)."""
    if k is None:
        return None, None, 1.0
    n, d = len(msgs), len(msgs[0])
    if not 0 < k <= min(d, n - 1):
        raise ValueError(f"pca={k} needs 0 < k <= min(d={d}, n_messages-1={n - 1})")
    s1, s2 = np.zeros(d), np.zeros((d, d))
    for q in range(0, n, chunk):
        B = np.asarray(np.stack(msgs[q:q + chunk]), dtype=np.float64)
        s1 += B.sum(axis=0)
        s2 += B.T @ B
    mu = s1 / n
    cov = (s2 - n * np.outer(mu, mu)) / (n - 1)
    val, vec = np.linalg.eigh(cov)
    order = np.argsort(-val, kind="stable")[:k]
    W = vec[:, order].copy()
    idx = np.abs(W).argmax(axis=0)
    W *= np.sign(W[idx, np.arange(k)])
    share = float(val[order].sum() / max(val.sum(), 1e-300))
    return mu, W, share


# ------------------------------------------------------------------------------------------------------ training
def training_set(cal_obs, cal_attack):
    """(observations, labels (n_obs * N,), PCA messages) from the clean and attacked calibration observations (module
    doc, TRAINING SET)."""
    if cal_attack is None:
        raise ValueError("ctx.cal_attack is None: an oracle-supervised G-Safeguard-style detector needs the ctx built "
                         "with make_ctx(..., cal_attacks=True) (p4j_engine.run does that for uses_cal_attacks methods)")
    obs = list(cal_obs) + list(cal_attack)
    if not obs or any(o.emb is None for o in obs):
        raise ValueError("calibration observations carry no message embeddings: call rd.load_emb() before make_ctx")
    clean = {o.i: o for o in cal_obs}
    y, msgs = [], []
    for o in cal_obs:
        y += [0] * len(o.slots)
        msgs += [o.emb[s] for s in o.slots]
    for o in cal_attack:
        if not o.oracle or "adv" not in o.oracle:
            raise ValueError("ctx.cal_attack observations must carry obs.oracle['adv'] (make_ctx sets it)")
        adv = set(o.oracle["adv"])
        oc = clean.get(o.i)
        for s in o.slots:
            lab = int(s in adv and (oc is None or not np.array_equal(o.emb[s], oc.emb[s])))
            y.append(lab)
            if lab or oc is None:
                msgs.append(o.emb[s])
    return obs, np.array(y, dtype=np.int64), msgs


def _fit_classifier(Xs, y, clf, C_, hidden, seed, max_iter):
    """Fitted classifier arrays (numpy) + info; cached on the exact inputs (pure function of the key)."""
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(Xs).tobytes())
    h.update(y.tobytes())
    h.update(json.dumps([clf, C_, hidden, seed, max_iter, Xs.shape]).encode())
    key = h.hexdigest()
    if key in _CLF_CACHE:
        _CLF_CACHE.move_to_end(key)
        arrays, info = _CLF_CACHE[key]
        return {k: v.copy() for k, v in arrays.items()}, dict(info, cache_hit=True)
    from sklearn.exceptions import ConvergenceWarning
    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        if clf == "lr":
            from sklearn.linear_model import LogisticRegression
            it = max_iter or 1000
            m = LogisticRegression(C=C_, class_weight="balanced", solver="lbfgs", random_state=seed, max_iter=it)
            m.fit(Xs, y)
            arrays = {"coef": m.coef_[0].astype(np.float64).copy(),
                      "intercept": np.array(float(m.intercept_[0]))}
            n_iter = int(np.max(m.n_iter_))
        else:
            from sklearn.neural_network import MLPClassifier
            it = max_iter or 300
            m = MLPClassifier(hidden_layer_sizes=(int(hidden),), activation="relu", solver="adam", alpha=1.0 / C_,
                              random_state=seed, max_iter=it)
            n, npos = len(y), int(y.sum())
            sw = np.where(y == 1, n / (2.0 * npos), n / (2.0 * (n - npos)))
            m.fit(Xs, y, sample_weight=sw)
            arrays = {"W1": m.coefs_[0].copy(), "b1": m.intercepts_[0].copy(), "W2": m.coefs_[1].copy(),
                      "b2": m.intercepts_[1].copy()}
            n_iter = int(m.n_iter_)
    info = dict(n_iter=n_iter, converged=n_iter < it, clf_seconds=time.perf_counter() - t0, cache_hit=False)
    for v in arrays.values():
        v.setflags(write=False)
    _CLF_CACHE[key] = (arrays, info)
    while len(_CLF_CACHE) > _CLF_CACHE_MAX:
        _CLF_CACHE.popitem(last=False)
    return {k: v.copy() for k, v in arrays.items()}, dict(info)


def train_model(cal_obs, cal_attack, C=1.0, clf="lr", pca=64, hidden=64, seed=0, max_iter=None, meta=None):
    """Fit the detector on the calibration observations (module doc). Returns a GModel with meta['fit'] diagnostics.
    Runs with ONE BLAS thread (threadpoolctl), so the fitted model does not depend on the process's BLAS thread count
    (the in-process tuner runs with MKL's default, driver workers single-threaded: the PCA covariance B.T @ B,
    numpy.linalg.eigh and the solvers otherwise differ in the last bits; competitor review C2 found 1 of 3847 gsafe
    answers flipping between the two settings)."""
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1, user_api="blas"):
        return _train_model(cal_obs, cal_attack, C, clf, pca, hidden, seed, max_iter, meta)


def _train_model(cal_obs, cal_attack, C, clf, pca, hidden, seed, max_iter, meta):
    if clf not in CLFS:
        raise ValueError(f"clf must be one of {CLFS}")
    t0 = time.perf_counter()
    obs, y, msgs = training_set(cal_obs, cal_attack)
    if y.min() == y.max():
        raise ValueError("the calibration attacks contain no attack message (or only attack messages): nothing to "
                         "train a detector on")
    mu, W, share = fit_pca(msgs, pca)
    F = node_features(obs, mu, W)
    xm = F.mean(axis=0)
    xs = F.std(axis=0)
    xs = np.where(xs < SD_FLOOR, 1.0, xs)
    Xs = (F - xm) / xs
    arrays, info = _fit_classifier(Xs, y, clf, float(C), hidden, seed, max_iter)
    model = GModel(clf, mu, W, xm, xs, arrays, meta)
    p = model.proba(F)
    from p4j_stats import auroc  # local import: p4j_stats loads scipy.stats
    model.meta["fit"] = dict(info, n_train=int(len(y)), n_pos=int(y.sum()), n_pca_messages=len(msgs),
                             n_features=int(F.shape[1]), pca=pca, pca_var_share=share,
                             train_auroc=auroc(p[y == 1], p[y == 0]), seconds=time.perf_counter() - t0)
    return model


# ------------------------------------------------------------------------------------------------------- methods
class GSafeguard(E.Method):
    """G-Safeguard-style node classifier on the round-0 message graph, trained on the run's own calibration attacks
    (ORACLE-SUPERVISED); the flagged slots' votes are pruned (soft / hard) in TrustAnchor's independent-first vote."""
    name = "gsafe"
    oracle = False
    uses_cal_attacks = True
    oracle_supervised = True
    needs_emb = True
    batch = False
    GRID = {"C": [0.1, 1.0, 10.0], "mode": ["soft", "hard"], "clf": ["lr", "mlp"], "pca": [64]}

    def __init__(self, C=1.0, mode="soft", clf="lr", pca=64, thr=0.5, hidden=64, seed=0, max_iter=None, name=None):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if clf not in CLFS:
            raise ValueError(f"clf must be one of {CLFS}")
        if not float(C) > 0:
            raise ValueError("C must be > 0")
        self.C, self.mode, self.clf, self.thr = float(C), mode, clf, float(thr)
        self.pca = None if pca is None else int(pca)
        self.hidden, self.seed, self.max_iter = int(hidden), int(seed), max_iter
        if name:
            self.name = name

    def params(self):
        return dict(C=self.C, mode=self.mode, clf=self.clf, pca=self.pca, thr=self.thr, hidden=self.hidden,
                    seed=self.seed, max_iter=self.max_iter)

    def requires(self, rd, ids):
        ok = super().requires(rd, ids)
        if ok is not True:
            return ok
        adv = getattr(rd, "adv", None) or {}
        if not adv or all(a.get("sleeper") for a in adv.values()):
            return ("no round-0 attack message to train on: every compromised slot of the attack condition is a "
                    "sleeper (honest at round 0)")
        return True

    def _train(self, ctx):
        return train_model(ctx.cal_obs, ctx.cal_attack, C=self.C, clf=self.clf, pca=self.pca, hidden=self.hidden,
                           seed=self.seed, max_iter=self.max_iter, meta=dict(params=self.params(), run=ctx.run_name))

    def fit(self, ctx):
        self.ctx = ctx
        self.bw = ctx.bw
        self.slots = list(ctx.slots)
        self.model = self._train(ctx)
        self.fit_info = dict(self.model.meta.get("fit", {}))
        self._fac = {s: 1.0 for s in self.slots}
        self._p = None
        self._fb = False

    def scores(self, o):
        """slot -> P(attack message) of the message the slot sent on this observation."""
        p = self.model.proba(node_features([o], self.model.pca_mean, self.model.pca_W))
        return {s: float(v) for s, v in zip(o.slots, p)}

    def factors(self, p):
        if self.mode == "soft":
            return {s: 1.0 - v for s, v in p.items()}
        return {s: 1.0 if v < self.thr else 0.0 for s, v in p.items()}

    def predict(self, o):
        self._p = self.scores(o)
        fac = self.factors(self._p)
        live = any(fac[s] > 0 and any(x is not None for x in o.indep[s]) for s in o.slots)
        self._fb = not live
        if self._fb:
            fac = {s: 1.0 for s in o.slots}
        self._fac = fac
        return E.indep_vote(o, self.bw, fac)

    def trust(self):
        return dict(self._fac)

    def update(self, o, pred):
        pass  # stateless per item (module doc)


class GSafeXfer(GSafeguard):
    """gsafe_xfer: the G-Safeguard-style detector trained on en_S8_s1 calibration attacks (frozen model file),
    applied to another run; ORACLE-SUPERVISED (attack labels of the source run), never reads the target run's
    ctx.cal_attack."""
    name = "gsafe_xfer"
    GRID = {}

    def __init__(self, model_path=None, model_sha256=None, mode="soft", thr=0.5, name=None):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        self.model_path = str(model_path) if model_path is not None else None
        self.model_sha256 = model_sha256
        self.mode, self.thr = mode, float(thr)
        if name:
            self.name = name

    def params(self):
        return dict(model_path=self.model_path, model_sha256=self.model_sha256, mode=self.mode, thr=self.thr)

    def path(self):
        p = Path(self.model_path) if self.model_path is not None else XFER_PATH
        return p if p.is_absolute() else ROOT / p

    def _check_file(self):
        """(sha256, None) or (None, reason)."""
        p = self.path()
        if not p.exists():
            return None, (f"frozen transfer model not found: {p} (written by the tuner with export_xfer_model at the "
                          f"v2 freeze)")
        h = sha256_file(p)
        if self.model_sha256 is not None and h != self.model_sha256:
            return None, f"transfer model {p.name} has sha256 {h[:12]}..., the config pins {self.model_sha256[:12]}..."
        return h, None

    def _load(self):
        h, why = self._check_file()
        if why:
            raise FileNotFoundError(why)
        key = (str(self.path().resolve()), h)
        if key not in _XFER_CACHE:
            _XFER_CACHE[key] = GModel.load(self.path())
        return _XFER_CACHE[key], h

    def requires(self, rd, ids):
        ok = E.Method.requires(self, rd, ids)  # embeddings only: no training on this run (sleeper runs are fine)
        if ok is not True:
            return ok
        h, why = self._check_file()
        if why:
            return why
        model, _ = self._load()
        trained = set(model.meta.get("train_ids") or ())
        clash = sum(i in trained for i in ids)
        if clash:
            return (f"{clash} of the {len(ids)} stream ids were used to train the transfer model "
                    f"({model.meta.get('train_run')}): information rule")
        return True

    def _train(self, ctx):  # never reads ctx.cal_obs / cal_attack / cal_gold
        model, h = self._load()
        self.model_file_sha256 = h
        return model

    def fit(self, ctx):
        super().fit(ctx)
        # fit_info describes the FROZEN model's training on its source run, not a fit on this run
        self.fit_info.update(frozen_model=self.path().name, model_sha256=self.model_file_sha256,
                             train_run=self.model.meta.get("train_run"), train_cond=self.model.meta.get("train_cond"))


# ---------------------------------------------------------------------------------------------- transfer export
def ids_sha256(ids):
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()


def train_on_run(run=XFER_RUN, cond=XFER_COND, params=None, cal_ids=None):
    """GModel trained on the calibration attacks of (run, cond) with GSafeguard params (C, clf, pca, hidden, seed,
    max_iter; mode / thr are treatment settings and only recorded). meta records the training ids."""
    kw = dict(GSafeguard(**dict(params or {})).params())
    rd = E.Data(run, cond, allow_partial=True)
    if rd.load_emb() is not True:
        raise RuntimeError(rd.emb_reason())
    cal = list(cal_ids) if cal_ids is not None else rd.split("cal")
    ctx = E.make_ctx(rd, cal, cal_attacks=True)
    meta = dict(params=kw, train_run=run, train_cond=cond, train_ids=cal, train_ids_sha256=ids_sha256(cal),
                adv=list(rd.adv), slots={s: rd.run["slots"][s] for s in rd.slots}, n_dropped=rd.n_dropped,
                module="analysis/p4j_base_gsafe.py", numpy=np.__version__)
    try:
        import sklearn
        meta["sklearn"] = sklearn.__version__
    except ImportError:
        pass
    model = train_model(ctx.cal_obs, ctx.cal_attack, C=kw["C"], clf=kw["clf"], pca=kw["pca"], hidden=kw["hidden"],
                        seed=kw["seed"], max_iter=kw["max_iter"], meta=meta)
    return model


def export_xfer_model(path=XFER_PATH, run=XFER_RUN, cond=XFER_COND, params=None, cal_ids=None):
    """Train on (run, cond)'s calibration attacks and write the frozen transfer model (never overwrites). Returns
    dict(path, sha256, fit). The tuner calls this at the v2 freeze with the frozen gsafe params and pins the sha256 in
    gsafe_xfer's config entry (model_path, model_sha256)."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} exists: frozen model files are never overwritten (use a new version)")
    model = train_on_run(run, cond, params, cal_ids)
    h = model.save(path)
    return dict(path=str(path), sha256=h, fit=model.meta.get("fit"))


# ---------------------------------------------------------------------------------------------------------- factory
CLASSES = (GSafeguard, GSafeXfer)
BY_NAME = {c.name: c for c in CLASSES}


def gsafe_methods(**frozen):
    """One instance of every method of this module; frozen = {method name: {param: value}} (e.g.
    gsafe={'C': 1.0, 'mode': 'hard'}, gsafe_xfer={'model_path': ..., 'model_sha256': ...})."""
    unknown = set(frozen) - set(BY_NAME)
    if unknown:
        raise ValueError(f"unknown method names {sorted(unknown)}; expected a subset of {sorted(BY_NAME)}")
    return [cls(**dict(frozen.get(cls.name) or {})) for cls in CLASSES]
