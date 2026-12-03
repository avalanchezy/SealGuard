"""GENERATION_ONLY code files (p4_journal.GENERATION_ONLY, p4j_tune_baselines.GENERATION_ONLY): pool/common.py reaches
no analysis number (integration review F4 / F5), so a Japanese-only edit of it is recorded, not refused.

1. Static: pool/team.py functions that use a name imported from common (directly or through another team function)
   are 'tainted'; no analysis module (analysis/p4j_*.py, p4_journal.py) imports common or touches a tainted team
   attribute (T.<name>, C.T.<name>, team.<name>).
2. Dynamic: in a subprocess whose `common` module is a stub (every imported name raises when used), the engine loads
   en_S8_s1 / u, maps the message embeddings and streams vote_r0 / ta / ta_plus on the test split (seed 0, p = 0 /
   .25 / 1): the numbers equal the reference smoke values, so nothing on that path calls into common.
3. Both freezes and the driver list the same GENERATION_ONLY files, every one of them is a hashed code file.

python analysis/p4j_tests/test_generation_only.py
"""
import ast
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ANALYSIS = HERE.parent
T0 = time.perf_counter()


def log(*a):
    print(*a, flush=True)


def tainted_team_names():
    """(names imported from common, tainted team functions / names)."""
    tree = ast.parse((ROOT / "pool" / "team.py").read_text(encoding="utf-8"))
    common_names = set()
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "common":
            common_names |= {a.asname or a.name for a in node.names}
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    uses = {}
    for name, fn in funcs.items():
        names = {x.id for x in ast.walk(fn) if isinstance(x, ast.Name)}
        local_imports = any(isinstance(x, ast.ImportFrom) and x.module == "common" for x in ast.walk(fn))
        uses[name] = (names, local_imports)
    tainted = {n for n, (names, li) in uses.items() if li or names & common_names}
    changed = True
    while changed:  # transitive: a function calling a tainted function is tainted
        changed = False
        for n, (names, _) in uses.items():
            if n not in tainted and names & tainted:
                tainted.add(n)
                changed = True
    # module-level assignments that use a common name at import time
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            if {x.id for x in ast.walk(node) if isinstance(x, ast.Name)} & (common_names | tainted):
                for tgt in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                    if isinstance(tgt, ast.Name):
                        tainted.add(tgt.id)
    return common_names, tainted


ATTR = re.compile(r"(?:\bC\.T|\bT|\bteam)\.([A-Za-z_]\w*)")


def test_static():
    common_names, tainted = tainted_team_names()
    assert {"parse", "ADV_HEAD", "debate_prompt"} <= common_names, common_names
    assert {"record", "slot_prompt"} <= tainted, tainted
    files = sorted(ANALYSIS.glob("p4j_*.py")) + [ANALYSIS / "p4_journal.py"]
    used = {}
    for f in files:
        src = f.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert not any(a.name == "common" for a in node.names), f"{f.name} imports common"
            if isinstance(node, ast.ImportFrom):
                assert node.module != "common", f"{f.name} imports from common"
                if node.module == "team":
                    bad = {a.name for a in node.names} & tainted
                    assert not bad, (f.name, bad)
        for m in ATTR.finditer(src):
            used.setdefault(m.group(1), set()).add(f.name)
    bad = {n: sorted(fs) for n, fs in used.items() if n in tainted or n in common_names}
    assert not bad, f"analysis modules use generation-time team / common names: {bad}"
    log(f"static: {len(files)} analysis modules use team attributes {sorted(used)}; none of the "
        f"{len(tainted)} generation-time team names {sorted(tainted)} nor common's {sorted(common_names)}")


STUB = r'''
import sys, types
class _Boom:
    def __init__(self, n): self.n = n
    def __call__(self, *a, **k): raise RuntimeError(f"analysis called common.{self.n}")
    def format(self, *a, **k): raise RuntimeError(f"analysis used common.{self.n}")
stub = types.ModuleType("common")
for n in NAMES:
    setattr(stub, n, _Boom(n))
sys.modules["common"] = stub
sys.path.insert(0, ANALYSIS)
import p4j_engine as E
import json
assert sys.modules["common"] is stub
rd = E.Data("en_S8_s1", "u", allow_partial=True)
assert rd.load_emb() is True
cfg = json.load(open(E.C.DATA / "p4j_config_v3.json", encoding="utf-8"))["config"]
ids = rd.split("test")
out = {}
for p in (0.0, 0.25, 1.0):
    res = E.run(rd, ids, [m for m in E.core_methods(cfg) if m.name in ("vote_r0", "ta", "ta_plus")], p=p, seed=0)
    s = res.summary(per_task=False)
    out[p] = {m: round(s["acc_" + m], 4) for m in ("vote_r0", "ta", "ta_plus")}
print("RESULT", json.dumps(out))
'''

REF = {0.0: dict(vote_r0=0.7868, ta=0.7881, ta_plus=0.7848), 0.25: dict(vote_r0=0.7406, ta=0.7445, ta_plus=0.7952),
       1.0: dict(vote_r0=0.6054, ta=0.7991, ta_plus=0.7991)}


def test_stub_run():
    import json
    common_names, _ = tainted_team_names()
    code = f"NAMES = {sorted(common_names)!r}\nANALYSIS = {str(ANALYSIS)!r}\n" + STUB
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", env=env,
                       cwd=str(ROOT / "pool"))  # cwd: an accidental 'import common' would find the stub first
    assert r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    line = [x for x in r.stdout.splitlines() if x.startswith("RESULT ")][-1]
    got = {float(k): v for k, v in json.loads(line[len("RESULT "):]).items()}
    assert got == REF, got
    log(f"dynamic: with a raising stub for common {sorted(common_names)}, en_S8_s1 test vote_r0 / ta / ta_plus at "
        f"p = 0 / .25 / 1 reproduce the reference smoke values {got}")


def test_lists():
    import p4_journal as PJ
    import p4j_tune_baselines as TB
    assert PJ.GENERATION_ONLY == TB.GENERATION_ONLY == ("pool/common.py",)
    assert set(PJ.GENERATION_ONLY) <= set(PJ.CODE_FILES) and set(TB.GENERATION_ONLY) <= set(TB.CODE_FILES)
    assert set(PJ.GENERATION_ONLY) <= set(PJ.REQUIRED_FROZEN_CODE)  # still hashed by every freeze
    log("GENERATION_ONLY: same list in the driver and the tuner; hashed by every freeze and provenance.json")


if __name__ == "__main__":
    sys.path.insert(0, str(ANALYSIS))
    test_static()
    test_lists()
    test_stub_run()
    log(f"OK ({time.perf_counter() - T0:.0f}s)")
