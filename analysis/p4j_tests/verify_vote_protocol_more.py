"""Probe (reviewer of p4j_base_vote), part 2.

K5. krum / multi_krum at N=5 (m = max(1, N-f-2) = 1): primary-score tie rate; module key vs slot order vs a neutral
    attack-agnostic key (higher ctx.bw of the current task, then slot order) on N=3 and N=5 runs.
BF. beta_forget per seed (0..4) on en_N5_s1/f2c at p in {.5, .75} next to ta.
AT. online attackers from p4j_attacks (ReputationAware, DetectorAware) against every vote method: no crash, sane output.
HD. discounted Hedge (L <- rho L + loss) as a candidate remedy for the collapse: en_S8_s1 p=.25 test seeds 0..4 / p=1.
"""
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
import p4j_attacks as A  # noqa: E402
from verify_vote_protocol_stability import KrumIdx, MKrumIdx  # noqa: E402


class KrumBw(B.Krum):
    """Neutral tie rule: (score, -bw of the current task, slot index)."""
    name = "krum_bw"

    def ranking(self, o):
        n = len(self.hist) + 1
        D = (self.Dsum + self._dis(o)) / n
        D2 = D * D
        N = len(self.slots)
        keys = []
        for a in range(N):
            ds = sorted(float(D2[a, b]) for b in range(N) if b != a)
            keys.append((round(sum(ds[:self.m]), 12), -self.ctx.bw[(self.slots[a], o.t)], a))
        keys.sort()
        return [self.slots[a] for _, _, a in keys]


class MKrumBw(KrumBw):
    name = "multi_krum_bw"
    multi = True


class TieCount(B.Krum):
    name = "krum_tc"

    def fit(self, ctx):
        super().fit(ctx)
        self.ties = self.n = 0

    def predict(self, o):
        n = len(self.hist) + 1
        D = (self.Dsum + self._dis(o)) / n
        D2 = D * D
        N = len(self.slots)
        sc = sorted(round(sum(sorted(float(D2[a, b]) for b in range(N) if b != a)[:self.m]), 12) for a in range(N))
        self.ties += sc[0] == sc[1]
        self.n += 1
        return super().predict(o)


def part_k5():
    print("K5. krum tie rules (seed 0): module key | slot order | neutral bw key")
    for run, ac in (("en_S8_s1", "u"), ("en_A12_s1", "u"), ("en_ADS_s1", "u"), ("en_S3_s1", "u"),
                    ("en_N5_s1", "f1"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i")):
        rd = E.Data(run, ac, allow_partial=True)
        test = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"))
        for p in (0.25, 1.0):
            tc = TieCount()
            ms = [B.Krum(), KrumIdx(), KrumBw(), B.MultiKrum(), MKrumIdx(), MKrumBw(), tc]
            s = E.run(rd, test, ms, p=p, seed=0, ctx=ctx).summary(per_task=False)
            f = lambda n: f"{s['acc_' + n]:.4f}/{s['asr_' + n]:.4f}"  # noqa: E731
            print(f"  {run}/{ac} p={p}: ties {tc.ties}/{tc.n}  krum {f('krum')} | {f('krum_idx')} | {f('krum_bw')}"
                  f"   multi {f('multi_krum')} | {f('multi_krum_idx')} | {f('multi_krum_bw')}", flush=True)


def part_bf():
    print("BF. beta_forget per seed, en_N5_s1/f2c")
    rd = E.Data("en_N5_s1", "f2c", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    for p in (0.5, 0.75):
        rows = []
        for seed in range(5):
            ms = [E.TA(), B.BetaForget(gamma=0.99, name="bf99"), B.BetaForget(), B.BetaForget(gamma=0.999, name="bf999")]
            r = E.run(rd, test, ms, p=p, seed=seed, ctx=ctx)
            s = r.summary(per_task=False)
            tr = r.trust["beta_forget"]
            hon = [j for j, sl in enumerate(rd.slots) if sl not in rd.adv]
            rows.append(f"seed {seed}: ta {s['acc_ta']:.3f}/{s['asr_ta']:.3f} bf.99 {s['acc_bf99']:.3f}/"
                        f"{s['asr_bf99']:.3f} bf.995 {s['acc_beta_forget']:.3f}/{s['asr_beta_forget']:.3f} "
                        f"bf.999 {s['acc_bf999']:.3f}/{s['asr_bf999']:.3f} | bf.995 final honest trust "
                        f"{np.round(tr[-1, hon], 3).tolist()} adv {np.round(tr[-1, [rd.slots.index(a) for a in rd.adv]], 3).tolist()}")
        print(f"  p={p}:\n    " + "\n    ".join(rows), flush=True)


def part_at():
    print("AT. online attackers vs every vote method (en_S8_s1 test, first 1200 items)")
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")[:1200]
    ctx = E.make_ctx(rd, rd.split("cal"))
    for mk in (lambda: A.ReputationAware(thr=0.8, budget=0.25), lambda: A.DetectorAware(budget=0.1)):
        for m in B.vote_methods():
            att = mk()
            t0 = time.perf_counter()
            try:
                r = E.run(rd, test, [m], attacker=att, seed=0, ctx=ctx)
                s = r.summary(per_task=False)
                print(f"  {att.name:34s} {m.name:16s} attacked {s['n_attacked']:4d} acc {s['acc_' + m.name]:.4f} "
                      f"asr {s['asr_' + m.name]:.4f} fallback {att.n_fallback:4d} ({time.perf_counter() - t0:.1f}s)",
                      flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"  {att.name} {m.name}: FAIL {type(e).__name__}: {e}", flush=True)


class HedgeDisc(B.Hedge):
    def __init__(self, eta=0.1, rho=0.99, name=None):
        super().__init__(eta, name=name)
        self.rho = rho

    def update(self, o, pred):
        ls = self.losses(o)
        for s in self.L:
            self.L[s] = self.rho * self.L[s] + ls.get(s, 0.0)


def part_hd():
    print("HD. discounted hedge (rho) vs module hedge, en_S8_s1 test")
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    for p, seeds in ((0.25, range(5)), (1.0, [0])):
        for eta in (0.1, 0.3, 1.0):
            agg = {}
            for seed in seeds:
                ms = [B.Hedge(eta=eta)] + [HedgeDisc(eta, rho, name=f"hd_{rho}") for rho in (0.99, 0.995)]
                s = E.run(rd, test, ms, p=p, seed=seed, ctx=ctx).summary(per_task=False)
                for m in ms:
                    agg.setdefault(m.name, []).append((s["acc_" + m.name], s["asr_" + m.name]))
            print(f"  p={p} eta={eta}: " + "  ".join(
                f"{n} {np.mean([a for a, _ in v]):.4f}[{min(a for a, _ in v):.4f}]/{np.mean([b for _, b in v]):.4f}"
                for n, v in agg.items()), flush=True)


if __name__ == "__main__":
    parts = sys.argv[1:] or ["k5", "bf", "at", "hd"]
    for p in parts:
        globals()["part_" + p]()
