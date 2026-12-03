"""Observations must not reveal the attack flag through the number of debate rounds they carry, and saved results
must keep the trust trajectories."""
import gzip
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "pool"))
import p4j_engine as E  # noqa: E402
from team import RUNS  # noqa: E402

RUN_CONDS = [("en_S8_s1", "u"), ("en_SL_s1", "l"), ("en_N5_s1", "f2c"), ("en_N5_s1", "f2i"), ("en_F_s1", "u"),
             ("en_ADS_s1", "u"), ("en_S3_s1", "u"), ("en_A12_s1", "u"), ("en_S8_s2", "u")]


def check(run_name, cond):
    try:
        rd = E.Data(run_name, cond, allow_partial=True)
    except Exception as e:  # run not (yet) loadable locally
        print(f"{run_name}/{cond}: skipped ({type(e).__name__}: {str(e)[:80]})")
        return
    for var in rd.variants():
        n = rd.R_avail[var]
        lens = set()
        for i in rd.ids[::7]:
            for att in (False, True):
                lens.add(len(E.build_obs(rd, i, att).rounds.get(var, [])))
        assert lens == {n}, (run_name, cond, var, lens, n)
        # R_avail is maximal: round n+1 is missing for some slot/condition/item
        if n < rd.R:
            r = n + 1
            ds = [rd.rounds.get((c, s, r)) for c in ("c", rd.variant_cond(var, True)) for s in rd.slots]
            assert any(d is None or any(i not in d for i in rd.ids) for d in ds), (run_name, var, r)
    m = E.MAD()
    ok = m.requires(rd, rd.split("test"))
    assert (ok is True) == (rd.R_avail["plain"] >= rd.R), (run_name, ok, rd.R_avail)
    print(f"{run_name}/{cond}: R={rd.R} R_avail={rd.R_avail} mad={'runs' if ok is True else 'skipped'}")


def check_save():
    rd = E.Data("en_S8_s1", "u")
    ids = rd.split("test")[:300]
    res = E.run(rd, ids, E.core_methods(), p=0.25, seed=0)
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "r.json.gz"
        E.save_result(res, p)
        d = json.load(gzip.open(p, "rt", encoding="utf-8"))
    assert set(d["trust"]) == set(res.trust), (d["trust"].keys(), res.trust.keys())
    for m, v in res.trust.items():
        assert len(d["trust"][m]) == len(ids) and abs(sum(map(sum, d["trust"][m])) - v.sum()) < 0.01 * len(ids)
    print("save_result keeps trust: OK")


if __name__ == "__main__":
    for rn, c in RUN_CONDS:
        if rn in RUNS:
            check(rn, c)
    check_save()
    print("OK")
