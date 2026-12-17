#!/usr/bin/env python3
"""Check numerical validation results in raw JSON files.
Usage: check_numerical.py <glob/files...>
Tolerance (FP32): frob_rel <= 1e-5 and max_abs <= 1e-2.
"""
import glob
import json
import sys

TOL_FROB_REL = 1e-5
TOL_MAX_ABS = 1e-2


def main(paths):
    files = []
    for p in paths:
        files.extend(glob.glob(p))
    if not files:
        print("FAIL: no files matched")
        return 1
    ok = True
    for f in sorted(files):
        with open(f) as fh:
            d = json.load(fh)
        v = d.get("validation")
        if v and "frob_rel" in v:
            good = v["frob_rel"] <= TOL_FROB_REL and v["max_abs"] <= TOL_MAX_ABS
            print(f"{'PASS' if good else 'FAIL'} {f}: max_abs={v['max_abs']:.3e} max_rel={v['max_rel']:.3e} frob_rel={v['frob_rel']:.3e}")
            ok = ok and good
        elif "validate" in d:
            v = d["validate"]
            good = v["frob_rel"] <= TOL_FROB_REL and v["max_abs"] <= TOL_MAX_ABS
            print(f"{'PASS' if good else 'FAIL'} {f}: max_abs={v['max_abs']:.3e} max_rel={v['max_rel']:.3e} frob_rel={v['frob_rel']:.3e}")
            ok = ok and good
        else:
            print(f"SKIP {f}: no validation block")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
