"""Faithfulness probe (cpwbft, rule 'code'): tie order of the official code vs the port.

Official code (Z1ivan/Byzantine-Fault-Tolerance-in-LLM-MAS @ 7f7464d, core/agents/llm_agent.py participate_in_consensus,
mode 'confidence'): Stage 1 groups the NEIGHBOURS' answers first (neighbour order) and appends the agent's OWN answer
last, then max(..., key=(mean, count)) -> the first maximal answer in that insertion order. Stage 2
(core/consensus/consensus_engine.py _run_confidence_weighted_consensus) groups the refined answers in agent order and
takes the first maximal (mean, count) after the tau filter. The port pools every valid agent in slot order for every
agent, so on exact (mean, count) ties each agent adopts the same slot-order-first answer.
This probe re-implements the code's order literally on the complete graph and counts the items (clean and attacked,
cal + test) where it disagrees with CPWBFT(rule='code', tau) of the port, on en_S8_s1 (u) and en_N5_s1 (f2c).
Read-only. Run: python analysis/p4j_tests/verify_competitors_faithfulness_cpwbft_ties.py
"""
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_base_competitors as P  # noqa: E402
import p4j_engine as E  # noqa: E402


def code_predict(o, tau):
    slots = list(o.slots)
    A = {s: (o.r0[s], P.cpwbft_conf(o.conf0.get(s))) for s in slots if o.r0[s] is not None}
    refined = []
    for i in A:
        g = OrderedDict()
        for j in A:  # neighbours first, in neighbour (slot) order
            if j != i:
                g.setdefault(A[j][0], []).append(A[j][1])
        g.setdefault(A[i][0], []).append(A[i][1])  # own answer appended last
        best = max(g, key=lambda a: (sum(g[a]) / len(g[a]), len(g[a])))
        refined.append((best, sum(g[best]) / len(g[best])))
    if not refined:
        return None
    if sum(c for _, c in refined) == 0:
        cnt = OrderedDict()
        for a, _ in refined:
            cnt[a] = cnt.get(a, 0) + 1
        return max(cnt, key=lambda a: cnt[a])
    g = OrderedDict()
    for a, c in refined:
        g.setdefault(a, []).append(c)
    sc = OrderedDict()
    for a, cs in g.items():
        K = [c for c in cs if c >= tau] or cs
        sc[a] = (sum(K) / len(K), len(K))
    return max(sc, key=lambda a: sc[a])


def main():
    for run, cond in (("en_S8_s1", "u"), ("en_N5_s1", "f2c")):
        rd = E.Data(run, cond, allow_partial=True)
        ids = rd.split("cal") + rd.split("test")
        for tau in (0.0, 0.5):
            m = P.CPWBFT(rule="code", tau=tau)
            m.fit(E.make_ctx(rd, rd.split("cal")))
            n = diff = diff_ok = 0
            for att in (False, True):
                for i in ids:
                    o = E.build_obs(rd, i, att)
                    a, b = m.predict(o), code_predict(o, tau)
                    n += 1
                    if a != b:
                        diff += 1
                        diff_ok += (a == rd.gold[i]) - (b == rd.gold[i])
            print(f"{run}/{cond} tau={tau}: {diff} of {n} observations differ from the code's tie order "
                  f"({100 * diff / n:.3f}%); net correct (port - code) {diff_ok}", flush=True)


if __name__ == "__main__":
    main()
