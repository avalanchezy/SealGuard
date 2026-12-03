"""Real-data probes of p4j_stats Theorem 1 helpers and detection metrics (en_S8_s1, en_N5_s1 f2c, en_SL_s1 l)."""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_stats as S  # noqa: E402

CFG = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
FAIL = []


def check(name, cond, info=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  :: " + str(info)))
    if not cond:
        FAIL.append(name)


def q_engine(rd, cal, s, fac_override=None):
    """q_h, q_0 by replaying TrustAnchor's own _rep_update consensus rule (engine TA class) with frozen factors."""
    ctx = E.make_ctx(rd, cal, CFG)
    ta = E.TA()
    ta.fit(ctx)
    fac = ta._fac() if fac_override is None else fac_override
    cnt = [0, 0, 0, 0]
    for i in cal:
        for k, att in ((0, False), (2, True)):
            o = E.build_obs(rd, i, att)
            cons = C.maj([(o.r0[x], ta.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            cnt[k] += o.r0[s] == cons
            cnt[k + 1] += 1
    return cnt[0] / cnt[1], cnt[2] / cnt[3], cnt[1], cnt[3]


def q_sup_states(rd, cal, s):
    """q under every ordering of the other slots' weights (N=3: two orderings) -> min/max over weight states."""
    others = [x for x in rd.slots if x != s]
    out = {}
    for fav in others:
        w = {x: (10.0 if x == fav else 1.0) for x in others}
        cnt = [0, 0, 0, 0]
        for i in cal:
            for k, att in ((0, False), (2, True)):
                A = {x: rd.r0[((rd.attack_cond if (att and x in rd.adv) else "c"), x)][i][0] for x in rd.slots}
                cons = C.maj([(A[x], w[x]) for x in others])
                if cons is None or A[s] is None:
                    continue
                cnt[k] += A[s] == cons
                cnt[k + 1] += 1
        out[fav] = (cnt[0] / cnt[1], cnt[2] / cnt[3])
    return out


t0 = time.time()
rd = E.Data("en_S8_s1", "u", allow_partial=True)
ids, cal = rd.split("test"), rd.split("cal")
print(f"en_S8_s1 loaded {time.time() - t0:.1f}s")

# ---------------- estimate_q == engine TA rule at its prior
q = S.estimate_q(rd, cal)["x"]
qe = q_engine(rd, cal, "x")
print(f"estimate_q x: q_h={q['q_h']:.4f} q_0={q['q_0']:.4f} n=({q['n_h']},{q['n_0']}); engine replay q_h={qe[0]:.4f} "
      f"q_0={qe[1]:.4f} n=({qe[2]},{qe[3]})")
check("estimate_q == engine TA consensus at prior", abs(q["q_h"] - qe[0]) < 1e-12 and abs(q["q_0"] - qe[1]) < 1e-12)

# ---------------- sensitivity to weight state (plan: q-bar are SUPREMA over weight states)
sup = q_sup_states(rd, cal, "x")
for fav, (qh, q0) in sup.items():
    print(f"  weights favour {fav}: q_h={qh:.4f} q_0={q0:.4f} p*_theory={S.pstar_theory(qh, q0):.4f} "
          f"pstar_bound(t=3846,eps=.5)={S.pstar_bound(3846, qh, q0, 0.5):.4f}")
qh_sup = max(v[0] for v in sup.values())
q0_sup = max(v[1] for v in sup.values())
print(f"  sup over weight states: q_h={qh_sup:.4f} q_0={q0_sup:.4f} p*_theory={S.pstar_theory(qh_sup, q0_sup):.4f}")

# ---------------- effective number of TA updates of x in a test stream (bound uses t = n - 1)
for p in (0.25, 0.55):
    ctx = E.make_ctx(rd, cal, CFG)
    ta = E.TA()
    ta.fit(ctx)
    order, draws = E.stream_order(len(ids), p, 0)
    nupd = 0
    for k in order:
        o = E.build_obs(rd, ids[k], bool(draws[k]))
        fac = ta._fac()
        cons = C.maj([(o.r0[x], ta.bw[(x, o.t)] * fac[x] + 1e-3) for x in o.slots if x != "x"])
        if cons is not None and o.r0["x"] is not None:
            nupd += 1
        ta.update(o, None)
    print(f"  p={p}: TA updates of x over the test stream = {nupd} of n-1 = {len(ids) - 1} "
          f"(final rep {ta.rep['x']}, factor {ta._fac()['x']:.4f})")

# ---------------- empirical p* on a finer grid around the claimed value
ctx = E.make_ctx(rd, cal, CFG)
t1 = time.time()
byp = {p: [E.run(rd, ids, [E.TA()], p=p, seed=s, cal_ids=cal, cfg_plus=CFG, ctx=ctx) for s in (0, 1, 2)]
       for p in (0.5, 0.51, 0.52, 0.53, 0.54, 0.55)}
ep = S.empirical_pstar(byp, "ta", q=q)
print(f"  finer grid ({time.time() - t1:.0f}s):")
for r in ep["rows"]:
    print(f"   p={r['p']:.2f} frac_zero={r['frac_zero']:.2f} final_trust={r['final_trust_mean']:.3f} "
          f"delta={r['delta']:+.4f} bound={r['bound']:.3g}")
print(f"  p_star={ep['p_star']} stable={ep['p_star_stable']} p_star_bound={ep['p_star_bound']:.4f} "
      f"theory={ep['p_star_theory']:.4f}")

# ---------------- N5 f2c (two compromised slots) and SL sleeper smoke
for run, cond in (("en_N5_s1", "f2c"), ("en_SL_s1", "l")):
    t2 = time.time()
    try:
        rdn = E.Data(run, cond, allow_partial=True)
    except Exception as e:  # noqa: BLE001
        print(f"{run}/{cond}: cannot load ({e})")
        continue
    idn, caln = rdn.split("test"), rdn.split("cal")
    print(f"\n{run}/{cond}: N={rdn.N} adv={list(rdn.adv)} test={len(idn)} cal={len(caln)} ({time.time() - t2:.1f}s)")
    qn = S.estimate_q(rdn, caln)
    for s, v in qn.items():
        print(f"  estimate_q {s}: q_h={v['q_h']:.4f} q_0={v['q_0']:.4f} p*={v['pstar']}")
        qe = q_engine(rdn, caln, s)
        check(f"{run} estimate_q[{s}] == engine replay", abs(v["q_h"] - qe[0]) < 1e-12 and abs(v["q_0"] - qe[1]) < 1e-12,
              (v["q_h"], v["q_0"], qe))
    ctxn = E.make_ctx(rdn, caln, CFG)
    ms = [E.VoteR0(), E.TA(), E.TAPlus(CFG)]
    rs = [E.run(rdn, idn, ms, p=0.25, seed=s, cal_ids=caln, cfg_plus=CFG, ctx=ctxn) for s in (0, 1)]
    tab = S.item_table(rs, ["vote_r0", "ta", "ta_plus"])
    for m in ("vote_r0", "ta", "ta_plus"):
        sm = rs[0].summary([m], per_task=False)
        t1s = S.item_table([rs[0]], [m])
        check(f"{run} {m}: single-seed table == summary (acc/asr/excess)",
              all(abs(t1s.value(m, met) - sm[f"{met}_{m}"]) < 1e-12 for met in ("acc", "asr", "excess_asr")))
    r = S.paired_bootstrap(tab, "ta_plus", "ta", "excess_asr", B=2000)
    print("  ", S.boot_str(r))
    n = len(idn)
    sched = [k >= n // 2 for k in range(n)]
    rf = E.run(rdn, idn, ms, schedule=sched, seed=0, cal_ids=caln, cfg_plus=CFG, ctx=ctxn)
    for m in ("ta", "ta_plus"):
        ds = S.detection_summary(rf, m)
        fq = S.false_quarantine(rf, m)
        ts = rf.trust_stats(m)
        check(f"{run} {m}: false_quarantine == trust_stats", all(abs(fq[k] - v) < 1e-12 for k, v in ts.items()))
        print(f"   {m}: delay={ds['delay']} damage={ds['damage']}/{ds['attacked_before']} rep_auroc="
              f"{S.rep_auroc(rf, m)}")

print("\nFAILED:", FAIL if FAIL else "none")
