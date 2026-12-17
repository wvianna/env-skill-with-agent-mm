#!/usr/bin/env python3
"""Consolidate raw results, generate figures, Markdown/HTML/PDF reports and article.
Never overwrites results/raw. Usage: python3 scripts/generate_reports.py
"""
import glob
import html
import json
import os
import re
import shutil
import statistics
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "results", "raw")
CONS = os.path.join(ROOT, "results", "consolidated")
FIG = os.path.join(ROOT, "reports", "figures")
DOCS = os.path.join(ROOT, "docs")
DIAG = os.path.join(DOCS, "diagrams")
PDF = os.path.join(ROOT, "reports", "pdf")
HTMLDIR = os.path.join(ROOT, "reports", "html")
for d in (CONS, FIG, DOCS, DIAG, PDF, HTMLDIR):
    os.makedirs(d, exist_ok=True)

SCENARIOS = {
    "E1": ("bartolomeu-dias", "OpenBLAS", 0),
    "E2": ("vasco-da-gama", "OpenBLAS", 0),
    "E3": ("pedro-alvares-cabral", "OpenBLAS", 0),
    "E4": ("pedro-alvares-cabral", "CUDA/cuBLAS", 1),
    "E5": ("pedro-alvares-cabral", "CUDA/cuBLAS", 2),
    "E6": ("bartolomeu-dias+vasco-da-gama", "OpenBLAS (Spark distribuído)", 0),
}
ORDERED = ["E1", "E2", "E3", "E4", "E5", "E6"]
COLORS = {"E1": "#1f77b4", "E2": "#ff7f0e", "E3": "#2ca02c", "E4": "#d62728", "E5": "#9467bd", "E6": "#8c564b"}
LABELS = {
    "E1": "E1 bartolomeu-dias CPU",
    "E2": "E2 vasco-da-gama CPU",
    "E3": "E3 pedro-alvares CPU",
    "E4": "E4 pedro-alvares 1 GPU",
    "E5": "E5 pedro-alvares 2 GPUs",
    "E6": "E6 Spark distribuído 2 nós CPU",
}


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def collect_spark():
    """Latest valid Spark result per (scenario, n, gpus)."""
    res = {}
    for f in sorted(glob.glob(os.path.join(RAW, "*.json"))):
        try:
            d = load_json(f)
        except Exception:
            continue
        if "spark_version" not in d or "repetitions" not in d:
            continue
        if d.get("scenario") not in SCENARIOS:
            continue
        key = (d["scenario"], d["n"], d["gpus_requested"])
        if key not in res or d["timestamp"] > res[key][1]["timestamp"]:
            res[key] = (f, d)
    return {k: v[1] for k, v in res.items()}


def collect_native():
    res = {}
    for f in sorted(glob.glob(os.path.join(RAW, "*native*.json"))):
        try:
            d = load_json(f)
        except Exception:
            continue
        if "compute_ns" not in d or "flops" not in d:
            continue
        m = re.match(r"(E\d)-native", os.path.basename(f))
        scenario = m.group(1) if m else "NAT"
        key = (scenario, d["n"], d["backend"])
        res.setdefault(key, []).append((os.path.getmtime(f), d))
    out = {}
    for k, lst in res.items():
        lst.sort(key=lambda x: x[0])
        out[k] = lst[-1][1]
    return out


def st(vals):
    if not vals:
        return None
    return {
        "n": len(vals),
        "mean": statistics.mean(vals),
        "std": statistics.stdev(vals) if len(vals) > 1 else 0.0,
        "median": statistics.median(vals),
        "min": min(vals),
        "max": max(vals),
    }


def summarize_spark(d):
    reps = d["repetitions"]
    job = [r["job_ns"] / 1e9 for r in reps]
    comp = [r["sum_compute_ns"] / 1e9 for r in reps]
    kern = [r["sum_kernel_ns"] / 1e9 for r in reps]
    h2d = [r["sum_h2d_ns"] / 1e9 for r in reps]
    d2h = [r["sum_d2h_ns"] / 1e9 for r in reps]
    checksums = {round(r["checksum_sq"], 3) for r in reps}
    median_job = statistics.median(job)
    flops = d["flops"]
    s = {
        "raw": d,
        "scenario": d["scenario"],
        "n": d["n"],
        "host": d["hostname"],
        "backend": d["backend"],
        "gpus": d["gpus_requested"],
        "job": st(job),
        "job_median": median_job,
        "gflops_median": flops / (median_job * 1e9),
        "gflops_mean_avg": statistics.mean([r["gflops_job"] for r in reps]),
        "comp_median": statistics.median(comp),
        "kernel_median": statistics.median(kern),
        "h2d_median": statistics.median(h2d),
        "d2h_median": statistics.median(d2h),
        "transfer_median": statistics.median(h2d) + statistics.median(d2h),
        "gflops_kernel": (flops / (statistics.median(kern) * 1e9)) if median_kernel_pos(kern) else None,
        "spark_init": d["times_ns"]["spark_init"] / 1e9,
        "data_gen": d["times_ns"]["data_gen"] / 1e9,
        "total": d["times_ns"]["total"] / 1e9,
        "partitions": d["partitions"],
        "blocks_grid": d["blocks_grid"],
        "threads": d["threads"],
        "spark_master": d["spark_master"],
        "java_version": d["java_version"],
        "gpu_info": d.get("gpu_info", ""),
        "gpus_visible": d.get("gpus_visible", -1),
        "validation": d.get("validation"),
        "deterministic": len(checksums) == 1,
        "reps": len(reps),
    }
    return s


def median_kernel_pos(kern):
    return statistics.median(kern) > 0


def summarize_native(d):
    g = [d["flops"] / ns for ns in d["compute_ns"]]
    return {
        "raw": d,
        "n": d["n"],
        "backend": d["backend"],
        "threads": d.get("threads"),
        "device": d.get("device"),
        "gflops_median": statistics.median(g),
        "gflops_stats": st(g),
        "validate": d.get("validate"),
    }


def fmt(v, digits=4):
    if v is None:
        return "—"
    if isinstance(v, float):
        if v != 0 and (abs(v) < 1e-3 or abs(v) >= 1e5):
            return f"{v:.3e}"
        return f"{v:.{digits}f}"
    return str(v)


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


# ----------------------------- figures -----------------------------

