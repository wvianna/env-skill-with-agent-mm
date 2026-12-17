# Operação Slurm

## Partições e nós
- `cpu` (default): `bartolomeu-dias`, `vasco-da-gama` (64 CPUs, 257 GB, `DefMemPerCPU=4000`).
- `gpu`: `pedro-alvares-cabral` (`gres/gpu:2`).

## Scripts
| Script | Uso |
|---|---|
| `scripts/benchmark_job.sbatch` | job genérico E1–E5 por variáveis (`SCENARIO`, `BACKEND`, `GPUS`, `DIMS`, `THREADS`, `PARTITIONS`, `BLOCKS`, `REPS`, `WARMUP`, `VALIDATE`) |
| `scripts/native_job.sbatch` | benchmark nativo (`bench_native`) CPU/GPU |
| `scripts/spark_distributed.sbatch` | E6: Spark standalone em 2 nós CPU |
| `scripts/test_gpu.sh` | teste numérico GPU (sbatch com `--gres=gpu:1`) |
| `scripts/run_benchmark.sh` | atalho de submissão por cenário |

## Exemplos
```bash
# E1/E2/E3
sbatch --partition=cpu -w bartolomeu-dias \
  --export=ALL,SCENARIO=E1,BACKEND=cpu,GPUS=0,DIMS="512 1024 2048 4096 8192",THREADS=4,PARTITIONS=4,BLOCKS=4,REPS=7,WARMUP=1,VALIDATE=true \
  scripts/benchmark_job.sbatch
# E4/E5
sbatch --partition=gpu -w pedro-alvares-cabral --gres=gpu:1 --cpus-per-task=8 --mem=64G \
  --export=ALL,SCENARIO=E4,BACKEND=gpu,GPUS=1,DIMS="512 1024 2048 4096 8192",THREADS=1,PARTITIONS=1,BLOCKS=4,REPS=5,WARMUP=1,VALIDATE=true \
  scripts/benchmark_job.sbatch
```
Consultas: `squeue -u $USER`, `sacct -j <id>`, `scontrol show job <id>`.
Jobs E4/E5 devem ser sequenciais (E5 com `--dependency=afterok:<E4>`) para evitar
concorrência entre GPUs.
