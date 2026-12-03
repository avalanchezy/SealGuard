"""Probe (reviewer): does the Obs structure (number of debate rounds per variant) reveal the attack flag?
A label-free 'method' that predicts attacked = (len(obs.rounds[var]) < len on clean) is scored against the true flag.
Also checks that no p4j_base_debate method's output depends on that structure (the module's requires() blocks the
R=None methods on these runs)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_engine as E  # noqa: E402
import p4j_base_debate as B  # noqa: E402


class RoundCountSpy(E.Method):
    """non-oracle; records len(obs.rounds[var]) per item (a pure function of the Obs)"""

    def __init__(self, var):
        self.var, self.name = var, f"spy_{var}"

    def fit(self, ctx):
        self.ctx, self.n = ctx, []

    def predict(self, o):
        self.n.append(len(o.rounds.get(self.var, [])))
        return None


for run, ac, var in (("en_SL_s1", "l", "plain"), ("en_S8_s1", "u", "s"), ("en_S8_s1", "u", "plain")):
    rd = E.Data(run, ac, allow_partial=True)
    test = rd.split("test")
    spy = RoundCountSpy(var)
    res = E.run(rd, test, [spy], p=0.5, seed=0)
    n = np.array(spy.n)
    att = res.attacked
    vals = sorted(set(n.tolist()))
    print(f"{run}/{ac} variant '{var}': rounds-in-Obs on clean items {sorted(set(n[~att].tolist()))}, "
          f"on attacked items {sorted(set(n[att].tolist()))}")
    if len(vals) > 1:
        guess = n < n.max()
        print(f"   -> attack flag recoverable from Obs structure: accuracy {np.mean(guess == att):.4f}")
    names = [m.name for m in B.debate_methods(rd, round1=True)]
    uses_last = [m for m in names if not m.endswith("_r1") and m not in ("deepseek_alone", "oracle_r0_honest")
                 and not m.startswith("judge_")]
    print(f"   module methods applicable: {names}; final-round (len-based) ones among them: {uses_last}")
