#!/usr/bin/env python3
"""Generate LaTeX tables, copy figures and data for the LaTeX article.

Reads results/consolidated/consolidated.json (produced by
scripts/generate_reports.py). Never modifies results/raw.
Usage: python3 article/scripts/generate_article_assets.py
"""
import glob
import json
import os
import shutil
import statistics

ART = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJ = os.path.dirname(ART)
CONS = os.path.join(PROJ, "results", "consolidated", "consolidated.json")
RAW = os.path.join(PROJ, "results", "raw")
FIGS = os.path.join(PROJ, "reports", "figures")
MERMAID = os.path.join(PROJ, "docs", "diagrams")

TAB = os.path.join(ART, "tables")
FIG = os.path.join(ART, "figures")
DATA = os.path.join(ART, "data")
os.makedirs(TAB, exist_ok=True)
os.makedirs(os.path.join(FIG, "mermaid"), exist_ok=True)
os.makedirs(DATA, exist_ok=True)

ORDERED = ["E1", "E2", "E3", "E4", "E5", "E6"]
NODE_SHORT = {
    "E1": "bartolomeu-dias", "E2": "vasco-da-gama", "E3": "pedro-alvares-cabral",
    "E4": "pedro-alvares-cabral", "E5": "pedro-alvares-cabral",
    "E6": "2 n\\'os CPU",

}
BACKEND_SHORT = {
    "E1": "OpenBLAS", "E2": "OpenBLAS", "E3": "OpenBLAS",
    "E4": "cuBLAS", "E5": "cuBLAS", "E6": "OpenBLAS*",
}


def tex_esc(s):
    out = str(s)
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#")):
        out = out.replace(a, b)
    return out


def fmt(v, nd=4):
    if v is None:
        return "--"
    if isinstance(v, float):
        if v != 0 and (abs(v) < 1e-3 or abs(v) >= 1e5):
            return f"{v:.3e}"
        return f"{v:.{nd}f}"
    return str(v)


def load():
    with open(CONS) as fh:
        d = json.load(fh)
    spark = {}
    for k, v in d.get("spark", {}).items():
        spark[(v["scenario"], v["n"])] = v
    native = {}
    for k, v in d.get("native", {}).items():
        native[(v.get("n"), v.get("backend"))] = v  # overwritten below properly
    native = {}
    for name, v in d.get("native", {}).items():
        # name like E1_n1024_cpu
        parts = name.split("_")
        scen, n, backend = parts[0], int(parts[1][1:]), parts[2]
        native[(scen, n, backend)] = v
    return spark, native


def write_table(name, content):
    # Evita overfull hbox: limita a largura da tabular a largura da linha.
    if "\\begin{tabular}" in content:
        content = content.replace("\\begin{tabular}", "\\resizebox{\\linewidth}{!}{%\n\\begin{tabular}", 1)
        content = content.replace("\\end{tabular}", "\\end{tabular}}", 1)
    with open(os.path.join(TAB, name), "w") as fh:
        fh.write(content)
    print("wrote tables/" + name)


