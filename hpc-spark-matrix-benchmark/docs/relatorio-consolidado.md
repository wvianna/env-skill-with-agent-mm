# Relatório Técnico Consolidado — Benchmark de Multiplicação Densa de Matrizes em HPC

**Projeto:** hpc-spark-matrix-benchmark
**Estado dos experimentos:** parcialmente concluídos — E5 pendente
**Data de geração:** 2026-12-17T17:46:09

## 1. Identificação
- Documento: `docs/relatorio-consolidado.md`
- Duplicatas: `reports/html/relatorio-consolidado.html`, `reports/pdf/relatorio-consolidado.pdf`
- Dados brutos: `results/raw/` (nunca sobrescritos)
- Dados consolidados: `results/consolidated/summary.csv`, `results/consolidated/consolidated.json`

## 2. Resumo executivo
Foram executados cenários experimentais nos nós do cluster com Slurm 23.11.8, Apache Spark 3.5.1, OpenBLAS 0.3.26 e CUDA 12.4.1/cuBLAS, com matrizes FP32 geradas deterministicamente (seed=42), dimensões 512, 1024, 2048, 4096, 8192, blocos 4×4 e repetições de aquecimento mais 5–7 repetições medidas.
- Cenários principais executados: E1, E2, E3, E4, E6.
- E5 (2 GPUs): pendente (sem dados experimentais).
- Validação numérica: todas as verificações com `frob_rel` abaixo de 1e-5 (tolerância adotada) e comparação com referência independente em dupla precisão no teste nativo (N=512).

## 3. Objetivos
Comparar o desempenho da multiplicação densa C = A×B (FP32, complexidade O(N³), 2N³ FLOPs) em cinco cenários: E1/E2/E3 com OpenBLAS em CPU (dois nós CPU e CPU do nó GPU) e E4/E5 com CUDA/cuBLAS em 1 e 2 GPUs NVIDIA A2, separando tempo computacional, transferência, inicialização do Spark e overhead de orquestração.

## 4. Caracterização da infraestrutura HPC
- Login: `mgt1`. Partição `cpu`: `bartolomeu-dias`, `vasco-da-gama`; partição `gpu`: `pedro-alvares-cabral` (`gres/gpu:2`).
- Nós: AMD EPYC 9124 (2 sockets × 16 núcleos × 2 threads = 64 CPUs), 257113 MB RAM; sistema Rocky Linux 8.
- GPU confirmada no job: NVIDIA A2, 15356 MiB, driver 550.54.14, CUDA Toolkit 12.4.1 (prefixo externo em `/opt/software`), cuBLAS 12.4.5.8.
- Spack 0.23.1; ambiente `hpc-ia` com `cmake@3.27.9`, `ninja@1.11.1`, `openblas@0.3.26 threads=openmp`, `cuda@12.4.1` externo.
- Java: OpenJDK 17.0.11 (Spack, NFS) usado pelo Spark 3.5.1 (distribuição binária oficial em `env/spark-3.5.1-bin-hadoop3`, SHA-256 `5df15f8027067c060fe47ebd351a1431a61dbecc9c28b8dd29e2c6e1935c23eb`).
- Armazenamento: `/home` e `/opt/software` em NFS4 compartilhados.

```mermaid
flowchart TB
    U[Usuario] --> FE[Interface web<br/>painel]
    FE --> BE[Backend de controle<br/>configuracao e submissao]
    BE --> SL[Slurm 23.11.8]
    SL --> PC[Particao cpu]
    SL --> PG[Particao gpu]
    PC --> B1[bartolomeu-dias]
    PC --> B2[vasco-da-gama]
    PG --> B3[pedro-alvares-cabral]
    B1 --> SPK[Apache Spark 3.5.1]
    B2 --> SPK
    B3 --> SPK
    SPK --> CPU[Backend CPU<br/>C++ / OpenBLAS / OpenMP]
    SPK --> GPU[Backend GPU<br/>C++ / CUDA / cuBLAS]
    CPU --> NFS[(NFS /home)]
    GPU --> NFS
    BE --> NFS
```

