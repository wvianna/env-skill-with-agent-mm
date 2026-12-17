# Arquitetura

## Camadas
- **Interface (`app/`)**: painel web (Python stdlib HTTP + HTML/JS) para status, configuração, submissão, monitoramento, histórico e gráficos.
- **Orquestração (`src/spark/`)**: aplicação Java + Apache Spark 3.5.1; RDD de blocos 4×4 de C; tarefas invocam a biblioteca nativa via JNI.
- **Computacional (`src/cpu`, `src/gpu`)**: backend C++17 com OpenBLAS (`cblas_sgemm`) e CUDA/cuBLAS (`cublasSgemm`, eventos CUDA).
- **Infraestrutura**: Slurm 23.11.8, NFS `/home`, Spack 0.23.1 (ambiente `hpc-ia`), CUDA 12.4.1 externo.

## Diagramas
Os diagramas Mermaid estão em `docs/diagrams/` e renderizados no relatório/artigo:
- `arquitetura.mmd`
- `fluxo-execucao.mmd`
- `integracao-spark-cuda.mmd`
- `pipeline-experimental.mmd`
- `fluxo-duas-gpus.mmd`

## Decisões
- Integração Spark/CUDA via JNI (`libmatrixbench.so`) — escolhida em vez de processo auxiliar por evitar cópia extra de dados; processo auxiliar permanece como alternativa.
- Spark 3.5.1 binário oficial em NFS (SHA-256 registrado); Java 17 do Spack em NFS.
- CUDA externo somente leitura; OpenBLAS do ambiente `hpc-ia`.
- Seleção de GPU por tarefa via `cudaSetDevice(partitionId % ngpus)` com visibilidade controlada pelo Slurm (`CUDA_VISIBLE_DEVICES`).
- Execução principal em modo Spark local por nó; experimento complementar E6 em cluster Spark standalone sobre 2 nós CPU via Slurm.