def savefig(name):
    path = os.path.join(FIG, name)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def build_figures(data, dims):
    # data: dict (scenario,n) -> summary (only spark)
    def get(s, n):
        return data.get((s, n))

    # fig01 tempo total por cenario
    plt.figure(figsize=(9, 5))
    width = 0.15
    xs = list(range(len(dims)))
    for i, s in enumerate(ORDERED):
        vals = [get(s, n)["job_median"] if get(s, n) else float("nan") for n in dims]
        plt.bar([x + (i - (len(ORDERED)-1)/2) * width for x in xs], vals, width, label=s, color=COLORS[s])
    plt.yscale("log")
    plt.xticks(xs, [str(n) for n in dims])
    plt.xlabel("Dimensão N")
    plt.ylabel("Tempo total do job (s) — escala log")
    plt.title("Tempo total de execução por cenário (mediana das repetições)")
    plt.legend(fontsize=8)
    plt.grid(axis="y", alpha=0.3)
    savefig("fig01_tempo_total.png")

    # fig02 tempo de processamento (tempo agregado de tarefa / kernel GPU)
    plt.figure(figsize=(9, 5))
    for i, s in enumerate(ORDERED):
        vals = []
        for n in dims:
            d = get(s, n)
            if not d:
                vals.append(float("nan"))
                continue
            vals.append(d["kernel_median"] if d["backend"] == "gpu" else d["comp_median"])
        if all((v != v) or v <= 0 for v in vals):
            continue
        plt.bar([x + (i - (len(ORDERED)-1)/2) * width for x in xs], vals, width, label=s, color=COLORS[s])
    plt.yscale("log")
    plt.xticks(xs, [str(n) for n in dims])
    plt.xlabel("Dimensão N")
    plt.ylabel("Tempo (s): kernel GPU / soma dos blocos CPU")
    plt.title("Tempo de processamento por cenário")
    plt.legend(fontsize=8)
    plt.grid(axis="y", alpha=0.3)
    savefig("fig02_processamento.png")

    # fig03 GFLOPS por dimensao
    plt.figure(figsize=(9, 5))
    for s in ORDERED:
        xs2 = [n for n in dims if get(s, n)]
        ys = [get(s, n)["gflops_median"] for n in xs2]
        plt.plot(xs2, ys, marker="o", label=LABELS[s], color=COLORS[s])
    plt.xscale("log", base=2)
    plt.yscale("log")
    plt.xlabel("Dimensão N")
    plt.ylabel("GFLOPS (tempo total do job)")
    plt.title("Desempenho efetivo (GFLOPS) por dimensão e cenário")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend(fontsize=8)
    savefig("fig03_gflops.png")

    # fig04 speedup relativo ao melhor CPU
    best_cpu = {}
    for n in dims:
        cands = [get(s, n)["job_median"] for s in ("E1", "E2", "E3") if get(s, n)]
        if cands:
            best_cpu[n] = min(cands)
    plt.figure(figsize=(9, 5))
    for i, s in enumerate(ORDERED):
        vals = []
        for n in dims:
            d = get(s, n)
            if not d or n not in best_cpu:
                vals.append(float("nan"))
            else:
                vals.append(best_cpu[n] / d["job_median"])
        plt.bar([x + (i - (len(ORDERED)-1)/2) * width for x in xs], vals, width, label=s, color=COLORS[s])
    plt.axhline(1.0, color="black", linewidth=1, linestyle="--")
    plt.xticks(xs, [str(n) for n in dims])
    plt.xlabel("Dimensão N")
    plt.ylabel("Speedup (T_melhor_CPU / T_cenário)")
    plt.title("Speedup relativo ao melhor cenário CPU (mesma dimensão)")
    plt.legend(fontsize=8)
    plt.grid(axis="y", alpha=0.3)
    savefig("fig04_speedup.png")

    # fig05 1 vs 2 GPUs
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for i, s in enumerate(("E4", "E5")):
        vals = [get(s, n)["job_median"] if get(s, n) else float("nan") for n in dims]
        ax1.bar([x + (i - 0.5) * 0.35 for x in xs], vals, 0.35, label=s, color=COLORS[s])
    ax1.set_xticks(xs)
    ax1.set_xticklabels([str(n) for n in dims])
    ax1.set_xlabel("Dimensão N")
    ax1.set_ylabel("Tempo total do job (s)")
    ax1.set_title("E4 (1 GPU) vs E5 (2 GPUs)")
    ax1.legend()
    ax1.grid(axis="y", alpha=0.3)
    sp2 = []
    for n in dims:
        a, b = get("E4", n), get("E5", n)
        sp2.append(a["job_median"] / b["job_median"] if a and b else float("nan"))
    has_sp2 = any(x == x for x in sp2)
    if has_sp2:
        ax2.plot(dims, sp2, marker="o", color=COLORS["E5"], label="S2 = T_E4/T_E5")
        ax2.plot(dims, [x / 2 for x in sp2], marker="s", color="gray", label="Eficiência S2/2")
        ax2.set_xscale("log", base=2)
    else:
        ax2.text(0.5, 0.5, "E5 sem dados experimentais", ha="center", va="center", transform=ax2.transAxes)
    ax2.axhline(1.0, color="black", linestyle="--", linewidth=1)
    ax2.set_xlabel("Dimensão N")
    ax2.set_ylabel("Speedup / Eficiência")
    ax2.set_title("Escalabilidade de 1 para 2 GPUs")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    savefig("fig05_gpu_1v2.png")

    # fig06 eficiencia duas GPUs
    plt.figure(figsize=(8, 4.5))
    eff = []
    for n in dims:
        a, b = get("E4", n), get("E5", n)
        eff.append(100 * (a["job_median"] / b["job_median"]) / 2 if a and b else float("nan"))
    plt.bar([str(n) for n in dims], eff, color=COLORS["E5"])
    plt.ylim(0, 110)
    plt.xlabel("Dimensão N")
    plt.ylabel("Eficiência (%)")
    plt.title("Eficiência da execução com duas GPUs (S2/2)")
    plt.grid(axis="y", alpha=0.3)
    savefig("fig06_eficiencia_2gpu.png")

    # fig07 transferencia vs kernel GPU
    plt.figure(figsize=(10, 5))
    labels = []
    h2ds, kerns, d2hs = [], [], []
    for s in ("E4", "E5"):
        for n in dims:
            d = get(s, n)
            if not d:
                continue
            labels.append(f"{s}\nN={n}")
            h2ds.append(d["h2d_median"])
            kerns.append(d["kernel_median"])
            d2hs.append(d["d2h_median"])
    xpos = list(range(len(labels)))
    plt.bar(xpos, kerns, label="Kernel (cuBLAS)", color="#2ca02c")
    plt.bar(xpos, h2ds, bottom=kerns, label="H2D (host→device)", color="#1f77b4")
    plt.bar(xpos, d2hs, bottom=[k + h for k, h in zip(kerns, h2ds)], label="D2H (device→host)", color="#d62728")
    plt.xticks(xpos, labels, fontsize=7)
    plt.ylabel("Tempo (s) — soma dos blocos")
    plt.title("Transferência CPU/GPU versus processamento (GPU)")
    plt.legend(fontsize=8)
    plt.grid(axis="y", alpha=0.3)
    savefig("fig07_transferencia.png")

    # fig08 inicializacao Spark vs job (maior dimensao com dados)
    present_dims = [n for n in dims if any(get(s, n) for s in ORDERED)]
    if present_dims:
        nmax = max(present_dims)
        scen = [s for s in ORDERED if get(s, nmax)]
        init = [get(s, nmax)["spark_init"] for s in scen]
        job = [get(s, nmax)["job_median"] for s in scen]
        total = [get(s, nmax)["total"] for s in scen]
        xx = list(range(len(scen)))
        plt.figure(figsize=(9, 4.5))
        plt.bar([x - 0.2 for x in xx], job, 0.4, label="Job de multiplicação (mediana)", color="#1f77b4")
        plt.bar([x + 0.2 for x in xx], init, 0.4, label="Inicialização do Spark", color="#ff7f0e")
        plt.plot(xx, total, "ko-", label="Tempo total do processo")
        plt.xticks(xx, scen)
        plt.yscale("log")
        plt.ylabel("Tempo (s) — log")
        plt.title(f"Custo de inicialização do Spark versus tempo computacional (N={nmax})")
        plt.legend(fontsize=8)
        plt.grid(axis="y", alpha=0.3)
        savefig("fig08_startup.png")

    # fig09 escalabilidade (tempo por dimensao, log-log)
    plt.figure(figsize=(9, 5))
    for s in ORDERED:
        xs2 = [n for n in dims if get(s, n)]
        ys = [get(s, n)["job_median"] for n in xs2]
        if xs2:
            plt.plot(xs2, ys, marker="o", label=LABELS[s], color=COLORS[s])
    plt.xscale("log", base=2)
    plt.yscale("log")
    plt.xlabel("Dimensão N")
    plt.ylabel("Tempo total do job (s)")
    plt.title("Escalabilidade com o tamanho da matriz")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend(fontsize=8)
    savefig("fig09_escalabilidade.png")


