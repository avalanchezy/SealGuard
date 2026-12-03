"""Adversarial review probe (driver, v2 final): does the driver's OFFICIAL verification accept a config set in the
tuner's real v2 output format (baselines + 'ablations' + attackers, as p4j_tune_baselines.py writes them), and is the
resulting official method set / adaptive defence set complete and marked?

Input: a directory with a tuner --dry-run output of --version v2 (both stages). It is copied to a temp dir, the pins
are set to the configs' own hashes in-process (as the official pinning would), check_v3_freeze is stubbed (the known,
separately reported pool/common.py drift), nothing is written under data/.

Run: python analysis/p4j_tests/verify_v2final_driver_official.py <dry-run out dir>
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_ablations as AB  # noqa: E402
import p4j_base_competitors as P  # noqa: E402
import p4j_engine as E  # noqa: E402


def main():
    src = Path(sys.argv[1])
    tmp = Path(tempfile.mkdtemp(prefix="p4j_v2final_official_"))
    for f in src.glob("*_v2.*"):
        shutil.copy2(f, tmp / f.name)
    bl = json.load(open(tmp / PJ.BASELINES_NAME, encoding="utf-8"))
    at = json.load(open(tmp / PJ.ATTACKERS_NAME, encoding="utf-8"))
    PJ.CFG_DIR = tmp
    PJ.BASELINES_SHA, PJ.ABLATIONS_SHA, PJ.ATTACKERS_SHA = bl["sha256"], bl["ablations_sha256"], at["sha256"]
    PJ.check_v3_freeze = lambda: []
    args = PJ.build_parser().parse_args(["verify"])
    try:
        spec = PJ.load_spec(args)
    except PJ.Refusal as e:
        print("REFUSED:", e)
        return
    print("official load_spec: OK; notes:", spec["notes"])
    built = PJ.method_set(None, None, spec)
    names = [m.name for m in built]
    meta = {m.name: PJ.method_meta(m) for m in built}
    cfg_names = set(bl["methods"]) | set(bl["references"]) | set(bl["ablations"])
    run_names = {n for n in names if not PJ.TIE_RE.match(n)}
    print(f"method set: {len(names)} instances; config entries {len(cfg_names)}")
    print("  in the method set but not frozen:", sorted(run_names - cfg_names))
    print("  frozen but not in the method set:", sorted(cfg_names - run_names))
    print("  extra (generic) methods:", spec["extra"])
    print("  group 'other':", sorted(k for k, v in meta.items() if v["group"] == "other"))
    print("  ORACLE-SUPERVISED:", sorted(k for k, v in meta.items() if v["oracle_supervised"]),
          "config lists", bl.get("oracle_supervised"))
    print("  ablations:", sorted(k for k, v in meta.items() if v["ablation"]))
    # frozen params actually reach the instances (tuned classes: the selected variant)
    bad = []
    for name, entry in list(bl["methods"].items()) + list(bl["ablations"].items()):
        m = next(x for x in built if x.name == name)
        want = PJ._norm({k: v for k, v in (entry.get("params") or {}).items() if k != "name"})
        if PJ._norm(PJ.ctor_params(m)) != want:
            bad.append(name)
    print("  instances whose constructor params differ from the frozen entry:", bad)
    tun = {k: v.get("selected") for k, v in (bl.get("tuning") or {}).items() if v.get("tuned")}
    print("  tuned classes in the config:", sorted(tun))
    abt = {k: v.get("selected") for k, v in (bl.get("ablations_tuning") or {}).items() if v.get("tuned")}
    print("  tuned ablation classes:", sorted(abt))
    # adaptive defences: official vs dev, and DetectorAware settings for every budget
    off = PJ.defences(spec)
    dev = PJ.defences(dict(spec, mode="dev"))
    print(f"adaptive defences official: {len(off)} instances; dev: {len(dev)}")
    print("  dev but not official:", sorted(set(dev) - set(off)))
    print("  official but not dev:", sorted(set(off) - set(dev)))
    print("  attackers config defences:", sorted(spec["attackers"]))
    print("  ablation defences in the attackers config:", sorted(set(spec["attackers"]) & set(PJ.ABLATIONS)),
          "config lists", at.get("ablation_defences"))
    trusting = [c.name for c in P.CLASSES if c.trust is not E.Method.trust]
    print("  trust-exposing competitor classes absent from official defences:", sorted(set(trusting) - set(off)))
    errs = []
    for d in off:
        for b in PJ.DA_BUDGETS:
            try:
                PJ.da_setting(spec, d, b)
            except Exception as e:  # noqa: BLE001
                errs.append((d, b, str(e)))
    print("  da_setting errors:", errs[:5], len(errs))
    srcs = {d: sorted({PJ.da_setting(spec, d, b)[2] for b in PJ.DA_BUDGETS}) for d in ("crs", "gsafe_xfer") if d in off}
    print("  borrowed settings sources:", srcs)
    # the default official results root (data/p4j_results) already holds v1-era official results: would a v2 official
    # subcommand be accepted there? (copy of its provenance.json only)
    prov = PJ.DATA / "p4j_results" / "provenance.json"
    if prov.exists():
        paths = PJ.Paths(str(tmp / "root"), False)
        paths.results.mkdir(parents=True)
        shutil.copy2(prov, paths.prov)
        try:
            PJ.check_provenance(paths, spec, False, print)
            print("default root data/p4j_results: accepted")
        except PJ.Refusal as e:
            print("default root data/p4j_results: REFUSED:", str(e)[-260:])
    print("tmp:", tmp)


if __name__ == "__main__":
    main()
