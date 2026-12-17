# Test results — 2026-12-17T17:46:10-03:00

## 1. Build
BUILD_OK
-rwxrwxr-x 1 william.vianna william.vianna 38984 Dec 17 17:46 /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/bin/bench_native
-rwxrwxr-x 1 william.vianna william.vianna 24368 Dec 17 17:46 /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/lib/libmatrixbench.so
SPARK_BUILD_OK
MatrixGen.class
MatrixNative.class
SparkBench$Block.class
SparkBench$BlockResult.class
SparkBench.class

## 2. Dependencies
OK   g++: /usr/bin/g++
OK   Java 17: /home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3/bin/java
OK   Spark: /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/env/spark-3.5.1-bin-hadoop3/bin/spark-submit
OK   CUDA nvcc: /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7/bin/nvcc
OK   cuBLAS: /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7/lib64/libcublas.so
OK   OpenBLAS: /home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openblas-0.3.26-hfd4q5spdho4hz2e4qtfuq62fmqsw5a6/lib/libopenblas.so
OK   JNI lib: /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/lib/libmatrixbench.so
OK   Native CLI: /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/bin/bench_native
OK   Spark classes: /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/build/classes/SparkBench.class
OK   Spark jar: /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/build/bench.jar

## 3. Native CPU numerical validation (naive double reference)
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/TEST-cpu-n256.json: max_abs=1.422e-05 max_rel=8.196e-02 frob_rel=2.836e-07
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/TEST-cpu-n512.json: max_abs=1.967e-05 max_rel=3.482e-01 frob_rel=2.867e-07
RESULT: PASS

## 4. Spark GPU numerical validation vs OpenBLAS (collected runs)
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E4-gpu-n1024-g1-20261217-173748.json: max_abs=2.861e-05 max_rel=1.900e+01 frob_rel=3.041e-07
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E4-gpu-n2048-g1-20261217-173751.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E4-gpu-n4096-g1-20261217-173754.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E4-gpu-n512-g1-20261217-173746.json: max_abs=2.193e-05 max_rel=2.143e-01 frob_rel=2.788e-07
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E4-gpu-n8192-g1-20261217-173758.json: no validation block
RESULT: PASS

## 5. Spark CPU numerical validation vs OpenBLAS (collected runs)
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E1-cpu-n1024-g0-20261217-173654.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E1-cpu-n2048-g0-20261217-173657.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E1-cpu-n4096-g0-20261217-173700.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E1-cpu-n512-g0-20261217-173652.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E1-cpu-n8192-g0-20261217-173706.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E2-cpu-n1024-g0-20261217-173656.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E2-cpu-n2048-g0-20261217-173659.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E2-cpu-n4096-g0-20261217-173701.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E2-cpu-n512-g0-20261217-173654.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E2-cpu-n8192-g0-20261217-173707.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n1024-g0-20261217-173702.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n1024-g0-20261217-173846.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n2048-g0-20261217-173705.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n2048-g0-20261217-173848.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n4096-g0-20261217-173707.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n4096-g0-20261217-173851.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n512-g0-20261217-173700.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n512-g0-20261217-173843.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n8192-g0-20261217-173714.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E3-cpu-n8192-g0-20261217-173856.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E6-dist-cpu-n1024-20261217-174213.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E6-dist-cpu-n2048-20261217-174217.json: no validation block
SKIP /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E6-dist-cpu-n4096-20261217-174221.json: no validation block
PASS /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/E6-dist-cpu-n512-20261217-174209.json: max_abs=0.000e+00 max_rel=0.000e+00 frob_rel=0.000e+00
RESULT: PASS

## 6. Error handling checks
- n divisivel pela grade (SparkBench lança IllegalArgumentException)
- OpenBLAS threads fixadas uma vez por processo (evita corrida em cpus concorrentes)
- JNI lança RuntimeException em falha CUDA/cuBLAS
- submissão bloqueada na interface para dimensões inválidas

## 7. Determinism (checksum_sq constante entre repetições)
checked 29 runs, inconsistent=0
