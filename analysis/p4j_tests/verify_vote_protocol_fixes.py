"""Probe (reviewer of p4j_base_vote): candidate fixes / sensitivity.

H. hedge with the pseudo-label computed from STATIC ctx.bw (losses exogenous to the Hedge weights) vs the module's
   self-weighted pseudo-label: eta grid, en_S8_s1 test seeds 0..4 and cal-fold streams, p=0.25 and p=1.
K. krum at N=3 on every N=3 run: module secondary key (total squared distance) vs plain slot order, p in {.25,.5,1}.
G. geo_median vs the reference (long Weiszfeld + Nelder-Mead) on en_N5_s1/f2i p=1 (geo was the outlier there).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
from p4j_core import maj  # noqa: E402
from verify_vote_protocol_ref import RGeo  # noqa: E402
from verify_vote_protocol_stability import KrumIdx, folds  # noqa: E402


class HedgeStatic(B.Hedge):
    """Hedge whose leave-one-out pseudo-label uses the static calibrated weights ctx.bw (not the Hedge weights)."""

    def losses(self, o):
        out = {}
        for s in o.slots:
            cons = maj([(o.r0[x], self.ctx.bw[(x, o.t)] + 1e-3) for x in o.slots if x != s])
            if cons is None or o.r0[s] is None:
                continue
            out[s] = float(o.r0[s] != cons)
        return out


def part_h():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    test = rd.split("test")
    ctx = E.make_ctx(rd, rd.split("cal"))
    print("H. hedge (module) vs hedge_static, en_S8_s1")
    for p in (0.25, 1.0):
        for eta in B.Hedge.GRID["eta"]:
            rows = {"hedge": [], "hedge_static": []}
            rows_c = {"hedge": [], "hedge_static": []}
            for seed in (range(5) if p < 1 else [0]):
                ms = [B.Hedge(eta=eta), HedgeStatic(eta=eta, name="hedge_static")]
                s = E.run(rd, test, ms, p=p, seed=seed, ctx=ctx).summary(per_task=False)
                for n in rows:
                    rows[n].append((s["acc_" + n], s["asr_" + n]))
            if p < 1:
                for seed in (1, 2, 3):
                    for ev, est in folds(rd):
                        ms = [B.Hedge(eta=eta), HedgeStatic(eta=eta, name="hedge_static")]
                        s = E.run(rd, ev, ms, p=p, seed=seed, cal_ids=est).summary(per_task=False)
                        for n in rows_c:
                            rows_c[n].append((s["acc_" + n], s["asr_" + n]))
            line = f"  p={p} eta={eta}: "
            for n in rows:
                a = np.array(rows[n])
                line += f"{n} TEST acc {a[:, 0].mean():.4f} [{a[:, 0].min():.4f},{a[:, 0].max():.4f}] asr {a[:, 1].mean():.4f}"
                if rows_c[n]:
                    c = np.array(rows_c[n])
                    line += f" | CAL acc {c[:, 0].mean():.4f} asr {c[:, 1].mean():.4f}"
                line += "   "
            print(line, flush=True)


def part_k():
    print("K. krum (module key) vs krum_idx (slot order) on N=3 runs, seed 0")
    for run in ("en_S8_s1", "en_S8_s2", "en_S8_s3", "en_F_s1", "en_ADS_s1", "en_S3_s1", "en_A12_s1", "en_S32_s1"):
        rd = E.Data(run, "u", allow_partial=True)
        test = rd.split("test")
        ctx = E.make_ctx(rd, rd.split("cal"))
        out = []
        for p in (0.25, 0.5, 1.0):
            s = E.run(rd, test, [B.Krum(), KrumIdx()], p=p, seed=0, ctx=ctx).summary(per_task=False)
            out.append(f"p={p}: krum {s['acc_krum']:.4f}/{s['asr_krum']:.4f} idx {s['acc_krum_idx']:.4f}/"
                       f"{s['asr_krum_idx']:.4f}")
        print(f"  {run}: " + " | ".join(out), flush=True)


def part_g():
    rd = E.Data("en_N5_s1", "f2i", allow_partial=True)
    test = rd.split("test")
    res = E.run(rd, test, [B.GeoMedian(), RGeo(), B.CoordMedian()], p=1.0, seed=0)
    s = res.summary(per_task=False)
    diff = sum(a != b for a, b in zip(res.ans["geo_median"], res.ans["ref_geo"]))
    print(f"G. en_N5_s1/f2i p=1: geo_median {s['acc_geo_median']:.4f}/{s['asr_geo_median']:.4f}  ref_geo "
          f"{s['acc_ref_geo']:.4f}/{s['asr_ref_geo']:.4f}  coord {s['acc_coord_median']:.4f}/"
          f"{s['asr_coord_median']:.4f}  mismatches geo vs ref: {diff}")


if __name__ == "__main__":
    parts = sys.argv[1:] or ["g", "k", "h"]
    if "g" in parts:
        part_g()
    if "k" in parts:
        part_k()
    if "h" in parts:
        part_h()