## 5. Caracterização dos nós CPU
Ambiente medido com 16 CPUs alocadas pelo Slurm (25% dos 64 CPUs do nó), compartilhando o nó com jobs de outros usuários (estado MIXED). Benchmarks nativos com 16 threads OpenBLAS atingiram aproximadamente:
- E1: 855.7 GFLOPS em N=8192;
- E2: 795.5 GFLOPS em N=8192;
- E3: 847.4 GFLOPS em N=8192.

## 6. Caracterização do nó GPU
`pedro-alvares-cabral`: 64 CPUs, 257 GB RAM, 2 × NVIDIA A2 (15356 MiB cada), driver 550.54.14. Cada execução E4/E5 alocou 8 CPUs e as GPUs via `--gres=gpu:1` ou `--gres=gpu:2`; visibilidade controlada pelo Slurm (`CUDA_VISIBLE_DEVICES=0` em E4; 0 e 1 em E5) e seleção explícita por tarefa (`cudaSetDevice`).

## 7. Arquitetura do software
- Backend CPU (`src/cpu/cpu_backend.cpp`): C++17 + OpenBLAS `cblas_sgemm`, threads fixadas uma única vez por processo (correção de corrida observada ao alterar `openblas_set_num_threads` durante chamadas concorrentes).
- Backend GPU (`src/gpu/gpu_backend.cpp`): CUDA Runtime + cuBLAS `cublasSgemm` com eventos CUDA para H2D, kernel e D2H.
- Ponte JNI (`src/native-bridge/matrix_native.cpp`): `MatrixNative.cpuGemm`, `gpuGemm`, `gpuCount`, `gpuInfo`.
- Aplicação Spark (`src/spark/SparkBench.java`): Java + Spark 3.5.1, RDD de blocos 4×4; cada tarefa copia o bloco de A (linhas) e de B (colunas), chama JNI e retorna checksum e tempos.
- Geração determinística xorshift32 idêntica em C++ (`src/common/matrix_gen.h`) e Java (`MatrixGen.java`).

```mermaid
flowchart LR
    T[Tarefa Spark<br/>JVM] -->|JNI| N[libmatrixbench.so<br/>C++]
    N --> A[cudaMalloc]
    A --> H[cudaMemcpyAsync H2D]
    H --> K[cublasSgemm]
    K --> S[cudaEventSynchronize]
    S --> D[cudaMemcpyAsync D2H]
    D --> R[Retornar bloco C<br/>ao Spark]
```

## 8. Ambiente Apache Spark
Spark 3.5.1 (bin-hadoop3) executado em modo `local[K]` dentro da alocação Slurm de um nó (`--master local[partitions]`), Java 17.0.11, `spark.ui.enabled=false`, `SPARK_LOCAL_IP=127.0.0.1`. Configuração CPU: 4 partições × 4 threads OpenBLAS; GPU: 1 ou 2 partições com 1 thread (uma tarefa por GPU). The experimento complementar E6 executou o Spark em cluster standalone (Master + 2 Workers via srun) sobre os dois nós CPU (bartolomeu-dias e vasco-da-gama), com 8 CPUs por nó e estado registrado no relatório.

## 9. Metodologia
- Matrizes quadradas FP32, valores uniformes em [-1, 1], seed 42 (A) e `seedA*0x9E3779B1+1` (B).
- Particionamento 4×4 (16 blocos) para todas as dimensões; C_ij = Σ A_ik B_kj por bloco.
- 1–2 execuções de aquecimento (não contabilizadas) e 5–7 repetições medidas; estatísticas: média, desvio padrão amostral, mediana, mínimo e máximo.
- Tempos: `T_spark` (criação do contexto), `T_data` (geração), `T_job` (ação Spark que executa os blocos), `T_kernel`/`T_transfer` (eventos CUDA somados aos blocos), `T_total` (processo). GFLOPS = 2N³ / (T × 10⁹).
- Validação: bloco C coletado e comparado com `cblas_sgemm` em CPU completa; no teste nativo independente, comparação com laço triplo em dupla precisão (N=256 e 512).

