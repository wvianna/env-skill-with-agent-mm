# Métricas

| Métrica | Definição | Onde |
|---|---|---|
| `T_spark` | Criação do `SparkContext` | `times_ns.spark_init` |
| `T_data` | Geração determinística de A e B | `times_ns.data_gen` |
| `T_job` | Tempo de parede da ação Spark que calcula todos os blocos | `repetitions[].job_ns` |
| `T_compute` | CPU: tempo `cblas_sgemm` somado às tarefas; GPU: H2D + kernel + D2H por tarefa | `sum_compute_ns` |
| `T_h2d` / `T_kernel` / `T_d2h` | Eventos CUDA por bloco, acumulados por repetição | `sum_h2d_ns`, `sum_kernel_ns`, `sum_d2h_ns` |
| `T_total` | Tempo total do processo da aplicação | `times_ns.total` |
| GFLOPS (job) | 2N³ / (T_job × 10⁹) | `repetitions[].gflops_job` |
| GFLOPS (compute) | 2N³ / (T_compute × 10⁹) | `repetitions[].gflops_compute` |
| Speedup | T_melhor_CPU / T_cenário (mesma N) | `results/consolidated/summary.csv` |
| Eficiência 2 GPUs | (T_E4 / T_E5) / 2 | relatório §15 |
| Redução de tempo | (T_ref − T_teste) / T_ref × 100 | relatório §11.3 |

Estatísticas por configuração: média, desvio padrão amostral, mediana, mínimo e máximo
das repetições. Dimensões e precisões diferentes não são misturadas.
