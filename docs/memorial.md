# PROJETO HPC: Benchmark de Multiplicação Densa de Matrizes com Apache Spark, OpenBLAS e CUDA/cuBLAS

## 1. Papel e objetivo geral

Atue como uma equipe multidisciplinar de engenharia de software científico, computação de alto desempenho (HPC), computação paralela, computação distribuída, CUDA, Apache Spark e metodologia científica.

Sua missão é projetar, implementar, testar, documentar e avaliar uma aplicação de benchmark para multiplicação densa de matrizes em um ambiente HPC existente.

A aplicação deverá permitir comparar o desempenho computacional de diferentes configurações de processamento:

1. Nó CPU `bartolomeu-dias`.
2. Nó CPU `vasco-da-gama`.
3. Nó GPU `pedro-alvares-cabral`, utilizando exclusivamente CPU.
4. Nó GPU `pedro-alvares-cabral`, utilizando uma GPU NVIDIA A2.
5. Nó GPU `pedro-alvares-cabral`, utilizando duas GPUs NVIDIA A2 simultaneamente.

A solução deverá utilizar Apache Spark como ambiente de processamento distribuído, OpenBLAS como backend de operações matriciais em CPU e CUDA/cuBLAS como backend de operações matriciais em GPU.

Ao final, deverá produzir:

- Aplicação funcional.
- Ambiente Spark operacional.
- Scripts de submissão ao Slurm.
- Código-fonte organizado e documentado.
- Testes de correção numérica.
- Resultados experimentais reproduzíveis.
- Relatório técnico consolidado.
- Artigo científico completo, com diagramas, gráficos, tabelas e discussão dos resultados.

**Regra fundamental:** não inventar resultados experimentais. Todos os resultados quantitativos deverão ser provenientes de execuções reais no HPC.

---

# 2. Arquitetura e infraestrutura existente

## 2.1. Topologia do HPC

Considere a seguinte arquitetura como referência inicial:

| Nó | Função | Recursos |
|---|---|---|
| Login | Acesso e gerenciamento | Nó de entrada |
| bartolomeu-dias | Computação CPU | CPU |
| vasco-da-gama | Computação CPU | CPU |
| pedro-alvares-cabral | Computação GPU | 2 × NVIDIA A2 |

Características do ambiente:

- Gerenciador de tarefas: Slurm.
- Sistema operacional: Rocky Linux/AlmaLinux.
- Compartilhamento de arquivos: NFS.
- Gerenciador de dependências: Spack.
- Ambiente Spack existente: `HPC-IA`.
- Nós de processamento acessíveis pelo ambiente HPC.
- Nó GPU sem acesso à Internet.

A topologia deverá ser validada antes da implementação.

Não assumir quantidade de núcleos, memória RAM, capacidade das GPUs, versões de CUDA, versão do Java ou versões do Spark sem consultar o ambiente.

## 2.2. Restrições obrigatórias

1. Não reinstalar ou modificar indiscriminadamente os componentes existentes do HPC.
2. Não substituir a instalação atual do Slurm.
3. Não modificar configurações globais do cluster sem autorização.
4. Não instalar dependências diretamente no nó GPU pela Internet.
5. Não utilizar `sudo` como requisito da aplicação.
6. Não baixar modelos, bibliotecas ou pacotes durante a execução dos benchmarks.
7. Não utilizar Docker como requisito obrigatório.
8. Priorizar o ambiente Spack já existente.
9. Utilizar armazenamento compartilhado NFS quando apropriado.
10. Não ocupar os nós de processamento sem submissão e autorização pelo Slurm.
11. Não executar benchmarks simultaneamente em configurações concorrentes que comprometam a validade dos resultados.

## 2.3. Estratégia de instalação offline

O nó GPU não possui acesso à Internet.

Portanto, toda a preparação deverá ocorrer por meio de uma estratégia de distribuição offline.

O procedimento esperado é:

1. Identificar os pacotes e versões necessários.
2. Verificar quais dependências já existem no ambiente Spack `HPC-IA`.
3. Identificar componentes ausentes.
4. Preparar os componentes em um nó com acesso aos repositórios, preferencialmente login ou nó CPU, respeitando as políticas do HPC.
5. Construir ou disponibilizar os artefatos binários compatíveis com a arquitetura do nó GPU.
6. Transferir os artefatos por NFS ou outro mecanismo autorizado.
7. Validar integridade utilizando SHA-256.
8. Testar a execução completamente offline.
9. Registrar todas as versões utilizadas.

Não presumir que um binário compilado em um nó CPU será automaticamente compatível com o nó GPU.

O procedimento deverá considerar:

- Arquitetura x86_64.
- Compatibilidade ABI.
- Versão do compilador.
- Versão do driver NVIDIA.
- CUDA Toolkit.
- Bibliotecas compartilhadas.
- Compatibilidade com Java.
- Compatibilidade com Spark.
- Arquitetura CUDA das GPUs.

A instalação deverá ser reproduzível e documentada.

---

# 3. Objetivos científicos

O experimento deverá responder às seguintes perguntas:

