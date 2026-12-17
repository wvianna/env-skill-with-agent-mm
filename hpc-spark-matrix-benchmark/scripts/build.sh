#!/bin/bash
# Build native backends (OpenBLAS CPU + CUDA/cuBLAS GPU), JNI library and native CLI.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OPENBLAS_PREFIX="${OPENBLAS_PREFIX:-/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openblas-0.3.26-hfd4q5spdho4hz2e4qtfuq62fmqsw5a6}"
CUDA_PREFIX="${CUDA_PREFIX:-/opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7}"
JAVA_INC="${JAVA_INC:-/usr/lib/jvm/java-11-openjdk/include}"
BUILD="$ROOT/build"
mkdir -p "$BUILD" "$ROOT/lib" "$ROOT/bin"

CXX=g++
CXXFLAGS="-O3 -std=c++17 -fPIC"
INC="-I$ROOT/src -I$OPENBLAS_PREFIX/include -I$CUDA_PREFIX/include"
LIBS="-L$OPENBLAS_PREFIX/lib -lopenblas -L$CUDA_PREFIX/lib64 -lcudart -lcublas"
RPATH="-Wl,-rpath,$OPENBLAS_PREFIX/lib -Wl,-rpath,$CUDA_PREFIX/lib64"

# Shared library used by JNI (Spark executors) and native CLI.
$CXX $CXXFLAGS -shared $INC \
  "$ROOT/src/cpu/cpu_backend.cpp" \
  "$ROOT/src/gpu/gpu_backend.cpp" \
  "$ROOT/src/native-bridge/matrix_native.cpp" \
  -I"$JAVA_INC" -I"$JAVA_INC/linux" \
  $LIBS $RPATH -o "$ROOT/lib/libmatrixbench.so"

# Native CLI benchmark.
$CXX $CXXFLAGS $INC \
  "$ROOT/src/cpu/bench_native.cpp" \
  "$ROOT/src/cpu/cpu_backend.cpp" \
  "$ROOT/src/gpu/gpu_backend.cpp" \
  $LIBS $RPATH -o "$ROOT/bin/bench_native"

echo "BUILD_OK"
ls -l "$ROOT/lib/libmatrixbench.so" "$ROOT/bin/bench_native"