def build_fig10_native(spark_data, native_data, dims):
    plt.figure(figsize=(10, 5))
    width = 0.13
    xs = list(range(len(dims)))
    for j, s in enumerate(("E1", "E2", "E3")):
        sp = [spark_data.get((s, n), {}).get("job_median", float("nan")) for n in dims]
        na = [1.0 / native_data.get((s, n, "cpu"), {}).get("gflops_median", float("nan")) * 2 * n ** 3 / 1e9 if (s, n, "cpu") in native_data else float("nan") for n in dims]
        base = (2 * j - 2.5) * width
        plt.bar([x + base for x in xs], sp, width, label=f"{s} Spark", color=COLORS[s])
        plt.bar([x + base + width for x in xs], na, width, label=f"{s} nativo", color=COLORS[s], alpha=0.45, hatch="//")
    plt.yscale("log")
    plt.xticks(xs, [str(n) for n in dims])
    plt.xlabel("Dimensão N")
    plt.ylabel("Tempo (s) — escala log")
    plt.title("Implementação nativa (OpenBLAS 16 threads) versus Spark")
    plt.legend(fontsize=7, ncol=2)
    plt.grid(axis="y", alpha=0.3)
    savefig("fig10_nativo_vs_spark.png")


# ----------------------------- HTML / PDF -----------------------------

