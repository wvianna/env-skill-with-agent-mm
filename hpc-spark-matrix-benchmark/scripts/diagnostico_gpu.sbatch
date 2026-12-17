#!/bin/bash
#SBATCH --job-name=diag-hpc
#SBATCH --partition=gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --gres=gpu:1
#SBATCH --mem=2G
#SBATCH --time=00:05:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/diag-%j.out

echo "HOST $(hostname)"
echo "DATE $(date -Is)"
echo "JOBID $SLURM_JOB_ID"
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"
echo "NPROC $(nproc)  MEM_MB $(free -m | awk '/Mem:/{print $2}')"
echo "--- nvidia-smi -L ---"; nvidia-smi -L 2>&1
echo "--- nvidia-smi ---"; nvidia-smi --query-gpu=name,memory.total,driver_version,utilization.gpu,memory.used --format=csv 2>&1
echo "--- nvcc ---"; /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7/bin/nvcc --version 2>&1 | tail -2
echo "--- libcublas ---"; ls /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7/lib64/libcublas.so.* 2>&1
echo "--- java ---"; /usr/lib/jvm/java-11-openjdk/bin/java -version 2>&1 | head -1; /usr/bin/java -version 2>&1 | head -1
echo "--- home nfs test ---"; touch /home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/.diag_gpu_ok && echo "home writable ok"
echo "--- internet (5s) ---"; timeout 5 curl -sI https://archive.apache.org 2>&1 | head -1; echo "curl_rc=$?"
echo "--- g++ ---"; g++ --version 2>&1 | head -1
echo "--- python ---"; python3 --version 2>&1
echo DONE
