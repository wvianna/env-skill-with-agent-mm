# Instalação offline

O nó GPU não possui acesso à Internet. Todo artefato reside em `/home` (NFS), visível
pelos nós de processamento.

## Componentes
1. **CUDA 12.4.1 / cuBLAS**: instalação institucional somente leitura em `/opt/software` (NFS); não reinstalada.
2. **OpenBLAS 0.3.26**: já instalada na árvore Spack do usuário (`openblas@0.3.26 threads=openmp`).
3. **OpenJDK 17.0.11_9**: já instalado na árvore Spack (NFS).
4. **Apache Spark 3.5.1**: tarball oficial `spark-3.5.1-bin-hadoop3.tgz` baixado no nó de login (com Internet), extraído em `env/spark-3.5.1-bin-hadoop3`. SHA-256: `5df15f8027067c060fe47ebd351a1431a61dbecc9c28b8dd29e2c6e1935c23eb` (registrado em `env/SHA256SUMS`).
5. **Bibliotecas nativas do projeto**: `lib/libmatrixbench.so` e `bin/bench_native`, compilados contra o prefixo CUDA institucional e OpenBLAS do Spack, com `rpath` explícito.

## Verificação
```bash
./scripts/build.sh && ./scripts/build_spark.sh
./scripts/prepare_offline.sh
./scripts/check_dependencies.sh
./scripts/verify_offline.sh
```
A execução do Spark nas partições de processamento não acessa a rede externa; o nó GPU
fica offline conforme comprovado em job (`curl` sem resposta).
