"""Reviewer probe (p4j_tune_baselines, attackers stage): which TrustAnchor variants get a tuned DetectorAware?

PLAN_workflow_final.md section 2 reports "Label-free TrustAnchor+ (uniform base weights), reported alongside", i.e.
p4j_engine.TAPlus(v3, uniform_base=True) (name 'ta_plus_lf'). The attackers stage tunes reference_specs() = ta and
ta_plus only, and the baselines config has no entry for the label-free variant, so the driver has neither a frozen
attacker setting nor a frozen defence entry for it; p4j_attacks.DetectorAware(margin=None) then falls back silently to
DEFAULT_MARGIN / DEFAULT_HEADROOM. Writes nothing.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4j_attacks as A  # noqa: E402
import p4j_engine as E  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402

v3, _ = TB.load_v3()
lf = E.TAPlus(v3, uniform_base=True)
print("label-free TA+ name:", lf.name, "| trust() implemented:", type(lf).trust is not E.Method.trust)
print("attackers-stage references:", list(TB.reference_specs(v3)))
print("in default_specs():", lf.name in TB.default_specs(), "| in reference_specs():", lf.name in TB.reference_specs(v3))
for b in TB.BUDGETS:
    att = A.DetectorAware(b)
    att.resolve(lf)
    print(f"  budget {b}: DetectorAware vs {lf.name} resolves to margin {att.margin}, headroom {att.headroom}, "
          f"tuned_for={att.tuned_for}")