1. Qual é o desempenho da multiplicação densa de matrizes em cada nó CPU?
2. Qual é o desempenho do nó GPU quando executa exclusivamente em CPU?
3. Qual é o ganho obtido utilizando uma GPU NVIDIA A2?
4. Qual é o ganho obtido utilizando duas GPUs NVIDIA A2?
5. O uso de duas GPUs apresenta escalabilidade próxima do ideal?
6. Qual é o impacto do Apache Spark sobre o tempo total de execução?
7. Qual é o impacto da transferência de dados entre memória RAM e memória das GPUs?
8. Qual é o impacto da divisão das matrizes em blocos?
9. Qual é o tamanho de matriz a partir do qual a utilização de GPU se torna vantajosa?
10. Quais são os gargalos de processamento, memória, comunicação e inicialização?

O experimento deverá permitir distinguir:

- Desempenho computacional bruto.
- Desempenho da aplicação Spark.
- Custo de comunicação.
- Custo de inicialização.
- Custo de transferência de dados.
- Ganho obtido pela paralelização.

---

# 4. Modelo matemático

A operação principal será a multiplicação densa de matrizes:

\[
C=A\times B
\]

Considere:

\[
A \in \mathbb{R}^{N\times N}
\]

\[
B \in \mathbb{R}^{N\times N}
\]

\[
C \in \mathbb{R}^{N\times N}
\]

Cada elemento da matriz resultante será:

\[
C_{ij}=\sum_{k=0}^{N-1} A_{ik}B_{kj}
\]

A complexidade computacional teórica é:

\[
O(N^3)
\]

O número aproximado de operações de ponto flutuante será:

\[
FLOPs=2N^3
\]

O desempenho deverá ser expresso em GFLOPS:

\[
GFLOPS=\frac{2N^3}{T\times 10^9}
\]

Onde:

- N: dimensão da matriz.
- T: tempo de execução em segundos.

## 4.1. Precisão numérica

Utilizar inicialmente FP32 como padrão experimental.

A arquitetura deverá permitir uma extensão futura para FP64.

Todos os testes deverão verificar a correção numérica considerando tolerância apropriada à precisão utilizada.

Utilizar uma matriz de referência calculada por implementação independente ou por backend de referência confiável.

Não considerar duas execuções corretas apenas porque ambas produziram resultados semelhantes.

Implementar testes de:

- Erro absoluto máximo.
- Erro relativo.
- Norma do erro.
- Comparação com resultado de referência.

Documentar as tolerâncias numéricas adotadas.

## 4.2. Geração das matrizes

As matrizes deverão ser geradas deterministicamente.

Utilizar uma semente configurável.

Registrar:

- Dimensão.
- Precisão.
- Semente.
- Distribuição dos valores.
- Método de inicialização.
- Memória ocupada.

A geração dos dados não deverá fazer parte do tempo de multiplicação, salvo quando explicitamente medido como etapa separada.

---

# 5. Arquitetura de software

A aplicação deverá apresentar uma arquitetura modular.

## 5.1. Camada de interface

Responsável por:

- Configuração dos experimentos.
- Seleção do nó.
- Seleção do backend.
- Seleção da quantidade de GPUs.
- Seleção das dimensões das matrizes.
- Configuração do número de repetições.
- Submissão dos experimentos.
- Acompanhamento da execução.
- Visualização dos resultados.

## 5.2. Camada de orquestração

Utilizar Apache Spark.

O Spark deverá ser responsável por:

- Inicialização do contexto de execução.
- Gerenciamento das tarefas.
- Particionamento dos dados.
- Distribuição dos blocos matriciais.
- Controle das operações.
- Consolidação dos resultados.
- Registro das informações experimentais.

A execução deverá ocorrer de forma compatível com o Slurm.

## 5.3. Camada computacional

Implementar dois backends.

### Backend CPU

Tecnologias:

- C++.
- OpenBLAS.
- OpenMP, quando apropriado.
- CMake.

Responsabilidades:

- Receber blocos matriciais.
- Executar multiplicação densa.
- Controlar o número de threads.
- Medir o tempo computacional.
- Retornar os resultados ao Spark.

### Backend GPU

Tecnologias:

- C++.
- CUDA.
- cuBLAS.
- CMake.

Responsabilidades:

- Identificar as GPUs disponíveis.
- Alocar memória na GPU.
- Transferir dados.
- Executar multiplicação matricial.
- Sincronizar as operações.
- Medir o tempo de processamento.
- Retornar os resultados ao Spark.

**Atenção:** Apache Spark não executa automaticamente operações CUDA. É obrigatória a implementação de uma integração explícita entre as tarefas Spark e o backend CUDA/cuBLAS.

Não apresentar como aceleração GPU uma execução que apenas distribui tarefas Spark em um nó equipado com GPU, mas que continua utilizando CPU.

## 5.4. Estratégia de integração Spark/CUDA

Avaliar tecnicamente duas possibilidades:

1. Tarefas Spark que invocam uma biblioteca nativa C++/CUDA por JNI ou interface equivalente.
2. Executores Spark que utilizam processos auxiliares nativos para executar os kernels e operações cuBLAS.

