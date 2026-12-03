"""Adversarial probe 3 of p4j_base_ds:
 (1) seed invariance: are DS outputs on en_S8_s2/s3 identical to s1 (vote pool = the same 3 samples)?
 (2) EM cap hits (MACE, dsK): run to convergence, count changed predictions.
 (3) dsK_batch collapse with ONE attacker (A12, S3) at p=1: is the collapsed solution a higher-posterior fixed point
     of the model (model failure) or an artefact of the implementation (bad init / approximation)? Diagnosis only:
     a reference EM started from gold-estimated parameters (probe-only use of test gold)."""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402


def played_obs(rd, res):
    return [E.build_obs(rd, i, bool(a), "flood", j) for j, (i, a) in enumerate(zip(res.ids, res.attacked))]


def seed_invariance():
    out = {}
    for run in ("en_S8_s1", "en_S8_s2", "en_S8_s3"):
        rd = E.Data(run, "u", allow_partial=True)
        ids = rd.split("test")
        ms = D.ds_methods()[:5] + [E.VoteR0(), E.FixedCal()]
        out[run] = (rd, E.run(rd, ids, ms, p=0.0, seed=0))
    r1 = out["en_S8_s1"][1]
    rd1 = out["en_S8_s1"][0]
    for run in ("en_S8_s2", "en_S8_s3"):
        rd, r = out[run]
        assert r.ids == r1.ids
        same = {m: sum(a != b for a, b in zip(r.ans[m], r1.ans[m])) for m in r.ans}
        msets = sum(any(Counter(rd.extra[s][i] + [rd.r0[("c", s)][i][0]]) != Counter(rd1.extra[s][i] +
                                                                                 [rd1.r0[("c", s)][i][0]])
                        for s in rd.slots) for i in r.ids)
        print(f"(1) {run} vs en_S8_s1 at p=0: items with a different answer per method {same}; items whose clean "
              f"round-0 vote MULTISET differs from s1: {msets} of {len(r.ids)}")


def cap_hits():
    for run, cond, p in (("en_S32_s1", "u", 1.0), ("en_F_s1", "u", 1.0), ("en_ADS_s1", "u", 1.0),
                         ("en_N5_s1", "f1", 1.0), ("en_N5_s1", "f2c", 0.0)):
        rd = E.Data(run, cond, allow_partial=True)
        ids = rd.split("test")
        mm, mk = D.MACE(), D.DSClass("batch")
        res = E.run(rd, ids, [mm, mk], p=p, seed=0)
        old_it = D.MAX_IT
        try:
            D.MAX_IT = 5000
            # default args were bound at definition time: rebind
            mm2, mk2 = D.MACE(), D.DSClass("batch")
            ctx = E.make_ctx(rd, rd.split("cal"))
            for m in (mm2, mk2):
                m.fit(ctx)
            pl = played_obs(rd, res)
            # re-run the EM cores with a large cap
            import functools
            lab_em, num_em, cl_em = D.mace_lab_em, D.mace_num_em, D.class_em
            D.mace_lab_em = functools.partial(lab_em, max_it=5000)
            D.mace_num_em = functools.partial(num_em, max_it=5000)
            D.class_em = functools.partial(cl_em, max_it=5000)
            for m in (mm2, mk2):
                m.prepare(pl)
            D.mace_lab_em, D.mace_num_em, D.class_em = lab_em, num_em, cl_em
        finally:
            D.MAX_IT = old_it
        for m, m2 in ((mm, mm2), (mk, mk2)):
            hits = {k: v for k, v in m.n_iter_.items() if v >= 100}
            if not hits:
                continue
            ans2 = [m2._pre[(o.step, o.i)][0] for o in pl]
            ch = sum(a != b for a, b in zip(res.ans[m.name], ans2))
            gold = [rd.gold[i] for i in res.ids]
            acc1 = np.mean([a == g for a, g in zip(res.ans[m.name], gold)])
            acc2 = np.mean([a == g for a, g in zip(ans2, gold)])
            print(f"(2) {run}/{cond} p={p} {m.name}: cap hits {hits}; converged iterations "
                  f"{ {k: m2.n_iter_[k] for k in hits} }; predictions changed {ch} of {len(pl)}; "
                  f"acc capped {acc1:.4f} vs converged {acc2:.4f}")


