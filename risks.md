# Riscos técnicos

| ID | Risco | Estado | Mitigação/evidência |
|---|---|---|---|
| R1 | Spark ausente | Resolvido | Spark 3.5.1 binário em NFS, executado nos jobs |
| R2 | Java 8 do sistema incompatível | Resolvido | OpenJDK 17.0.11_9 do Spack em NFS |
| R3 | Nó GPU ocupado por outros usuários | Ativo | E4 com 1 GPU livre; E5 (2 GPUs) aguarda (job 27986) |
| R4 | Modelo/memória das GPUs desconhecidos | Resolvido | 2 x NVIDIA A2, 15356 MiB, driver 550.54.14 (job) |
| R5 | Internet no nó GPU não confirmada | Resolvido | teste sem resposta HTTP em job (offline) |
| R6 | Binário CPU incompatível com nó GPU | Resolvido | E3/E4/E6 executaram no nó GPU |
| R7 | View do `hpc-ia` não gerada | Mitigado | prefixos OpenBLAS/OpenJDK usados diretamente |
| R8 | Memória para N=8192 | OK | 3 x 256 MiB em Java; blocos de 64 MB por tarefa GPU |
| R9 | Nós CPU compartilhados (MIXED) | Ativo | mediana de 5-7 repetições; limitação documentada |
| R10 | Duas GPUs sem controle de visibilidade | Mitigado | `cudaSetDevice` por partição; E5 pendente |
| R11 | Benchmarks simultâneos | Mitigado | E5 com dependência após E4; cenários sequenciais |
| R12 | Perfis de agente não invocáveis | Registrado | trabalho conduzido pelo orquestrador |
