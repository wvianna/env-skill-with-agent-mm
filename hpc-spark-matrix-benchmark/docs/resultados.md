# Resultados

Os resultados consolidados são gerados por `scripts/generate_reports.py` a partir de
`results/raw/*.json` (nunca sobrescritos).

- Tabelas: `results/consolidated/summary.csv`, `results/consolidated/consolidated.json`
- Relatório: `docs/relatorio-consolidado.md` (HTML/PDF em `reports/`)
- Artigo: `docs/artigo-cientifico.md` (HTML/PDF em `reports/`)
- Figuras: `reports/figures/fig01..fig10*.png`

Sumários rápidos: `python3 scripts/summarize.py`.
