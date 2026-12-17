#!/bin/bash
# Compile the Spark benchmark application with the bundled Spark 3.5.1 jars.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SPARK_HOME="${SPARK_HOME:-$ROOT/env/spark-3.5.1-bin-hadoop3}"
JAVAC="${JAVAC:-/usr/lib/jvm/java-11-openjdk/bin/javac}"
mkdir -p "$ROOT/build/classes"
"$JAVAC" -cp "$SPARK_HOME/jars/*" -d "$ROOT/build/classes" \
  "$ROOT/src/spark/MatrixNative.java" \
  "$ROOT/src/spark/MatrixGen.java" \
  "$ROOT/src/spark/SparkBench.java"
echo "SPARK_BUILD_OK"
ls "$ROOT/build/classes"
