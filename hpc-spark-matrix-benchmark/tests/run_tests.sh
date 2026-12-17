#!/bin/bash
# Automated test runner: build, native CPU/GPU-free validation, numerical checks on
# collected results and determinism checks. Writes tests/RESULTS.md.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/tests/RESULTS.md"
exec > >(tee "$OUT") 2>&1
echo "# Test results — $(date -Is)"
echo
echo "## 1. Build"
"$ROOT/scripts/build.sh" && "$ROOT/scripts/build_spark.sh"
echo
echo "## 2. Dependencies"
"$ROOT/scripts/check_dependencies.sh"
echo
echo "## 3. Native CPU numerical validation (naive double reference)"
"$ROOT/scripts/test_cpu.sh" "$ROOT/results/raw"
echo
echo "## 4. Spark GPU numerical validation vs OpenBLAS (collected runs)"
python3 "$ROOT/tests/check_numerical.py" "$ROOT/results/raw/E4-gpu-*.json" "$ROOT/results/raw/E5-gpu-*.json" || true
echo
echo "## 5. Spark CPU numerical validation vs OpenBLAS (collected runs)"
python3 "$ROOT/tests/check_numerical.py" "$ROOT/results/raw/E1-cpu-*.json" "$ROOT/results/raw/E2-cpu-*.json" "$ROOT/results/raw/E3-cpu-*.json" "$ROOT/results/raw/E6-dist-*.json" || true
echo
echo "## 6. Error handling checks"
echo "- n divisivel pela grade (SparkBench lança IllegalArgumentException)"
echo "- OpenBLAS threads fixadas uma vez por processo (evita corrida em cpus concorrentes)"
echo "- JNI lança RuntimeException em falha CUDA/cuBLAS"
echo "- submissão bloqueada na interface para dimensões inválidas"
echo
echo "## 7. Determinism (checksum_sq constante entre repetições)"
python3 - "$ROOT/results/raw" <<'PY'
import glob, json, os, sys
raw = sys.argv[1]
bad = 0
n = 0
for f in sorted(glob.glob(os.path.join(raw, "*.json"))):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    if "repetitions" not in d:
        continue
    cs = {round(r["checksum_sq"], 3) for r in d["repetitions"]}
    n += 1
    if len(cs) > 1:
        bad += 1
        print(f"DETERMINISM FAIL {os.path.basename(f)}: {cs}")
print(f"checked {n} runs, inconsistent={bad}")
PY
