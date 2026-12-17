#!/bin/bash
#SBATCH --job-name=hpc-native
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/native-%A.out

set -euo pipefail
ROOT="/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark"
SCENARIO="${SCENARIO:?SCENARIO}"
BACKEND="${BACKEND:-cpu}"
DIMS="${DIMS:-512 1024 2048 4096}"
THREADS="${THREADS:-16}"
REPS="${REPS:-5}"
WARMUP="${WARMUP:-1}"
DEVICE="${DEVICE:-0}"
SEED="${SEED:-42}"

echo "=== NATIVE JOB $SLURM_JOB_ID scenario=$SCENARIO backend=$BACKEND host=$(hostname) ==="
for N in $DIMS; do
  EXTRA=""
  if [ "$N" -le 512 ]; then EXTRA="--validate"; fi
  if [ "$BACKEND" = "gpu" ]; then
    OUT="$ROOT/results/raw/${SCENARIO}-native-gpu-n${N}-$(date +%Y%m%d-%H%M%S).json"
    "$ROOT/bin/bench_native" --backend gpu --device "$DEVICE" --n "$N" --reps "$REPS" --warmup "$WARMUP" --seed "$SEED" $EXTRA > "$OUT"
  else
    OUT="$ROOT/results/raw/${SCENARIO}-native-cpu-n${N}-$(date +%Y%m%d-%H%M%S).json"
    "$ROOT/bin/bench_native" --backend cpu --n "$N" --threads "$THREADS" --reps "$REPS" --warmup "$WARMUP" --seed "$SEED" $EXTRA > "$OUT"
  fi
  echo "wrote $OUT"
done
echo "=== NATIVE_DONE ==="
