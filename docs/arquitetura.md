# Arquitetura proposta

Baseada no diagnóstico (`docs/diagnostico.md`). Sem código nesta fase.

## 1. Visão geral

```mermaid
flowchart TB
    U[Usuário] --> FE[Interface web<br/>painel]
    FE --> BE[Backend de controle<br/>config + submissão]
    BE --> SL[Slurm<br/>sbatch/squeue/sacct]
    SL --> SP[Apache Spark<br/>driver + executores]
    SP --> CPU[Backend CPU<br/>C++/OpenBLAS/OpenMP]
    SP --> GPU[Backend GPU<br/>C++/CUDA/cuBLAS]
    CPU --> FS[(NFS<br/>dados + resultados)]
    GPU --> FS
    BE --> FS
```

## 2. Camadas

| Camada | Responsabilidade | Base |
|---|---|---|
| Interface | Configurar cenário, submeter, acompanhar, visualizar | Web |
| Orquestração | Contexto Spark, particionamento, distribuição, consolidação | Apache Spark 3.5.x |
| Computacional | Multiplicação densa A×B | OpenBLAS (CPU) / cuBLAS (GPU) |
| Infraestrutura | Alocação de recursos e agendamento | Slurm 23.11.8 |

## 3. Integração Spark → CUDA

```mermaid
flowchart LR
    T[Tarefa Spark<br/>JVM] -->|JNI| N[Biblioteca nativa<br/>C++/CUDA]
    N --> A[Alocar memória GPU<br/>cudaMalloc]
    A --> H[H2D<br/>cudaMemcpyAsync]
    H --> K[cuBLAS gemm<br/>cublasSgemm]
    K --> S[Sincronizar<br/>cudaStreamSynchronize]
    S --> D[D2H<br/>cudaMemcpyAsync]
    D --> R[Retornar bloco C<br/>ao Spark]
```

- Uma tarefa Spark = um bloco/faixa de C por executor.
- `spark.executor.resource.gpu.amount` = 1 por executor; `CUDA_VISIBLE_DEVICES`
  definido pelo Slurm (`--gres=gpu:1` ou `--gres=gpu:2`).
- Para duas GPUs: dois executores (ou duas tarefas) fixados em GPUs distintas;
  registrar o id do dispositivo em cada resultado.
- Medição com eventos CUDA (`cudaEventRecord`/`cudaEventElapsedTime`).

## 4. Fluxo de execução

```mermaid
flowchart LR
    A[Configurar] --> B[Validar recursos]
    B --> C[Submeter ao Slurm]
    C --> D[Iniciar Spark]
    D --> E[Particionar matrizes]
    E --> F[Executar blocos]
    F --> G[Consolidar]
    G --> H[Verificar correção numérica]
    H --> I[Coletar métricas]
    I --> J[Gerar resultados]
```

## 5. Decisões pendentes

- Integração JNI vs processo nativo auxiliar (ver `docs/diagnostico.md` §4).
- Fonte do Spark: Spack (`spark@3.5.1`) vs tarball oficial em NFS.
- Java do Spark: módulo/Spack 17.0.11_9 vs sistema 8.
- Dimensões das matrizes viáveis na memória disponível (depende de verificação
  no nó GPU e da ocupação dos nós).
- Anteparo de restrição de recursos: `--mem` e `--cpus-per-task` por cenário.
