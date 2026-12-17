# Tarefas

Atualizado em 2026-12-17 (execução completa; E5 aguardando GPU).

## Fases

| Fase | Estado | Entrega |
|---|---|---|
| 1 — Diagnóstico | Concluída | `docs/infraestrutura-hpc.md`, `docs/diagnostico.md`, `docs/arquitetura.md` |
| 2 — Dependências | Concluída | Spark 3.5.1 em NFS, Java 17 Spack, `hpc-spark-matrix-benchmark/docs/instalacao-offline.md` |
| 3 — CPU | Concluída | backend OpenBLAS + testes + nativo vs Spark |
| 4 — GPU | Concluída (E5 pendente) | backend CUDA/cuBLAS + eventos CUDA; E4 validado |
| 5 — Spark | Concluída | aplicação Java Spark, integração Slurm, JNI, E6 distribuído |
| 6 — Interface | Concluída | `hpc-spark-matrix-benchmark/app/server.py` + painel |
| 7 — Experimentos | Parcial (E1-E4, E6 concluídos; E5 enfileirado) | `results/raw/*.json` |
| 8 — Publicação | Concluída (regenerável) | relatório, artigo, figuras, PDF/HTML |

## Critérios de aceitação (memorial §15)

### Infraestrutura
- [x] Topologia HPC identificada
- [x] Slurm validado
- [x] Spack identificado
- [x] Ambiente `HPC-IA` validado
- [x] GPUs identificadas (2 x NVIDIA A2, driver 550.54.14)
- [x] CUDA validado (12.4.1, cuBLAS 12.4.5.8)
- [x] Ambiente Spark operacional (3.5.1, Java 17)
- [x] Execução offline validada (artefatos em NFS; nó GPU sem Internet)

### Implementação
- [x] Multiplicação CPU funcional
- [x] Multiplicação GPU funcional
- [x] Integração Spark funcional
- [x] Integração Spark/CUDA funcional (JNI + cuBLAS)
- [x] Execução com uma GPU (E4)
- [ ] Execução com duas GPUs (E5 — job 27986 enfileirado)
- [x] Execução em CPU do nó GPU (E3)
- [x] Execução nos dois nós CPU (E1, E2, E6 distribuído)

### Correção
- [x] Testes numéricos aprovados (`tests/RESULTS.md`)
- [x] Comparação com referência independente (laço triplo dupla precisão)
- [x] Resultados reproduzíveis (checksum determinístico em 29 execuções)
- [x] Tratamento de erros implementado

### Benchmark
- [x] Cenários E1-E4 e E6 executados (E5 pendente)
- [x] Repetições realizadas
- [x] Tempos registrados
- [x] GFLOPS calculados
- [x] Speedup calculado
- [ ] Eficiência de duas GPUs calculada (depende de E5)
- [x] Impacto de transferência avaliado
- [x] Impacto do Spark avaliado

### Documentação científica
- [x] Relatório consolidado gerado
- [x] Artigo científico gerado
- [x] Tabelas comparativas geradas
- [x] Gráficos reais gerados
- [x] Diagramas incluídos
- [x] Referências verificadas
- [x] Resultados reproduzíveis documentados
