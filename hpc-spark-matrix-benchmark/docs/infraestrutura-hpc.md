# Infraestrutura HPC (validada por comandos e jobs)

| Nó | Partição | CPUs | RAM (MB) | GPUs | Observação |
|---|---|---|---|---|---|
| mgt1 | login | — | — | — | acesso com Internet (download Spark) |
| bartolomeu-dias | cpu | 64 (2×16×2) | 257113 | — | AMD EPYC 9124 |
| vasco-da-gama | cpu | 64 (2×16×2) | 257113 | — | AMD EPYC 9124 |
| pedro-alvares-cabral | gpu | 64 (2×16×2) | 257113 | 2 × NVIDIA A2 (15356 MiB) | driver 550.54.14 |

- Slurm 23.11.8; partições `cpu` (default, `DefaultTime=1-00:00:00`, `MaxTime=UNLIMITED`, `DefMemPerCPU=4000`) e `gpu` (`gres/gpu=2`, `TRESBillingWeights GPU=20`).
- Spack 0.23.1; árvore `/home/william.vianna/spack` (`linux-rocky8-zen/gcc-8.5.0`); ambiente `hpc-ia` com cmake@3.27.9, ninja@1.11.1, openblas@0.3.26 (threads=openmp), cuda@12.4.1 externo.
- CUDA 12.4.1 em `/opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7` (nvcc 12.4.131, cuBLAS 12.4.5.8).
- Java: OpenJDK 17.0.11_9 no Spack (usado pelo Spark); sistema tem Java 8 e 11.
- Spark 3.5.1 instalado em `env/spark-3.5.1-bin-hadoop3` (NFS).
- `/home` e `/opt/software` em NFS4; visíveis nos nós de processamento (confirmado em jobs).
- Nó GPU sem Internet (job de diagnóstico executado; ver `results/raw/` logs).