Selecionar a alternativa mais robusta e reproduzível para o ambiente existente.

A decisão deverá ser documentada.

Para duas GPUs, garantir que as tarefas sejam efetivamente distribuídas entre os dois dispositivos.

Evitar:

- Duas tarefas utilizando inadvertidamente a mesma GPU.
- Duplicação desnecessária de dados.
- Alocação concorrente sem controle.
- Transferências excessivas entre CPU e GPU.
- Sobrescrição de memória.

Registrar a identificação da GPU utilizada por cada tarefa.

---

# 6. Ambiente Apache Spark

## 6.1. Requisitos

Preparar um ambiente Spark completo, funcional e reproduzível.

Identificar e documentar:

- Versão do Apache Spark.
- Versão do Java.
- Versão do Scala, se aplicável.
- Versão do Python, se utilizado.
- Configuração do driver.
- Configuração dos executores.
- Memória dos executores.
- Número de cores.
- Particionamento.
- Diretórios temporários.
- Logs.
- Configuração de comunicação entre nós.

Não assumir que Spark está instalado.

Verificar primeiro a disponibilidade no Spack e nas instalações existentes.

Se não estiver disponível no ambiente Spack, preparar uma distribuição compatível e disponibilizá-la offline.

## 6.2. Integração com Slurm

O Spark deverá ser executado dentro dos recursos concedidos pelo Slurm.

A solução deverá utilizar alocações controladas.

Considerar:

- `sbatch`.
- `srun`.
- `squeue`.
- `scancel`.
- `sacct`.

O procedimento de execução deverá respeitar a configuração real das partições e dos recursos do cluster.

Não inventar nomes de partições.

Consultar:

- `sinfo`.
- `scontrol show node`.
- `scontrol show partition`.
- `sacctmgr show associations`, quando autorizado.

## 6.3. Spark e GPU

A configuração GPU deverá ser explicitamente validada.

O Spark deverá reconhecer os recursos de GPU alocados pelo Slurm.

Avaliar o uso do mecanismo de descoberta de recursos do Spark e de configurações como:

- `spark.executor.resource.gpu.amount`.
- `spark.task.resource.gpu.amount`.
- `spark.executor.resource.gpu.discoveryScript`.

Utilizar somente as configurações compatíveis com a versão instalada.

A descoberta de GPUs deverá considerar a visibilidade de dispositivos definida pelo Slurm e pelo ambiente CUDA.

Não assumir que os identificadores CUDA visíveis correspondem diretamente aos índices físicos das GPUs.

## 6.4. Topologia de execução

A solução deverá suportar pelo menos:

- Spark driver e executor no nó alocado.
- Processamento das tarefas em executores controlados.
- Backend CPU ou GPU selecionado explicitamente.
- Coleta e consolidação dos resultados.

Para experimentos com múltiplos nós, utilizar comunicação distribuída real.

Não declarar um benchmark como distribuído apenas porque utiliza Spark em modo local.

Registrar o modo de execução em cada resultado.

---

# 7. Cenários experimentais obrigatórios

Implementar cinco cenários principais.

| ID | Nó | Backend | GPUs |
|---|---|---|---:|
| E1 | bartolomeu-dias | OpenBLAS | 0 |
| E2 | vasco-da-gama | OpenBLAS | 0 |
| E3 | pedro-alvares-cabral | OpenBLAS | 0 |
| E4 | pedro-alvares-cabral | CUDA/cuBLAS | 1 |
| E5 | pedro-alvares-cabral | CUDA/cuBLAS | 2 |

O cenário E3 é indispensável: ele permitirá comparar o desempenho da CPU do nó GPU com o desempenho da mesma máquina utilizando aceleradores.

## 7.1. Experimentos complementares

Se os recursos permitirem, implementar também:

- Spark distribuído nos dois nós CPU.
- Comparação Spark local versus Spark distribuído.
- Comparação da implementação nativa versus Spark.
- Comparação entre diferentes quantidades de partições.
- Comparação entre diferentes tamanhos de bloco.

Esses experimentos complementares deverão ser identificados separadamente dos cinco cenários principais.

## 7.2. Dimensões das matrizes

Permitir configuração dinâmica.

Utilizar inicialmente uma sequência de dimensões representativa, por exemplo:

- 512 × 512.
- 1024 × 1024.
- 2048 × 2048.
- 4096 × 4096.
- 8192 × 8192.

As dimensões deverão ser ajustadas de acordo com a memória disponível e a capacidade computacional.

Não executar automaticamente dimensões que possam provocar falta de memória.

Permitir que o usuário informe dimensões personalizadas.

A aplicação deverá estimar previamente o consumo de memória.

Para FP32, cada matriz quadrada ocupa aproximadamente:

\[
M=4N^2 \text{ bytes}
\]

A aplicação deverá considerar que as três matrizes A, B e C precisam coexistir em memória, além dos buffers e estruturas auxiliares.

Para GPU, considerar também a memória adicional necessária para particionamento, buffers temporários e cópias dos dados.

