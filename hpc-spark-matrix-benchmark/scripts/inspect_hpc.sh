#!/bin/bash
# Read-only inspection of the HPC environment.
set -uo pipefail
echo "=== hostname / user ==="; hostname; whoami; date -Is
echo "=== sinfo ==="; sinfo 2>&1
echo "=== partitions ==="; scontrol show partition 2>&1 | grep -E "PartitionName|Nodes=|TotalCPUs|DefaultTime|DefMemPerCPU"
echo "=== nodes ==="; scontrol show node 2>&1 | grep -E "NodeName|CPUTot|RealMemory|Gres=|State="
echo "=== squeue (gpu) ==="; squeue -p gpu -o "%.8i %.10u %.12j %.8T %.10M %b %R" 2>&1
echo "=== spack ==="; spack --version 2>&1; spack env list 2>&1
echo "=== nvidia-smi (if available) ==="; nvidia-smi -L 2>&1 || true
