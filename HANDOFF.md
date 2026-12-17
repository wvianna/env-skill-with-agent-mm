# HANDOFF

## Objetivo
Implementar o projeto de benchmark de multiplicação densa de matrizes em HPC
(Apache Spark + OpenBLAS + CUDA/cuBLAS) conforme `docs/memorial.md`.

## Estado
Execução completa em 2026-12-17 no projeto `hpc-spark-matrix-benchmark/`.
Cenários E1, E2, E3, E4 e E6 executados com validação numérica. E5 (2 GPUs)
submetido (job Slurm 27986) aguardando a segunda GPU NVIDIA A2, ocupada por
outro usuário; job dependente 27991 regenera relatório, artigo, figuras e
testes automaticamente após E5.

## Etapas concluídas
- Fase 1: `docs/infraestrutura-hpc.md`, `docs/diagnostico.md`, `docs/arquitetura.md`.
- Fases 2-6: Spark 3.5.1 em NFS (Java 17 Spack), biblioteca nativa
  OpenBLAS/cuBLAS + JNI, aplicação Spark Java, painel web stdlib, scripts Slurm.
- Fase 7: E1/E2/E3 (CPU Spark + nativo), E4 (1 GPU + nativo), E6 (Spark
  distribuído em 2 nós). Dados em `hpc-spark-matrix-benchmark/results/raw/`.
- Fase 8: `docs/relatorio-consolidado.md`, `docs/artigo-cientifico.md`,
  `reports/figures/fig01..fig10`, `reports/html/`, `reports/pdf/`.

## Decisões
- Integração Spark/CUDA via JNI (`libmatrixbench.so`), C++17 + OpenBLAS 0.3.26
  + cuBLAS 12.4.5.8, eventos CUDA para tempos.
- Spark 3.5.1 binário oficial em `env/` (SHA-256 registrado); Java 17.0.11_9
  do Spack (NFS).
- CPU Spark: 4 partições x 4 threads OpenBLAS (16 CPUs alocadas); GPU: 1
  tarefa por GPU, `cudaSetDevice(partitionId % gpus)`.
- `openblas_set_num_threads` chamado uma vez por processo (correção de corrida).
- E5 com `--dependency=afterok` após E4 para evitar concorrência.

## Validações executadas
- `tests/run_tests.sh`: build, dependências, validação nativa CPU (frob_rel
  ~2.8e-7), Spark GPU (~2.8-3.0e-7) e CPU (0), determinismo (29 execuções).
- Jobs Slurm: 27974/27975/27976 (E1/E2/E3), 27977/27978/27979 (nativos),
  27980/27985 (E4), 27987 (E3 isolado), 27988 (nativo GPU), 27989 (E6),
  27986 (E5 pendente), 27991 (finalize dependente).

## Pendências
- E5 (job 27986): aguarda liberação da 2a GPU em `pedro-alvares-cabral`.
  Ao concluir, o job 27991 executa `scripts/generate_reports.py` e
  `tests/run_tests.sh`, atualizando relatório/artigo/figuras/PDF.

## Próximo agente
Verificar `sacct -j 27986` e `squeue -u william.vianna`; se E5 concluído,
confirmar `results/raw/E5-*.json` e revisar `docs/relatorio-consolidado.md`
seções 11.4 e 15.

## Observação de processo
Perfis em `.github/agents/` não estavam invocáveis como subagentes nesta
sessão; o trabalho foi conduzido diretamente pelo orquestrador.
