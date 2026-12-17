#!/bin/bash
#SBATCH --job-name=hpc-finalize
#SBATCH --partition=cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --output=/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/results/raw/finalize-%j.out

set -euo pipefail
ROOT="/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark"
cd "$ROOT"
python3 scripts/generate_reports.py
bash tests/run_tests.sh
echo "FINALIZE_DONE"
