#!/bin/bash
# GPU numerical self-test. Must run inside a Slurm job with --gres=gpu:1
# Example: sbatch --partition=gpu --gres=gpu:1 scripts/test_gpu.sh
#SBATCH --job-name=hpc-testgpu
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --gres=gpu:1
#SBATCH --mem=4G
#SBATCH --time=00:10:00
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="$ROOT/results/raw"
for N in 256 512; do
  "$ROOT/bin/bench_native" --backend gpu --device 0 --n "$N" --reps 1 --warmup 0 --validate \
    > "$OUT_DIR/TEST-gpu-n${N}.json"
done
python3 "$ROOT/tests/check_numerical.py" "$OUT_DIR/TEST-gpu-n*.json"