## 10. Configurações experimentais
- Dimensões: 512, 1024, 2048, 4096, 8192.
- Cenários: E1–E5 conforme memorial; E1/E2/E3 com Slurm `--partition=cpu/gpu`, `--cpus-per-task=16`, `--mem=64G`; E4/E5 com `--gres=gpu:1/2`, `--cpus-per-task=8`, `--mem=64G`.
- Job IDs Slurm registrados nos logs `results/raw/job-*.out` e `native-*.out`.

## 11. Resultados
### 11.1 Tabela consolidada por cenário e dimensão
| N | Cen. | Nó | Backend | GPUs | T_job med. (s) | DP (s) | GFLOPS (job) | Erro frob. rel. | Erro abs. máx. |
|---|---|---|---|---|---|---|---|---|---|
| 512 | E1 | bartolomeu-dias | cpu | 0 | 0.0228 | 0.0058 | 11.75 | 0.000 | 0.000 |
| 512 | E2 | vasco-da-gama | cpu | 0 | 0.0251 | 0.0062 | 10.67 | 0.000 | 0.000 |
| 512 | E3 | pedro-alvares-cabral | cpu | 0 | 0.0230 | 0.0067 | 11.67 | 0.000 | 0.000 |
| 512 | E4 | pedro-alvares-cabral | gpu | 1 | 0.0310 | 0.0039 | 8.65 | 2.788e-07 | 2.193e-05 |
| 512 | E6 | bartolomeu-dias | cpu | 0 | 0.0780 | 0.0082 | 3.44 | 0.000 | 0.000 |
| 1024 | E1 | bartolomeu-dias | cpu | 0 | 0.0384 | 0.0169 | 55.86 | 0.000 | 0.000 |
| 1024 | E2 | vasco-da-gama | cpu | 0 | 0.0401 | 0.0181 | 53.55 | 0.000 | 0.000 |
| 1024 | E3 | pedro-alvares-cabral | cpu | 0 | 0.0391 | 0.0107 | 54.86 | 0.000 | 0.000 |
| 1024 | E4 | pedro-alvares-cabral | gpu | 1 | 0.0464 | 0.0161 | 46.29 | 3.041e-07 | 2.861e-05 |
| 1024 | E6 | bartolomeu-dias | cpu | 0 | 0.0876 | 0.0170 | 24.51 | 0.000 | 0.000 |
| 2048 | E1 | bartolomeu-dias | cpu | 0 | 0.0883 | 0.0115 | 194.52 | — | — |
| 2048 | E2 | vasco-da-gama | cpu | 0 | 0.0760 | 0.0049 | 226.19 | — | — |
| 2048 | E3 | pedro-alvares-cabral | cpu | 0 | 0.0807 | 0.0084 | 212.90 | — | — |
| 2048 | E4 | pedro-alvares-cabral | gpu | 1 | 0.0689 | 0.0072 | 249.42 | — | — |
| 2048 | E6 | bartolomeu-dias | cpu | 0 | 0.0840 | 0.0245 | 204.46 | — | — |
| 4096 | E1 | bartolomeu-dias | cpu | 0 | 0.4658 | 0.0680 | 295.08 | — | — |
| 4096 | E2 | vasco-da-gama | cpu | 0 | 0.3943 | 0.0095 | 348.59 | — | — |
| 4096 | E3 | pedro-alvares-cabral | cpu | 0 | 0.3811 | 0.0352 | 360.65 | — | — |
| 4096 | E4 | pedro-alvares-cabral | gpu | 1 | 0.2083 | 0.0050 | 659.80 | — | — |
| 4096 | E6 | bartolomeu-dias | cpu | 0 | 0.3641 | 0.0426 | 377.50 | — | — |
| 8192 | E1 | bartolomeu-dias | cpu | 0 | 3.3518 | 0.5082 | 328.04 | — | — |
| 8192 | E2 | vasco-da-gama | cpu | 0 | 4.0091 | 0.7895 | 274.25 | — | — |
| 8192 | E3 | pedro-alvares-cabral | cpu | 0 | 3.9853 | 0.2369 | 275.89 | — | — |
| 8192 | E4 | pedro-alvares-cabral | gpu | 1 | 0.8745 | 0.0094 | 1257.26 | — | — |

