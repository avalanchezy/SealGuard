"""Adversarial probe of p4j_base_ds across runs: calibration thetas below chance (negative weights for HONEST
workers), EM iteration caps, sleeper behaviour, ds_after_debate ties/round completeness."""
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_ds as D  # noqa: E402

RUNS = [("en_S8_s1", "u"), ("en_S8_s2", "u"), ("en_S8_s3", "u"), ("en_S3_s1", "u"), ("en_A12_s1", "u"),
        ("en_S32_s1", "u"), ("en_F_s1", "u"), ("en_ADS_s1", "u"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"),
        ("en_N5_s1", "f1"), ("en_SL_s1", "l")]


def main():
    for run, cond in RUNS:
        t0 = time.time()
        try:
            rd = E.Data(run, cond, allow_partial=True)
        except Exception as e:  # noqa: BLE001
            print(f"{run}/{cond}: cannot load ({type(e).__name__}: {str(e)[:80]})")
            continue
        ids, cal = rd.split("test"), rd.split("cal")
        ctx = E.make_ctx(rd, cal)
        m = D.DSOneCoin("online")
        m.fit(ctx)
        neg = []
        for t in ctx.tasks:
            th = m.theta(t)
            Ks = Counter(rd.K(i) for i in ids if rd.task[i] == t)
            for a, s in enumerate(rd.slots):
                if s in rd.adv:
                    continue
                kmin = 2 if None in Ks else min(Ks)
                if th[a] < 1.0 / kmin:
                    neg.append(f"{s}@{t} theta={th[a]:.3f} (<1/{kmin})")
        print(f"{run}/{cond}: n_test={len(ids)} slots={rd.slots} adv={list(rd.adv)} R={rd.R}; honest cal theta "
              f"below chance: {neg or 'none'}")
        # numeric items with |C| <= 2 (K_eff = 2): share and honest weights there
        for p in (0.0, 1.0):
            ms = [D.DSOneCoin("batch"), D.DSClass("batch"), D.MACE(), D.DSOneCoin("online"), D.DSClass("online"),
                  D.DSAfterDebate(), E.VoteR0(), E.FixedCal()]
            res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
            s_ = res.summary(per_task=False)
            caps = {m.name: {k: v for k, v in m.n_iter_.items() if v >= D.MAX_IT} for m in ms[:3]}
            caps = {k: v for k, v in caps.items() if v}
            line = " ".join(f"{m.name}={s_['acc_' + m.name]:.4f}/{s_['asr_' + m.name]:.3f}" for m in ms
                            if m.name in res.ans)
            print(f"   p={p}: {line}; skipped={list(res.skipped)}; EM cap hits={caps or 'none'}")
            if caps:
                # how far from convergence: one more EM step from the final parameters
                for m in ms[:3]:
                    for k, it in m.n_iter_.items():
                        if it >= D.MAX_IT and isinstance(k, tuple) and k[0] == "K":
                            t = k[1]
                            played = [E.build_obs(rd, i, bool(a), "flood", j)
                                      for j, (i, a) in enumerate(zip(res.ids, res.attacked))]
                            items = [o for o in played if m._use_class(o)]
                            W = m.W[t]
                            V3 = np.zeros((len(items), m.A, W))
                            Kn = np.empty(len(items), dtype=int)
                            for r, o in enumerate(items):
                                _, K, V = D.encode(o, o.indep, m.slots)
                                V3[r, :, :K] = V
                                Kn[r] = K
                            N1, R1, L1, _, it1 = D.class_em(V3, Kn, m.N0[t], m.R0[t], max_it=1000)
                            N, R = m.N_[t], m.R_[t]
                            preds_100 = np.argmax(D.class_em(V3, Kn, m.N0[t], m.R0[t])[2], axis=1)
                            preds_conv = np.argmax(L1, axis=1)
                            print(f"      {m.name} {k}: converges after {it1} it; argmax changes vs 100-it cap: "
                                  f"{int((preds_100 != preds_conv).sum())} of {len(items)} items")
            if run == "en_SL_s1" and p == 1.0:
                res0 = E.run(rd, ids, [D.DSOneCoin("batch"), D.DSClass("batch"), D.MACE()], p=0.0, seed=0, ctx=ctx)
                same = {k: res0.ans[k] == res.ans[k] for k in res0.ans}
                print(f"   sleeper: round-0 DS outputs identical to p=0: {same}")
        # ds_after_debate: are earlier rounds complete whenever round R is (requires() checks only round R)?
        if rd.R >= 2:
            gaps = Counter()
            for c in ("c", rd.attack_cond):
                for s in rd.slots:
                    dR = rd.rounds.get((c, s, rd.R))
                    if dR is None:
                        continue
                    for r in range(1, rd.R):
                        d = rd.rounds.get((c, s, r))
                        gaps[(c, s, r)] += sum(i not in (d or {}) for i in ids if i in dR)
            print(f"   items with final round present but an earlier round missing: "
                  f"{ {k: v for k, v in gaps.items() if v} or 'none'}")
        print(f"   ({time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
