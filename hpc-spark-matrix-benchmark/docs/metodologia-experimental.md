# Metodologia experimental

- Precision: FP32. Matrizes A, B ∈ ℝ^(N×N), geradas por xorshift32 determinístico
  (`src/common/matrix_gen.h` e `src/spark/MatrixGen.java`), seed 42 para A e
  `seed*0x9E3779B1+1` para B, valores em [-1, 1].
- Dimensões: 512, 1024, 2048, 4096, 8192 (n divisível pela grade).
- Particionamento: grade 4×4 de blocos (16 blocos). Cada tarefa Spark calcula um bloco C:
  C_block = A_rowblock × B_colblock usando `cblas_sgemm` ou `cublasSgemm`.
- Cenários: E1–E5 (principais), E6 (Spark distribuído em 2 nós CPU, complementar).
- Repetições: aquecimento 1 + 5 (GPU) ou 7 (CPU) repetições medidas; a geração de dados
  é medida separadamente e não entra no tempo de multiplicação.
- Métricas: `T_spark` (inicialização do contexto), `T_data` (geração), `T_job` (ação
  Spark de multiplicação), `T_transfer` (H2D+D2H por eventos CUDA), `T_kernel`,
  `T_total`; GFLOPS = 2N³/(T×10⁹); speedup vs melhor CPU; eficiência S2/2.
- Validação: bloco C coletado e comparado com `cblas_sgemm` CPU completo (tolerância
  `frob_rel <= 1e-5`, `max_abs <= 1e-2`); teste nativo independente contra laço triplo
  em dupla precisão para N=256 e 512.
- Controle: execução exclusiva por cenário (E5 submetido com dependência após E4);
  nós compartilhados com outros usuários (registrar como limitação); ID do job Slurm e
  host registrados nos logs.
