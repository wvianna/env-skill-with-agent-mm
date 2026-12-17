#!/bin/bash
#SBATCH --job-name=diag-offline
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:03:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/diag2-%j.out

echo "HOST $(hostname) DATE $(date -Is)"
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
echo "--- nvidia-smi -L ---"; nvidia-smi -L 2>&1
echo "--- internet test (5s) ---"; timeout 5 curl -sI https://archive.apache.org 2>&1 | head -1; echo "curl_rc=$?"
echo "--- nfs ---"; ls /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/bin/bench_native 2>&1; df -h /home | tail -1
echo "--- cuda ---"; /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7/bin/nvcc --version 2>&1 | tail -1
echo "--- java17 ---"; /home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3/bin/java -version 2>&1 | head -1
echo DONE
