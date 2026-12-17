# Infraestrutura HPC — fatos observados

Fonte primária: comandos somente-leitura executados no nó de login `mgt1` em
2026-12-17 pelo usuário `william.vianna`. Rótulos de origem usados em todo o
documento:

- **CMD** — confirmado por comando no ambiente.
- **ARQ** — encontrado em arquivo de configuração.
- **INF** — inferido a partir de CMD/ARQ.
- **NV** — não verificado (exige job no nó de processamento).

## 1. Topologia

```mermaid
flowchart LR
    U[Usuário] --> L[mgt1<br/>nó de login]
    L --> S[Slurm 23.11.8]
    S --> PC[partição cpu]
    S --> PG[partição gpu]
    PC --> B[bartolomeu-dias<br/>64 CPUs / 257113 MB]
    PC --> V[vasco-da-gama<br/>64 CPUs / 257113 MB]
    PG --> P[pedro-alvares-cabral<br/>64 CPUs / 257113 MB / gres/gpu:2]
    L -. NFS .-> FS[(armazenamento compartilhado)]
```

## 2. Nós e partições

| Nó | Partição | CPUs | Threads/ núcleo | RAM (MB) | GPUs (Slurm) | Estado | Origem |
|---|---|---|---:|---|---|---|---|
| bartolomeu-dias | cpu | 64 | 2 | 257113 | — | MIXED | CMD |
| vasco-da-gama | cpu | 64 | 2 | 257113 | — | MIXED | CMD |
| pedro-alvares-cabral | gpu | 64 | 2 | 257113 | `gres/gpu:2` | MIXED | CMD |
| mgt1 | — | — | — | — | — | login | CMD |

- Todos: `Arch=x86_64`, `CoresPerSocket=16`, `Sockets=2`, OS
  `Linux 4.18.0-513.5.1.el8_9.x86_64` (Rocky Linux 8), Slurm `23.11.8` (CMD).
- Partição `cpu`: `Default=YES`, `DefaultTime=1-00:00:00`, `MaxTime=UNLIMITED`,
  `DefMemPerCPU=4000`, `TRES=cpu=128,mem=514226M,node=2` (CMD).
- Partição `gpu`: `Default=NO`, `DefaultTime=1-00:00:00`, `MaxTime=UNLIMITED`,
  `DefMemPerCPU=4000`, `TRES=cpu=64,mem=257113M,node=1,gres/gpu=2`,
  `TRESBillingWeights=GPU=20.0` (CMD).
- Ocupação no instante da consulta (`squeue`, 20 jobs): 7 jobs em execução em
  bartolomeu-dias, 6 em vasco-da-gama (job array), 2 em execução e 1 pendente
  na partição gpu (CMD).

## 3. Slurm

- `sinfo`: partições `cpu*` e `gpu`, ambas `up` (CMD).
- `scontrol show node` / `show partition` / `squeue` / `sacctmgr show assoc`
  executados; associação do usuário: cluster `uerj`, conta `sagres` (CMD).
- Sem reservas dedicadas e sem `OverSubscribe` (CMD).

## 4. Spack

- `spack --version` → `0.23.1` (CMD).
- Árvore do usuário: `/home/william.vianna/spack`, arquitetura
  `linux-rocky8-zen`, compilador `gcc@8.5.0` (CMD).
- Ambiente `hpc-ia`: `/home/william.vianna/spack/env/hpc-ia` (CMD).
  - `spack.yaml`: `cmake@3.27.9`, `ninja@1.11.1`,
    `openblas@0.3.26 threads=openmp`, `cuda@12.4.1` externo
    (`buildable: false`), `view: true`, `concretizer: unify: true` (ARQ/CMD).
  - O diretório do ambiente contém apenas `spack.yaml` e `spack.lock` — a
    view ainda não foi gerada (CMD).
  - Pacotes instalados no ambiente: `cmake@3.27.9`, `ninja@1.11.1`,
    `openblas@0.3.26` e dependências (berkeley-db@18.1.40, bzip2@1.0.8,
    ca-certificates-mozilla@2023-05-30, curl@8.7.1, diffutils@3.10,
    expat@2.6.2, gcc-runtime@8.5.0, gdbm@1.23, gettext@0.22.5, glibc@2.28,
    gmake@4.4.1, libbsd@0.12.1, libffi@3.4.6, libiconv@1.17, libmd@1.0.4,
    libxcrypt@4.4.35, libxml2@10.2.3, ncurses@6.5, nghttp2@1.57.0,
    openssl@3.3.0, perl@5.38.0, pigz@2.8, pkgconf@2.2.0, python@3.11.7,
    re2c@2.2, readline@8.2, sqlite@3.43.2, tar@1.34,
    util-linux-uuid@2.38.1, xz@5.4.6, zlib-ng@2.1.6, zstd@1.5.6) (CMD).
