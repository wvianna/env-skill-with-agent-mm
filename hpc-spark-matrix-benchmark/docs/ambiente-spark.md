# Ambiente Apache Spark

- Versão: Apache Spark **3.5.1** (`bin-hadoop3`), em `env/spark-3.5.1-bin-hadoop3`.
- Java: OpenJDK **17.0.11_9** (Spack, NFS).
- Scala: embutida na distribuição (não usada diretamente).
- Python: não utilizado pelo Spark (aplicação em Java).
- Modo principal: `spark-submit --master local[K]` dentro da alocação Slurm de um nó.
  - CPU: `local[4]`, 4 partições, 4 threads OpenBLAS por tarefa (16 CPUs alocadas).
  - GPU: `local[1]` ou `local[2]`, 1 partição por GPU, 1 tarefa por GPU.
- Configurações: `spark.ui.enabled=false`, `spark.local.dir` em `/tmp`, `SPARK_LOCAL_IP=127.0.0.1`
  (modo local), heap via `SPARK_SUBMIT_OPTS=-Xmx8g`, `OMP_NUM_THREADS=1`.
- Modo distribuído complementar (E6): cluster Spark standalone (`Master` + 2 `Worker`s)
  iniciado via `srun` nos nós `bartolomeu-dias` e `vasco-da-gama` (8 CPUs cada), driver em
  `bartolomeu-dias`, `--total-executor-cores 16`, jar `build/bench.jar`.
- Logs: `results/raw/*.log` e `results/raw/spark-logs/`.
