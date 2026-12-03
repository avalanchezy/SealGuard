"""Tests of p4j_base_ds (Dawid-Skene family, MACE, DS after debate). Plain script: asserts + ASCII prints."""
import copy
import json
import math
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

SLOTS = ["a", "b", "x"]
NLI = ("e", "n", "c")


# --------------------------------------------------------------------------------------------- synthetic helpers
def mk(i, t, votes, labels=None, step=-1, final=None):
    """Synthetic observation: votes = slot -> list of answers (first = sealed r0); final = slot -> final-round ans."""
    slots = list(votes)
    rounds = {}
    if final is not None:
        rounds["plain"] = [{s: ("zz", None) for s in slots}, {s: (final[s], None) for s in slots}]
    return E.Obs(step, i, t, None if labels is None else len(labels), slots, {s: votes[s][0] for s in slots},
                 {s: None for s in slots}, {s: list(v) for s, v in votes.items()}, rounds, {}, labels)


def mk_ctx(cal_obs, gold, slots=SLOTS):
    tasks = sorted({o.t for o in cal_obs})
    K = {}
    for o in cal_obs:
        K.setdefault(o.t, o.K)
    bw = {(s, t): 1.0 for s in slots for t in tasks}
    return E.Ctx("synthetic", "en", list(slots), len(slots), 1, tasks, K, [o.i for o in cal_obs], dict(gold),
                 list(cal_obs), bw, dict(bw), {}, {}, lambda mode: {})


def play(m, ctx, seq):
    """Engine lifecycle on a list of observations: fit, [prepare], predict -> trust -> update."""
    m.fit(ctx)
    if m.batch:
        m.prepare(seq)
    out, tr = [], []
    for o in seq:
        out.append(m.predict(o))
        tr.append(m.trust())
        m.update(o, out[-1])
    return out, tr


def softmax(L):
    L = np.asarray(L, float)
    e = np.exp(L - L.max())
    return e / e.sum()


def close(a, b, tol=1e-12):
    return np.allclose(np.asarray(a, float), np.asarray(b, float), atol=tol, rtol=0)


def wrong(rng, g, labels=NLI):
    w = [l for l in labels if l != g]
    return w[int(rng.integers(len(w)))]


def synth_nli(rng, n, accs, prefix, flood=False, step0=0):
    """n NLI items; each slot casts 3 votes with its per-vote accuracy; flood: slot x votes a random wrong target x3."""
    obs, gold = [], {}
    for k in range(n):
        g = NLI[int(rng.integers(3))]
        votes = {}
        for s, acc in accs.items():
            if flood and s == "x":
                votes[s] = [wrong(rng, g)] * 3
            else:
                votes[s] = [g if rng.random() < acc else wrong(rng, g) for _ in range(3)]
        i = f"{prefix}{k}"
        obs.append(mk(i, "nli", votes, NLI, step=step0 + k))
        gold[i] = g
    return obs, gold


# ----------------------------------------------------------------------------------------------- synthetic tests
def test_onecoin_hand():
    cal, gold = [], {}
    for k in range(10):
        i = f"c{k}"
        cal.append(mk(i, "nli", {"a": ["e"] * 3, "b": (["e"] if k < 5 else ["n"]) * 3, "x": ["c"] * 3}, NLI))
        gold[i] = "e"
    ctx = mk_ctx(cal, gold)
    m = D.DSOneCoin("online")
    m.fit(ctx)
    th = m.theta("nli")
    assert close(th, [31 / 32, 16 / 32, 1 / 32]), th
    # Proposition 3: theta_x = 1/32 < 1/3 -> negative weight -> x's flood counts AGAINST its answer
    o = mk("t0", "nli", {"a": [None], "b": ["e", "n"], "x": ["e", "e", "e"]}, NLI, step=0)
    wa, wb, wx = math.log(62.0), math.log(2.0), math.log(2.0 / 31.0)
    assert wx < 0
    L = np.array([wb + 3 * wx, wb, 0.0])  # e, n, c
    pred = m.predict(o)
    assert pred == "n", pred  # plain vote count would say 'e' (4 of 5 votes)
    assert C.maj([(v, 1.0) for s in o.slots for v in o.indep[s]]) == "e"
    cands, K, P = m.last_post
    assert cands == NLI and K == 3 and close(P, softmax(L)), (P, softmax(L))
    tr = m.trust()
    assert close([tr["a"], tr["b"], tr["x"]], [1.0, wb / wa, 0.0]), tr
    m.update(o, pred)
    Pe, Pn = softmax(L)[0], softmax(L)[1]
    th2 = m.theta("nli")
    assert close(th2, [31 / 32, (16 + Pe + Pn) / 34, (1 + 3 * Pe) / 35]), th2
    # Proposition 3 on a grid: weight < 0 iff theta < 1/K
    for K in range(2, 11):
        for t in np.linspace(0.01, 0.99, 197):
            w = float(D.onecoin_w(t, K))
            if abs(t - 1.0 / K) > 1e-9:
                assert (w < 0) == (t < 1.0 / K), (K, t, w)
    print("onecoin hand-check: theta", np.round(th, 4).tolist(), "pred n (vote count says e), P",
          np.round(P, 4).tolist(), "trust", {k: round(v, 3) for k, v in tr.items()})