- `spack info spark` → versões disponíveis 3.5.1 (preferida), 3.4.3, 3.3.4,
  3.2.4, 3.1.1, 3.0.2, 3.0.1, 2.4.7; download de `archive.apache.org` (CMD).
- `openjdk@17.0.11_9` instalado no Spack em
  `/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3` (CMD).

## 5. Módulos (`module avail`)

- `openblas/0.3.28` (dois builds, um marcado `(D)`), `openjdk/17.0.11_9 (D)`,
  `cuda/12.4.1 (D)`, `cuda/12.3.2`, `cmake/3.30.5` entre outros (CMD).
- **Não** há módulo de Spark (CMD).

## 6. Java

- `/usr/bin/java` → OpenJDK 1.8.0_392 (CMD).
- `/usr/lib/jvm`: `java-1.8.0-openjdk`, `java-11-openjdk` (11.0.21.0.9) (CMD).
- Spark 3.5.x requer Java 8/11/17; Java 17 disponível via módulo/Spack (INF).

## 7. Apache Spark

- **Não instalado** no nó de login: sem `spark-submit`, sem `pyspark`, sem
  módulo (CMD).
- Disponível no repositório Spack (ver §4) (CMD).

## 8. CUDA / cuBLAS

- CUDA 12.4.1 externo em
  `/opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-keiif6ssnp6ie2fldnbjbhuh2j55isb7`
  (CMD).
- `bin/nvcc` existe (CMD); versão exata do `nvcc` não foi executada (NV); o
  comentário do `spack.yaml` registra `nvcc 12.4.131` (ARQ).
- `lib64/libcublas.so`, `.so.12`, `.so.12.4.5.8` presentes → cuBLAS
  12.4.5.8 (CMD).
- Driver NVIDIA 550.54.14 no nó GPU (ARQ — comentário do `spack.yaml`).
- `nvidia-smi` em `mgt1` falha (nó de login sem driver) (CMD).

## 9. OpenBLAS

- Ambiente `hpc-ia`:
  `/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openblas-0.3.26-hfd4q5spdho4hz2e4qtfuq62fmqsw5a6`,
  `threads=openmp` (CMD).

## 10. GPUs

- `gres/gpu:2` em `pedro-alvares-cabral` (CMD).
- Confirmado em job Slurm: **2 × NVIDIA A2, 15356 MiB cada**, driver **550.54.14**
  (`nvidia-smi -L` e `--query-gpu`, CMD; job 27980).
- Temperatura observada em execução: 77 °C (CMD).

## 11. Acesso à Internet

- `mgt1`: `curl -sI https://archive.apache.org` → `HTTP/1.1 200 OK` (CMD).
- Nó GPU: sem resposta HTTP ao teste `curl` em job (ver `results/raw/diag2-*.out`) (CMD).

## 12. Armazenamento compartilhado (NFS)

- `/home` e `/opt/software` em NFS4, visíveis e graváveis nos nós de processamento
  (CMD: job E4/E3 e `df -h /home`).

## 13. Comandos utilizados (resumo)

```bash
sinfo
scontrol show node
scontrol show partition
squeue -o "%.10i %.10P %.14j %.8u %.2t %.10M %.6D %R"
sacctmgr -n show assoc user=$(whoami) format=Cluster,Account,Partition,GrpTRES,MaxJobs
spack --version
spack -e /home/william.vianna/spack/env/hpc-ia find
spack -e /home/william.vianna/spack/env/hpc-ia location -i openblas
spack info spark
spack find --loaded openjdk
command -v java; java -version; ls /usr/lib/jvm
command -v spark-submit pyspark
module avail
ls /opt/software/spack/opt/spack/linux-rocky8-zen/gcc-8.5.0/cuda-12.4.1-*/bin /opt/software/.../lib64
nvidia-smi -L
timeout 8 curl -sI https://archive.apache.org
timeout 8 ssh -o BatchMode=yes -o ConnectTimeout=5 pedro-alvares-cabral hostname
```
