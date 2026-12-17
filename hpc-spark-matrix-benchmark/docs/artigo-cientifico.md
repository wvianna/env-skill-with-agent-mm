# Avaliação de Desempenho da Multiplicação Densa de Matrizes em Ambiente HPC utilizando Apache Spark, OpenBLAS e GPUs NVIDIA A2

## Performance Evaluation of Dense Matrix Multiplication in an HPC Environment using Apache Spark, OpenBLAS and NVIDIA A2 GPUs

**Palavras-chave:** Computação de Alto Desempenho; Apache Spark; CUDA; Multiplicação de Matrizes; Computação Paralela; GPU; Escalabilidade.

## Resumo
Este trabalho avalia o desempenho da multiplicação densa de matrizes FP32 (C = A×B, 2N³ FLOPs) em um cluster HPC gerenciado pelo Slurm, combinando Apache Spark 3.5.1, OpenBLAS 0.3.26 e CUDA 12.4.1/cuBLAS em GPUs NVIDIA A2. Foram comparados cinco cenários: dois nós CPU, a CPU do nó GPU e o nó GPU com uma e duas GPUs, além de execução nativa como referência. Os resultados reais mostram validação numérica com erro de Frobenius relativo da ordem de 1e-7; em N=8192, a execução com uma GPU obteve 1257.3 GFLOPS (tempo total do job) contra 328.0 GFLOPS do melhor cenário CPU (E1). O custo de inicialização do Spark (~0.5–0.7 s) dominou as dimensões menores, enquanto transferências Host-to-Device representaram parcela relevante do tempo de tarefa nas GPUs. A execução com duas GPUs não foi concluída nesta execução porque uma das GPUs ficou ocupada por outro usuário; o job permaneceu enfileirado no Slurm.

## Abstract
This work evaluates dense FP32 matrix multiplication (C = A×B, 2N³ FLOPs) on a Slurm-managed HPC cluster using Apache Spark 3.5.1, OpenBLAS 0.3.26 and CUDA 12.4.1/cuBLAS on NVIDIA A2 GPUs. Five scenarios were compared: two CPU nodes, the GPU node CPU-only, and the GPU node with one and two GPUs, complemented by native runs. Real measurements show numerical agreement with relative Frobenius error around 1e-7; at N=8192, the single-GPU job reached 1257.3 GFLOPS versus 328.0 GFLOPS for the best CPU scenario. Spark startup (~0.5–0.7 s) dominated small dimensions, while Host-to-Device transfers were a significant share of GPU task time. Two-GPU execution could not be completed because one GPU remained allocated to another user job.

## 1. Introdução
A multiplicação de matrizes densas é uma operação central em álgebra linear computacional e aprendizado de máquina, com custo O(N³) [1]. Em ambientes de alto desempenho, sua execução eficiente depende da combinação entre bibliotecas BLAS otimizadas [2], [3], aceleradores GPU e frameworks de processamento distribuído como o Apache Spark [4], [5]. Este artigo apresenta uma avaliação experimental em um cluster com Slurm, Spack e GPUs NVIDIA A2.

## 2. Fundamentação teórica
### 2.1 Multiplicação densa de matrizes
Para A, B ∈ ℝ^(N×N), C_ij = Σ (k=0..N-1) A_ik B_kj, com 2N³ operações de ponto flutuante. O desempenho é expresso em GFLOPS = 2N³ / (T × 10⁹) [1].
### 2.2 Apache Spark
O Spark organiza o processamento em RDDs e tarefas paralelas [4], [5]. Neste trabalho, o Spark particiona a matriz C em blocos e distribui as tarefas entre executores locais às alocações Slurm.
### 2.3 OpenBLAS, CUDA e cuBLAS
OpenBLAS [7] fornece kernels BLAS otimizados para CPU; cuBLAS [6] executa operações equivalentes em GPU com transferências de memória explícitas entre host e dispositivo.
### 2.4 Escalabilidade
A escalabilidade é avaliada por speedup S = T_ref/T e eficiência E_2 = S_2/2 para duas GPUs.