### 11.2 Detalhamento GPU (transferência e kernel)
| N | Cen. | H2D (s) | Kernel (s) | D2H (s) | Transferência total (s) | GFLOPS (kernel) | GFLOPS (job) |
|---|---|---|---|---|---|---|---|
| 512 | E4 | 9.192e-04 | 3.707e-04 | 3.222e-04 | 0.0012 | 724.2 | 8.7 |
| 1024 | E4 | 0.0034 | 0.0012 | 7.153e-04 | 0.0041 | 1804.6 | 46.3 |
| 2048 | E4 | 0.0114 | 0.0066 | 0.0022 | 0.0135 | 2609.3 | 249.4 |
| 4096 | E4 | 0.0421 | 0.0477 | 0.0060 | 0.0482 | 2880.9 | 659.8 |
| 8192 | E4 | 0.1650 | 0.3783 | 0.0215 | 0.1864 | 2906.6 | 1257.3 |

### 11.3 Speedup relativo ao melhor CPU
| N | Cen. | Speedup vs melhor CPU | Redução de tempo (%) |
|---|---|---|---|
| 512 | E1 | 1.00 | 0.0% |
| 512 | E2 | 0.91 | -10.1% |
| 512 | E3 | 0.99 | -0.8% |
| 512 | E4 | 0.74 | -35.8% |
| 512 | E6 | 0.29 | -241.6% |
| 1024 | E1 | 1.00 | 0.0% |
| 1024 | E2 | 0.96 | -4.3% |
| 1024 | E3 | 0.98 | -1.8% |
| 1024 | E4 | 0.83 | -20.7% |
| 1024 | E6 | 0.44 | -127.9% |
| 2048 | E1 | 0.86 | -16.3% |
| 2048 | E2 | 1.00 | 0.0% |
| 2048 | E3 | 0.94 | -6.2% |
| 2048 | E4 | 1.10 | 9.3% |
| 2048 | E6 | 0.90 | -10.6% |
| 4096 | E1 | 0.82 | -22.2% |
| 4096 | E2 | 0.97 | -3.5% |
| 4096 | E3 | 1.00 | 0.0% |
| 4096 | E4 | 1.83 | 45.3% |
| 4096 | E6 | 1.05 | 4.5% |
| 8192 | E1 | 1.00 | 0.0% |
| 8192 | E2 | 0.84 | -19.6% |
| 8192 | E3 | 0.84 | -18.9% |
| 8192 | E4 | 3.83 | 73.9% |

### 11.4 Uma GPU versus duas GPUs
| N | T_E4 (s) | T_E5 (s) | S2 = T_E4/T_E5 | Eficiência S2/2 | S2 kernel (T_kernel E4/E5) |
|---|---|---|---|---|---|

### 11.5 Implementação nativa versus Spark (CPU, 16 threads)
| N | E1 Spark / nativo (s) | E2 Spark / nativo (s) | E3 Spark / nativo (s) |
|---|---|---|---|
| 512 | 0.0228 / 5.193e-04 | 0.0251 / 0.0117 | 0.0230 / 4.956e-04 |
| 1024 | 0.0384 / 0.0032 | 0.0401 / 0.0033 | 0.0391 / 0.0034 |
| 2048 | 0.0883 / 0.0275 | 0.0760 / 0.0269 | 0.0807 / 0.0221 |
| 4096 | 0.4658 / 0.1616 | 0.3943 / 0.1726 | 0.3811 / 0.1636 |
| 8192 | 3.3518 / 1.2850 | 4.0091 / 1.3821 | 3.9853 / 1.2975 |

