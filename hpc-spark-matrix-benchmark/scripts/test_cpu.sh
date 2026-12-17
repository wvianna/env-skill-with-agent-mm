#!/bin/bash
# CPU numerical self-test (native OpenBLAS vs naive double reference).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="${1:-$ROOT/results/raw}"
mkdir -p "$OUT_DIR"
for N in 256 512; do
  "$ROOT/bin/bench_native" --backend cpu --n "$N" --threads 4 --reps 1 --warmup 0 --validate \
    > "$OUT_DIR/TEST-cpu-n${N}.json"
done
python3 "$ROOT/tests/check_numerical.py" "$OUT_DIR/TEST-cpu-n*.json"
