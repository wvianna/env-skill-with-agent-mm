#!/usr/bin/env python3
"""Minimal control panel for the HPC matrix benchmark (Python stdlib only).

Serves the dashboard and JSON APIs:
  GET  /                 dashboard
  GET  /api/status       Slurm/Spack/node/GPU status (read-only commands)
  GET  /api/results      consolidated results (JSON)
  GET  /api/history      list of raw Spark runs with summary metrics
  GET  /api/logs/<jobid> Slurm job output file
  POST /api/submit       validate configuration and submit a Slurm job (sbatch)

Usage: python3 app/server.py [port]   (default 8080)
"""
import glob
import json
import os
import re
import statistics
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATIC = os.path.join(os.path.dirname(__file__), "static")
RAW = os.path.join(ROOT, "results", "raw")
CONS = os.path.join(ROOT, "results", "consolidated")

NODES = {"E1": "bartolomeu-dias", "E2": "vasco-da-gama", "E3": "pedro-alvares-cabral",
         "E4": "pedro-alvares-cabral", "E5": "pedro-alvares-cabral"}
PARTITION = {"E1": "cpu", "E2": "cpu", "E3": "gpu", "E4": "gpu", "E5": "gpu"}
GPUS = {"E1": 0, "E2": 0, "E3": 0, "E4": 1, "E5": 2}
BACKEND = {"E1": "cpu", "E2": "cpu", "E3": "cpu", "E4": "gpu", "E5": "gpu"}


def run(cmd, timeout=15):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (out.stdout or "") + (out.stderr or "")
    except Exception as e:
        return f"ERROR: {e}"


def status():
    sinfo = run(["sinfo", "-o", "%P %a %l %D %t %N"])
    squeue = run(["squeue", "-p", "gpu", "-o", "%.8i %.10u %.12j %.8T %.10M %b %R"])
    nodes = run(["scontrol", "show", "node", "bartolomeu-dias,vasco-da-gama,pedro-alvares-cabral"])
    parsed = {}
    for block in nodes.split("NodeName=")[1:]:
        name = block.split()[0]
        m_cpu = re.search(r"CPUTot=(\d+)", block)
        m_alloc = re.search(r"AllocTRES=([^\n]+)", block)
        m_state = re.search(r"State=(\w+)", block)
        m_gres = re.search(r"Gres=(\(null\)|gpu:\d+)", block)
        parsed[name] = {
            "cpus": int(m_cpu.group(1)) if m_cpu else None,
            "state": m_state.group(1) if m_state else "?",
            "alloc": m_alloc.group(1) if m_alloc else "",
            "gpu": m_gres.group(1) if m_gres else "",
        }
    spark_dir = os.path.join(ROOT, "env", "spark-3.5.1-bin-hadoop3")
    return {
        "partition": sinfo.strip().splitlines(),
        "gpu_queue": squeue.strip().splitlines(),
        "nodes": parsed,
        "spark_version": "3.5.1" if os.path.isdir(spark_dir) else "ausente",
        "spack_env": "hpc-ia (OpenBLAS 0.3.26, CUDA 12.4.1 externo)",
        "results_available": len(glob.glob(os.path.join(RAW, "E*-*.json"))),
    }


def history():
    out = []
    for f in sorted(glob.glob(os.path.join(RAW, "*.json"))):
        try:
            with open(f) as fh:
                d = json.load(fh)
        except Exception:
            continue
        if "spark_version" not in d or "repetitions" not in d:
            continue
        jobs = [r["job_ns"] / 1e9 for r in d["repetitions"]]
        med = statistics.median(jobs)
        out.append({
            "run_id": d.get("run_id"), "scenario": d.get("scenario"), "n": d.get("n"),
            "host": d.get("hostname"), "backend": d.get("backend"), "gpus": d.get("gpus_requested"),
            "timestamp": d.get("timestamp"), "job_median_s": med,
            "gflops": d.get("flops", 0) / (med * 1e9), "reps": len(jobs),
            "file": os.path.basename(f),
        })
    return sorted(out, key=lambda x: (x["scenario"] or "", x["n"] or 0, x["timestamp"] or ""))


def validate_submit(payload):
    scenario = payload.get("scenario")
    if scenario not in NODES:
        return None, "cenario invalido"
    dims = payload.get("dims") or [512, 1024]
    try:
        dims = [int(x) for x in dims]
    except Exception:
        return None, "dimensoes invalidas"
    blocks = int(payload.get("blocks", 4))
    reps = int(payload.get("reps", 5))
    warmup = int(payload.get("warmup", 1))
    threads = int(payload.get("threads", 4 if BACKEND[scenario] == "cpu" else 1))
    partitions = int(payload.get("partitions", 4 if BACKEND[scenario] == "cpu" else max(1, GPUS[scenario])))
    if blocks < 1 or threads < 1 or partitions < 1 or reps < 1:
        return None, "parametros devem ser positivos"
    for n in dims:
        if n < 128 or n > 16384 or n % blocks != 0:
            return None, f"dimensao {n} invalida (128..16384 e divisivel por {blocks})"
    if BACKEND[scenario] == "cpu" and partitions != 4:
        pass  # allowed, but document; keep any positive value
    cmd = ["sbatch", "--parsable", f"--partition={PARTITION[scenario]}", f"--nodes=1",
           f"--ntasks=1", f"-w", NODES[scenario],
           f"--cpus-per-task={16 if BACKEND[scenario] == 'cpu' else 8}",
           "--mem=64G", "--time=01:00:00"]
    if GPUS[scenario] > 0:
        cmd.append(f"--gres=gpu:{GPUS[scenario]}")
    export = (f"ALL,SCENARIO={scenario},BACKEND={BACKEND[scenario]},GPUS={GPUS[scenario]},"
              f"DIMS=\"{' '.join(str(n) for n in dims)}\",THREADS={threads},"
              f"PARTITIONS={partitions},BLOCKS={blocks},REPS={reps},WARMUP={warmup},VALIDATE=true")
    cmd += [f"--export={export}", os.path.join(ROOT, "scripts", "benchmark_job.sbatch")]
    return cmd, None


class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _file(self, path, ctype):
        if not os.path.isfile(path):
            self.send_error(404)
            return
        with open(path, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            self._file(os.path.join(STATIC, "index.html"), "text/html; charset=utf-8")
        elif u.path == "/api/status":
            self._json(status())
        elif u.path == "/api/results":
            p = os.path.join(CONS, "consolidated.json")
            if os.path.isfile(p):
                self._file(p, "application/json")
            else:
                self._json({"detail": "sem resultados consolidados; execute scripts/generate_reports.py"})
        elif u.path == "/api/history":
            self._json(history())
        elif u.path.startswith("/api/logs/"):
            jid = u.path.rsplit("/", 1)[-1]
            if not re.match(r"^\d+$", jid):
                self.send_error(400)
                return
            self._file(os.path.join(RAW, f"job-{jid}.out"), "text/plain; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/api/submit":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length).decode() or "{}")
        except Exception:
            self._json({"error": "JSON invalido"}, 400)
            return
        cmd, err = validate_submit(payload)
        if err:
            self._json({"error": err}, 400)
            return
        out = run(cmd, timeout=20).strip()
        m = re.search(r"(\d+)", out)
        if not m:
            self._json({"error": f"falha ao submeter: {out}"}, 500)
            return
        self._json({"job_id": m.group(1), "command": " ".join(cmd)})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Serving on port {port} (root={ROOT})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
