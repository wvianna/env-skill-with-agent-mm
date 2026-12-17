#!/bin/bash
# Runs on each allocated node of the distributed Spark job.
set -uo pipefail
ROOT="$1"; MASTER_FILE="$2"; STOP_FILE="$3"; DIMS="$4"; REPS="$5"; WARMUP="$6"
HOST="$(hostname)"
export JAVA_HOME="/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3"
export PATH="$JAVA_HOME/bin:$PATH"
export SPARK_HOME="$ROOT/env/spark-3.5.1-bin-hadoop3"
export MATRIX_NATIVE_LIB="$ROOT/lib/libmatrixbench.so"
export SPARK_LOCAL_IP="$HOST"
export OMP_NUM_THREADS=1
echo "node=$HOST nodeid=${SLURM_NODEID} cpus=$(nproc)"

if [ "${SLURM_NODEID}" = "0" ]; then
  echo "$HOST" > "$MASTER_FILE"
  "$SPARK_HOME/bin/spark-class" org.apache.spark.deploy.master.Master --host "$HOST" --port 7077 --webui-port 8081 \
      > "$ROOT/results/raw/dist-master-${SLURM_JOB_ID}.log" 2>&1 &
  MPID=$!
  sleep 5
  "$SPARK_HOME/bin/spark-class" org.apache.spark.deploy.worker.Worker "spark://$HOST:7077" --cores "${SLURM_CPUS_PER_TASK:-8}" --memory 24g \
      > "$ROOT/results/raw/dist-worker0-${SLURM_JOB_ID}.log" 2>&1 &
  WPID=$!
  sleep 8
  for N in $DIMS; do
    VAL="false"; [ "$N" -le 1024 ] && VAL="true"
    RUN_ID="E6-dist-cpu-n${N}-$(date +%Y%m%d-%H%M%S)"
    OUT="$ROOT/results/raw/${RUN_ID}.json"
    "$SPARK_HOME/bin/spark-submit" --master "spark://$HOST:7077" --deploy-mode client \
      --driver-memory 8g --executor-memory 20g --total-executor-cores 16 \
      --conf spark.ui.enabled=false --class SparkBench "$ROOT/build/bench.jar" \
      --scenario E6 --backend cpu --gpus 0 --n "$N" --blocks 4 --threads 1 --partitions 16 \
      --reps "$REPS" --warmup "$WARMUP" --seed 42 --validate "$VAL" \
      --run-id "$RUN_ID" --out "$OUT" > "$ROOT/results/raw/${RUN_ID}.log" 2>&1
    echo "N=$N rc=$? out=$OUT"
  done
  touch "$STOP_FILE"
  sleep 2
  kill "$WPID" "$MPID" 2>/dev/null || true
else
  for i in $(seq 1 120); do [ -f "$MASTER_FILE" ] && break; sleep 1; done
  MHOST="$(cat "$MASTER_FILE")"
  sleep 5
  "$SPARK_HOME/bin/spark-class" org.apache.spark.deploy.worker.Worker "spark://$MHOST:7077" --cores "${SLURM_CPUS_PER_TASK:-8}" --memory 24g \
      > "$ROOT/results/raw/dist-worker1-${SLURM_JOB_ID}.log" 2>&1 &
  WPID=$!
  for i in $(seq 1 3600); do [ -f "$STOP_FILE" ] && break; sleep 1; done
  kill "$WPID" 2>/dev/null || true
fi
echo "node=$HOST done"
