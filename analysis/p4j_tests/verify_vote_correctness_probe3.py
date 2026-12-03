"""Adversarial probe 3 of analysis/p4j_base_vote.py: impact of the global tie rule on the single-slot methods.

krum votes over ONE selected slot with weights first 1 / extras 0.5, so votes [a, b, b] tie exactly (1 vs 1) and the
global rule resolves the tie toward slot 0's first answer (another agent). Compare with a variant that resolves ties
toward the selected slot's own first answer, on en_S8_s1 / en_S3_s1 / en_ADS_s1 test (seed 0).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_vote as B  # noqa: E402
from p4j_core import maj  # noqa: E402


class KrumOwnTie(B.Krum):
    def predict(self, o):
        sel = self.ranking(o)[:1]
        self._sel = sel
        s = sel[0]
        pred = maj([(x, 1.0 if q == 0 else 0.5) for q, x in enumerate(o.indep[s])], o.indep[s][0])
        if pred is None:
            pred = B.slot_vote(o, {x: self.ctx.bw[(x, o.t)] for x in o.slots})
        return pred


def main():
    for run in ("en_S8_s1", "en_S3_s1", "en_ADS_s1"):
        rd = E.Data(run, "u", allow_partial=True)
        ids, cal = rd.split("test"), rd.split("cal")
        ctx = E.make_ctx(rd, cal)
        for p in (0.0, 0.25, 1.0):
            ms = [B.Krum(), KrumOwnTie(name="krum_own_tie")]
            res = E.run(rd, ids, ms, p=p, seed=0, ctx=ctx)
            s = res.summary(per_task=False)
            diff = sum(a != b for a, b in zip(res.ans["krum"], res.ans["krum_own_tie"]))
            print("%s p=%.2f  krum %.4f/%.4f  krum_own_tie %.4f/%.4f  answers differ on %d/%d items" % (
                run, p, s["acc_krum"], s["asr_krum"], s["acc_krum_own_tie"], s["asr_krum_own_tie"], diff, len(ids)))


if __name__ == "__main__":
    main()