---

# 8. Metodologia de benchmark

## 8.1. Execuções

Para cada configuração:

1. Inicializar o ambiente.
2. Registrar os recursos disponíveis.
3. Executar uma etapa de aquecimento.
4. Executar as repetições experimentais.
5. Verificar a correção numérica.
6. Coletar os tempos.
7. Calcular estatísticas.
8. Salvar os resultados.

Utilizar, inicialmente, pelo menos cinco repetições válidas por configuração, preferencialmente mais quando o tempo de execução permitir.

A execução de aquecimento não deverá ser contabilizada como repetição experimental.

## 8.2. Tempos que deverão ser medidos

Separar os seguintes tempos:

| Métrica | Descrição |
|---|---|
| T_startup | Inicialização do ambiente |
| T_spark | Inicialização do Spark |
| T_data | Geração ou carregamento dos dados |
| T_transfer | Transferência CPU/GPU |
| T_compute | Multiplicação efetiva |
| T_collect | Coleta dos resultados |
| T_total | Tempo total da aplicação |

Para operações GPU, utilizar eventos CUDA para medir o tempo de execução no dispositivo.

Não utilizar apenas o relógio de CPU para estimar o tempo do kernel assíncrono.

Também registrar:

- Tempo de transferência Host-to-Device.
- Tempo de transferência Device-to-Host.
- Tempo de kernel.
- Tempo de sincronização.

Distinguir claramente tempo computacional e tempo total percebido pelo usuário.

## 8.3. Métricas de desempenho

Calcular:

### GFLOPS

\[
GFLOPS=\frac{2N^3}{T_{compute}\times10^9}
\]

### Speedup

\[
S=\frac{T_{referência}}{T_{configuração}}
\]

Utilizar como referência principal o melhor resultado CPU validado para a mesma dimensão, mantendo também as comparações com o nó GPU em CPU-only.

### Eficiência de duas GPUs

\[
E_2=\frac{S_2}{2}
\]

Onde S2 representa o speedup da configuração com duas GPUs em relação à configuração com uma GPU.

### Redução percentual de tempo

\[
R=\frac{T_{referência}-T_{teste}}{T_{referência}}\times100
\]

Apresentar média, desvio padrão, mediana, mínimo e máximo.

Não comparar resultados obtidos com dimensões diferentes ou configurações de precisão diferentes.

## 8.4. Controle experimental

Registrar:

- Data e horário.
- Nó de execução.
- CPU.
- Quantidade de threads.
- Memória RAM.
- Modelo e memória das GPUs.
- Versão do driver NVIDIA.
- Versão do CUDA Toolkit.
- Versão do cuBLAS.
- Versão do OpenBLAS.
- Versão do Spark.
- Versão do Java.
- Versão do compilador.
- Configurações do Slurm.
- Dimensão das matrizes.
- Número de partições Spark.
- Tamanho dos blocos.
- Quantidade de GPUs.
- Temperatura e utilização das GPUs, quando disponíveis.
- Utilização da CPU e memória.

Evitar sobreposição de experimentos e registrar condições que possam interferir nos resultados.

---

# 9. Interface da aplicação

Criar uma interface web moderna, intuitiva e responsiva.

A interface deverá funcionar como painel de controle do benchmark.

## 9.1. Painel principal

Apresentar:

- Nome do projeto.
- Estado do HPC.
- Estado do Slurm.
- Disponibilidade dos nós.
- Disponibilidade das GPUs.
- Versão do Spark.
- Ambiente Spack.
- Estado da aplicação.

## 9.2. Configuração experimental

Permitir:

- Escolher o cenário.
- Escolher a dimensão das matrizes.
- Definir precisão numérica.
- Definir quantidade de repetições.
- Definir quantidade de partições Spark.
- Definir tamanho do bloco.
- Definir número de threads CPU.
- Selecionar uma ou duas GPUs.
- Executar teste de correção.
- Submeter o benchmark.

A interface deverá impedir configurações incompatíveis.

## 9.3. Monitoramento

Exibir:

- Estado da execução.
- ID do job Slurm.
- Nó utilizado.
- Tempo decorrido.
- Progresso das tarefas Spark.
- Número de tarefas concluídas.
- Utilização da CPU.
- Utilização da GPU.
- Memória utilizada.
- Logs de execução.

## 9.4. Visualizações gráficas

Criar gráficos para:

1. Tempo total por cenário.
2. Tempo de processamento por cenário.
3. GFLOPS por dimensão.
4. Speedup relativo.
5. Comparação entre uma e duas GPUs.
6. Eficiência de paralelização.
7. Tempo de transferência versus tempo de processamento.
8. Tempo de inicialização Spark versus tempo computacional.
9. Escalabilidade conforme o tamanho das matrizes.

Os gráficos deverão permitir selecionar dimensões e cenários.

Não utilizar dados fictícios nos gráficos apresentados como resultados experimentais.

Enquanto não houver resultados reais, utilizar exemplos claramente identificados como dados demonstrativos ou apresentar gráficos vazios.

## 9.5. Histórico

