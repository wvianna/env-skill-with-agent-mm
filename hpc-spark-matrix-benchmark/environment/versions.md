# Versões e ambiente

Registrado em 2026-12-17 a partir de comandos no cluster e dos jobs Slurm.

| Componente | Versão / caminho | Origem |
|---|---|---|
| Slurm | 23.11.8 | `sinfo`/`scontrol` |
| Sistema | Rocky Linux 8, kernel 4.18.0-513.5.1.el8_9.x86_64 | `scontrol show node` |
| CPU | AMD EPYC 9124, 2 sockets × 16 núcleos × 2 threads (64 CPUs), 257113 MB RAM | job `lscpu`/`free` |
| GPU | 2 × NVIDIA A2, 15356 MiB cada | job `nvidia-smi` |
| Driver NVIDIA | 550.54.14 | job `nvidia-smi` |
| CUDA Toolkit | 12.4.1 (externo, somente leitura) em `/opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7` | `ls`/spack |
| cuBLAS | 12.4.5.8 (`libcublas.so.12.4.5.8`) | `ls` |
| OpenBLAS | 0.3.26 `threads=openmp` em `/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openblas-0.3.26-hfd4q5spdho4hz2e4qtfuq62fmqsw5a6` | `spack find` |
| Spack | 0.23.1; ambiente `hpc-ia` | `spack --version` |
| Java | OpenJDK 17.0.11_9 (Spack, NFS) usado pelo Spark; Java 11/8 disponíveis no sistema | `java -version` |
| Apache Spark | 3.5.1 `bin-hadoop3`, extraído em `env/spark-3.5.1-bin-hadoop3` | download `archive.apache.org` (SHA-256 em `env/SHA256SUMS`) |
| Compilador | gcc/g++ 8.5.0 (sistema) | `g++ --version` |
| Python | 3.12 (miniconda Spack) com matplotlib 3.9.3, numpy 2.1.3 | `python3 -c` |

## Reprodução do ambiente

- CUDA é externo e somente leitura (`environment/spack.yaml`).
- Spark foi obtido como distribuição binária oficial no nó de login (com Internet) e
  colocado em `/home` (NFS compartilhado). O nó GPU é executado offline.
- OpenBLAS e OpenJDK são provenientes da árvore Spack já instalada.
