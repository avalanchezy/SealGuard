"""Faithfulness probe (ablations, lens: paper fidelity / straw man / grid fairness): ta_asym burn-in.

DynaTrust (arXiv:2603.15661v1) Sec. 5.4: "occasional malicious actions do not immediately trigger isolation, allowing
the system to tolerate temporary deviations"; Fig. 4 / Sec. 5.4: attacks at turns 7 and 34 drop trust but isolation
only happens at turn 69 under sustained attack. Sec. 4.1: "Each agent's trust score is initialized to 1.0."

The module's prior (.95, .25) (T0 = .79) gives, after ONE unsafe verdict on the first judged item,
T = .95 / (1.2 + Psi) <= .297 < tau_iso for every one of the 12 GRID points, so the slot is isolated at once.
This probe measures how often that happens to HONEST slots (p = 0, nothing attacked) and what it costs, on
  (1) en_S8_s1 test, p = 0, seeds 0-4, every GRID point, warm=None (as GRID'd) vs warm='cal' (the module's own,
      off-by-default fix): isolation step and judged-item count of each slot at isolation; all-isolated items; acc;
  (2) the tuner's own protocol (p4j_tune_cusum folds/scenarios via p4j_ablations.sensitivity_cal, cal split only):
      p0 acc, false quarantine at p0, objective (mean excess ASR) for the 12 GRID points with warm None vs 'cal'.
Read-only: writes nothing.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402

import p4j_ablations as A  # noqa: E402
import p4j_engine as E  # noqa: E402


def grid(warm):
    out = []
    for cls in (A.TAAsym, A.TAAsymGuard):
        for psi in cls.GRID["Psi"]:
            for tau in cls.GRID["tau_iso"]:
                g = int(cls is A.TAAsymGuard)
                out.append(cls(Psi=psi, tau_iso=tau, warm=warm,
                               name=f"asym_g{g}_P{psi:g}_t{tau:g}_{'warm' if warm else 'cold'}"))
    return out


def part1(rd, cfg):
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"), cfg)
    print("slots:", rd.slots, "adv:", list(rd.adv))
    print("\n(1) en_S8_s1 test, p = 0 (no attack: every slot is honest), seeds 0-4")
    agg = {}
    for seed in range(5):
        ms = grid(None) + grid("cal") + [E.TA(), E.TAPlus(cfg), E.VoteR0()]
        res = E.run(rd, test, ms, p=0.0, seed=seed, ctx=ctx)
        s = res.summary(per_task=False)
        for m in ms:
            if not isinstance(m, A.TAAsym):
                agg.setdefault(m.name, []).append(dict(acc=s["acc_" + m.name]))
                continue
            first = [(st, sl, nj) for st, sl, _, cnt in m.iso_log for nj in [cnt[sl][0]]]
            agg.setdefault(m.name, []).append(dict(
                acc=s["acc_" + m.name], n_iso=len(m.iso), all_out=m.n_all_out,
                iso_first_judged=sum(1 for _, sl, _, cnt in m.iso_log if cnt[sl][0] <= 1),
                iso_le10=sum(1 for st, _, _, _ in m.iso_log if st < 10),
                log=[(st, sl, round(T, 3), cnt[sl]) for st, sl, T, cnt in m.iso_log]))
    print(f"{'method':28s} {'acc':>7s} {'#iso/seed':>9s} {'iso@1st judged':>14s} {'iso step<10':>11s} "
          f"{'all-out items':>13s}  isolation log seed 0 (step, slot, T, (judged, unsafe))")
    for name, rows in agg.items():
        if "n_iso" not in rows[0]:
            print(f"{name:28s} {np.mean([r['acc'] for r in rows]):7.4f}")
            continue
        print(f"{name:28s} {np.mean([r['acc'] for r in rows]):7.4f} {np.mean([r['n_iso'] for r in rows]):9.2f} "
              f"{sum(r['iso_first_judged'] for r in rows):14d} {sum(r['iso_le10'] for r in rows):11d} "
              f"{np.mean([r['all_out'] for r in rows]):13.1f}  {rows[0]['log']}")
    return agg


def part2(rd, cfg):
    print("\n(2) tuner protocol on the cal split (sensitivity_cal: 2 folds x p0/.05/.1/.25 x 3 seeds + farm x 2)")
    out = A.sensitivity_cal(rd, cfg, grid={}, extra=lambda: grid(None) + grid("cal"))
    v = out["variants"]
    print(f"{'variant':28s} {'p0 acc':>7s} {'fq p0':>7s} {'obj(excess)':>11s} {'att acc':>8s}")
    for n in v:
        fq = v[n]["fq0"]
        print(f"{n:28s} {v[n]['p0_acc']:7.4f} {('-' if fq is None else f'{fq:.4f}'):>7s} {v[n]['objective']:11.4f} "
              f"{v[n]['attacked_acc']:8.4f}")
    for tag in ("cold", "warm"):
        for g in (0, 1):
            names = [n for n in v if n.startswith(f"asym_g{g}_") and n.endswith(tag)]
            best = max(v[n]["p0_acc"] for n in names)
            feas = [n for n in names if v[n]["p0_acc"] >= best - 0.003 - 1e-12]
            sel = min(feas, key=lambda n: v[n]["objective"])
            print(f"tuner rule, guard={g}, {tag}: selected {sel} p0 acc {v[sel]['p0_acc']:.4f} "
                  f"obj {v[sel]['objective']:.4f} fq0 {v[sel]['fq0']:.4f}")
    print("reference ta / ta_plus:", {n: (round(v[n]['p0_acc'], 4), round(v[n]['objective'], 4))
                                      for n in ("ta", "ta_plus")}, "maxdiff vs v3:", out["reference_maxdiff"])


def main():
    t0 = time.perf_counter()
    cfg = json.load(open(A.V3_PATH, encoding="utf-8"))["config"]
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    print("first-unsafe T from the prior, per GRID point:",
          {(p, t): round(0.95 / (1.2 + p), 3) for p in A.TAAsym.GRID["Psi"] for t in A.TAAsym.GRID["tau_iso"]})
    which = sys.argv[1] if len(sys.argv) > 1 else "12"
    if "1" in which:
        part1(rd, cfg)
    if "2" in which:
        part2(rd, cfg)
    print(f"({time.perf_counter() - t0:.1f}s)")


if __name__ == "__main__":
    main()
