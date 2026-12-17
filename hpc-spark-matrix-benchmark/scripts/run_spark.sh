#!/bin/bash
# Run one Spark benchmark configuration. Intended to be called inside a Slurm job.
# Usage: run_spark.sh <scenario> <backend> <gpus> <n> <blocks> <threads> <partitions> <reps> <warmup> <validate>
set -euo pipefail
SCENARIO="${1:?scenario}"
BACKEND="${2:?cpu|gpu}"
GPUS="${3:-0}"
N="${4:-512}"
BLOCKS="${5:-8}"
THREADS="${6:-1}"
PARTITIONS="${7:-$((BLOCKS * BLOCKS))}"
REPS="${8:-5}"
WARMUP="${9:-1}"
VALIDATE="${10:-false}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# OpenJDK 17 from the Spack tree lives on NFS and is visible on all nodes.
export JAVA_HOME="${JAVA_HOME:-/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3}"
export PATH="$JAVA_HOME/bin:$PATH"
export SPARK_HOME="${SPARK_HOME:-$ROOT/env/spark-3.5.1-bin-hadoop3}"
export MATRIX_NATIVE_LIB="${MATRIX_NATIVE_LIB:-$ROOT/lib/libmatrixbench.so}"
export SPARK_LOCAL_IP=127.0.0.1
export SPARK_DRIVER_HOST=127.0.0.1
export OMP_NUM_THREADS=1
export SPARK_LOG_DIR="$ROOT/results/raw/spark-logs"
mkdir -p "$SPARK_LOG_DIR" "$ROOT/results/raw"

STAMP="$(date +%Y%m%d-%H%M%S)"
RUN_ID="${SCENARIO}-${BACKEND}-n${N}-g${GPUS}-${STAMP}"
OUT="$ROOT/results/raw/${RUN_ID}.json"
TMPDIR="${TMPDIR:-/tmp}/spark-${RUN_ID}"
mkdir -p "$TMPDIR"
export TMPDIR

SPARK_SUBMIT_OPTS="-Xmx8g -Xms1g" "$SPARK_HOME/bin/spark-submit" \
  --master "local[${PARTITIONS}]" \
  --driver-memory 8g \
  --conf "spark.local.dir=$TMPDIR" \
  --conf "spark.ui.enabled=false" \
  --conf "spark.driver.extraJavaOptions=-Djava.io.tmpdir=$TMPDIR" \
  --class SparkBench \
  "$ROOT/build/classes" \
  --scenario "$SCENARIO" --backend "$BACKEND" --gpus "$GPUS" --n "$N" \
  --blocks "$BLOCKS" --threads "$THREADS" --partitions "$PARTITIONS" \
  --reps "$REPS" --warmup "$WARMUP" --seed 42 --validate "$VALIDATE" \
  --run-id "$RUN_ID" --out "$OUT" \
  > "$ROOT/results/raw/${RUN_ID}.log" 2>&1

echo "RESULT_JSON=$OUT"
tail -2 "$ROOT/results/raw/${RUN_ID}.log"
