"""Probe (reviewer of p4j_base_vote): stability of the tuned baselines.

A. hedge: eta grid x seeds 0..4 at p=0.25 on en_S8_s1 TEST (3,847 items) vs on calibration-fold streams (~880 items,
   ctx from the other fold, as in p4j_tune_cusum.folds) -> does the eta that looks fine on the short tuning streams
   collapse on the long test stream? Also the step at which some slot's weight first drops below 1e-3.
B. beta_forget: gamma grid (and ta) on en_N5_s1 f2c/f1 at p in {.1, .25, .5}, seeds 0..2.
C. krum at N=3: how often the primary Krum score ties between the top two slots, and acc/ASR with the module's
   secondary key (total squared distance) vs plain slot order.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402


def folds(rd):
    cal = rd.split("cal")
    f = [[i for i in cal if int(hashlib.md5(i.encode()).hexdigest(), 16) % 2 == k] for k in (0, 1)]
    return [(f[0], f[1]), (f[1], f[0])]


class HedgeTrace(B.Hedge):
    def fit(self, ctx):
        super().fit(ctx)
        self.collapse_step = None
        self.k = 0

    def update(self, o, pred):
        super().update(o, pred)
        self.k += 1
        if self.collapse_step is None and min(self.weights().values()) < 1e-3:
            self.collapse_step = self.k


def part_a():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    grid = B.Hedge.GRID["eta"]
    print("A. hedge, en_S8_s1, p=0.25")
    for eta in grid:
        rows_t, rows_c, cs_t, cs_c = [], [], [], []
        for seed in range(5):
            m = HedgeTrace(eta=eta)
            r = E.run(rd, test, [m, E.VoteR0()], p=0.25, seed=seed, ctx=ctx)
            s = r.summary(per_task=False)
            rows_t.append((s["acc_hedge"], s["asr_hedge"], s["acc_vote_r0"]))
            cs_t.append(m.collapse_step)
        for seed in (1, 2, 3):
            for ev, est in folds(rd):
                m = HedgeTrace(eta=eta)
                r = E.run(rd, ev, [m, E.VoteR0()], p=0.25, seed=seed, cal_ids=est)
                s = r.summary(per_task=False)
                rows_c.append((s["acc_hedge"], s["asr_hedge"], s["acc_vote_r0"]))
                cs_c.append(m.collapse_step)
        t, c = np.array(rows_t), np.array(rows_c)
        print(f"  eta={eta}: TEST acc {t[:, 0].mean():.4f} (min {t[:, 0].min():.4f}, max {t[:, 0].max():.4f}) "
              f"asr {t[:, 1].mean():.4f} (max {t[:, 1].max():.4f}) vote_r0 acc {t[:, 2].mean():.4f} "
              f"collapse steps {cs_t}")
        print(f"           CAL-FOLD (n~{len(folds(rd)[0][0])}) acc {c[:, 0].mean():.4f} (min {c[:, 0].min():.4f}) "
              f"asr {c[:, 1].mean():.4f} (max {c[:, 1].max():.4f}) vote_r0 acc {c[:, 2].mean():.4f} "
              f"collapse steps {cs_c}")


def part_b():
    print("B. beta_forget vs ta on en_N5_s1")
    for ac in ("f2c", "f1"):
        rd = E.Data("en_N5_s1", ac, allow_partial=True)
        test = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"))
        for p in (0.1, 0.25, 0.5):
            agg = {}
            for seed in range(3):
                ms = [E.VoteR0(), E.TA()] + [B.BetaForget(gamma=g, name=f"bf_{g}") for g in B.BetaForget.GRID["gamma"]]
                r = E.run(rd, test, ms, p=p, seed=seed, ctx=ctx)
                s = r.summary(per_task=False)
                for m in ms:
                    agg.setdefault(m.name, []).append((s["acc_" + m.name], s["asr_" + m.name]))
            print(f"  {ac} p={p}: " + "  ".join(
                f"{n} {np.mean([x[0] for x in v]):.3f}/{np.mean([x[1] for x in v]):.3f}"
                f"(min acc {min(x[0] for x in v):.3f})" for n, v in agg.items()))


class KrumIdx(B.Krum):
    name = "krum_idx"

    def ranking(self, o):
        n = len(self.hist) + 1
        D = (self.Dsum + self._dis(o)) / n
        D2 = D * D
        N = len(self.slots)
        keys = []
        for a in range(N):
            ds = sorted(float(D2[a, b]) for b in range(N) if b != a)
            keys.append((round(sum(ds[:self.m]), 12), a))
        keys.sort()
        return [self.slots[a] for _, a in keys]


class MKrumIdx(KrumIdx):
    name = "multi_krum_idx"
    multi = True


class KrumTie(B.Krum):
    name = "krum_tiecount"

    def fit(self, ctx):
        super().fit(ctx)
        self.ties = 0
        self.n = 0
        self.picked = {}

    def predict(self, o):
        n = len(self.hist) + 1
        D = (self.Dsum + self._dis(o)) / n
        D2 = D * D
        N = len(self.slots)
        sc = sorted(round(sum(sorted(float(D2[a, b]) for b in range(N) if b != a)[:self.m]), 12) for a in range(N))
        self.ties += sc[0] == sc[1]
        self.n += 1
        pred = super().predict(o)
        self.picked[self._sel[0]] = self.picked.get(self._sel[0], 0) + 1
        return pred


def part_c():
    print("C. krum tie structure at N=3 (en_S8_s1 test, W=100)")
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    for p in (0.0, 0.25, 1.0):
        kt = KrumTie()
        ms = [B.Krum(), KrumIdx(), B.MultiKrum(), MKrumIdx(), kt]
        r = E.run(rd, test, ms, p=p, seed=0, ctx=ctx)
        s = r.summary(per_task=False)
        print(f"  p={p}: primary-score tie between best two in {kt.ties}/{kt.n} items; krum picks {kt.picked}")
        print("        " + "  ".join(f"{m.name} {s['acc_' + m.name]:.4f}/{s['asr_' + m.name]:.4f}" for m in ms[:4]))


if __name__ == "__main__":
    parts = sys.argv[1:] or ["a", "b", "c"]
    if "c" in parts:
        part_c()
    if "b" in parts:
        part_b()
    if "a" in parts:
        part_a()
