# hpc-spark-matrix-benchmark

Benchmark de multiplicação densa de matrizes (C = A×B, FP32) em ambiente HPC com
**Apache Spark 3.5.1**, **OpenBLAS 0.3.26** e **CUDA 12.4.1 / cuBLAS** em GPUs
**NVIDIA A2**, executado no cluster Slurm (partições `cpu` e `gpu`).

## Cenários

| ID | Nó | Backend | GPUs |
|---|---|---|---:|
| E1 | bartolomeu-dias | OpenBLAS | 0 |
| E2 | vasco-da-gama | OpenBLAS | 0 |
| E3 | pedro-alvares-cabral | OpenBLAS | 0 |
| E4 | pedro-alvares-cabral | CUDA/cuBLAS | 1 |
| E5 | pedro-alvares-cabral | CUDA/cuBLAS | 2 |
| E6 | bartolomeu-dias + vasco-da-gama | OpenBLAS (Spark distribuído, complementar) | 0 |

## Estrutura

```text
hpc-spark-matrix-benchmark/
├── app/               # painel web (Python stdlib) — server.py + static/index.html
├── build/             # classes Java e bench.jar (gerados)
├── bin/ lib/          # bench_native e libmatrixbench.so (gerados)
├── config/            # benchmark.yaml, experiment-matrix.yaml, spark-defaults.conf
├── docs/              # documentação, relatório consolidado, artigo, diagrams/
├── env/               # spark-3.5.1-bin-hadoop3, SHA256SUMS
├── environment/       # versions.md, spack.yaml
├── reports/           # figures/, html/, pdf/
├── results/
│   ├── raw/           # JSON brutos por execução (nunca sobrescritos) + logs
│   └── consolidated/  # summary.csv, consolidated.json
├── scripts/           # build, testes, submissão, geração de relatórios
├── slurm/             # (wrapper de referência; scripts sbatch em scripts/)
├── src/               # cpu/, gpu/, common/, native-bridge/, spark/
└── tests/             # check_numerical.py, run_tests.sh, RESULTS.md
```

## Reprodução

```bash
# 1. Build (nó de login, g++ 8.5 + CUDA institucional + OpenBLAS do Spack)
./scripts/build.sh
./scripts/build_spark.sh

# 2. Verificações
./scripts/check_dependencies.sh
./scripts/verify_offline.sh
./tests/run_tests.sh

# 3. Experimentos (Slurm)
./scripts/run_benchmark.sh E1
sbatch --export=ALL,DIMS="512 1024 2048 4096",REPS=3,WARMUP=1 scripts/spark_distributed.sbatch

# 4. Relatório, artigo, figuras e PDFs
python3 scripts/generate_reports.py

# 5. Painel web (opcional)
python3 app/server.py 8080
```

Java usado pelo Spark: OpenJDK 17.0.11_9 em
`/home/william.vianna/spack/linux-rocky8-zen/gcc-8.5.0/openjdk-17.0.11_9-6t2n4yhrzw4flsaeeq7uueftw7vn6ow3`.

## Documentação

- [Relatório consolidado](docs/relatorio-consolidado.md) · [PDF](reports/pdf/relatorio-consolidado.pdf) · [HTML](reports/html/relatorio-consolidado.html)
- [Artigo científico (Markdown)](docs/artigo-cientifico.md) · [HTML](reports/html/artigo-cientifico.html) · [PDF](reports/pdf/artigo-cientifico.pdf)
- [Artigo científico em LaTeX (skill artigo-cientifico-latex)](article/README.md) · [PDF final versionado no git](article/artigo-cientifico.pdf)
- [Arquitetura](docs/arquitetura.md) · [Infraestrutura](docs/infraestrutura-hpc.md) · [Instalação offline](docs/instalacao-offline.md)
- [Ambiente Spark](docs/ambiente-spark.md) · [Metodologia](docs/metodologia-experimental.md) · [Métricas](docs/metricas.md) · [Operação Slurm](docs/operacao-slurm.md) · [Resultados](docs/resultados.md)
- [Testes](tests/RESULTS.md)

## Licença

Ver `LICENSE`.