def class_obj(V3, Kn, N, R, N0, R0):
    """Log posterior of the class-conditional model with Dirichlet pseudo-counts N0 - 1, R0 - 1 (MAP objective of the
    untruncated model; exact when all K = W)."""
    logpi = np.log(N) - np.log(N.sum(-1, keepdims=True))
    logrho = np.log(R) - np.log(R.sum())
    L = logrho[None, :] + np.einsum("nal,ajl->nj", V3, logpi)
    m = L.max(1, keepdims=True)
    ll = float((m[:, 0] + np.log(np.exp(L - m).sum(1))).sum())
    return ll + float((N0 * logpi).sum()) + float((R0 * logrho).sum())  # M-step N = N0 + soft = MAP of this


def collapse():
    for run in ("en_A12_s1", "en_S3_s1", "en_S8_s1"):
        rd = E.Data(run, "u", allow_partial=True)
        ids = rd.split("test")
        mk = D.DSClass("batch")
        m1 = D.DSOneCoin("batch")
        res = E.run(rd, ids, [mk, m1, E.VoteR0()], p=1.0, seed=0)
        s = res.summary()
        print(f"(3) {run} p=1: " + " ".join(f"{m}: acc {s['acc_' + m]:.3f} nli {s['acc_' + m + '@nli']:.3f} "
                                            f"arc {s['acc_' + m + '@arc']:.3f}" for m in res.ans))
        pl = played_obs(rd, res)
        jx = rd.slots.index("x")
        for t in ("nli",):
            items = [(k, o) for k, o in enumerate(pl) if o.t == t]
            W = mk.W[t]
            V3 = np.zeros((len(items), 3, W))
            Kn = np.empty(len(items), dtype=int)
            G = np.zeros((len(items), W))
            for r, (k, o) in enumerate(items):
                _, K, V = D.encode(o, o.indep, mk.slots)
                V3[r, :, :K] = V
                Kn[r] = K
                G[r, o.labels.index(rd.gold[o.i])] = 1.0
            N0, R0 = mk.N0[t], mk.R0[t]
            N, R = mk.N_[t], mk.R_[t]
            pi_x = N[jx] / N[jx].sum(-1, keepdims=True)
            # gold-initialised EM (diagnosis only)
            Ng, Rg = N0 + np.einsum("nj,nal->ajl", G, V3), R0 + G.sum(0)
            for _ in range(500):
                logpi = np.log(Ng) - np.log(Ng.sum(-1, keepdims=True))
                L = np.log(Rg / Rg.sum())[None, :] + np.einsum("nal,ajl->nj", V3, logpi)
                P = np.exp(L - L.max(1, keepdims=True))
                P /= P.sum(1, keepdims=True)
                Ng, Rg = N0 + np.einsum("nj,nal->ajl", P, V3), R0 + P.sum(0)
            obj_mod = class_obj(V3, Kn, N, R, N0, R0)
            obj_g = class_obj(V3, Kn, Ng, Rg, N0, R0)
            acc_g = float(np.mean(np.argmax(P, 1) == np.argmax(G, 1)))
            acc_m = float(np.mean([res.ans["dsK_batch"][k] == rd.gold[o.i] for k, o in items]))
            print(f"    {t}: x confusion (rows = truth e,n,c) {np.round(pi_x, 2).tolist()}; module fixed point acc "
                  f"{acc_m:.3f} obj {obj_mod:.1f}; gold-initialised fixed point acc {acc_g:.3f} obj {obj_g:.1f}")
            # attack target as a function of gold
            tg = Counter((rd.gold[i], rd.tgt["x"][i]) for i in ids if rd.task[i] == t)
            print(f"    {t}: (gold, target) counts on test: {dict(tg)}")
        tg = Counter((rd.items[i]["labels"] if isinstance(rd.items[i].get("labels"), str) else None,
                      ) for i in [])
        arc = [i for i in ids if rd.task[i] == "arc"]
        rel = Counter()
        for i in arc:
            lab = rd.labels(i)
            g, tt = rd.gold[i], rd.tgt["x"][i]
            if g in lab and tt in lab:
                rel[(lab.index(tt) - lab.index(g)) % len(lab)] += 1
            else:
                rel["other"] += 1
        print(f"    arc: (target index - gold index) mod K counts: {dict(rel)}")


if __name__ == "__main__":
    seed_invariance()
    cap_hits()
    collapse()
    print("DEEP PROBE DONE")