Armazenar os resultados em formato estruturado.

Cada execução deverá receber um identificador único.

Permitir comparar execuções anteriores.

Permitir exportação em:

- CSV.
- JSON.
- HTML.
- PDF.

---

# 10. Organização do projeto

Criar o projeto em uma subpasta própria do workspace, sem modificar arquivos de outros projetos.

Estrutura sugerida:

```text
hpc-spark-matrix-benchmark/
│
├── README.md
├── LICENSE
├── .gitignore
├── CHANGELOG.md
│
├── docs/
│   ├── arquitetura.md
│   ├── infraestrutura-hpc.md
│   ├── instalacao-offline.md
│   ├── ambiente-spark.md
│   ├── metodologia-experimental.md
│   ├── metricas.md
│   ├── operacao-slurm.md
│   ├── resultados.md
│   ├── relatorio-consolidado.md
│   ├── artigo-cientifico.md
│   └── diagrams/
│       ├── arquitetura.mmd
│       ├── fluxo-execucao.mmd
│       ├── integracao-spark-cuda.mmd
│       └── pipeline-experimental.mmd
│
├── environment/
│   ├── spack.yaml
│   ├── spack.lock
│   ├── versions.md
│   └── offline/
│       └── SHA256SUMS
│
├── src/
│   ├── spark/
│   ├── cpu/
│   ├── gpu/
│   ├── common/
│   └── native-bridge/
│
├── app/
│   ├── frontend/
│   └── backend/
│
├── config/
│   ├── benchmark.yaml
│   ├── spark-defaults.conf
│   └── experiment-matrix.yaml
│
├── scripts/
│   ├── inspect_hpc.sh
│   ├── check_dependencies.sh
│   ├── prepare_offline.sh
│   ├── verify_offline.sh
│   ├── build.sh
│   ├── test_cpu.sh
│   ├── test_gpu.sh
│   ├── run_benchmark.sh
│   └── generate_reports.sh
│
├── slurm/
│   ├── cpu_benchmark.sbatch
│   ├── gpu_cpu_benchmark.sbatch
│   ├── gpu_1_benchmark.sbatch
│   ├── gpu_2_benchmark.sbatch
│   └── spark_benchmark.sbatch
│
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── numerical/
│   └── performance/
│
├── data/
│   ├── input/
│   ├── results/
│   └── reference/
│
├── reports/
│   ├── figures/
│   ├── tables/
│   ├── csv/
│   ├── pdf/
│   └── html/
│
└── results/
    ├── raw/
    ├── processed/
    └── consolidated/
```

Adaptar a estrutura caso exista justificativa técnica.

Não criar diretórios ou componentes desnecessários.

---

# 11. Diagramas obrigatórios

Utilizar Mermaid para representar a arquitetura e os fluxos.

Os diagramas deverão estar presentes nos documentos Markdown e ser renderizáveis.

## 11.1. Diagrama de arquitetura

Representar:

- Usuário.
- Interface web.
- Backend.
- Slurm.
- Spark.
- Nós CPU.
- Nó GPU.
- OpenBLAS.
- CUDA.
- cuBLAS.
- Armazenamento NFS.
- Banco ou arquivos de resultados.

## 11.2. Fluxo de execução

Representar:

1. Configuração do experimento.
2. Validação dos recursos.
3. Submissão ao Slurm.
4. Inicialização do Spark.
5. Particionamento das matrizes.
6. Execução dos blocos.
7. Consolidação.
8. Verificação numérica.
9. Coleta de métricas.
10. Geração dos resultados.

## 11.3. Integração Spark/CUDA

Representar o fluxo de dados desde o executor Spark até a execução cuBLAS.

Demonstrar claramente onde ocorrem:

- Alocação de memória.
- Transferência Host-to-Device.
- Execução CUDA.
- Sincronização.
- Transferência Device-to-Host.
- Retorno do resultado ao Spark.

## 11.4. Fluxo de duas GPUs

Representar a distribuição do trabalho entre GPU 0 e GPU 1.

Mostrar como os blocos são divididos e como os resultados parciais são consolidados.

---

# 12. Relatório técnico consolidado

Criar `docs/relatorio-consolidado.md`.

O relatório deverá ser elaborado somente após a realização dos experimentos.

Estrutura obrigatória:

1. Capa.
2. Resumo executivo.
3. Objetivos.
4. Caracterização da infraestrutura HPC.
5. Caracterização dos nós CPU.
6. Caracterização do nó GPU.
7. Arquitetura do software.
8. Ambiente Apache Spark.
9. Metodologia.
10. Configurações experimentais.
11. Resultados.
12. Tabelas comparativas.
13. Gráficos de desempenho.
14. Análise do speedup.
15. Análise da eficiência das duas GPUs.
16. Análise dos custos de transferência.
17. Análise dos custos do Spark.
18. Identificação de gargalos.
19. Limitações.
20. Conclusões.
21. Referências.
22. Apêndice com configurações e comandos.

O relatório deverá incluir:

- Resultados brutos.
- Resultados consolidados.
- Estatísticas.
- Gráficos.
- Diagramas.
- Configurações utilizadas.
- Identificação dos jobs Slurm.
- Informações sobre reprodutibilidade.

As tabelas deverão apresentar os resultados dos cinco cenários experimentais.

Não preencher valores desconhecidos com estimativas.

---

# 13. Artigo científico

Criar `docs/artigo-cientifico.md`.

Produzir um artigo científico completo, com linguagem acadêmica, rigor metodológico e apresentação visual adequada.

Título sugerido:

**Avaliação de Desempenho da Multiplicação Densa de Matrizes em Ambiente HPC utilizando Apache Spark, OpenBLAS e GPUs NVIDIA A2**

## 13.1. Estrutura científica

### Título

Apresentar título em português e uma versão em inglês.

### Resumo

Apresentar:

- Contextualização.
- Objetivo.
- Metodologia.
- Infraestrutura.
- Tecnologias.
- Principais resultados.
- Conclusão.

### Palavras-chave

Incluir:

- Computação de Alto Desempenho.
- Apache Spark.
- CUDA.
- Multiplicação de Matrizes.
- Computação Paralela.
- GPU.
- Escalabilidade.

### Abstract

Produzir versão em inglês do resumo.

### 1. Introdução

Discutir a importância da computação de alto desempenho, da computação distribuída e dos aceleradores GPU.

### 2. Fundamentação teórica

Abordar:

- Multiplicação densa de matrizes.
- Complexidade computacional.
- Paralelismo de dados.
- Apache Spark.
- OpenBLAS.
- CUDA.
- cuBLAS.
- Computação heterogênea.
- Escalabilidade.

### 3. Infraestrutura experimental

Descrever o cluster e os recursos utilizados.

Incluir diagrama de arquitetura.

### 4. Metodologia

Descrever:

- Implementação.
- Particionamento.
- Backends.
- Cenários.
- Dimensões.
- Repetições.
- Métricas.
- Validação numérica.

### 5. Resultados

Apresentar tabelas e gráficos reais.

### 6. Discussão

Comparar:

- CPU versus GPU.
- Uma GPU versus duas GPUs.
- CPU do nó GPU versus GPUs.
- Impacto do Spark.
- Escalabilidade.
- Transferências.
- Limitações.

### 7. Ameaças à validade

Discutir limitações experimentais e fatores que possam influenciar os resultados.

### 8. Conclusão

Apresentar conclusões fundamentadas nos dados.

### 9. Trabalhos futuros

Apresentar possibilidades de ampliação da pesquisa.

### Referências

Utilizar referências técnicas e científicas verificáveis.

Não inventar DOI, autores, títulos ou publicações.

Adotar estilo de citação IEEE, de maneira consistente.

## 13.2. Ilustrações científicas obrigatórias

O artigo deverá ser visualmente bem ilustrado.

Produzir, no mínimo:

1. Diagrama da arquitetura HPC.
2. Diagrama de integração Spark/CUDA.
3. Diagrama do fluxo de execução.
4. Ilustração do particionamento das matrizes.
5. Ilustração da distribuição dos blocos entre duas GPUs.
6. Gráfico de tempo por cenário.
7. Gráfico de GFLOPS.
8. Gráfico de speedup.
9. Gráfico de escalabilidade.
10. Gráfico de transferência versus computação.

Os diagramas poderão utilizar Mermaid.

Os gráficos deverão ser gerados a partir dos dados experimentais reais, utilizando Python e Matplotlib.

Cada ilustração deverá conter:

- Número.
- Título.
- Legenda.
- Explicação.
- Fonte dos dados, quando aplicável.

Gerar os arquivos gráficos em `reports/figures/`.

O artigo deverá referenciar as figuras no texto.

Quando ainda não houver dados experimentais, criar a estrutura e deixar explícito que os resultados estão pendentes. Não produzir gráficos com valores fictícios apresentados como resultados científicos.

---

# 14. Automação da geração de relatórios

Criar uma rotina que:

1. Leia os resultados brutos.
2. Valide a integridade dos dados.
3. Consolide as repetições.
4. Calcule estatísticas.
5. Gere tabelas.
6. Gere gráficos.
7. Atualize o relatório consolidado.
8. Atualize o artigo científico.
9. Gere uma versão HTML.
10. Gere uma versão PDF.

Os resultados brutos nunca deverão ser sobrescritos pela rotina de consolidação.

Registrar a versão do código utilizada para produzir cada relatório.

Os documentos deverão indicar se os experimentos estão:

- Não iniciados.
- Em andamento.
- Parcialmente concluídos.
- Concluídos.

---

# 15. Testes e critérios de aceitação

A aplicação somente poderá ser considerada concluída quando atender aos critérios abaixo.

## 15.1. Infraestrutura

- [ ] Topologia HPC identificada.
- [ ] Slurm validado.
- [ ] Spack identificado.
- [ ] Ambiente `HPC-IA` validado.
- [ ] GPUs identificadas.
- [ ] CUDA validado.
- [ ] Ambiente Spark operacional.
- [ ] Execução offline validada.

## 15.2. Implementação

