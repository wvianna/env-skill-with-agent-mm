# Avaliação de Desempenho da Multiplicação Densa de Matrizes em Ambiente HPC utilizando Apache Spark, OpenBLAS e GPUs NVIDIA A2

## Autores
- Equipe do projeto `hpc-spark-matrix-benchmark`
- Cluster HPC institucional (Slurm/Spack)

## Objetivo
Avaliar experimentalmente a multiplicação densa de matrizes FP32 (C = A×B) em
ambiente HPC com Apache Spark 3.5.1, OpenBLAS 0.3.26 e CUDA 12.4.1/cuBLAS em
GPUs NVIDIA A2, separando tempo computacional, transferências, inicialização e
orquestração.

## Estrutura do projeto
```text
main.tex              # preâmbulo e entrada das seções
references.bib        # referências bibliográficas (BibTeX, estilo numérico)
sections/             # abstract, introduction, literature, infrastructure,
                      # methodology, results, discussion, validity, conclusion, future
figures/              # gráficos PNG reais (copiados de reports/figures)
figures/tikz/         # diagramas TikZ (alternativa aos Mermaid)
figures/mermaid/      # fontes .mmd copiados de docs/diagrams
tables/               # tabelas LaTeX geradas a partir dos dados consolidados
data/                 # consolidated.json e summary.csv copiados
scripts/              # generate_article_assets.py
artigo-cientifico.pdf # PDF final compilado (mantido versionado no git)
build/                # saída temporária do latexmk
```

## Requisitos e dependências
- TeX Live com `latexmk`, `pdflatex`, `bibtex` (disponível: TeX Live do sistema).
- Pacotes usados: `amsmath`, `amssymb`, `graphicx`, `booktabs`, `array`, `float`,
  `caption`, `hyperref`, `tikz` (`positioning`, `arrows`, `shapes.geometric`,
  `fit`), `lmodern`, `microtype`, `babel` (português).
- Sem `mmdc` no ambiente: os diagramas Mermaid ficam em `figures/mermaid/*.mmd`
  e as figuras conceituais foram implementadas em TikZ (`figures/tikz/*.tex`).
- Sem `pgfplots` no TeX Live local: os gráficos quantitativos usam PNGs gerados
  por Matplotlib a partir dos dados reais (`reports/figures/`).

## Como compilar
```bash
# 1) Atualizar tabelas/figuras/dados a partir dos resultados consolidados
python3 scripts/generate_article_assets.py

# 2) LaTeX (pdflatex + bibtex + pdflatex x2)
latexmk -pdf -interaction=nonstopmode -outdir=build main.tex
cp build/main.pdf artigo-cientifico.pdf
```

O PDF final versionado é `artigo-cientifico.pdf`.
