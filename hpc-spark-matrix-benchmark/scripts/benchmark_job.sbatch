#!/bin/bash
#SBATCH --job-name=hpc-mbench
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/job-%A.out

set -euo pipefail
ROOT="/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark"
SCENARIO="${SCENARIO:?SCENARIO}"
BACKEND="${BACKEND:-cpu}"
GPUS="${GPUS:-0}"
DIMS="${DIMS:-512 1024 2048 4096}"
BLOCKS="${BLOCKS:-4}"
PARTITIONS="${PARTITIONS:-16}"
THREADS="${THREADS:-1}"
REPS="${REPS:-5}"
WARMUP="${WARMUP:-1}"
VALIDATE="${VALIDATE:-false}"

echo "=== JOB $SLURM_JOB_ID scenario=$SCENARIO backend=$BACKEND gpus=$GPUS ==="
echo "host=$(hostname) date=$(date -Is) cpus_alloc=${SLURM_CPUS_PER_TASK} mem_alloc_mb=$((SLURM_MEM_PER_NODE))"
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
echo "nproc=$(nproc) cpu_alloc=$(scontrol show job $SLURM_JOB_ID | grep -m1 NumCPUs)"
if [ "$BACKEND" = "gpu" ]; then
  nvidia-smi --query-gpu=index,name,memory.total,driver_version,temperature.gpu,utilization.gpu --format=csv
  nvidia-smi -L
fi
free -m | head -2
lscpu | grep -E "Model name|Socket|Core|Thread" | head -6 || true

for N in $DIMS; do
  VAL="$VALIDATE"
  if [ "$VALIDATE" = "true" ] && [ "$N" -gt 1024 ]; then VAL="false"; fi
  echo ">>> N=$N validate=$VAL $(date -Is)"
  "$ROOT/scripts/run_spark.sh" "$SCENARIO" "$BACKEND" "$GPUS" "$N" "$BLOCKS" "$THREADS" "$PARTITIONS" "$REPS" "$WARMUP" "$VAL"
done
echo "=== JOB_DONE $SLURM_JOB_ID $(date -Is) ==="