## 3. Infraestrutura experimental
Cluster com Slurm 23.11.8, partição `cpu` (`bartolomeu-dias`, `vasco-da-gama`) e partição `gpu` (`pedro-alvares-cabral`, 2 × NVIDIA A2 15356 MiB, driver 550.54.14, CUDA 12.4.1). Nós com AMD EPYC 9124 (64 CPUs lógicas) e 257 GB RAM; Spack 0.23.1 com ambiente `hpc-ia` (OpenBLAS 0.3.26, CMake 3.27.9, Ninja 1.11.1, CUDA 12.4.1 externo).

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

## 4. Metodologia
Foram executados E1 (bartolomeu-dias, OpenBLAS), E2 (vasco-da-gama, OpenBLAS), E3 (pedro-alvares-cabral, OpenBLAS) e E4 (1 GPU, cuBLAS); E5 (2 GPUs, cuBLAS) ficou pendente por indisponibilidade simultânea das duas GPUs, nas dimensões 512, 1024, 2048, 4096, 8192, com matrizes determinísticas (xorshift32, seed 42), particionamento 4×4, 1 aquecimento e 5–7 repetições. A integração Spark/CUDA usa biblioteca nativa C++ via JNI; cada tarefa executa `cublasSgemm` em um bloco e registra tempos com eventos CUDA.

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

## 5. Resultados
### 5.1 Tempo e desempenho por cenário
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

### 5.2 Transferência e processamento GPU
| N | Cen. | H2D (s) | Kernel (s) | D2H (s) | Transferência total (s) | GFLOPS (kernel) | GFLOPS (job) |
|---|---|---|---|---|---|---|---|
| 512 | E4 | 9.192e-04 | 3.707e-04 | 3.222e-04 | 0.0012 | 724.2 | 8.7 |
| 1024 | E4 | 0.0034 | 0.0012 | 7.153e-04 | 0.0041 | 1804.6 | 46.3 |
| 2048 | E4 | 0.0114 | 0.0066 | 0.0022 | 0.0135 | 2609.3 | 249.4 |
| 4096 | E4 | 0.0421 | 0.0477 | 0.0060 | 0.0482 | 2880.9 | 659.8 |
| 8192 | E4 | 0.1650 | 0.3783 | 0.0215 | 0.1864 | 2906.6 | 1257.3 |

### 5.3 Speedup e eficiência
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

| N | T_E4 (s) | T_E5 (s) | S2 = T_E4/T_E5 | Eficiência S2/2 | S2 kernel (T_kernel E4/E5) |
|---|---|---|---|---|---|

![Figura 1 — Tempo total por cenário](../reports/figures/fig01_tempo_total.png)
![Figura 2 — GFLOPS por dimensão](../reports/figures/fig03_gflops.png)
![Figura 3 — Speedup relativo](../reports/figures/fig04_speedup.png)
![Figura 4 — Uma GPU versus duas GPUs](../reports/figures/fig05_gpu_1v2.png)
![Figura 5 — Transferência versus processamento](../reports/figures/fig07_transferencia.png)
![Figura 6 — Escalabilidade](../reports/figures/fig09_escalabilidade.png)

## 6. Discussão
- N=512: melhor CPU = E1 (T=0.0228 s, 11.8 GFLOPS); E4 = 0.0310 s (8.7 GFLOPS), speedup 0.74x.
- N=1024: melhor CPU = E1 (T=0.0384 s, 55.9 GFLOPS); E4 = 0.0464 s (46.3 GFLOPS), speedup 0.83x.
- N=2048: melhor CPU = E2 (T=0.0760 s, 226.2 GFLOPS); E4 = 0.0689 s (249.4 GFLOPS), speedup 1.10x.
- N=4096: melhor CPU = E3 (T=0.3811 s, 360.6 GFLOPS); E4 = 0.2083 s (659.8 GFLOPS), speedup 1.83x.
- N=8192: melhor CPU = E1 (T=3.3518 s, 328.0 GFLOPS); E4 = 0.8745 s (1257.3 GFLOPS), speedup 3.83x.
- N=512: transferência 0.0012 s (77.0% do tempo tarefa GPU) vs kernel 0.0004 s; inicialização Spark 0.586 s.
- N=1024: transferência 0.0041 s (77.4% do tempo tarefa GPU) vs kernel 0.0012 s; inicialização Spark 0.554 s.
- N=2048: transferência 0.0135 s (67.3% do tempo tarefa GPU) vs kernel 0.0066 s; inicialização Spark 0.535 s.
- N=4096: transferência 0.0482 s (50.2% do tempo tarefa GPU) vs kernel 0.0477 s; inicialização Spark 0.562 s.
- N=8192: transferência 0.1864 s (33.0% do tempo tarefa GPU) vs kernel 0.3783 s; inicialização Spark 0.540 s.