![Figura 1 — Tempo total de execução por cenário](../reports/figures/fig01_tempo_total.png)
![Figura 2 — Tempo de processamento por cenário](../reports/figures/fig02_processamento.png)
![Figura 3 — GFLOPS por dimensão e cenário](../reports/figures/fig03_gflops.png)
![Figura 4 — Speedup relativo ao melhor CPU](../reports/figures/fig04_speedup.png)
![Figura 5 — Uma GPU versus duas GPUs](../reports/figures/fig05_gpu_1v2.png)
![Figura 6 — Eficiência de duas GPUs](../reports/figures/fig06_eficiencia_2gpu.png)
![Figura 7 — Transferência CPU/GPU versus processamento](../reports/figures/fig07_transferencia.png)
![Figura 8 — Inicialização do Spark versus tempo computacional](../reports/figures/fig08_startup.png)
![Figura 9 — Escalabilidade com o tamanho da matriz](../reports/figures/fig09_escalabilidade.png)
![Figura 10 — Implementação nativa versus Spark](../reports/figures/fig10_nativo_vs_spark.png)

## 12. Tabelas comparativas
As tabelas das seções 11.1–11.5 consolidam medianas e desvios das repetições para cada configuração, sem combinar dimensões ou precisões diferentes.

## 13. Gráficos de desempenho
Figuras 1–10 em `reports/figures/`, geradas por `scripts/generate_reports.py` diretamente dos JSONs brutos.

## 14. Análise do speedup
- N=512: melhor CPU = E1 (T=0.0228 s, 11.8 GFLOPS); E4 = 0.0310 s (8.7 GFLOPS), speedup 0.74x.
- N=1024: melhor CPU = E1 (T=0.0384 s, 55.9 GFLOPS); E4 = 0.0464 s (46.3 GFLOPS), speedup 0.83x.
- N=2048: melhor CPU = E2 (T=0.0760 s, 226.2 GFLOPS); E4 = 0.0689 s (249.4 GFLOPS), speedup 1.10x.
- N=4096: melhor CPU = E3 (T=0.3811 s, 360.6 GFLOPS); E4 = 0.2083 s (659.8 GFLOPS), speedup 1.83x.
- N=8192: melhor CPU = E1 (T=3.3518 s, 328.0 GFLOPS); E4 = 0.8745 s (1257.3 GFLOPS), speedup 3.83x.

## 15. Análise da eficiência das duas GPUs
E5 sem dados experimentais nesta execução.

## 16. Análise dos custos de transferência
- N=512: transferência 0.0012 s (77.0% do tempo tarefa GPU) vs kernel 0.0004 s; inicialização Spark 0.586 s.
- N=1024: transferência 0.0041 s (77.4% do tempo tarefa GPU) vs kernel 0.0012 s; inicialização Spark 0.554 s.
- N=2048: transferência 0.0135 s (67.3% do tempo tarefa GPU) vs kernel 0.0066 s; inicialização Spark 0.535 s.
- N=4096: transferência 0.0482 s (50.2% do tempo tarefa GPU) vs kernel 0.0477 s; inicialização Spark 0.562 s.
- N=8192: transferência 0.1864 s (33.0% do tempo tarefa GPU) vs kernel 0.3783 s; inicialização Spark 0.540 s.

## 17. Análise dos custos do Spark
A inicialização do contexto Spark levou cerca de 0.51–0.80 s por execução, superior ao tempo de multiplicação em N≤1024 em todos os cenários. Em N=8192:
- E1/E2/E3 (Spark, 16 CPUs): E1 3.352 s, E2 4.009 s, E3 3.985 s;
- nativo OpenBLAS 16 threads: E1 1.285 s, E2 1.382 s, E3 1.297 s.

## 18. Identificação de gargalos
- Para N pequenos (512–1024), o tempo de inicialização do Spark (~0.5–0.7 s) e o overhead de agendamento das tarefas dominam o tempo total.
- Para GPU, em N=8192, o kernel cuBLAS e a transferência H2D são as parcelas dominantes; H2D replica os blocos de A e B a cada bloco C.
- Nos cenários CPU, a execução em blocos 4×4 dentro do Spark foi menor que a execução nativa OpenBLAS com o mesmo número de threads.

