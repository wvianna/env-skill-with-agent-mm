#!/bin/bash
#SBATCH --job-name=hpc-dist
#SBATCH --partition=cpu
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:40:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/dist-%A.out

set -euo pipefail
ROOT="/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark"
DIMS="${DIMS:-512 1024 2048 4096}"
REPS="${REPS:-3}"
WARMUP="${WARMUP:-1}"
MASTER_FILE="$ROOT/results/raw/dist-master-${SLURM_JOB_ID}.txt"
STOP_FILE="$ROOT/results/raw/dist-stop-${SLURM_JOB_ID}.txt"
rm -f "$MASTER_FILE" "$STOP_FILE"
echo "=== DIST JOB $SLURM_JOB_ID nodes=$(scontrol show hostnames $SLURM_JOB_NODELIST | tr '\n' ' ') ==="
srun --ntasks=2 --ntasks-per-node=1 --export=ALL \
  bash "$ROOT/scripts/distributed_node.sh" "$ROOT" "$MASTER_FILE" "$STOP_FILE" "$DIMS" "$REPS" "$WARMUP"
rm -f "$MASTER_FILE" "$STOP_FILE"
echo "=== DIST_DONE $SLURM_JOB_ID ==="