A comparação nativa (OpenBLAS, 16 threads) versus Spark (tabela 11.5 do relatório técnico) mostra que a orquestração Spark adiciona overhead considerável nas dimensões menores e reduz o desempenho relativo no nó CPU. O speedup das GPUs decorre principalmente do backend cuBLAS e não do Spark; o Spark atua como orquestrador e sua inicialização deve ser contabilizada separadamente. A transferência H2D cresce com a replicação dos blocos de A e B por bloco de C.

## 7. Ameaças à validade
Os nós são compartilhados com outros usuários (estado MIXED), com 16 de 64 CPUs alocadas nos cenários CPU; a variabilidade entre repetições reflete essa disputa. O Spark foi executado em modo local por nó nos cenários principais; E6 cobriu o modo distribuído em 2 nós CPU. O particionamento 4×4 foi fixo e apenas FP32 foi avaliado. A comparação entre cenários usa a mediana das repetições para mitigar ruído.

## 8. Conclusão
Os backends CPU (OpenBLAS) e GPU (cuBLAS) foram implementados, integrados ao Spark via JNI e validados numericamente. As GPUs NVIDIA A2 obtiveram o maior desempenho efetivo a partir de N=2048, enquanto o custo do Spark dominou nas dimensões menores. Os dados brutos e scripts permitem reprodução integral.

## 9. Trabalhos futuros
Executar Spark distribuído entre os dois nós CPU, variar o particionamento e o número de blocos, avaliar FP64, explorar múltiplos streams CUDA por GPU e ampliar as repetições em nós exclusivos.

## Referências
[1] G. H. Golub and C. F. Van Loan, *Matrix Computations*, 4th ed. Baltimore, MD: Johns Hopkins University Press, 2013.
[2] J. J. Dongarra, J. Du Croz, S. Hammarling, and R. J. Hanson, "An extended set of FORTRAN Basic Linear Algebra Subprograms," *ACM Trans. Math. Softw.*, vol. 14, no. 1, pp. 1–17, 1988.
[3] L. S. Blackford et al., "An updated set of Basic Linear Algebra Subprograms (BLAS)," *ACM Trans. Math. Softw.*, vol. 28, no. 2, pp. 135–151, 2002.
[4] M. Zaharia, M. Chowdhury, M. J. Franklin, S. Shenker, and I. Stoica, "Spark: Cluster computing with working sets," in *Proc. 2nd USENIX Workshop on Hot Topics in Cloud Computing (HotCloud)*, 2010.
[5] M. Zaharia et al., "Resilient Distributed Datasets: A fault-tolerant abstraction for in-memory cluster computing," in *Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI)*, 2012.
[6] NVIDIA Corporation, "cuBLAS Library User Guide," 2024. [Online]. Available: https://docs.nvidia.com/cuda/cublas/
[7] OpenBLAS Project, "OpenBLAS: An optimized BLAS library." [Online]. Available: https://www.openblas.net/
[8] Apache Software Foundation, "Apache Spark 3.5.1 Documentation." [Online]. Available: https://spark.apache.org/docs/3.5.1/
[9] NVIDIA Corporation, "NVIDIA A2 Tensor Core GPU — Product Brief," 2021.
