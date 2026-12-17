# Diagnóstico — Fase 1

Fatos detalhados em `docs/infraestrutura-hpc.md`. Rótulos: **CMD** (confirmado
por comando), **ARQ** (arquivo de configuração), **INF** (inferido), **NV**
(não verificado — exige job no nó de processamento).

## 1. Resposta aos 15 itens da seção 20 do memorial

| # | Item | Estado | Origem |
|---|---|---|---|
| 1 | Topologia identificada | Login `mgt1`; `cpu`: bartolomeu-dias, vasco-da-gama; `gpu`: pedro-alvares-cabral | CMD |
| 2 | Recursos por nó | 64 CPUs, 2 sockets × 16 núcleos × 2 threads, 257113 MB RAM nos três nós | CMD |
| 3 | Estado do Slurm | 23.11.8; partições `cpu` (default) e `gpu`; ambas `up` | CMD |
| 4 | Estado do Spack | 0.23.1; árvore do usuário `linux-rocky8-zen/gcc-8.5.0` | CMD |
| 5 | Pacotes do ambiente `hpc-ia` | cmake@3.27.9, ninja@1.11.1, openblas@0.3.26 (threads=openmp), cuda@12.4.1 externo + dependências | CMD |
| 6 | Java | Sistema: OpenJDK 1.8.0_392 e 11.0.21.0.9; Spack/módulo: openjdk@17.0.11_9 | CMD |
| 7 | Apache Spark | Ausente; disponível no Spack (3.5.1 preferida) | CMD |
| 8 | CUDA Toolkit | 12.4.1 externo, prefix somente leitura; `nvcc` presente | CMD (versão exata do nvcc NV) |
| 9 | cuBLAS | `libcublas.so.12.4.5.8` no prefix CUDA | CMD |
| 10 | OpenBLAS | 0.3.26 OpenMP no ambiente `hpc-ia`; módulos 0.3.28 | CMD |
| 11 | Duas GPUs NVIDIA A2 | `gres/gpu:2` confirmado; modelo/memória NV | CMD (gres) / NV (modelo) |
| 12 | Internet no nó GPU | Login tem acesso (HTTP 200); nó GPU NV; SSH direto negado | CMD / NV |
| 13 | Estratégia offline | Avaliada abaixo | INF |
| 14 | Integração Spark/CUDA | Proposta abaixo | INF |
| 15 | Plano por etapas | Abaixo (Fases 2–8) | INF |

## 2. Lacunas fechadas em jobs autorizados (2026-12-17)

- GPUs: 2 × NVIDIA A2, 15356 MiB cada; driver 550.54.14 (CMD, job E4 27980).
- CUDA/cuBLAS no nó GPU: nvcc 12.4.131 e cuBLAS 12.4.5.8 acessíveis via `/opt/software`
  (CMD, job de diagnóstico).
- Internet no nó GPU: sem resposta ao `curl` com timeout de 5 s (CMD, job diag2).
- NFS: `/home` e `/opt/software` visíveis nos nós de processamento (CMD).
- Compatibilidade de binários CPU → nó GPU: `libmatrixbench.so` e o Spark executaram
  corretamente no nó GPU em E3/E4 (CMD).
- Pendente apenas E5 (2 GPUs simultâneas): job 27986 aguardando liberação da segunda
  GPU ocupada por outro usuário.

## 3. Avaliação da estratégia de instalação offline

- O nó GPU não aceita SSH (CMD) e é presumido sem Internet (memorial), mas o
  acesso é via Slurm e o armazenamento compartilhado deve ser NFS (NV).
- Spark e Java 17 podem ser preparados no nó de login (tem Internet, CMD):
  - Spark 3.5.x via `spack install spark` ou distribuição binária baixada de
    `archive.apache.org` (CMD: disponível).
  - Java 17 já existe no Spack (CMD) — evita depender do Java 8 do sistema.
- CUDA/cuBLAS já são externos e somente leitura em `/opt/software` (CMD):
  - verificar se `/opt/software` é visível no nó GPU (NV);
  - não reinstalar CUDA; usar o prefix existente.
- Binários CPU (C++/OpenBLAS) devem ser compilados na mesma árvore
  (`linux-rocky8-zen/gcc-8.5.0`) e transferidos por diretório compartilhado;
  reutilizar `openblas@0.3.26` do ambiente `hpc-ia`.
- Registrar SHA-256 dos artefatos e testar execução offline antes do benchmark
  (checklist do memorial §2.3).

## 4. Proposta preliminar de integração Spark/CUDA

| Abordagem | Prós | Contras |
|---|---|---|
| JNI direto (biblioteca nativa chamada pela JVM) | Só uma cópia nativa em memória por executor; evita serialização de processos; reutiliza contexto CUDA | Requer `libjvm` no link; depuração mais difícil; JVM precisa carregar `.so` com CUDA no classpath |
| Processo nativo auxiliar (executor invoca binário por pipe/arquivo) | Simples de compilar e testar isolado; isolamento de falhas; mesmo binário do benchmark nativo | Cópia extra de dados (arquivo/IPC); sobrecarga de processo por tarefa; precisa de controle explícito da GPU usada |

**Recomendação preliminar:** JNI para o backend CPU (OpenBLAS) e JNI (ou
biblioteca nativa em C++) para GPU, com descoberta de GPU via
`spark.executor.resource.gpu.discoveryScript` e índice `CUDA_VISIBLE_DEVICES`
atribuído por executor. Se o build JNI se mostrar problemático, usar processo
nativo auxiliar como fallback. Decisão definitiva na Fase 2.

## 5. Plano por etapas (Fases 2–8)

1. **Fase 2 — Dependências:** confirmar lacunas do nó GPU em job curto;
   consolidar `spack.yaml` do projeto (hpc-ia + spark + java 17); validar
   CUDA/cuBLAS no nó GPU; fechar decisão Spark/CUDA; documentar versões e
   SHA-256. **Gate:** aprovação antes de instalar.
2. **Fase 3 — CPU:** backend C++/OpenBLAS, testes numéricos, execução em
   bartolomeu-dias, vasco-da-gama e CPU de pedro-alvares-cabral.
3. **Fase 4 — GPU:** backend CUDA/cuBLAS, 1 e 2 GPUs, eventos CUDA para
   tempos, distribuição por GPU.
4. **Fase 5 — Spark:** ambiente Spark, integração Slurm, particionamento,
   backends CPU e GPU.
5. **Fase 6 — Interface:** painel web, submissão, monitoramento, histórico,
   gráficos.
6. **Fase 7 — Experimentos:** cenários E1–E5, repetições, consolidação,
   gargalos.
7. **Fase 8 — Publicação:** relatório consolidado, artigo, figuras, PDF/HTML.

## 6. Riscos imediatos

Ver `risks.md`. Principais: Spark ausente; Java 8 do sistema;
nó GPU ocupado por outros usuários; lacunas de verificação do nó GPU.