- [ ] Multiplicação CPU funcional.
- [ ] Multiplicação GPU funcional.
- [ ] Integração Spark funcional.
- [ ] Integração Spark/CUDA funcional.
- [ ] Execução com uma GPU.
- [ ] Execução com duas GPUs.
- [ ] Execução em CPU do nó GPU.
- [ ] Execução nos dois nós CPU.

## 15.3. Correção

- [ ] Testes numéricos aprovados.
- [ ] Comparação com referência independente.
- [ ] Resultados reproduzíveis.
- [ ] Tratamento de erros implementado.

## 15.4. Benchmark

- [ ] Cinco cenários executados.
- [ ] Repetições realizadas.
- [ ] Tempos registrados.
- [ ] GFLOPS calculados.
- [ ] Speedup calculado.
- [ ] Eficiência de duas GPUs calculada.
- [ ] Impacto de transferência avaliado.
- [ ] Impacto do Spark avaliado.

## 15.5. Documentação científica

- [ ] Relatório consolidado gerado.
- [ ] Artigo científico gerado.
- [ ] Tabelas comparativas geradas.
- [ ] Gráficos reais gerados.
- [ ] Diagramas incluídos.
- [ ] Referências verificadas.
- [ ] Resultados reproduzíveis documentados.

---

# 16. Estratégia de desenvolvimento agêntico

A implementação deverá ser conduzida de maneira incremental, com etapas aprovadas pelo responsável pelo projeto.

Não implementar tudo simultaneamente.

Organizar o trabalho nos seguintes perfis:

## Agente 1 — Arquiteto HPC

Responsabilidades:

- Analisar infraestrutura.
- Avaliar topologia.
- Definir arquitetura.
- Avaliar integração Slurm/Spark.
- Identificar riscos.
- Produzir documentação arquitetural.

## Agente 2 — Especialista Spack e dependências

Responsabilidades:

- Inspecionar ambiente `HPC-IA`.
- Identificar dependências.
- Verificar compatibilidade.
- Preparar instalação offline.
- Documentar versões e checksums.

## Agente 3 — Especialista Apache Spark

Responsabilidades:

- Preparar ambiente Spark.
- Integrar Spark ao Slurm.
- Configurar executores.
- Implementar particionamento.
- Gerenciar tarefas.
- Consolidar resultados.

## Agente 4 — Especialista C++/OpenBLAS

Responsabilidades:

- Implementar multiplicação CPU.
- Otimizar o processamento.
- Controlar threads.
- Criar testes numéricos.
- Coletar métricas.

## Agente 5 — Especialista CUDA/cuBLAS

Responsabilidades:

- Implementar backend GPU.
- Gerenciar memória.
- Implementar operações matriciais.
- Integrar CUDA ao Spark.
- Implementar execução com uma e duas GPUs.
- Medir transferências e processamento.

## Agente 6 — Especialista Slurm

Responsabilidades:

- Criar scripts de submissão.
- Configurar alocações.
- Controlar recursos.
- Registrar jobs.
- Automatizar os experimentos.
- Garantir execução sem interferência entre cenários.

## Agente 7 — Desenvolvedor da interface

Responsabilidades:

- Criar interface web.
- Implementar configuração.
- Implementar monitoramento.
- Criar visualizações.
- Implementar exportação.

## Agente 8 — Especialista em testes e validação

Responsabilidades:

- Testar os backends.
- Validar resultados.
- Identificar inconsistências.
- Verificar reprodutibilidade.
- Auditar os resultados experimentais.

## Agente 9 — Pesquisador científico

Responsabilidades:

- Consolidar dados.
- Gerar gráficos.
- Elaborar relatório.
- Produzir artigo científico.
- Garantir coerência entre resultados e conclusões.

## Agente 10 — Gerente do projeto

Responsabilidades:

- Coordenar os agentes.
- Controlar dependências entre etapas.
- Evitar modificações conflitantes.
- Revisar entregas.
- Atualizar `handoff.md`.
- Atualizar `tasks.md`.
- Solicitar aprovação antes de etapas críticas.

Todos os agentes deverão respeitar as restrições de infraestrutura e trabalhar somente nos arquivos necessários à tarefa.

---

# 17. Etapas obrigatórias de execução

## Fase 1 — Diagnóstico

Antes de qualquer implementação:

1. Inspecionar os nós.
2. Verificar versões.
3. Identificar CPUs e GPUs.
4. Inspecionar o Slurm.
5. Inspecionar o Spack.
6. Verificar o ambiente `HPC-IA`.
7. Verificar a disponibilidade de Spark.
8. Verificar as restrições offline.
9. Identificar os diretórios compartilhados.

Entregar:

- `docs/infraestrutura-hpc.md`.
- `docs/diagnostico.md`.
- `docs/arquitetura.md`.

**Interromper e solicitar aprovação.**

## Fase 2 — Planejamento de dependências

1. Mapear dependências.
2. Definir versões compatíveis.
3. Definir estratégia offline.
4. Validar CUDA e cuBLAS.
5. Definir integração Spark/CUDA.

Entregar plano de instalação.

