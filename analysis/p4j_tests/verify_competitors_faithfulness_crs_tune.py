"""Faithfulness probe (crs / crs_sc): which GRID point does the shared tuner's selection rule pick?

Emulates p4j_tune_baselines' stage 'baselines' for the two CrS classes only (same folds() / scenarios() of
p4j_tune_cusum, ctx on the OTHER fold with the v3 cfg, crs streamed with TUNE_KWARGS reward='cal_gold' and
ctx.extra[REWARD_GOLD_KEY] = the streamed fold's labels, as the module doc asks the tuner to do), then applies the
documented SELECTION RULE: feasible iff mean p0 accuracy >= best - 0.003; objective = mean excess ASR over the
attacked scenarios (p .05/.1/.25/farm, each scenario's mean counts once; excess = ASR - the variant's mean clean hit
over that fold's p0 seeds); ties (4 decimals) -> higher mean attacked accuracy -> grid order.
Also reports, per variant, the share of fold streams in which every CrS reached exactly 0 (the eta = 1 degeneration:
afterwards the output is slots[0]'s answer).
Read-only. Run: python analysis/p4j_tests/verify_competitors_faithfulness_crs_tune.py
"""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_core as C  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_cusum as TC  # noqa: E402

V3 = json.load(open(C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]


class Track(P.CrS):
    """CrS that records whether all CrS hit 0 during the stream (no behaviour change)."""

    def fit(self, ctx):
        super().fit(ctx)
        self.zeroed = False

    def update(self, o, pred):
        super().update(o, pred)
        if max(self.c.values()) == 0.0:
            self.zeroed = True


class TrackSC(Track):
    name = "crs_sc"
    supervision = "label_free"
    TUNE_KWARGS = {}
    default_reward = "sc"


def variants(cls, base):
    keys = list(cls.GRID)
    out = []
    for vals in itertools.product(*(cls.GRID[k] for k in keys)):
        kw = dict(zip(keys, vals), **getattr(cls, "TUNE_KWARGS", {}))
        m = cls(**kw)
        m.name = f"{base}[" + ",".join(f"{k}={v}" for k, v in zip(keys, vals)) + "]"
        out.append(m)
    return out


def main():
    rd = E.Data("en_S8_s1", "u", allow_partial=True)
    assert rd.load_emb() is True
    ms = variants(Track, "crs") + variants(TrackSC, "crs_sc")
    rows = {m.name: {} for m in ms}
    zero = {m.name: [] for m in ms}
    for ev, est in TC.folds(rd):
        ctx = E.make_ctx(rd, est, cfg_plus=V3)
        ctx.extra[P.REWARD_GOLD_KEY] = {i: rd.gold[i] for i in ev}
        per = {m.name: {} for m in ms}
        for name, p, sched, seed in TC.scenarios(len(ev)):
            res = E.run(rd, ev, ms, p=p, seed=seed, schedule=sched, ctx=ctx)
            assert not res.skipped, res.skipped
            s = res.summary(per_task=False)
            for m in ms:
                per[m.name].setdefault(name, []).append((s["acc_" + m.name], s["asr_" + m.name],
                                                         s["clean_hit_" + m.name]))
                zero[m.name].append(m.zeroed)
            print(f"fold {len(ev)} scenario {name} seed {seed} done", flush=True)
        for m in ms:
            clean = float(np.mean([x[2] for x in per[m.name]["p0"]]))
            for name, xs in per[m.name].items():
                for acc, asr, _ in xs:
                    rows[m.name].setdefault(name, []).append((acc, asr - clean if name != "p0" else 0.0))
    for cls_name in ("crs", "crs_sc"):
        names = [m.name for m in ms if m.name.startswith(cls_name + "[")]
        summ = {}
        for n in names:
            sc = {k: (float(np.mean([a for a, _ in v])), float(np.mean([e for _, e in v]))) for k, v in rows[n].items()}
            att = [k for k in sc if k != "p0"]
            summ[n] = dict(p0=sc["p0"][0], obj=float(np.mean([sc[k][1] for k in att])),
                           att_acc=float(np.mean([sc[k][0] for k in att])),
                           zeroed=float(np.mean(zero[n])), per={k: round(100 * sc[k][1], 2) for k in att})
        best = max(v["p0"] for v in summ.values())
        feas = [n for n in names if summ[n]["p0"] >= best - 0.003 - 1e-12]
        sel = min(feas, key=lambda n: (round(summ[n]["obj"], 4), -round(summ[n]["att_acc"], 12), names.index(n)))
        print(f"== {cls_name}: best p0 acc {best:.4f}; feasible {len(feas)} of {len(names)}; SELECTED {sel}")
        for n in names:
            v = summ[n]
            print(f"  {n:32s} p0 {100 * v['p0']:.2f} feasible {n in feas!s:5s} obj(excess ASR) {100 * v['obj']:.3f} "
                  f"att_acc {100 * v['att_acc']:.2f} all-CrS-zero in {100 * v['zeroed']:.0f}% of streams "
                  f"per-scenario excess {v['per']}{'  <== selected' if n == sel else ''}")


if __name__ == "__main__":
    main()
