# Decisões

| ID | Data | Decisão | Motivo |
|---|---|---|---|
| D1 | 2026-12-17 | Usar ambiente Spack `hpc-ia` como base, sem reinstalar CUDA | CUDA 12.4.1 externo somente leitura |
| D2 | 2026-12-17 | OpenBLAS `0.3.26 threads=openmp` do `hpc-ia` | já instalado |
| D3 | 2026-12-17 | Não modificar Slurm nem instalar via Internet no nó GPU | restrições do memorial |
| D4 | 2026-12-17 | Diagramas em Mermaid | requisito §11 |
| D5 | 2026-12-17 | Rótulo de origem no diagnóstico | requisito §20 |
| D6 | 2026-12-17 | Fase 1 encerrada antes da implementação | memorial §20 |
| D7 | 2026-12-17 | Integração Spark/CUDA via JNI (`libmatrixbench.so`) | evita cópia extra de dados |
| D8 | 2026-12-17 | Spark 3.5.1 binário em NFS + OpenJDK 17.0.11_9 do Spack | nó GPU offline; Java 17 em NFS |
| D9 | 2026-12-17 | CPU Spark: 4 partições x 4 threads; GPU: 1 partição por GPU | 16 CPUs alocadas; balanceamento |
| D10 | 2026-12-17 | GPU por `cudaSetDevice(partitionId % ngpus)` com `CUDA_VISIBLE_DEVICES` | local mode sem agendador GPU do Spark |
| D11 | 2026-12-17 | E5 com dependência após E4 | evitar concorrência entre GPUs |
| D12 | 2026-12-17 | Experimento complementar E6 (Spark standalone 2 nós CPU) | demonstrar execução distribuída real |
| D13 | 2026-12-17 | `openblas_set_num_threads` uma vez por processo | corrida detectada na validação |
| D14 | 2026-12-17 | Relatórios Markdown + HTML + PDF via chromium headless | pandoc ausente |

## Pendentes
| ID | Questão | Situação |
|---|---|---|
| P1 | E5 (2 GPUs) | job 27986 enfileirado; 2a GPU ocupada por outro usuário |
| P2 | FP64 | extensão futura |
| P3 | Variação sistemática de blocos/partições | complementar não executado |
