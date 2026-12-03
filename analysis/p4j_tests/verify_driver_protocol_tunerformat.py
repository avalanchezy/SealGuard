"""Probe (review of analysis/p4_journal.py): does official mode accept a baselines config in the format the actual
tuner (analysis/p4j_tune_baselines.py) writes?

No data is loaded and nothing is tuned: the 'methods' dict is p4j_tune_baselines.default_specs() (the tuner starts
from it and only replaces the params of the tuned classes, so every untuned entry is written exactly like this), the
freeze file has the tuner's keys (config_sha256, v3_sha256, code = the tuner's CODE_FILES hashes). Everything goes to
a temp --config-dir / --root.

Run: python analysis/p4j_tests/verify_driver_protocol_tunerformat.py
"""
import io
import json
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import p4_journal as PJ  # noqa: E402
import p4j_tune_baselines as TB  # noqa: E402


def main():
    tmp = Path(tempfile.mkdtemp(prefix="p4j_verify_fmt_"))
    try:
        methods = TB.default_specs()
        for k in ("vote_r0", "ta_noq", "mad_r1", "mad_g", "judge_r0_qwen14b", "deepseek_alone", "krum"):
            if k in methods:
                print(f"tuner entry {k}: {json.dumps(methods[k])}")
        bl = dict(method="baselines", version="v1", v3_sha256=TB.V3_SHA, methods=methods, sha256=TB.sha_obj(methods),
                  references=TB.reference_specs(TB.load_v3()[0]))
        da = {"ta": {"0.02": [0.1, 4], "1.0": [0.2, 8]}, "ta_plus": {"0.02": [0.1, 8], "1.0": [0.2, 8]}}
        at = dict(version="v1", baselines_sha256=bl["sha256"], v3_sha256=TB.V3_SHA, detector_aware=da,
                  sha256=TB.sha_obj(da))
        fz = dict(version="v1", stage="baselines", config_sha256=bl["sha256"], v3_sha256=TB.V3_SHA,
                  code=TB.code_hashes())
        cfg = tmp / "cfg"
        cfg.mkdir()
        PJ.write_json(cfg / PJ.BASELINES_NAME, bl, indent=1)
        PJ.write_json(cfg / PJ.ATTACKERS_NAME, at, indent=1)
        PJ.write_json(cfg / PJ.FREEZE_NAME, fz, indent=1)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = PJ.main(["verify", "--config-dir", str(cfg), "--root", str(tmp / "root")])
        print(f"driver verify (official) on the tuner-format config: rc={rc}")
        for line in buf.getvalue().splitlines():
            if "REFUSED" in line or "official verification" in line:
                print("  ", line)
        # every individual entry the driver refuses
        refused = {}
        for name, spec in sorted(methods.items()):
            try:
                PJ.parse_baselines({name: spec})
            except PJ.Refusal as e:
                refused[name] = str(e)
        print(f"{len(refused)} of {len(methods)} tuner entries refused one by one by parse_baselines:")
        for k, v in refused.items():
            print(f"   {k}: {v}")
        # the freeze key the tuner writes (config_sha256) is not checked: a mismatching value still verifies
        ok_methods = {k: v for k, v in methods.items() if k not in refused}
        bl2 = dict(bl, methods=ok_methods, sha256=TB.sha_obj(ok_methods))
        at2 = dict(at, baselines_sha256=bl2["sha256"])
        fz2 = dict(fz, config_sha256="0" * 64)
        PJ.write_json(cfg / PJ.BASELINES_NAME, bl2, indent=1)
        PJ.write_json(cfg / PJ.ATTACKERS_NAME, at2, indent=1)
        PJ.write_json(cfg / PJ.FREEZE_NAME, fz2, indent=1)
        with redirect_stdout(io.StringIO()):
            rc2 = PJ.main(["verify", "--config-dir", str(cfg), "--root", str(tmp / "root")])
        print(f"freeze config_sha256 = 000..0 (does not match the baselines config), refused entries dropped: "
              f"verify rc={rc2} (0 = accepted)")
        # is the driver itself covered by the tuner's freeze?
        print(f"analysis/p4_journal.py in the tuner's freeze code list: {'analysis/p4_journal.py' in fz['code']}")
        # the tuner's attackers stage tolerates a change of the tuner file itself (SELF_FILE) since the baselines
        # freeze; the driver checks every code entry of freeze_baselines
        fz3 = dict(fz2, code=dict(fz["code"], **{TB.SELF_FILE: "f" * 64}))
        PJ.write_json(cfg / PJ.FREEZE_NAME, fz3, indent=1)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc3 = PJ.main(["verify", "--config-dir", str(cfg), "--root", str(tmp / "root")])
        old, now = fz3["code"], TB.code_hashes()
        hard = [f for f in sorted(f for f in set(old) | set(now) if old.get(f) != now.get(f)) if f != TB.SELF_FILE]
        print(f"only {TB.SELF_FILE} changed since the baselines freeze: tuner's own rule accepts: {not hard}; "
              f"driver verify rc={rc3}: "
              f"{[l for l in buf.getvalue().splitlines() if 'REFUSED' in l][:1]}")
        # an incomplete baselines config (one entry) verifies; the other tuned classes silently get class defaults
        one = {"hedge": ok_methods["hedge"]}
        bl4 = dict(bl, methods=one, sha256=TB.sha_obj(one))
        PJ.write_json(cfg / PJ.BASELINES_NAME, bl4, indent=1)
        PJ.write_json(cfg / PJ.ATTACKERS_NAME, dict(at, baselines_sha256=bl4["sha256"]), indent=1)
        PJ.write_json(cfg / PJ.FREEZE_NAME, fz2, indent=1)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc4 = PJ.main(["verify", "--config-dir", str(cfg), "--root", str(tmp / "root")])
        spec = PJ.load_spec(PJ.build_parser().parse_args(["verify", "--config-dir", str(cfg), "--root",
                                                           str(tmp / "root")]))
        ms = {m.name: m for m in PJ.method_set(None, None, spec)}
        print(f"baselines config with ONLY 'hedge': verify rc={rc4}; krum W={ms['krum'].W}, "
              f"eigentrust alpha={ms['eigentrust'].alpha}, ds1_online params={ms['ds1_online'].params()} "
              f"(class defaults); any warning printed: {'WARN' in buf.getvalue() or 'default' in buf.getvalue()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