def main():
    spark, native = load()
    dims = sorted({n for (_, n) in spark})
    if not dims:
        raise SystemExit("sem dados em results/consolidated/consolidated.json")

    # ---- table: main results ----
    rows = []
    for n in dims:
        for s in ORDERED:
            d = spark.get((s, n))
            if not d:
                continue
            v = d.get("validation") or {}
            rows.append(
                f"{n} & {s} & {NODE_SHORT[s]} & {BACKEND_SHORT[s]} & {d['gpus']} & "
                f"{fmt(d['job']['median'], 4)} & {fmt(d['job']['std'], 4)} & "
                f"{fmt(d['gflops_median'], 2)} & {fmt(d['spark_init'], 2)} & "
                f"{fmt(v.get('frob_rel'), 2)} \\\\"
            )
    write_table("table_main.tex", "\\begin{table}[htbp]\n\\centering\n"
                "\\caption{Tempo de parede do job Spark (mediana e desvio padr\\~ao amostral das "
                "repeti\\c{c}\\~oes), desempenho efetivo, inicializa\\c{c}\\~ao do Spark e erro de "
                "Frobenius relativo da valida\\c{c}\\~ao num\\'erica. Fonte: resultados reais coletados "
                "no cluster (\\texttt{results/raw}).}\n\\label{tab:main}\n\\footnotesize\n"
                "\\setlength{\\tabcolsep}{3.5pt}\n"
                "\\begin{tabular}{@{}rllrcrrrrr@{}}\n\\toprule\n"
                "$N$ & Cen. & N\\'o & Backend & GPUs & $T_{\\mathrm{job}}$ (s) & DP (s) & "
                "GFLOPS & Inic. (s) & $\\varepsilon_F$ \\\\\n\\midrule\n"
                + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    # ---- table: GPU breakdown ----
    grows = []
    for n in dims:
        for s in ("E4", "E5"):
            d = spark.get((s, n))
            if not d:
                continue
            grows.append(
                f"{n} & {s} & {fmt(d['h2d_median'], 4)} & {fmt(d['kernel_median'], 4)} & "
                f"{fmt(d['d2h_median'], 4)} & {fmt(d['transfer_median'], 4)} & "
                f"{fmt(d['gflops_kernel'], 1) if d.get('gflops_kernel') else '--'} & "
                f"{fmt(d['gflops_median'], 1)} \\\\"
            )
    if not grows:
        grows.append("\\multicolumn{8}{c}{Sem dados GPU coletados.}")
    write_table("table_gpu.tex", "\\begin{table}[htbp]\n\\centering\n"
                "\\caption{Custos de transfer\\^encia e processamento nas GPUs (medianas das "
                "repeti\\c{c}\\~oes; tempos acumulados dos blocos com eventos CUDA). Fonte: "
                "resultados reais (\\texttt{results/raw}).}\n\\label{tab:gpu}\n\\small\n"
                "\\begin{tabular}{@{}rllrrrrr@{}}\n\\toprule\n"
                "$N$ & Cen. & H2D (s) & Kernel (s) & D2H (s) & Transf. (s) & "
                "GFLOPS kernel & GFLOPS job \\\\\n\\midrule\n"
                + "\n".join(grows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    # ---- table: speedup ----
    best = {}
    for n in dims:
        c = [(spark[(s, n)]["job_median"], s) for s in ("E1", "E2", "E3") if (s, n) in spark]
        if c:
            best[n] = min(c)
    srows = []
    for n in dims:
        for s in ORDERED:
            d = spark.get((s, n))
            if not d:
                continue
            sp = (best[n][0] / d["job_median"]) if n in best else None
            red = (1 - d["job_median"] / best[n][0]) * 100 if n in best else None
            srows.append(f"{n} & {s} & {fmt(sp, 2)} & {fmt(red, 1) + ('' if red is None else '\\%')} \\\\")
    write_table("table_speedup.tex", "\\begin{table}[htbp]\n\\centering\n"
                "\\caption{Speedup e redu\\c{c}\\~ao percentual de tempo em rela\\c{c}\\~ao ao melhor "
                "cen\\'ario CPU validado para a mesma dimens\\~ao. Fonte: resultados reais.}\n"
                "\\label{tab:speedup}\n\\small\n"
                "\\begin{tabular}{@{}rlll@{}}\n\\toprule\n"
                "$N$ & Cen. & Speedup & Redu\\c{c}\\~ao de tempo \\\\\n\\midrule\n"
                + "\n".join(srows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    # ---- table: 1 vs 2 GPUs ----
    rows2 = []
    for n in dims:
        a, b = spark.get(("E4", n)), spark.get(("E5", n))
        if a and b:
            s2 = a["job_median"] / b["job_median"]
            s2k = (a["kernel_median"] / b["kernel_median"]) if b["kernel_median"] > 0 else None
            rows2.append(f"{n} & {fmt(a['job_median'], 4)} & {fmt(b['job_median'], 4)} & "
                         f"{fmt(s2, 2)} & {fmt(100 * s2 / 2, 1)}\\% & {fmt(s2k, 2)} \\\\")
    if not rows2:
        rows2.append("\\multicolumn{6}{l}{E5 (duas GPUs) pendente no momento da gera\\c{c}\\~ao: "
                     "a segunda GPU permanecia alocada a outro usu\\'ario.}"
                     " \\\\")
    write_table("table_2gpu.tex", "\\begin{table}[htbp]\n\\centering\n"
                "\\caption{Compara\\c{c}\\~ao entre uma GPU (E4) e duas GPUs (E5): speedup "
                "$S_2 = T_{E4}/T_{E5}$ e efici\\^encia $E_2 = S_2/2$. Fonte: resultados reais.}\n"
                "\\label{tab:2gpu}\n\\small\n"
                "\\begin{tabular}{@{}lrrrrr@{}}\n\\toprule\n"
                "$N$ & $T_{E4}$ (s) & $T_{E5}$ (s) & $S_2$ & $E_2$ & $S_2$ kernel \\\\\n\\midrule\n"
                + "\n".join(rows2) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    # ---- table: native vs Spark ----
    nrows = []
    for n in dims:
        row = [str(n)]
        for s in ("E1", "E2", "E3"):
            d = spark.get((s, n))
            nat = native.get((s, n, "cpu"))
            sp_t = d["job_median"] if d else None
            nat_t = (2 * n ** 3 / 1e9) / nat["gflops_median"] if nat else None
            row.append(f"{fmt(sp_t, 4)} / {fmt(nat_t, 4)}")
        nrows.append(" & ".join(row) + " \\\\")
    write_table("table_native.tex", "\\begin{table}[htbp]\n\\centering\n"
                "\\caption{Tempo de execu\\c{c}\\~ao Spark versus implementa\\c{c}\\~ao nativa "
                "(OpenBLAS, 16 threads) nos mesmos n\\'os CPU. Fonte: resultados reais.}\n"
                "\\label{tab:native}\n\\small\n"
                "\\begin{tabular}{@{}lccc@{}}\n\\toprule\n"
                "$N$ & E1 Spark / nativo (s) & E2 Spark / nativo (s) & E3 Spark / nativo (s) \\\\\n"
                "\\midrule\n" + "\n".join(nrows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    # ---- copy figures and mermaid sources ----
    for f in sorted(glob.glob(os.path.join(FIGS, "*.png"))):
        shutil.copy2(f, os.path.join(FIG, os.path.basename(f)))
    for f in sorted(glob.glob(os.path.join(MERMAID, "*.mmd"))):
        shutil.copy2(f, os.path.join(FIG, "mermaid", os.path.basename(f)))
    # ---- copy consolidated data ----
    shutil.copy2(CONS, os.path.join(DATA, "consolidated.json"))
    csv_src = os.path.join(PROJ, "results", "consolidated", "summary.csv")
    if os.path.isfile(csv_src):
        shutil.copy2(csv_src, os.path.join(DATA, "summary.csv"))
    print("ASSETS_OK")


if __name__ == "__main__":
    main()
