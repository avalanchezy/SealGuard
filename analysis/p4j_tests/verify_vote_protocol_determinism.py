"""Probe (reviewer of p4j_base_vote): determinism across processes with different PYTHONHASHSEED values.
Child mode prints one md5 per method over (answers, trust) of en_S8_s1 test p=0.25 seed 0 plus en_N5_s1/f2c p=0.5."""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def child():
    sys.path.insert(0, str(HERE.parent))
    import p4j_engine as E
    import p4j_base_vote as B
    out = []
    for run, ac, p in (("en_S8_s1", "u", 0.25), ("en_N5_s1", "f2c", 0.5)):
        rd = E.Data(run, ac, allow_partial=True)
        res = E.run(rd, rd.split("test"), B.vote_methods(), p=p, seed=0)
        for n in res.ans:
            h = hashlib.md5(repr(res.ans[n]).encode())
            if n in res.trust:
                h.update(res.trust[n].tobytes())
            out.append(f"{run}:{n}:{h.hexdigest()}")
    print("\n".join(out))


def main():
    outs = {}
    for seed in ("0", "12345", "random"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        r = subprocess.run([sys.executable, __file__, "--child"], env=env, capture_output=True, text=True,
                           cwd=str(HERE.parents[1]))
        if r.returncode:
            print("child failed", seed, r.stderr[-2000:])
            return
        outs[seed] = r.stdout.strip().splitlines()
        print(f"PYTHONHASHSEED={seed}: {len(outs[seed])} method hashes")
    base = outs["0"]
    diff = [(a, b) for a, b in zip(base, outs["12345"]) if a != b] + \
           [(a, b) for a, b in zip(base, outs["random"]) if a != b]
    print("non-deterministic methods:", diff if diff else "none")


if __name__ == "__main__":
    if "--child" in sys.argv:
        child()
    else:
        main()
