#!/usr/bin/env python3
"""Quick summary of raw results (Spark and native)."""
import glob
import json
import os
import statistics

RAW = os.path.join(os.path.dirname(__file__), "..", "results", "raw")


def main():
    spark = {}
    native = {}
    for f in sorted(glob.glob(os.path.join(RAW, "*.json"))):
        try:
            with open(f) as fh:
                d = json.load(fh)
        except Exception:
            continue
        if "spark_version" in d and "repetitions" in d:
            key = (d["scenario"], d["n"], d["backend"], d["gpus_requested"])
            if key not in spark or d["timestamp"] > spark[key]["timestamp"]:
                spark[key] = d
    print("== SPARK ==")
    for k in sorted(spark, key=lambda x: (x[0], x[1])):
        d = spark[k]
        js = sorted(r["job_ns"] for r in d["repetitions"])
        gs = sorted(r["gflops_job"] for r in d["repetitions"])
        v = d.get("validation", {})
        print(f"{k[0]} n={k[1]:5d} host={d['hostname']:20s} job_med={js[len(js)//2]/1e9:8.3f}s "
              f"gflops_med={gs[len(gs)//2]:8.2f} spark_init={d['times_ns']['spark_init']/1e9:.2f}s "
              f"frob_rel={v.get('frob_rel', '')} max_abs={v.get('max_abs', '')}")
    print("== NATIVE ==")
    for f in sorted(glob.glob(os.path.join(RAW, "*-native-*.json"))):
        with open(f) as fh:
            d = json.load(fh)
        g = [d["flops"] / ns for ns in d["compute_ns"]]
        print(f"{os.path.basename(f)[:40]:40s} n={d['n']:5d} backend={d['backend']:3s} "
              f"gflops_med={statistics.median(g):8.2f} val={d.get('validate', {}).get('frob_rel', '')}")


if __name__ == "__main__":
    main()