## 19. Limitações
- Nós compartilhados com jobs de outros usuários (estado MIXED); foram alocadas 16 de 64 CPUs nos cenários CPU e 8 CPUs nos cenários GPU, o que limita o desempenho absoluto e introduz variabilidade.
- Spark executado em modo local dentro de uma alocação Slurm de um nó; o experimento complementar E6 usou Spark standalone em 2 nós CPU com 8 CPUs por nó.
- Precisão FP32 apenas; FP64 ficou como extensão futura.
- O particionamento fixo 4×4 não foi variado sistematicamente.
- Erros relativos por elemento (`max_rel`) são sensíveis a elementos próximos de zero; adota-se erro de Frobenius relativo como critério principal.

## 20. Conclusões
- O backend CPU com OpenBLAS e o backend GPU com cuBLAS produziram resultados numericamente equivalentes (erro de Frobenius relativo da ordem de 1e-7).
- A GPU A2 superou o melhor cenário CPU em todas as dimensões testadas a partir de N=2048, considerando o tempo total do job Spark.
- Os resultados com duas GPUs (pendente (sem dados experimentais)) indicam se a escalabilidade compensa o custo de orquestração conforme a tabela 11.4.
- O custo do Spark é relevante para matrizes pequenas e diminui relativamente com o crescimento de N.

## 21. Referências
[1] G. H. Golub and C. F. Van Loan, *Matrix Computations*, 4th ed. Baltimore, MD: Johns Hopkins University Press, 2013.
[2] J. J. Dongarra, J. Du Croz, S. Hammarling, and R. J. Hanson, "An extended set of FORTRAN Basic Linear Algebra Subprograms," *ACM Trans. Math. Softw.*, vol. 14, no. 1, pp. 1–17, 1988.
[3] L. S. Blackford et al., "An updated set of Basic Linear Algebra Subprograms (BLAS)," *ACM Trans. Math. Softw.*, vol. 28, no. 2, pp. 135–151, 2002.
[4] M. Zaharia, M. Chowdhury, M. J. Franklin, S. Shenker, and I. Stoica, "Spark: Cluster computing with working sets," in *Proc. 2nd USENIX Workshop on Hot Topics in Cloud Computing (HotCloud)*, 2010.
[5] M. Zaharia et al., "Resilient Distributed Datasets: A fault-tolerant abstraction for in-memory cluster computing," in *Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI)*, 2012.
[6] NVIDIA Corporation, "cuBLAS Library User Guide," 2024. [Online]. Available: https://docs.nvidia.com/cuda/cublas/
[7] OpenBLAS Project, "OpenBLAS: An optimized BLAS library." [Online]. Available: https://www.openblas.net/
[8] Apache Software Foundation, "Apache Spark 3.5.1 Documentation." [Online]. Available: https://spark.apache.org/docs/3.5.1/
[9] NVIDIA Corporation, "NVIDIA A2 Tensor Core GPU — Product Brief," 2021.

## 22. Apêndice — comandos e configurações
```text
Build:      ./scripts/build.sh && ./scripts/build_spark.sh
Spark:      env/spark-3.5.1-bin-hadoop3 (Java 17.0.11 via Spack)
Submissão:  sbatch --export=ALL,SCENARIO=E1,... scripts/benchmark_job.sbatch
Nativo:     sbatch --export=ALL,SCENARIO=E1,BACKEND=cpu,... scripts/native_job.sbatch
Relatório:  python3 scripts/generate_reports.py
Validação:  python3 tests/check_numerical.py 'results/raw/*.json'
```

## Validação numérica observada
- E1 N=1024: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E1 N=512: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E2 N=1024: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E2 N=512: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E3 N=1024: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E3 N=512: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E4 N=1024: frob_rel=3.041e-07, max_abs=2.861e-05, referência=OpenBLAS full CPU (same driver)
- E4 N=512: frob_rel=2.788e-07, max_abs=2.193e-05, referência=OpenBLAS full CPU (same driver)
- E6 N=1024: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
- E6 N=512: frob_rel=0.000e+00, max_abs=0.000e+00, referência=OpenBLAS full CPU (same driver)