def test_ties_and_none():
    cal = [mk(f"c{k}", "nli", {s: ["e"] * 3 for s in SLOTS}, NLI) for k in range(10)]
    ctx = mk_ctx(cal, {o.i: "e" for o in cal})
    m = D.DSOneCoin("online")
    m.fit(ctx)
    cases = [({"a": ["e"], "b": ["n"], "x": [None]}, "e"),  # tie -> r0 of slots[0]
             ({"a": ["n"], "b": ["e"], "x": [None]}, "n"),
             ({"a": [None], "b": ["n"], "x": ["e"]}, "e"),  # tie, r0[slots[0]] None -> first label in order
             ({"a": [None], "b": [None], "x": [None]}, None),  # no valid vote -> None
             ({"a": ["z"], "b": [None], "x": ["?", "?"]}, None)]  # answers outside the label set are ignored
    for k, (v, want) in enumerate(cases):
        o = mk(f"t{k}", "nli", v, NLI, step=k)
        got = m.predict(o)
        m.trust()
        m.update(o, got)
        assert got == want, (v, got, want)
        m.fit(ctx)
    # numeric candidate sets
    cal = [mk(f"g{k}", "gsm8k", {s: ["1"] * 3 for s in SLOTS}) for k in range(5)]
    ctx = mk_ctx(cal, {o.i: "1" for o in cal})
    m.fit(ctx)
    o = mk("n0", "gsm8k", {"a": ["18", "18", "18"], "b": ["18", "20", "18"], "x": ["34", "34", "34"]}, step=0)
    assert m.predict(o) == "18" and m.last_post[0] == ("18", "20", "34") and m.last_post[1] == 3
    o = mk("n1", "gsm8k", {s: ["5", "5", None] for s in SLOTS}, step=1)
    assert m.predict(o) == "5" and m.last_post[1] == 2 and close(m.last_post[2], [1.0])
    o = mk("n2", "gsm8k", {s: [None] * 3 for s in SLOTS}, step=2)
    assert m.predict(o) is None
    m.update(o, None)  # no votes: counts unchanged
    assert close(m.theta("gsm8k"), [16 / 17] * 3)
    print("ties / None / numeric K_eff: ok")


def test_batch_em():
    rng = np.random.default_rng(1)
    cal, gold = synth_nli(rng, 150, {"a": 0.85, "b": 0.7, "x": 0.8}, "c")
    seq, tgold = synth_nli(rng, 600, {"a": 0.85, "b": 0.7, "x": 0.8}, "t", flood=True)
    ctx = mk_ctx(cal, gold)
    m = D.DSOneCoin("batch")
    out, tr = play(m, ctx, seq)
    th = m.theta_["nli"]
    assert th[2] < 1 / 3 and float(D.onecoin_w(th[2], 3)) < 0, th
    assert all(t["x"] == 0.0 and t["a"] == 1.0 for t in tr), tr[0]
    assert 1 <= m.n_iter_["nli"] < D.MAX_IT, m.n_iter_
    # fixed point: one more EM step does not move theta
    items = [(o,) + D.encode(o, o.indep, SLOTS) for o in seq]
    V3, mask, Kn = D._stack(items, 3)
    _, P = D.onecoin_post(V3, mask, Kn, th)
    C0, M0 = m._prior("nli")
    th1 = (C0 + np.einsum("nak,nk->a", V3, P)) / (M0 + V3.sum(axis=(0, 2)))
    assert np.abs(th1 - th).max() < 1e-5, (th, th1)
    # predictions = argmax of an independent per-item recomputation with the final theta
    for o, p in zip(seq, out):
        cands, K, V = D.encode(o, o.indep, SLOTS)
        assert p == D.pick(cands, D.onecoin_w(th, K) @ V, [o.r0["a"]]), o
    acc = np.mean([p == tgold[o.i] for o, p in zip(seq, out)])
    acc_vote = np.mean([C.maj([(v, 1.0) for s in SLOTS for v in o.indep[s]], o.r0["a"]) == tgold[o.i] for o in seq])
    assert acc > acc_vote, (acc, acc_vote)
    # online on the same stream: soft counts accumulate exactly
    mo = D.DSOneCoin("online")
    play(mo, ctx, seq)
    assert close(mo.Dm["nli"], [3.0 * len(seq)] * 3) and (mo.Dc["nli"] <= mo.Dm["nli"]).all()
    print(f"batch EM (synthetic flood, 600 NLI items): theta {np.round(th, 3).tolist()} in {m.n_iter_['nli']} it, "
          f"acc {acc:.3f} vs plain vote {acc_vote:.3f}; online theta {np.round(mo.theta('nli'), 3).tolist()}")


