# Changelog

## 2026-12-17
- Fase 1: diagnóstico da infraestrutura (Slurm 23.11.8, Spack 0.23.1, ambiente `hpc-ia`, CUDA 12.4.1, GPUs NVIDIA A2).
- Fase 2: Spark 3.5.1 binário instalado em NFS; Java 17 do Spack; biblioteca nativa (OpenBLAS + cuBLAS) e ponte JNI compiladas.
- Fase 3/4: backends CPU e GPU implementados, validados numericamente (erro de Frobenius relativo ~1e-7) e comparados com execução nativa.
- Fase 5: aplicação Spark em Java (particionamento 4×4, 1 e 2 GPUs, tempos por eventos CUDA) e experimento Spark distribuído em 2 nós CPU.
- Fase 6: painel web em Python stdlib (`app/server.py`).
- Fase 7: execução dos cenários E1–E6 no Slurm; consolidação em CSV/JSON.
- Fase 8: geração automática de figuras, relatório consolidado e artigo científico em Markdown, HTML e PDF.
- Correção: `openblas_set_num_threads` chamado uma única vez por processo (evitou corrida em chamadas concorrentes).