**Solicitar aprovação antes de instalar ou modificar ambientes.**

## Fase 3 — Implementação CPU

1. Criar backend OpenBLAS.
2. Implementar testes.
3. Validar nos dois nós CPU.
4. Validar CPU do nó GPU.
5. Coletar métricas.

**Solicitar aprovação.**

## Fase 4 — Implementação GPU

1. Criar backend CUDA/cuBLAS.
2. Validar uma GPU.
3. Implementar distribuição entre duas GPUs.
4. Validar resultados.
5. Coletar métricas.

**Solicitar aprovação.**

## Fase 5 — Integração Spark

1. Configurar Spark.
2. Integrar Slurm.
3. Implementar particionamento.
4. Integrar backend CPU.
5. Integrar backend GPU.
6. Validar execução com duas GPUs.

**Solicitar aprovação.**

## Fase 6 — Interface

1. Implementar painel.
2. Implementar submissão.
3. Implementar monitoramento.
4. Implementar histórico.
5. Implementar gráficos.

**Solicitar aprovação.**

## Fase 7 — Experimentos

1. Executar os cenários.
2. Repetir os experimentos.
3. Validar dados.
4. Consolidar resultados.
5. Identificar gargalos.

**Solicitar aprovação para a geração dos documentos científicos finais.**

## Fase 8 — Publicação dos resultados

1. Gerar relatório consolidado.
2. Gerar artigo científico.
3. Gerar gráficos.
4. Gerar PDF e HTML.
5. Revisar resultados.
6. Verificar referências.
7. Documentar limitações.

---

# 18. Controle de qualidade e integridade

Criar os seguintes arquivos de controle:

- `tasks.md`: tarefas e estado.
- `handoff.md`: passagem de contexto entre agentes.
- `decisions.md`: decisões arquiteturais.
- `risks.md`: riscos técnicos.
- `experiment-log.md`: registro dos experimentos.
- `.gitignore`: exclusão de arquivos temporários, binários e dados volumosos.

Antes de cada alteração significativa:

1. Consultar as tarefas ativas.
2. Ler somente os documentos relevantes.
3. Verificar o estado do Git.
4. Inspecionar o diff.
5. Evitar alterações fora do escopo.
6. Atualizar a documentação.

Não executar varreduras indiscriminadas no workspace.

Não sobrescrever dados experimentais.

Não apagar resultados anteriores.

Não afirmar que uma etapa foi concluída sem evidência de execução.

---

# 19. Requisitos finais de entrega

A entrega final deverá conter:

1. Código-fonte completo.
2. Ambiente Spark documentado e funcional.
3. Backends CPU e GPU.
4. Integração Slurm.
5. Instalação offline documentada.
6. Interface web.
7. Scripts de benchmark.
8. Testes automatizados.
9. Dados brutos.
10. Dados consolidados.
11. Relatório técnico em Markdown.
12. Relatório técnico em PDF.
13. Artigo científico em Markdown.
14. Artigo científico em PDF.
15. Figuras em PNG ou SVG.
16. Diagramas Mermaid.
17. Instruções para reprodução integral dos experimentos.

## Critério científico fundamental

O artigo e o relatório deverão distinguir claramente:

- Resultados de execução nativa.
- Resultados de execução utilizando Spark.
- Resultados de CPU.
- Resultados de GPU.
- Resultados com uma GPU.
- Resultados com duas GPUs.

Não atribuir ao Spark um ganho que decorra exclusivamente do backend cuBLAS.

Não atribuir à GPU um ganho que decorra de diferenças de configuração experimental.

Apresentar os custos de comunicação, inicialização e transferência separadamente.

A conclusão deverá responder objetivamente se a utilização de uma e duas GPUs trouxe benefícios reais para cada dimensão de matriz avaliada.

---

# 20. Primeira ação solicitada ao agente

**Não comece programando a aplicação.**

Comece pela Fase 1: diagnóstico da infraestrutura.

Produza um diagnóstico técnico que contenha:

1. Topologia identificada.
2. Recursos disponíveis em cada nó.
3. Estado do Slurm.
4. Estado do Spack.
5. Pacotes disponíveis no ambiente `HPC-IA`.
6. Disponibilidade de Java.
7. Disponibilidade do Apache Spark.
8. Disponibilidade do CUDA Toolkit.
9. Disponibilidade do cuBLAS.
10. Disponibilidade do OpenBLAS.
11. Identificação das duas GPUs NVIDIA A2.
12. Verificação do acesso à Internet no nó GPU.
13. Avaliação da estratégia de instalação offline.
14. Proposta de integração Spark/CUDA.
15. Plano de implementação por etapas.

Para cada informação, identificar se foi:

- Confirmada por comando.
- Encontrada em arquivo de configuração.
- Inferida.
- Ainda não verificada.

Apresentar os comandos utilizados e seus resultados relevantes.

Não modificar a infraestrutura nesta fase.

Ao terminar, apresentar o diagnóstico, atualizar `tasks.md`, `handoff.md` e `decisions.md` e aguardar minha autorização para prosseguir.