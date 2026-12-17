#!/bin/bash
# Verify required software and artifacts exist on the shared filesystem.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CUDA_PREFIX="${CUDA_PREFIX:-/opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7}"
OPENBLAS_PREFIX="${OPENBLAS_PREFIX:-/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openblas-0.3.26-hfd4q5spdho4hz2e4qtfuq62fmqsw5a6}"
JAVA_HOME="${JAVA_HOME:-/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3}"
check() { if [ -e "$2" ]; then echo "OK   $1: $2"; else echo "MISS $1: $2"; fi; }
check "g++" "$(command -v g++)"
check "Java 17" "$JAVA_HOME/bin/java"
check "Spark" "$ROOT/env/spark-3.5.1-bin-hadoop3/bin/spark-submit"
check "CUDA nvcc" "$CUDA_PREFIX/bin/nvcc"
check "cuBLAS" "$CUDA_PREFIX/lib64/libcublas.so"
check "OpenBLAS" "$OPENBLAS_PREFIX/lib/libopenblas.so"
check "JNI lib" "$ROOT/lib/libmatrixbench.so"
check "Native CLI" "$ROOT/bin/bench_native"
check "Spark classes" "$ROOT/build/classes/SparkBench.class"
check "Spark jar" "$ROOT/build/bench.jar"