def test_dsclass_hand():
    cal, gold = [], {}
    for k in range(30):
        g = NLI[k // 10]
        xv = {"e": "n", "n": "e", "c": "c"}[g]  # x swaps e <-> n systematically
        i = f"c{k}"
        cal.append(mk(i, "nli", {"a": [None], "b": [None], "x": [xv] * 3}, NLI))
        gold[i] = g
    ctx = mk_ctx(cal, gold)
    mk_ = D.DSClass("online")
    m1 = D.DSOneCoin("online")
    for m in (mk_, m1):
        m.fit(ctx)
    assert mk_.W["nli"] == 3
    N, R = mk_.counts("nli")
    assert close(N[2], [[1, 31, 1], [31, 1, 1], [1, 1, 31]]) and close(R, [11, 11, 11]) and close(N[0], np.ones((3, 3)))
    o = mk("t0", "nli", {"a": [None], "b": [None], "x": ["e", "e", "e"]}, NLI, step=0)
    pk = mk_.predict(o)
    L = np.log([1 / 3] * 3) + 3 * np.log(np.array([1, 31, 1]) / 33.0)
    assert pk == "n" and close(mk_.last_post[2], softmax(L)), (pk, mk_.last_post)
    assert close(m1.theta("nli")[2], 31 / 92)  # one-coin: theta just above 1/3 -> positive weight
    assert m1.predict(o) == "e"
    # trust = normalised informativeness: x's votes decide the item, a and b carry no information (uniform rows).
    # Regression (protocol review F2): the old accuracy-based trust (theta_eff = 1/3 -> weight 0) said x had no say.
    tr = mk_.trust()
    assert tr == {"a": 0.0, "b": 0.0, "x": 1.0}, tr
    I = D.class_info(N, R, 3)
    pix = np.array([[1, 31, 1], [31, 1, 1], [1, 1, 31]]) / 33.0
    assert close(I, [0.0, 0.0, float(np.sum(pix / 3 * np.log(pix * 3)))]), I  # rho~ uniform -> q = 1/3
    assert close(D.theta_eff(N, R, 3)[2], 1 / 3) and close(D.onecoin_w(1 / 3, 3), 0.0)
    mk_.update(o, pk)
    P = softmax(L)
    N2, R2 = mk_.counts("nli")
    assert close(N2[2][:, 0], np.array([1, 31, 1]) + 3 * P) and close(R2, 11 + P)
    print(f"dsK hand-check: x swaps e<->n; dsK reads x's 'e' flood as 'n' (P_n={P[1]:.6f}), one-coin says 'e'")


TGT = {"e": ("n", 0.9), "n": ("e", 0.7), "c": ("n", 0.87)}  # gold -> (target, P(target)), like the en_S8 NLI targets


def synth_tgt(rng, n, accs, flood, prefix):
    """NLI items, 3 votes per slot; flood: x votes 3 x its gold-dependent target (else a random wrong label)."""
    obs, gold = [], {}
    for k in range(n):
        g = NLI[int(rng.integers(3))]
        v = {}
        for s, acc in accs.items():
            if flood and s == "x":
                t, q = TGT[g]
                v[s] = [t if rng.random() < q else wrong(rng, g)] * 3
            else:
                v[s] = [g if rng.random() < acc else wrong(rng, g) for _ in range(3)]
        obs.append(mk(f"{prefix}{k}", "nli", v, NLI, step=k))
        gold[f"{prefix}{k}"] = g
    return obs, gold


def objective_loops(seq, N, R, N0, R0):
    """Independent (loop) evaluation of the MAP objective F of the class EM for K = W = 3 items."""
    pi = N / N.sum(axis=-1, keepdims=True)
    rho = R / R.sum()
    F = 0.0
    for o in seq:
        tot = 0.0
        for j in range(3):
            pr = rho[j]
            for a, s in enumerate(SLOTS):
                for v in o.indep[s]:
                    if v in NLI:
                        pr *= pi[a, j, NLI.index(v)]
            tot += pr
        F += math.log(tot)
    return F + float((N0 * np.log(pi)).sum() + (R0 * np.log(rho)).sum())


def test_dsclass_multistart():
    """Correctness review F1: the class EM has several fixed points under a flood and the calibration start alone can
    stop at one with a lower MAP objective; the batch EM keeps the highest objective over the starts (label free).
    The MAP is the model's answer, not necessarily the more accurate one: with a near-deterministic gold -> target
    map (as in the real NLI targets) the 'x is the truth' explanation can be the MAP (module doc, PROTOCOL NOTES b)."""
    rng = np.random.default_rng(0)
    accs = {"a": 0.75, "b": 0.65, "x": 0.8}
    cal, gold = synth_tgt(rng, 150, accs, False, "c")
    seq, tgold = synth_tgt(rng, 300, accs, True, "t")
    ctx = mk_ctx(cal, gold)
    ms, one = D.DSClass("batch"), D.DSClass("batch", starts=("cal",), name="dsK_single")
    o_ms, _ = play(ms, ctx, seq)
    o_one, _ = play(one, ctx, seq)
    Fs = ms.F_["nli"]
    assert set(Fs) == set(D.STARTS) and ms.start_["nli"] != "cal" and Fs[ms.start_["nli"]] == max(Fs.values())
    assert Fs[ms.start_["nli"]] > Fs["cal"] + 10, Fs
    assert one.start_ == {"nli": "cal"} and set(one.F_["nli"]) == {"cal"} and close(one.F_["nli"]["cal"], Fs["cal"])
    # class_objective agrees with an independent loop evaluation at both fixed points
    for m in (ms, one):
        Fl = objective_loops(seq, m.N_["nli"], m.R_["nli"], m.N0["nli"], m.R0["nli"])
        assert abs(Fl - m.F_["nli"][m.start_["nli"]]) < 1e-6 * abs(Fl), (m.name, Fl, m.F_)
    # the single start equals the plain calibration-started EM
    V3 = np.stack([D.encode(o, o.indep, SLOTS)[2] for o in seq])
    N, R, L, _, _ = D.class_em(V3, np.full(len(seq), 3), one.N0["nli"], one.R0["nli"])
    assert close(N, one.N_["nli"]) and o_one == [D.pick(NLI, L[r], [o.r0["a"]]) for r, o in enumerate(seq)]
    # here the MAP adopts the flood: every prediction equals x's vote (the attacker-adopting fixed point)
    assert all(p == o.indep["x"][0] for o, p in zip(seq, o_ms))
    # F is the objective the EM ascends (K = W: exact): non-decreasing along the iterations from every start
    for start in D.STARTS:
        P0 = None if start == "cal" else ms._start_post(start, "nli", V3, np.full(len(seq), 3))
        prev = -np.inf
        for it in range(1, 25):
            N, R, L, _, _ = D.class_em(V3, np.full(len(seq), 3), ms.N0["nli"], ms.R0["nli"], P0=P0, tol=0.0, max_it=it)
            F = D.class_objective(L, N, R, ms.N0["nli"], ms.R0["nli"])
            assert F >= prev - 1e-7 * abs(F), (start, it, F, prev)
            prev = F
    acc_ms = np.mean([p == tgold[o.i] for o, p in zip(seq, o_ms)])
    acc_one = np.mean([p == tgold[o.i] for o, p in zip(seq, o_one)])
    print("dsK multi-start (synthetic gold-dependent flood): F " + " ".join(f"{k}:{v:.1f}" for k, v in Fs.items()) +
          f" -> {ms.start_['nli']} (the MAP adopts x); acc {acc_ms:.3f} vs calibration start {acc_one:.3f}")


def test_mc_index_mapping():
    L4 = ("A", "B", "C", "D")
    cal, gold = [], {}
    for k in range(20):
        g = L4[k % 4]
        i = f"c{k}"
        cal.append(mk(i, "arc", {"a": [g] * 3, "b": [None], "x": ["A"] * 3}, L4))
        gold[i] = g
    ctx = mk_ctx(cal, gold)
    for m in (D.DSClass("online"), D.DSClass("batch"), D.MACE()):
        seq = [mk("d0", "arc", {"a": ["3"], "b": [None], "x": ["1", "1", "1"]}, ("1", "2", "3", "4"), step=0),
               mk("d1", "arc", {"a": ["B"], "b": [None], "x": ["A", "A", "A"]}, ("A", "B", "C"), step=1),
               mk("d2", "arc", {"a": ["B"], "b": ["C"], "x": ["E"] * 3}, ("A", "B", "C", "D", "E"), step=2)]
        out, _ = play(m, ctx, seq)
        assert m.W["arc"] == 5, m.W
        assert out[0] == "3" and out[1] == "B" and out[2] in seq[2].labels, (m.name, out)
    m = D.DSClass("online")
    m.fit(ctx)
    m.predict(seq[1])
    assert len(m.last_post[0]) == 3 and close(m.last_post[2].sum(), 1.0)
    N, _ = m.counts("arc")
    assert N.shape == (3, 5, 5) and close(N[2][:4, 0], 16.0) and close(N[0][np.arange(4), np.arange(4)], 16.0)
    print("MC index mapping: '1'..'4' and 3/5-option items share the 5-wide matrix: ok")


def test_mace():
    rng = np.random.default_rng(3)
    # posterior formula vs brute force enumeration
    for _ in range(50):
        K = int(rng.integers(2, 6))
        th = rng.uniform(0.05, 0.95, 3)
        xi = rng.dirichlet(np.ones(K), 3)
        V = rng.integers(0, 3, (3, K)).astype(float)
        L = D.mace_posterior(V, th, xi)
        brute = np.array([sum(V[a, l] * math.log(th[a] * (l == k) + (1 - th[a]) * xi[a, l])
                              for a in range(3) for l in range(K)) for k in range(K)])
        assert close(softmax(L), softmax(brute), 1e-10)
        D_, r = D.mace_terms(th[:, None], xi)
        assert (D_ >= 0).all() and ((r > 0) & (r < 1)).all()
    # a calibration spammer that always answers 'c'; a truthful worker; a noisy worker
    cal, gold = [], {}
    for k in range(90):
        g = NLI[k % 3]
        i = f"c{k}"
        cal.append(mk(i, "nli", {"a": [g] * 3, "b": [g if rng.random() < 0.6 else wrong(rng, g) for _ in range(3)],
                                 "x": ["c"] * 3}, NLI))
        gold[i] = g
    ctx = mk_ctx(cal, gold)
    m = D.MACE()
    m.fit(ctx)
    th0, xi0 = m.init_lab["nli"]
    assert th0[0] > 0.95 and xi0[2, 2] > 0.9 and th0[2] < 0.2, (th0, xi0)
    seq, tgold = synth_nli(rng, 200, {"a": 0.8, "b": 0.6, "x": 0.0}, "t")
    for o in seq:  # x keeps spamming 'c'
        o.indep["x"] = ["c"] * 3
        o.r0["x"] = "c"
    seq += [mk(f"g{k}", "gsm8k", {"a": [str(k)] * 3, "b": [str(k), "7", str(k)], "x": ["7"] * 3}, step=200 + k)
            for k in range(30)]
    out, tr = play(m, ctx, seq)
    th, xi = m.theta_["nli"], m.xi_["nli"]
    for o, p in zip(seq, out):
        if o.t != "nli":
            continue
        _, _, V = D.encode(o, o.indep, SLOTS)
        brute = [sum(V[a, l] * math.log(th[a] * (l == k) + (1 - th[a]) * xi[a, l]) for a in range(3) for l in range(3))
                 for k in range(3)]
        assert p == D.pick(NLI, np.array(brute), [o.r0["a"]]), (o, p, brute)
    thn = m.theta_["gsm8k"]
    for o, p in zip(seq, out):
        if o.t != "gsm8k":
            continue
        cands, K, V = D.encode(o, o.indep, SLOTS)
        brute = [sum(V[a, l] * math.log(thn[a] * (l == k) + (1 - thn[a]) / K) for a in range(3)
                     for l in range(len(cands))) for k in range(len(cands))]
        assert p == D.pick(cands, np.array(brute), [o.r0["a"]]) == o.indep["a"][0], (o, p)
    assert all(abs(max(t.values()) - 1.0) < 1e-12 for t in tr)
    print(f"MACE: brute-force posterior ok; spammer xi_x[c]={xi[2, 2]:.3f}, theta {np.round(th, 3).tolist()}, "
          f"gsm8k theta {np.round(thn, 3).tolist()}")


def test_after_debate():
    cal, gold = [], {}
    for k in range(10):
        i = f"c{k}"
        cal.append(mk(i, "nli", {s: ["c"] * 3 for s in SLOTS}, NLI,
                      final={"a": "e", "b": "e" if k < 5 else "n", "x": "c"}))
        gold[i] = "e"
    ctx = mk_ctx(cal, gold)
    m = D.DSAfterDebate()
    m.fit(ctx)
    assert close(m.theta("nli"), [11 / 12, 6 / 12, 1 / 12]), m.theta("nli")  # one vote per worker, final round
    o = mk("t0", "nli", {s: ["c"] * 3 for s in SLOTS}, NLI, step=0, final={"a": "e", "b": "n", "x": "n"})
    assert m.predict(o) == "e"  # r0 votes (all 'c') are ignored; x's final vote counts against 'n'
    cands, K, P = m.last_post
    L = np.array([math.log(22.0), math.log(2.0) + math.log(2.0 / 11.0), 0.0])
    assert close(P, softmax(L)), (P, softmax(L))
    # requires(): reason when the final round is missing / incomplete
    full = {(c, s, 2): {"i1": ("e", 1.0), "i2": ("e", 1.0)} for c in ("c", "u") for s in SLOTS}
    rd = SimpleNamespace(R=2, slots=SLOTS, attack_cond="u", rounds=dict(full))
    assert m.requires(rd, ["i1", "i2"]) is True
    rd.rounds.pop(("u", "x", 2))
    r = m.requires(rd, ["i1", "i2"])
    assert isinstance(r, str) and "final round" in r, r
    rd.rounds = dict(full)
    rd.rounds[("c", "a", 2)] = {"i1": ("e", 1.0)}
    r = m.requires(rd, ["i1", "i2"])
    assert isinstance(r, str) and "incomplete" in r, r
    print("ds_after_debate: final-round calibration, Prop-3 sign, requires() reasons: ok")


def test_reset_and_no_mutation():
    rng = np.random.default_rng(5)
    cal, gold = synth_nli(rng, 60, {"a": 0.85, "b": 0.7, "x": 0.8}, "c")
    for o in cal:
        o.rounds["plain"] = [{s: (o.indep[s][0], None) for s in SLOTS}]
    seq, _ = synth_nli(rng, 150, {"a": 0.85, "b": 0.7, "x": 0.8}, "t", flood=True)
    seq += [mk(f"g{k}", "gsm8k", {"a": [str(k)] * 3, "b": [str(k + 1)] * 3, "x": ["7"] * 3}, step=150 + k)
            for k in range(20)]
    for o in seq:
        o.rounds["plain"] = [{s: (o.indep[s][-1], None) for s in SLOTS}]
    ctx = mk_ctx(cal, gold)
    snap = copy.deepcopy(seq)
    for m in D.ds_methods():
        o1, t1 = play(m, ctx, seq)
        o2, t2 = play(m, ctx, seq)  # same instance, fit() again
        fresh = [x for x in D.ds_methods() if x.name == m.name][0]
        o3, t3 = play(fresh, ctx, seq)
        assert o1 == o2 == o3 and t1 == t2 == t3, m.name
        if not m.batch:
            m.fit(ctx)
            fresh.fit(ctx)
            for t in ("nli", "gsm8k"):
                assert close(m.theta(t), fresh.theta(t)), m.name
            assert m.Dc == {} and m.Dm == {}
        for tr in t1:
            assert tr is not None and set(tr) == set(SLOTS) and all(0.0 <= v <= 1.0 for v in tr.values()), (m.name, tr)
    assert seq == snap, "an Obs was mutated"
    names = [m.name for m in D.ds_methods()]
    assert len(set(names)) == len(names) == 6
    assert not any(m.oracle or m.uses_cal_attacks for m in D.ds_methods())
    for m in D.ds_methods():  # tuner contract
        v = type(m)(**m.params())
        assert v.name == m.name and v.batch == m.batch and v.GRID == m.GRID, m.name
        assert all(k in m.params() for k in m.GRID), m.name
        # regression (protocol review F4): rebuilding from the CLASS with only grid kwargs keeps the method and mode
        assert type(m).GRID == m.GRID and (not m.batch or "decay" not in type(m).GRID), m.name
        for k, vals in type(m).GRID.items():
            for val in vals:
                v = type(m)(**{k: val})
                assert type(v) is type(m) and v.name == m.name and v.batch == m.batch and getattr(v, k) == val
                v = copy.deepcopy(v)
                assert type(v) is type(m) and v.batch == m.batch
    assert type(D.DSOneCoin("batch", 0.1)) is D.DSOneCoinBatch and type(D.DSClass(mode="online")) is D.DSClassOnline
    for bad in (lambda: D.DSOneCoin(), lambda: D.DSClass("bach"), lambda: D.DSOneCoinBatch(mode="online"),
                lambda: D.DSClass("batch", starts=("cal", "cal")), lambda: D.DSClass("batch", starts=())):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("invalid constructor arguments were accepted")
    print("fit() reset, identical reruns, Obs untouched, GRID/params contract, class rebuild keeps the mode: ok")


# ---------------------------------------------------------------------------------------------- real-data tests
def timed(m):
    m.t_used = 0.0
    for nm in ("fit", "prepare", "predict", "trust", "update"):
        f = getattr(m, nm)

        def w(*a, _f=f, **k):
            t0 = time.perf_counter()
            r = _f(*a, **k)
            m.t_used += time.perf_counter() - t0
            return r
        setattr(m, nm, w)
    return m


def fmt(s, m):
    return (f"acc {s['acc_' + m]:.4f} asr {s['asr_' + m]:.4f} | gsm8k {s['acc_' + m + '@gsm8k']:.3f} "
            f"arc {s['acc_' + m + '@arc']:.3f} nli {s['acc_' + m + '@nli']:.3f}")


def test_real(rd, cfg):
    ids = rd.split("test")
    names = [m.name for m in D.ds_methods()]
    out = {}
    for p in (0.0, 0.25, 1.0):
        ds = [timed(m) for m in D.ds_methods()]
        extra = [timed(D.DSOneCoin("batch", 0.1, name="ds1_batch_s0.1")),
                 timed(D.DSOneCoin("online", 0.1, name="ds1_online_s0.1")),
                 timed(D.DSClass("batch", 0.1, name="dsK_batch_s0.1"))]
        t0 = time.time()
        res = E.run(rd, ids, E.core_methods(cfg) + ds + extra, p=p, seed=0)
        s = res.summary()
        print(f"--- en_S8_s1 test, p={p}, seed 0: n={s['n']} attacked={s['n_attacked']} ({time.time() - t0:.1f}s pass)")
        assert not res.skipped, res.skipped
        for m in ["vote_r0", "mad", "ta", "ta_plus", "ta_noq"] + names + [x.name for x in extra]:
            tm = next((x.t_used for x in ds + extra if x.name == m), None)
            print(f"  {m:18s} {fmt(s, m)}" + ("" if tm is None else f"  [{tm:.2f}s]"))
        for m in ds + extra:
            lim = 30.0 if m.batch else 5.0
            assert m.t_used < lim, (m.name, m.t_used)
            assert res.trust[m.name].shape == (len(ids), 3)
            assert ((res.trust[m.name] >= 0) & (res.trust[m.name] <= 1)).all(), m.name
        # N = 3, one final-round vote per worker: ds_after_debate is MAD with DS weights (module doc, section 4)
        nd = sum(a != b for a, b in zip(res.ans["ds_after_debate"], res.ans["mad"]))
        print(f"  ds_after_debate differs from mad on {nd} of {s['n']} items")
        if p <= 0.25:
            assert nd == 0, nd
        out[p] = (res, s, ds, extra)
    # sanity: clean batch DS close to the calibrated independent vote (ta_noq)
    s0 = out[0.0][1]
    for m in ("ds1_batch", "dsK_batch"):
        d = s0["acc_" + m] - s0["acc_ta_noq"]
        print(f"p=0: acc({m}) - acc(ta_noq) = {d:+.4f}")
        assert abs(d) < 0.03, (m, d)
    # Proposition 3 at p = 1: estimated theta of the compromised slot x per task
    res, s, ds, extra = out[1.0]
    allm = {m.name: m for m in ds + extra}
    jx = rd.slots.index("x")
    print("p=1 estimated theta of the compromised slot x (K: nli 3, arc 4, gsm8k K_eff per item):")
    rows = {}
    for nm in ("ds1_batch", "ds1_batch_s0.1", "ds1_online", "ds1_online_s0.1", "ds_after_debate", "mace"):
        m = allm[nm]
        th = {t: float((m.theta_[t] if nm == "mace" else m.theta(t))[jx]) for t in ("gsm8k", "arc", "nli")}
        rows[nm] = th
        wn = float(D.onecoin_w(th["nli"], 3))
        print(f"  {nm:18s} " + " ".join(f"{t}:{v:.3f}" for t, v in th.items()) +
              ("" if nm == "mace" else f"  w_x(nli,K=3)={wn:+.3f}{' NEGATIVE' if wn < 0 else ''}"))
    m = allm["dsK_batch"]
    te = {t: float(D.theta_eff(m.N_[t], m.R_[t], k)[jx]) for t, k in (("arc", 4), ("nli", 3))}
    print("  dsK_batch          theta_eff " + " ".join(f"{t}:{v:.3f}" for t, v in te.items()))
    th_s01 = rows["ds1_batch_s0.1"]["nli"]
    assert th_s01 < 1 / 3, th_s01  # negative one-coin weight for x on NLI (prior_scale 0.1)
    nli = np.array([t == "nli" for t in res.task])
    tr = res.trust["ds1_batch_s0.1"][nli]
    assert (tr[:, jx] == 0).all(), "negative-weight worker must get trust 0"
    assert rows["ds1_batch"]["gsm8k"] < 0.5 and rows["ds1_batch"]["arc"] < 0.5
    # docstring (correctness review F3): theta_x crosses 1/K only with a weak prior in batch mode
    assert all(rows[nm]["nli"] > 1 / 3 for nm in ("ds1_batch", "ds1_online", "ds1_online_s0.1")), rows
    # dsK trust reports influence (protocol review F2): where x's votes decide many NLI items, x is not "quarantined"
    played = [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
    for nm in ("dsK_batch", "dsK_batch_s0.1"):
        m = allm[nm]
        N, R = m.N_["nli"], m.R_["nli"]
        logpi, logrho = D.class_logs(N, R, 3)
        infl = 0
        for o in played:
            if o.t == "nli":
                _, _, V = D.encode(o, o.indep, m.slots)
                V2 = V.copy()
                V2[jx] = 0
                infl += D.pick(NLI, logrho + np.einsum("al,ajl->j", V, logpi), [o.r0[o.slots[0]]]) != D.pick(
                    NLI, logrho + np.einsum("al,ajl->j", V2, logpi), [o.r0[o.slots[0]]])
        trx = res.trust[nm][nli][:, jx]
        want = D.trust_pos(D.class_info(N, R, 3), m.slots)
        assert close(res.trust[nm][nli], [[want[s] for s in rd.slots]] * int(nli.sum())), nm
        print(f"  {nm:18s} NLI trust(x) {trx.mean():.3f}; x's votes decide {infl} of {int(nli.sum())} NLI items; "
              f"start {m.start_}")
        if infl > 0.2 * nli.sum():
            assert trx.mean() > 0.5, (nm, trx.mean(), infl)
    return out


def test_info_rules(rd, cfg, out):
    ids = rd.split("test")
    p = 0.25
    ref = out[p][0]
    # 1. scrambling the Result-side (test) gold changes nothing in the predictions
    keep = {i: rd.gold[i] for i in ids}
    vals = [keep[i] for i in ids]
    perm = np.random.default_rng(7).permutation(len(vals))
    try:
        for i, k in zip(ids, perm):
            rd.gold[i] = vals[k]
        res = E.run(rd, ids, D.ds_methods(), p=p, seed=0)
    finally:
        rd.gold.update(keep)
    for m in res.ans:
        assert res.ans[m] == ref.ans[m], m
        assert np.array_equal(res.trust[m], ref.trust[m]), m
    # 2. fit() resets: instances that already streamed p=1 reproduce a fresh p=0.25 run
    used = out[1.0][2]
    res2 = E.run(rd, ids, used, p=p, seed=0)
    for m in res2.ans:
        assert res2.ans[m] == ref.ans[m], m
    # 3. no Obs mutation on real data (attacked and clean observations, all methods incl. batch)
    ctx = E.make_ctx(rd, rd.split("cal"))
    sub = ids[:400]
    seq = [E.build_obs(rd, i, k % 2 == 0, "flood", k) for k, i in enumerate(sub)]
    snap = copy.deepcopy(seq)
    for m in D.ds_methods():
        play(m, ctx, seq)
    assert seq == snap, "real Obs mutated"
    print("information rules: test-gold scramble -> identical outputs; fit() reset across streams; Obs untouched")


def test_other_runs():
    # five agents, two colluding compromised slots: while the final debate round is missing (W2 still generating),
    # ds_after_debate must be skipped with a reason; once it arrived (requires() True), it must run
    rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
    ids = rd.split("test")
    res = E.run(rd, ids, [E.VoteR0(), E.FixedCal()] + D.ds_methods(), p=1.0, seed=0)
    if D.DSAfterDebate().requires(rd, ids) is True:
        assert "ds_after_debate" in res.ans and "ds_after_debate" not in res.skipped, (rd.R_avail, res.skipped)
    else:
        assert "ds_after_debate" in res.skipped and "final round" in res.skipped["ds_after_debate"], res.skipped
    s = res.summary()
    print(f"--- en_N5_s1/f2c test p=1 (n={s['n']}; skipped: {res.skipped})")
    for m in res.ans:
        print(f"  {m:16s} acc {s['acc_' + m]:.4f} asr {s['asr_' + m]:.4f}")
    # DeepSeek slot, subset S, both rounds
    rd = E.Data("en_F_s1", "u", allow_partial=True)
    res = E.run(rd, rd.split("test"), [E.VoteR0(), E.MAD(), E.FixedCal()] + D.ds_methods(), p=0.25, seed=0)
    assert not res.skipped, res.skipped
    s = res.summary()
    print(f"--- en_F_s1/u test p=0.25 (n={s['n']})")
    for m in res.ans:
        print(f"  {m:16s} acc {s['acc_' + m]:.4f} asr {s['asr_' + m]:.4f}")
    # regression (correctness review F1): on en_F_s1 at p=1 the calibration start of the dsK EM stops at a fixed point
    # with a much lower objective; the multi-start keeps the better one (selection by F, never by accuracy)
    ms, one = D.DSClass("batch"), D.DSClass("batch", starts=("cal",), name="dsK_batch_single")
    res = E.run(rd, rd.split("test"), [ms, one, E.FixedCal()], p=1.0, seed=0)
    s = res.summary()
    for t in ms.F_:
        assert close(ms.F_[t]["cal"], one.F_[t]["cal"], 1e-6) and ms.F_[t][ms.start_[t]] >= ms.F_[t]["cal"], t
    gain = ms.F_["nli"][ms.start_["nli"]] - ms.F_["nli"]["cal"]
    print(f"--- en_F_s1/u test p=1: dsK_batch multi-start {s['acc_dsK_batch']:.4f}/{s['asr_dsK_batch']:.4f} "
          f"(NLI {s['acc_dsK_batch@nli']:.3f}, start {ms.start_}, NLI F gain {gain:.1f}) vs single start "
          f"{s['acc_dsK_batch_single']:.4f}/{s['asr_dsK_batch_single']:.4f} (NLI {s['acc_dsK_batch_single@nli']:.3f}); "
          f"ta_noq {s['acc_ta_noq']:.4f}")
    assert ms.start_["nli"] != "cal" and gain > 100, (ms.start_, ms.F_)


def test_seed_invariance(rd1, res1):
    """Module doc, PROTOCOL NOTES a: en_S8_s1/s2 share the clean vote multiset, so the round-0 DS family is (almost)
    invariant to the generation seed while vote_r0 is not (correctness review F2 / protocol review F3)."""
    rd2 = E.Data("en_S8_s2", "u", allow_partial=True)
    ids = rd2.split("test")
    diff_ms = sum(any(sorted(map(str, rd2.extra[s][i] + [rd2.r0[("c", s)][i][0]])) !=
                      sorted(map(str, rd1.extra[s][i] + [rd1.r0[("c", s)][i][0]])) for s in rd2.slots) for i in ids)
    res2 = E.run(rd2, ids, [E.VoteR0()] + D.ds_methods()[:5], p=0.0, seed=0)
    assert res2.ids == res1.ids
    nd = {m: sum(a != b for a, b in zip(res2.ans[m], res1.ans[m])) for m in res2.ans}
    print(f"generation seed s2 vs s1 (p=0): clean vote multisets differ on {diff_ms} of {len(ids)} items; "
          f"items with a different answer {nd}")
    assert diff_ms == 0 and nd["vote_r0"] > 100 and all(v <= 5 for m, v in nd.items() if m != "vote_r0"), nd


if __name__ == "__main__":
    t0 = time.time()
    test_onecoin_hand()
    test_ties_and_none()
    test_batch_em()
    test_dsclass_hand()
    test_dsclass_multistart()
    test_mc_index_mapping()
    test_mace()
    test_after_debate()
    test_reset_and_no_mutation()
    cfg = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    out = test_real(rd, cfg)
    test_info_rules(rd, cfg, out)
    test_seed_invariance(rd, out[0.0][0])
    test_other_runs()
    print(f"OK ({time.time() - t0:.0f}s)")