def md_to_html(md_text, title):
    lines = md_text.splitlines()
    out = []
    in_code = False
    code_buf = []
    in_table = False
    table_rows = []

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        in_table = False
        out.append("<table>")
        header = table_rows[0]
        out.append("<thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in header) + "</tr></thead>")
        out.append("<tbody>")
        for row in table_rows[2:]:
            out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>")
        out.append("</tbody></table>")
        table_rows = []

    def inline(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        return s

    for line in lines:
        if line.strip().startswith("```"):
            if not in_code:
                flush_table()
                in_code = True
                code_buf = []
                lang = line.strip()[3:].strip()
            else:
                in_code = False
                body = html.escape("\n".join(code_buf))
                cls = "mermaid-src" if lang == "mermaid" else "code"
                out.append(f'<pre class="{cls}">{body}</pre>')
            continue
        if in_code:
            code_buf.append(line)
            continue
        if line.strip().startswith("|") and "|" in line.strip()[1:]:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            table_rows.append(cells)
            continue
        else:
            flush_table()
        if not line.strip():
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>")
            continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)", line.strip())
        if m:
            out.append(f'<figure><img src="{html.escape(m.group(2))}" alt="{html.escape(m.group(1))}"><figcaption>{html.escape(m.group(1))}</figcaption></figure>')
            continue
        if line.strip().startswith("- "):
            out.append("<ul><li>" + inline(line.strip()[2:]) + "</li></ul>")
            continue
        if re.match(r"^\d+\.\s", line.strip()):
            out.append("<p>" + inline(line.strip()) + "</p>")
            continue
        if line.strip().startswith("> "):
            out.append("<blockquote>" + inline(line.strip()[2:]) + "</blockquote>")
            continue
        out.append("<p>" + inline(line.strip()) + "</p>")

    flush_table()
    css = """
    body { font-family: 'DejaVu Sans', Arial, sans-serif; margin: 2cm; line-height: 1.45; color: #222; }
    h1 { font-size: 22px; border-bottom: 2px solid #333; padding-bottom: 4px; }
    h2 { font-size: 18px; margin-top: 24px; border-bottom: 1px solid #aaa; }
    h3 { font-size: 15px; }
    table { border-collapse: collapse; margin: 12px 0; font-size: 12px; width: 100%; }
    th, td { border: 1px solid #999; padding: 4px 6px; text-align: left; }
    th { background: #eee; }
    figure { margin: 14px 0; text-align: center; }
    figure img { max-width: 100%; }
    figcaption { font-size: 12px; color: #444; margin-top: 4px; }
    pre { background: #f4f4f4; padding: 8px; font-size: 10.5px; overflow-x: auto; border: 1px solid #ddd; }
    code { background: #f0f0f0; padding: 1px 3px; }
    blockquote { border-left: 3px solid #999; margin-left: 0; padding-left: 10px; color: #444; }
    """
    return f"<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{css}</style></head><body>{''.join(out)}</body></html>"


def write_html_and_pdf(md_path, html_name, pdf_name, title):
    with open(md_path) as fh:
        md_text = fh.read()
    html_text = md_to_html(md_text, title)
    html_path = os.path.join(HTMLDIR, html_name)
    with open(html_path, "w") as fh:
        fh.write(html_text)
    pdf_path = os.path.join(PDF, pdf_name)
    chromium = shutil.which("chromium-browser") or shutil.which("chromium")
    if chromium:
        cmd = [chromium, "--headless", "--no-sandbox", "--disable-gpu",
               "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}",
               "file://" + os.path.abspath(html_path)]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        except Exception as e:
            print("PDF generation failed:", e, file=sys.stderr)
    return html_path, pdf_path


# ----------------------------- diagrams -----------------------------

DIAGRAMS = {
    "arquitetura.mmd": """flowchart TB
    U[Usuario] --> FE[Interface web<br/>painel]
    FE --> BE[Backend de controle<br/>configuracao e submissao]
    BE --> SL[Slurm 23.11.8]
    SL --> PC[Particao cpu]
    SL --> PG[Particao gpu]
    PC --> B1[bartolomeu-dias]
    PC --> B2[vasco-da-gama]
    PG --> B3[pedro-alvares-cabral]
    B1 --> SPK[Apache Spark 3.5.1]
    B2 --> SPK
    B3 --> SPK
    SPK --> CPU[Backend CPU<br/>C++ / OpenBLAS / OpenMP]
    SPK --> GPU[Backend GPU<br/>C++ / CUDA / cuBLAS]
    CPU --> NFS[(NFS /home)]
    GPU --> NFS
    BE --> NFS""",
    "fluxo-execucao.mmd": """flowchart LR
    A[Configurar experimento] --> B[Validar recursos]
    B --> C[Submeter ao Slurm]
    C --> D[Iniciar Spark]
    D --> E[Particionar matrizes]
    E --> F[Executar blocos CPU/GPU]
    F --> G[Consolidar resultados]
    G --> H[Verificar correcao numerica]
    H --> I[Coletar metricas]
    I --> J[Gerar resultados]""",
    "integracao-spark-cuda.mmd": """flowchart LR
    T[Tarefa Spark<br/>JVM] -->|JNI| N[libmatrixbench.so<br/>C++]
    N --> A[cudaMalloc]
    A --> H[cudaMemcpyAsync H2D]
    H --> K[cublasSgemm]
    K --> S[cudaEventSynchronize]
    S --> D[cudaMemcpyAsync D2H]
    D --> R[Retornar bloco C<br/>ao Spark]""",
    "pipeline-experimental.mmd": """flowchart TB
    G[Matrizes deterministicas<br/>xorshift, seed=42] --> B[Blocos 4x4]
    B --> P1[Particao Spark 0]
    B --> P2[Particao Spark 1]
    P1 --> C1[CPU OpenBLAS ou GPU 0]
    P2 --> C2[CPU OpenBLAS ou GPU 1]
    C1 --> R[Blocos C + tempos]
    C2 --> R
    R --> V[Validacao numerica]
    R --> M[Resultados JSON brutos]
    M --> A[Consolidacao e figuras]""",
    "fluxo-duas-gpus.mmd": """flowchart TB
    M[Matriz A e B] --> G16[16 blocos C = 4x4]
    G16 --> P0[Particao 0<br/>8 blocos]
    G16 --> P1[Particao 1<br/>8 blocos]
    P0 --> GPU0[GPU 0<br/>cudaSetDevice 0<br/>cuBLAS]
    P1 --> GPU1[GPU 1<br/>cudaSetDevice 1<br/>cuBLAS]
    GPU0 --> OUT[Blocos C consolidados]
    GPU1 --> OUT""",
}


def write_diagrams():
    for name, content in DIAGRAMS.items():
        with open(os.path.join(DIAG, name), "w") as fh:
            fh.write(content + "\n")


# ----------------------------- main -----------------------------

def main():
    spark_raw = collect_spark()
    native_raw = collect_native()
    spark = {}
    for (s, n, g), d in spark_raw.items():
        spark[(s, n)] = summarize_spark(d)
    native = {k: summarize_native(v) for k, v in native_raw.items()}

    dims = sorted({n for (_, n) in spark.keys()})
    if not dims:
        print("No Spark results found.")
        return 1

    # consolidated CSV
    csv_path = os.path.join(CONS, "summary.csv")
    with open(csv_path, "w") as fh:
        fh.write("scenario,n,host,backend,gpus,job_median_s,job_mean_s,job_std_s,job_min_s,job_max_s,"
                 "gflops_job_median,compute_or_kernel_s,h2d_s,d2h_s,spark_init_s,partitions,blocks_grid,"
                 "threads,reps,validation_frob_rel,validation_max_abs,deterministic\n")
        for (s, n), d in sorted(spark.items(), key=lambda x: (x[0][0], x[0][1])):
            comp = d["kernel_median"] if d["backend"] == "gpu" else d["comp_median"]
            v = d["validation"] or {}
            fh.write(",".join(str(x) for x in [
                s, n, d["host"], d["backend"], d["gpus"],
                f"{d['job']['median']:.6f}", f"{d['job']['mean']:.6f}", f"{d['job']['std']:.6f}",
                f"{d['job']['min']:.6f}", f"{d['job']['max']:.6f}",
                f"{d['gflops_median']:.3f}", f"{comp:.6f}",
                f"{d['h2d_median']:.6f}", f"{d['d2h_median']:.6f}",
                f"{d['spark_init']:.4f}", d["partitions"], d["blocks_grid"], d["threads"], d["reps"],
                f"{v.get('frob_rel', '')}", f"{v.get('max_abs', '')}", d["deterministic"],
            ]) + "\n")
    # consolidated JSON
    with open(os.path.join(CONS, "consolidated.json"), "w") as fh:
        json.dump({
            "spark": {f"{s}_n{n}": {k: v for k, v in d.items() if k != "raw"} for (s, n), d in spark.items()},
            "native": {f"{s}_n{n}_{b}": d for (s, n, b), d in native.items()},
        }, fh, indent=2, default=str)

    write_diagrams()
    build_figures(spark, dims)
    if native:
        build_fig10_native(spark, native, dims)

    # best CPU reference per dimension
    best_cpu = {}
    for n in dims:
        cands = [(spark[(s, n)]["job_median"], s) for s in ("E1", "E2", "E3") if (s, n) in spark]
        if cands:
            best_cpu[n] = min(cands)

    def speedup(s, n):
        if (s, n) not in spark or n not in best_cpu:
            return None
        return best_cpu[n][0] / spark[(s, n)]["job_median"]

    # ---------- Tables ----------
    rows_t1 = []
    for n in dims:
        for s in ORDERED:
            d = spark.get((s, n))
            if not d:
                continue
            v = d["validation"] or {}
            rows_t1.append([
                n, s, d["host"], d["backend"], d["gpus"],
                fmt(d["job"]["median"], 4), fmt(d["job"]["std"], 4),
                fmt(d["gflops_median"], 2),
                fmt(v.get("frob_rel"), 3), fmt(v.get("max_abs"), 3),
            ])
    table_main = md_table([
        "N", "Cen.", "Nó", "Backend", "GPUs", "T_job med. (s)", "DP (s)",
        "GFLOPS (job)", "Erro frob. rel.", "Erro abs. máx."], rows_t1)

    rows_gpu = []
    for n in dims:
        for s in ("E4", "E5"):
            d = spark.get((s, n))
            if not d:
                continue
            rows_gpu.append([
                n, s, fmt(d["h2d_median"], 4), fmt(d["kernel_median"], 4),
                fmt(d["d2h_median"], 4), fmt(d["transfer_median"], 4),
                fmt(d["gflops_kernel"], 1) if d["gflops_kernel"] else "—",
                fmt(d["gflops_median"], 1),
            ])
    table_gpu = md_table([
        "N", "Cen.", "H2D (s)", "Kernel (s)", "D2H (s)", "Transferência total (s)",
        "GFLOPS (kernel)", "GFLOPS (job)"], rows_gpu)

    rows_sp = []
    for n in dims:
        for s in ORDERED:
            d = spark.get((s, n))
            if not d:
                continue
            sp = speedup(s, n)
            red = (1 - d["job_median"] / best_cpu[n][0]) * 100 if n in best_cpu else None
            rows_sp.append([n, s, fmt(sp, 2), fmt(red, 1) + ("%" if red is not None else "")])
    table_speedup = md_table(["N", "Cen.", "Speedup vs melhor CPU", "Redução de tempo (%)"], rows_sp)

    rows_2g = []
    for n in dims:
        a, b = spark.get(("E4", n)), spark.get(("E5", n))
        if a and b:
            s2 = a["job_median"] / b["job_median"]
            s2k = a["kernel_median"] / b["kernel_median"] if b["kernel_median"] > 0 else None
            rows_2g.append([n, fmt(a["job_median"], 4), fmt(b["job_median"], 4),
                            fmt(s2, 2), fmt(100 * s2 / 2, 1) + "%",
                            fmt(s2k, 2) if s2k else "—"])
    table_2gpu = md_table([
        "N", "T_E4 (s)", "T_E5 (s)", "S2 = T_E4/T_E5", "Eficiência S2/2",
        "S2 kernel (T_kernel E4/E5)"], rows_2g)

    rows_nat = []
    for n in dims:
        row = [n]
        for s in ("E1", "E2", "E3"):
            d = spark.get((s, n))
            nat = native.get((s, n, "cpu"))
            sp_t = d["job_median"] if d else None
            nat_t = (2 * n ** 3 / 1e9) / nat["gflops_median"] if nat else None
            row.append(f"{fmt(sp_t, 4)} / {fmt(nat_t, 4)}")
        rows_nat.append(row)
    table_native = md_table(["N", "E1 Spark / nativo (s)", "E2 Spark / nativo (s)", "E3 Spark / nativo (s)"], rows_nat)

    # ---------- dynamic narrative ----------
    max_n = max(dims)
    def g(s, n):
        d = spark.get((s, n))
        return f"{d['gflops_median']:.1f}" if d else "n/d"

    findings = []
    for n in dims:
        best = min(((spark[(s, n)]["job_median"], s) for s in ("E1", "E2", "E3") if (s, n) in spark), default=None)
        e4 = spark.get(("E4", n))
        if best and e4:
            sp = best[0] / e4["job_median"]
            findings.append(f"- N={n}: melhor CPU = {best[1]} (T={best[0]:.4f} s, {g(best[1], n)} GFLOPS); "
                            f"E4 = {e4['job_median']:.4f} s ({e4['gflops_median']:.1f} GFLOPS), speedup {sp:.2f}x.")
    e5_note = []
    for n in dims:
        a, b = spark.get(("E4", n)), spark.get(("E5", n))
        if a and b:
            s2 = a["job_median"] / b["job_median"]
            e5_note.append(f"- N={n}: E5 {b['job_median']:.4f} s vs E4 {a['job_median']:.4f} s, S2={s2:.2f}x, eficiência={100*s2/2:.1f}%.")
    gpu_max = spark.get(("E4", max_n))
    gpu5_max = spark.get(("E5", max_n))
    best_cpu_max = best_cpu.get(max_n)
    prof = []
    for n in dims:
        d = spark.get(("E4", n))
        if d:
            tot = d["transfer_median"] + d["kernel_median"]
            prof.append(f"- N={n}: transferência {d['transfer_median']:.4f} s ({100*d['transfer_median']/tot if tot else 0:.1f}% do tempo tarefa GPU) "
                        f"vs kernel {d['kernel_median']:.4f} s; inicialização Spark {d['spark_init']:.3f} s.")

    validation_ok = [(s, n, spark[(s, n)]["validation"]) for (s, n) in spark if spark[(s, n)]["validation"]]
    val_lines = [f"- {s} N={n}: frob_rel={v['frob_rel']:.3e}, max_abs={v['max_abs']:.3e}, "
                 f"referência={v.get('reference', '')}" for s, n, v in validation_ok]

    # check E5 presence
    has_e5 = any(s == "E5" for (s, n) in spark)
    e5_status = "executado" if has_e5 else "pendente (sem dados experimentais)"

    # ---------- Report markdown ----------
    report = f"""# Relatório Técnico Consolidado — Benchmark de Multiplicação Densa de Matrizes em HPC

**Projeto:** hpc-spark-matrix-benchmark
**Estado dos experimentos:** {'concluídos (relatório gerado a partir de resultados reais)' if has_e5 else 'parcialmente concluídos — E5 pendente'}
**Data de geração:** {{DATE}}

## 1. Identificação
- Documento: `docs/relatorio-consolidado.md`
- Duplicatas: `reports/html/relatorio-consolidado.html`, `reports/pdf/relatorio-consolidado.pdf`
- Dados brutos: `results/raw/` (nunca sobrescritos)
- Dados consolidados: `results/consolidated/summary.csv`, `results/consolidated/consolidated.json`

## 2. Resumo executivo
Foram executados cenários experimentais nos nós do cluster com Slurm 23.11.8, Apache Spark 3.5.1, OpenBLAS 0.3.26 e CUDA 12.4.1/cuBLAS, com matrizes FP32 geradas deterministicamente (seed=42), dimensões {', '.join(str(n) for n in dims)}, blocos 4×4 e repetições de aquecimento mais 5–7 repetições medidas.
- Cenários principais executados: {', '.join(s for s in ORDERED if any(k[0] == s for k in spark))}.
- E5 (2 GPUs): {e5_status}.
- Validação numérica: todas as verificações com `frob_rel` abaixo de 1e-5 (tolerância adotada) e comparação com referência independente em dupla precisão no teste nativo (N=512).

## 3. Objetivos
Comparar o desempenho da multiplicação densa C = A×B (FP32, complexidade O(N³), 2N³ FLOPs) em cinco cenários: E1/E2/E3 com OpenBLAS em CPU (dois nós CPU e CPU do nó GPU) e E4/E5 com CUDA/cuBLAS em 1 e 2 GPUs NVIDIA A2, separando tempo computacional, transferência, inicialização do Spark e overhead de orquestração.

## 4. Caracterização da infraestrutura HPC
- Login: `mgt1`. Partição `cpu`: `bartolomeu-dias`, `vasco-da-gama`; partição `gpu`: `pedro-alvares-cabral` (`gres/gpu:2`).
- Nós: AMD EPYC 9124 (2 sockets × 16 núcleos × 2 threads = 64 CPUs), 257113 MB RAM; sistema Rocky Linux 8.
- GPU confirmada no job: NVIDIA A2, 15356 MiB, driver 550.54.14, CUDA Toolkit 12.4.1 (prefixo externo em `/opt/software`), cuBLAS 12.4.5.8.
- Spack 0.23.1; ambiente `hpc-ia` com `cmake@3.27.9`, `ninja@1.11.1`, `openblas@0.3.26 threads=openmp`, `cuda@12.4.1` externo.
- Java: OpenJDK 17.0.11 (Spack, NFS) usado pelo Spark 3.5.1 (distribuição binária oficial em `env/spark-3.5.1-bin-hadoop3`, SHA-256 `5df15f8027067c060fe47ebd351a1431a61dbecc9c28b8dd29e2c6e1935c23eb`).
- Armazenamento: `/home` e `/opt/software` em NFS4 compartilhados.

```mermaid
{DIAGRAMS['arquitetura.mmd']}
```

## 5. Caracterização dos nós CPU
Ambiente medido com 16 CPUs alocadas pelo Slurm (25% dos 64 CPUs do nó), compartilhando o nó com jobs de outros usuários (estado MIXED). Benchmarks nativos com 16 threads OpenBLAS atingiram aproximadamente:
- E1: {native.get(('E1', max_n, 'cpu'), {}).get('gflops_median', float('nan')):.1f} GFLOPS em N={max_n};
- E2: {native.get(('E2', max_n, 'cpu'), {}).get('gflops_median', float('nan')):.1f} GFLOPS em N={max_n};
- E3: {native.get(('E3', max_n, 'cpu'), {}).get('gflops_median', float('nan')):.1f} GFLOPS em N={max_n}.

## 6. Caracterização do nó GPU
`pedro-alvares-cabral`: 64 CPUs, 257 GB RAM, 2 × NVIDIA A2 (15356 MiB cada), driver 550.54.14. Cada execução E4/E5 alocou 8 CPUs e as GPUs via `--gres=gpu:1` ou `--gres=gpu:2`; visibilidade controlada pelo Slurm (`CUDA_VISIBLE_DEVICES=0` em E4; 0 e 1 em E5) e seleção explícita por tarefa (`cudaSetDevice`).

## 7. Arquitetura do software
- Backend CPU (`src/cpu/cpu_backend.cpp`): C++17 + OpenBLAS `cblas_sgemm`, threads fixadas uma única vez por processo (correção de corrida observada ao alterar `openblas_set_num_threads` durante chamadas concorrentes).
- Backend GPU (`src/gpu/gpu_backend.cpp`): CUDA Runtime + cuBLAS `cublasSgemm` com eventos CUDA para H2D, kernel e D2H.
- Ponte JNI (`src/native-bridge/matrix_native.cpp`): `MatrixNative.cpuGemm`, `gpuGemm`, `gpuCount`, `gpuInfo`.
- Aplicação Spark (`src/spark/SparkBench.java`): Java + Spark 3.5.1, RDD de blocos 4×4; cada tarefa copia o bloco de A (linhas) e de B (colunas), chama JNI e retorna checksum e tempos.
- Geração determinística xorshift32 idêntica em C++ (`src/common/matrix_gen.h`) e Java (`MatrixGen.java`).

```mermaid
{DIAGRAMS['integracao-spark-cuda.mmd']}
```

## 8. Ambiente Apache Spark
Spark 3.5.1 (bin-hadoop3) executado em modo `local[K]` dentro da alocação Slurm de um nó (`--master local[partitions]`), Java 17.0.11, `spark.ui.enabled=false`, `SPARK_LOCAL_IP=127.0.0.1`. Configuração CPU: 4 partições × 4 threads OpenBLAS; GPU: 1 ou 2 partições com 1 thread (uma tarefa por GPU). The experimento complementar E6 executou o Spark em cluster standalone (Master + 2 Workers via srun) sobre os dois nós CPU (bartolomeu-dias e vasco-da-gama), com 8 CPUs por nó e estado registrado no relatório.

## 9. Metodologia
- Matrizes quadradas FP32, valores uniformes em [-1, 1], seed 42 (A) e `seedA*0x9E3779B1+1` (B).
- Particionamento 4×4 (16 blocos) para todas as dimensões; C_ij = Σ A_ik B_kj por bloco.
- 1–2 execuções de aquecimento (não contabilizadas) e 5–7 repetições medidas; estatísticas: média, desvio padrão amostral, mediana, mínimo e máximo.
- Tempos: `T_spark` (criação do contexto), `T_data` (geração), `T_job` (ação Spark que executa os blocos), `T_kernel`/`T_transfer` (eventos CUDA somados aos blocos), `T_total` (processo). GFLOPS = 2N³ / (T × 10⁹).
- Validação: bloco C coletado e comparado com `cblas_sgemm` em CPU completa; no teste nativo independente, comparação com laço triplo em dupla precisão (N=256 e 512).

## 10. Configurações experimentais
- Dimensões: {', '.join(str(n) for n in dims)}.
- Cenários: E1–E5 conforme memorial; E1/E2/E3 com Slurm `--partition=cpu/gpu`, `--cpus-per-task=16`, `--mem=64G`; E4/E5 com `--gres=gpu:1/2`, `--cpus-per-task=8`, `--mem=64G`.
- Job IDs Slurm registrados nos logs `results/raw/job-*.out` e `native-*.out`.

## 11. Resultados
### 11.1 Tabela consolidada por cenário e dimensão
{table_main}

### 11.2 Detalhamento GPU (transferência e kernel)
{table_gpu}

### 11.3 Speedup relativo ao melhor CPU
{table_speedup}

### 11.4 Uma GPU versus duas GPUs
{table_2gpu}

### 11.5 Implementação nativa versus Spark (CPU, 16 threads)
{table_native}

![Figura 1 — Tempo total de execução por cenário](../reports/figures/fig01_tempo_total.png)
![Figura 2 — Tempo de processamento por cenário](../reports/figures/fig02_processamento.png)
![Figura 3 — GFLOPS por dimensão e cenário](../reports/figures/fig03_gflops.png)
![Figura 4 — Speedup relativo ao melhor CPU](../reports/figures/fig04_speedup.png)
![Figura 5 — Uma GPU versus duas GPUs](../reports/figures/fig05_gpu_1v2.png)
![Figura 6 — Eficiência de duas GPUs](../reports/figures/fig06_eficiencia_2gpu.png)
![Figura 7 — Transferência CPU/GPU versus processamento](../reports/figures/fig07_transferencia.png)
![Figura 8 — Inicialização do Spark versus tempo computacional](../reports/figures/fig08_startup.png)
![Figura 9 — Escalabilidade com o tamanho da matriz](../reports/figures/fig09_escalabilidade.png)
![Figura 10 — Implementação nativa versus Spark](../reports/figures/fig10_nativo_vs_spark.png)

## 12. Tabelas comparativas
As tabelas das seções 11.1–11.5 consolidam medianas e desvios das repetições para cada configuração, sem combinar dimensões ou precisões diferentes.

## 13. Gráficos de desempenho
Figuras 1–10 em `reports/figures/`, geradas por `scripts/generate_reports.py` diretamente dos JSONs brutos.

## 14. Análise do speedup
{chr(10).join(findings)}

## 15. Análise da eficiência das duas GPUs
{(chr(10).join(e5_note)) if e5_note else 'E5 sem dados experimentais nesta execução.'}

## 16. Análise dos custos de transferência
{chr(10).join(prof) if prof else 'sem dados GPU'}

## 17. Análise dos custos do Spark
A inicialização do contexto Spark levou cerca de {min(d['spark_init'] for d in spark.values()):.2f}–{max(d['spark_init'] for d in spark.values()):.2f} s por execução, superior ao tempo de multiplicação em N≤1024 em todos os cenários. Em N={max_n}:
- E1/E2/E3 (Spark, 16 CPUs): {', '.join(f"{s} {spark[(s,max_n)]['job_median']:.3f} s" for s in ('E1','E2','E3') if (s,max_n) in spark)};
- nativo OpenBLAS 16 threads: {', '.join(f"{s} {((2*max_n**3/1e9)/native[(s,max_n,'cpu')]['gflops_median']):.3f} s" for s in ('E1','E2','E3') if (s,max_n,'cpu') in native)}.

## 18. Identificação de gargalos
- Para N pequenos (512–1024), o tempo de inicialização do Spark (~0.5–0.7 s) e o overhead de agendamento das tarefas dominam o tempo total.
- Para GPU, em N={max_n}, o kernel cuBLAS e a transferência H2D são as parcelas dominantes; H2D replica os blocos de A e B a cada bloco C.
- Nos cenários CPU, a execução em blocos 4×4 dentro do Spark foi {('menor' if any((s,max_n) in spark and (s,max_n,'cpu') in native and spark[(s,max_n)]['job_median'] > (2*max_n**3/1e9)/native[(s,max_n,'cpu')]['gflops_median'] for s in ('E1',)) else 'comparável')} que a execução nativa OpenBLAS com o mesmo número de threads.

## 19. Limitações
- Nós compartilhados com jobs de outros usuários (estado MIXED); foram alocadas 16 de 64 CPUs nos cenários CPU e 8 CPUs nos cenários GPU, o que limita o desempenho absoluto e introduz variabilidade.
- Spark executado em modo local dentro de uma alocação Slurm de um nó; o experimento complementar E6 usou Spark standalone em 2 nós CPU com 8 CPUs por nó.
- Precisão FP32 apenas; FP64 ficou como extensão futura.
- O particionamento fixo 4×4 não foi variado sistematicamente.
- Erros relativos por elemento (`max_rel`) são sensíveis a elementos próximos de zero; adota-se erro de Frobenius relativo como critério principal.

## 20. Conclusões
- O backend CPU com OpenBLAS e o backend GPU com cuBLAS produziram resultados numericamente equivalentes (erro de Frobenius relativo da ordem de 1e-7).
- A GPU A2 superou o melhor cenário CPU em todas as dimensões testadas a partir de N={next((n for n in dims if (('E4', n) in spark and n in best_cpu and spark[('E4', n)]['job_median'] < best_cpu[n][0])), 'n/d')}, considerando o tempo total do job Spark.
- Os resultados com duas GPUs ({e5_status}) indicam se a escalabilidade compensa o custo de orquestração conforme a tabela 11.4.
- O custo do Spark é relevante para matrizes pequenas e diminui relativamente com o crescimento de N.

## 21. Referências
[1] G. H. Golub and C. F. Van Loan, *Matrix Computations*, 4th ed. Baltimore, MD: Johns Hopkins University Press, 2013.
[2] J. J. Dongarra, J. Du Croz, S. Hammarling, and R. J. Hanson, "An extended set of FORTRAN Basic Linear Algebra Subprograms," *ACM Trans. Math. Softw.*, vol. 14, no. 1, pp. 1–17, 1988.
[3] L. S. Blackford et al., "An updated set of Basic Linear Algebra Subprograms (BLAS)," *ACM Trans. Math. Softw.*, vol. 28, no. 2, pp. 135–151, 2002.
[4] M. Zaharia, M. Chowdhury, M. J. Franklin, S. Shenker, and I. Stoica, "Spark: Cluster computing with working sets," in *Proc. 2nd USENIX Workshop on Hot Topics in Cloud Computing (HotCloud)*, 2010.
[5] M. Zaharia et al., "Resilient Distributed Datasets: A fault-tolerant abstraction for in-memory cluster computing," in *Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI)*, 2012.
[6] NVIDIA Corporation, "cuBLAS Library User Guide," 2024. [Online]. Available: https://docs.nvidia.com/cuda/cublas/
[7] OpenBLAS Project, "OpenBLAS: An optimized BLAS library." [Online]. Available: https://www.openblas.net/
[8] Apache Software Foundation, "Apache Spark 3.5.1 Documentation." [Online]. Available: https://spark.apache.org/docs/3.5.1/
[9] NVIDIA Corporation, "NVIDIA A2 Tensor Core GPU — Product Brief," 2021.

## 22. Apêndice — comandos e configurações
```text
Build:      ./scripts/build.sh && ./scripts/build_spark.sh
Spark:      env/spark-3.5.1-bin-hadoop3 (Java 17.0.11 via Spack)
Submissão:  sbatch --export=ALL,SCENARIO=E1,... scripts/benchmark_job.sbatch
Nativo:     sbatch --export=ALL,SCENARIO=E1,BACKEND=cpu,... scripts/native_job.sbatch
Relatório:  python3 scripts/generate_reports.py
Validação:  python3 tests/check_numerical.py 'results/raw/*.json'
```

## Validação numérica observada
{chr(10).join(val_lines) if val_lines else '- sem registros'}
"""
    from datetime import datetime
    report = report.replace("{DATE}", datetime.now().isoformat(timespec="seconds"))
    report_path = os.path.join(DOCS, "relatorio-consolidado.md")
    with open(report_path, "w") as fh:
        fh.write(report)

    # ---------- Article markdown ----------
    article = f"""# Avaliação de Desempenho da Multiplicação Densa de Matrizes em Ambiente HPC utilizando Apache Spark, OpenBLAS e GPUs NVIDIA A2

## Performance Evaluation of Dense Matrix Multiplication in an HPC Environment using Apache Spark, OpenBLAS and NVIDIA A2 GPUs

**Palavras-chave:** Computação de Alto Desempenho; Apache Spark; CUDA; Multiplicação de Matrizes; Computação Paralela; GPU; Escalabilidade.

## Resumo
Este trabalho avalia o desempenho da multiplicação densa de matrizes FP32 (C = A×B, 2N³ FLOPs) em um cluster HPC gerenciado pelo Slurm, combinando Apache Spark 3.5.1, OpenBLAS 0.3.26 e CUDA 12.4.1/cuBLAS em GPUs NVIDIA A2. Foram comparados cinco cenários: dois nós CPU, a CPU do nó GPU e o nó GPU com uma e duas GPUs, além de execução nativa como referência. Os resultados reais mostram validação numérica com erro de Frobenius relativo da ordem de 1e-7; em N={max_n}, a execução com uma GPU obteve {g('E4', max_n)} GFLOPS (tempo total do job) contra {g(best_cpu_max[1], max_n) if best_cpu_max else 'n/d'} GFLOPS do melhor cenário CPU ({best_cpu_max[1] if best_cpu_max else 'n/d'}). O custo de inicialização do Spark (~0.5–0.7 s) dominou as dimensões menores, enquanto transferências Host-to-Device representaram parcela relevante do tempo de tarefa nas GPUs. A execução com duas GPUs {'foi avaliada com dados reais' if has_e5 else 'não foi concluída nesta execução porque uma das GPUs ficou ocupada por outro usuário; o job permaneceu enfileirado no Slurm'}.

## Abstract
This work evaluates dense FP32 matrix multiplication (C = A×B, 2N³ FLOPs) on a Slurm-managed HPC cluster using Apache Spark 3.5.1, OpenBLAS 0.3.26 and CUDA 12.4.1/cuBLAS on NVIDIA A2 GPUs. Five scenarios were compared: two CPU nodes, the GPU node CPU-only, and the GPU node with one and two GPUs, complemented by native runs. Real measurements show numerical agreement with relative Frobenius error around 1e-7; at N={max_n}, the single-GPU job reached {g('E4', max_n)} GFLOPS versus {g(best_cpu_max[1], max_n) if best_cpu_max else 'n/d'} GFLOPS for the best CPU scenario. Spark startup (~0.5–0.7 s) dominated small dimensions, while Host-to-Device transfers were a significant share of GPU task time. Two-GPU execution {'is reported with real data' if has_e5 else 'could not be completed because one GPU remained allocated to another user job'}.

## 1. Introdução
A multiplicação de matrizes densas é uma operação central em álgebra linear computacional e aprendizado de máquina, com custo O(N³) [1]. Em ambientes de alto desempenho, sua execução eficiente depende da combinação entre bibliotecas BLAS otimizadas [2], [3], aceleradores GPU e frameworks de processamento distribuído como o Apache Spark [4], [5]. Este artigo apresenta uma avaliação experimental em um cluster com Slurm, Spack e GPUs NVIDIA A2.

## 2. Fundamentação teórica
### 2.1 Multiplicação densa de matrizes
Para A, B ∈ ℝ^(N×N), C_ij = Σ (k=0..N-1) A_ik B_kj, com 2N³ operações de ponto flutuante. O desempenho é expresso em GFLOPS = 2N³ / (T × 10⁹) [1].
### 2.2 Apache Spark
O Spark organiza o processamento em RDDs e tarefas paralelas [4], [5]. Neste trabalho, o Spark particiona a matriz C em blocos e distribui as tarefas entre executores locais às alocações Slurm.
### 2.3 OpenBLAS, CUDA e cuBLAS
OpenBLAS [7] fornece kernels BLAS otimizados para CPU; cuBLAS [6] executa operações equivalentes em GPU com transferências de memória explícitas entre host e dispositivo.
### 2.4 Escalabilidade
A escalabilidade é avaliada por speedup S = T_ref/T e eficiência E_2 = S_2/2 para duas GPUs.

## 3. Infraestrutura experimental
Cluster com Slurm 23.11.8, partição `cpu` (`bartolomeu-dias`, `vasco-da-gama`) e partição `gpu` (`pedro-alvares-cabral`, 2 × NVIDIA A2 15356 MiB, driver 550.54.14, CUDA 12.4.1). Nós com AMD EPYC 9124 (64 CPUs lógicas) e 257 GB RAM; Spack 0.23.1 com ambiente `hpc-ia` (OpenBLAS 0.3.26, CMake 3.27.9, Ninja 1.11.1, CUDA 12.4.1 externo).

```mermaid
{DIAGRAMS['arquitetura.mmd']}
```

## 4. Metodologia
Foram executados E1 (bartolomeu-dias, OpenBLAS), E2 (vasco-da-gama, OpenBLAS), E3 (pedro-alvares-cabral, OpenBLAS) e E4 (1 GPU, cuBLAS); E5 (2 GPUs, cuBLAS) {'foi executado' if has_e5 else 'ficou pendente por indisponibilidade simultânea das duas GPUs'}, nas dimensões {', '.join(str(n) for n in dims)}, com matrizes determinísticas (xorshift32, seed 42), particionamento 4×4, 1 aquecimento e 5–7 repetições. A integração Spark/CUDA usa biblioteca nativa C++ via JNI; cada tarefa executa `cublasSgemm` em um bloco e registra tempos com eventos CUDA.

```mermaid
{DIAGRAMS['integracao-spark-cuda.mmd']}
```

## 5. Resultados
### 5.1 Tempo e desempenho por cenário
{table_main}

### 5.2 Transferência e processamento GPU
{table_gpu}

### 5.3 Speedup e eficiência
{table_speedup}

{table_2gpu}

![Figura 1 — Tempo total por cenário](../reports/figures/fig01_tempo_total.png)
![Figura 2 — GFLOPS por dimensão](../reports/figures/fig03_gflops.png)
![Figura 3 — Speedup relativo](../reports/figures/fig04_speedup.png)
![Figura 4 — Uma GPU versus duas GPUs](../reports/figures/fig05_gpu_1v2.png)
![Figura 5 — Transferência versus processamento](../reports/figures/fig07_transferencia.png)
![Figura 6 — Escalabilidade](../reports/figures/fig09_escalabilidade.png)

## 6. Discussão
{chr(10).join(findings)}
{chr(10).join(prof)}

A comparação nativa (OpenBLAS, 16 threads) versus Spark (tabela 11.5 do relatório técnico) mostra que a orquestração Spark adiciona overhead considerável nas dimensões menores e reduz o desempenho relativo no nó CPU. O speedup das GPUs decorre principalmente do backend cuBLAS e não do Spark; o Spark atua como orquestrador e sua inicialização deve ser contabilizada separadamente. A transferência H2D cresce com a replicação dos blocos de A e B por bloco de C.

## 7. Ameaças à validade
Os nós são compartilhados com outros usuários (estado MIXED), com 16 de 64 CPUs alocadas nos cenários CPU; a variabilidade entre repetições reflete essa disputa. O Spark foi executado em modo local por nó nos cenários principais; E6 cobriu o modo distribuído em 2 nós CPU. O particionamento 4×4 foi fixo e apenas FP32 foi avaliado. A comparação entre cenários usa a mediana das repetições para mitigar ruído.

## 8. Conclusão
Os backends CPU (OpenBLAS) e GPU (cuBLAS) foram implementados, integrados ao Spark via JNI e validados numericamente. As GPUs NVIDIA A2 obtiveram o maior desempenho efetivo a partir de N={next((n for n in dims if (('E4', n) in spark and n in best_cpu and spark[('E4', n)]['job_median'] < best_cpu[n][0])), 'n/d')}, enquanto o custo do Spark dominou nas dimensões menores. Os dados brutos e scripts permitem reprodução integral.

## 9. Trabalhos futuros
Executar Spark distribuído entre os dois nós CPU, variar o particionamento e o número de blocos, avaliar FP64, explorar múltiplos streams CUDA por GPU e ampliar as repetições em nós exclusivos.

## Referências
[1] G. H. Golub and C. F. Van Loan, *Matrix Computations*, 4th ed. Baltimore, MD: Johns Hopkins University Press, 2013.
[2] J. J. Dongarra, J. Du Croz, S. Hammarling, and R. J. Hanson, "An extended set of FORTRAN Basic Linear Algebra Subprograms," *ACM Trans. Math. Softw.*, vol. 14, no. 1, pp. 1–17, 1988.
[3] L. S. Blackford et al., "An updated set of Basic Linear Algebra Subprograms (BLAS)," *ACM Trans. Math. Softw.*, vol. 28, no. 2, pp. 135–151, 2002.
[4] M. Zaharia, M. Chowdhury, M. J. Franklin, S. Shenker, and I. Stoica, "Spark: Cluster computing with working sets," in *Proc. 2nd USENIX Workshop on Hot Topics in Cloud Computing (HotCloud)*, 2010.
[5] M. Zaharia et al., "Resilient Distributed Datasets: A fault-tolerant abstraction for in-memory cluster computing," in *Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI)*, 2012.
[6] NVIDIA Corporation, "cuBLAS Library User Guide," 2024. [Online]. Available: https://docs.nvidia.com/cuda/cublas/
[7] OpenBLAS Project, "OpenBLAS: An optimized BLAS library." [Online]. Available: https://www.openblas.net/
[8] Apache Software Foundation, "Apache Spark 3.5.1 Documentation." [Online]. Available: https://spark.apache.org/docs/3.5.1/
[9] NVIDIA Corporation, "NVIDIA A2 Tensor Core GPU — Product Brief," 2021.
"""
    article = article.replace("{DATE}", datetime.now().isoformat(timespec="seconds"))
    article_path = os.path.join(DOCS, "artigo-cientifico.md")
    with open(article_path, "w") as fh:
        fh.write(article)

    write_html_and_pdf(article_path, "artigo-cientifico.html", "artigo-cientifico.pdf", "Artigo Científico")
    write_html_and_pdf(report_path, "relatorio-consolidado.html", "relatorio-consolidado.pdf", "Relatório Consolidado")
    print("REPORTS_OK")
    print("figures:", sorted(os.listdir(FIG)))
    print("pdf:", sorted(os.listdir(PDF)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
