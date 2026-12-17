#!/bin/bash
# Verify the application runs without network access (paths/libs/classpath + native test).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
"$ROOT/scripts/check_dependencies.sh"
"$ROOT/bin/bench_native" --backend cpu --n 256 --threads 2 --reps 1 --warmup 0 --validate
echo "OFFLINE_RUN_OK"
