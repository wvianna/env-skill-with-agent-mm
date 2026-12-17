#!/bin/bash
# Submit one scenario to Slurm. Usage:
#   run_benchmark.sh E1 [dims...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCENARIO="${1:?cenario E1..E6}"
shift || true
DIMS="${*:-512 1024 2048 4096 8192}"
case "$SCENARIO" in
  E1|E2) PART=cpu; NODE=$([ "$SCENARIO" = E1 ] && echo bartolomeu-dias || echo vasco-da-gama); BACK=cpu; GPUS=0; THREADS=4; PARTITIONS=4; CPUS=16 ;;
  E3) PART=gpu; NODE=pedro-alvares-cabral; BACK=cpu; GPUS=0; THREADS=4; PARTITIONS=4; CPUS=16 ;;
  E4) PART=gpu; NODE=pedro-alvares-cabral; BACK=gpu; GPUS=1; THREADS=1; PARTITIONS=1; CPUS=8 ;;
  E5) PART=gpu; NODE=pedro-alvares-cabral; BACK=gpu; GPUS=2; THREADS=1; PARTITIONS=2; CPUS=8 ;;
  E6) echo "Use: sbatch scripts/spark_distributed.sbatch"; exec sbatch --export=ALL,DIMS="$DIMS",REPS=3,WARMUP=1 "$ROOT/scripts/spark_distributed.sbatch" ;;
  *) echo "cenario invalido: $SCENARIO"; exit 2 ;;
esac
GRES=""
[ "$GPUS" -gt 0 ] && GRES="--gres=gpu:$GPUS"
# shellcheck disable=SC2086
sbatch --partition="$PART" -w "$NODE" $GRES --cpus-per-task="$CPUS" \
  --export="ALL,SCENARIO=$SCENARIO,BACKEND=$BACK,GPUS=$GPUS,DIMS=\"$DIMS\",THREADS=$THREADS,PARTITIONS=$PARTITIONS,BLOCKS=4,REPS=5,WARMUP=1,VALIDATE=true" \
  "$ROOT/scripts/benchmark_job.sbatch"
