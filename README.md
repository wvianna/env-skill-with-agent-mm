# env-skill-with-agent-mm

Repositório de perfis e skills para tarefas de HPC (Spack + Slurm) e do projeto de
benchmark **hpc-spark-matrix-benchmark** (Apache Spark + OpenBLAS + CUDA/cuBLAS),
executado no cluster gerenciado pelo Slurm.

## Estrutura

```text
.
├── .github/
│   ├── agents/              # perfis de agentes (orquestrador, spack, slurm, dev, testes, doc, revisor)
│   ├── skills/              # skills do repositório (sdd-software, slurm, artigo, monografia, etc.)
│   └── copilot-instructions.md
├── .agents/skills/          # skills espelhadas (slurm-job-assistant, spack-hpc-environment, ...)
├── docs/                    # documentação e memorial do projeto
│   ├── memorial.md          # especificação completa do benchmark
│   ├── infraestrutura-hpc.md
│   ├── diagnostico.md
│   └── arquitetura.md
├── hpc-spark-matrix-benchmark/   # aplicação, experimentos, testes e documentos científicos
├── AGENTS.md                # catálogo de perfis de agente
├── HANDOFF.md               # estado e continuação
├── tasks.md                 # tarefas e critérios de aceitação
├── decisions.md             # decisões arquiteturais
├── risks.md                 # riscos técnicos
└── LICENSE
```

## Agentes e skills

- Catálogo de perfis: [`AGENTS.md`](AGENTS.md)
- Regras comuns: [`.github/copilot-instructions.md`](.github/copilot-instructions.md)
- Perfis: `.github/agents/`; skills: `.github/skills/` e `.agents/skills/`
- Estado corrente do trabalho: [`HANDOFF.md`](HANDOFF.md)

## Projeto hpc-spark-matrix-benchmark

Benchmark de multiplicação densa de matrizes (C = A×B, FP32) com cinco cenários
principais (E1–E5: dois nós CPU, CPU do nó GPU e 1/2 GPUs NVIDIA A2) e um cenário
complementar distribuído (E6), com validação numérica, resultados reais, relatório
consolidado e artigo científico.

- Visão geral e reprodução: [`hpc-spark-matrix-benchmark/README.md`](hpc-spark-matrix-benchmark/README.md)
- Relatório consolidado: [`hpc-spark-matrix-benchmark/docs/relatorio-consolidado.md`](hpc-spark-matrix-benchmark/docs/relatorio-consolidado.md)
- Artigo científico: [`hpc-spark-matrix-benchmark/docs/artigo-cientifico.md`](hpc-spark-matrix-benchmark/docs/artigo-cientifico.md)
- Artigo científico em LaTeX (PDF final versionado): [`hpc-spark-matrix-benchmark/article/artigo-cientifico.pdf`](hpc-spark-matrix-benchmark/article/artigo-cientifico.pdf)
- Resultados brutos: `hpc-spark-matrix-benchmark/results/raw/`
- Figuras, HTML e PDF: `hpc-spark-matrix-benchmark/reports/`

## Ambiente

- Cluster: Slurm 23.11.8; partições `cpu` (bartolomeu-dias, vasco-da-gama) e `gpu`
  (pedro-alvares-cabral, 2 × NVIDIA A2).
- Software: Spack 0.23.1 (ambiente `hpc-ia`), OpenBLAS 0.3.26, CUDA 12.4.1/cuBLAS
  12.4.5.8, OpenJDK 17.0.11_9, Apache Spark 3.5.1.
- Detalhes: [`hpc-spark-matrix-benchmark/environment/versions.md`](hpc-spark-matrix-benchmark/environment/versions.md)

## Licença

Ver [`LICENSE`](LICENSE).
