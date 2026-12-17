import java.io.*;
import java.net.InetAddress;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

import org.apache.spark.SparkConf;
import org.apache.spark.TaskContext;
import org.apache.spark.api.java.JavaPairRDD;
import org.apache.spark.api.java.JavaSparkContext;
import org.apache.spark.api.java.function.PairFlatMapFunction;
import scala.Tuple2;

public class SparkBench implements Serializable {

    static class Block implements Serializable {
        int ib, jb;
        Block(int ib, int jb) { this.ib = ib; this.jb = jb; }
    }

    static class BlockResult implements Serializable {
        int blockId;
        int device;
        long computeNs, h2dNs, kernelNs, d2hNs;
        double checksumSum, checksumSq;
        float[] cBlock; // only when validating
    }

    static long nowNs() { return System.nanoTime(); }

    public static void main(String[] args) throws Exception {
        long tProcessStart = nowNs();
        Map<String, String> a = new HashMap<>();
        for (int i = 0; i < args.length; i++) {
            if (args[i].startsWith("--")) {
                String k = args[i].substring(2);
                if (i + 1 < args.length && !args[i + 1].startsWith("--")) a.put(k, args[++i]);
                else a.put(k, "true");
            }
        }
        String scenario = a.getOrDefault("scenario", "E0");
        String backend = a.getOrDefault("backend", "cpu");
        int gpus = Integer.parseInt(a.getOrDefault("gpus", "0"));
        int n = Integer.parseInt(a.getOrDefault("n", "512"));
        int grid = Integer.parseInt(a.getOrDefault("blocks", "8"));
        int threads = Integer.parseInt(a.getOrDefault("threads", "1"));
        int reps = Integer.parseInt(a.getOrDefault("reps", "5"));
        int warmup = Integer.parseInt(a.getOrDefault("warmup", "1"));
        int seed = Integer.parseInt(a.getOrDefault("seed", "42"));
        int partitions = Integer.parseInt(a.getOrDefault("partitions",
                backend.equals("cpu") ? String.valueOf(grid * grid) : String.valueOf(Math.max(1, gpus))));
        boolean validate = Boolean.parseBoolean(a.getOrDefault("validate", "false"));
        String outPath = a.get("out");
        String runId = a.getOrDefault("run-id", scenario + "-" + System.currentTimeMillis());
        int refThreads = Integer.parseInt(a.getOrDefault("ref-threads", "8"));

        if (n % grid != 0) throw new IllegalArgumentException("n must be divisible by blocks grid");
        int bs = n / grid;

        // --- data generation (deterministic, outside compute timing) ---
        long td0 = nowNs();
        float[] A = MatrixGen.generate((long) n * n, seed);
        float[] B = MatrixGen.generate((long) n * n, MatrixGen.seedB(seed));
        long dataGenNs = nowNs() - td0;

        // --- Spark init ---
        long ts0 = nowNs();
        SparkConf conf = new SparkConf().setAppName("MatrixBench-" + scenario);
        conf.setIfMissing("spark.master", "local[" + Math.max(1, partitions) + "]");
        conf.set("spark.ui.enabled", "false");
        String master0 = conf.get("spark.master", "local");
        if (master0.startsWith("local")) {
            conf.set("spark.driver.bindAddress", "127.0.0.1");
            conf.set("spark.driver.host", "127.0.0.1");
        }
        JavaSparkContext sc = new JavaSparkContext(conf);
        long sparkInitNs = nowNs() - ts0;

        final boolean doValidate = validate;
        final float[][] bA = {A};
        final float[][] bB = {B};
        final int finalN = n, finalBs = bs, finalGrid = grid, finalThreads = threads, finalGpus = gpus;
        org.apache.spark.broadcast.Broadcast<float[]> bcA = sc.broadcast(A);
        org.apache.spark.broadcast.Broadcast<float[]> bcB = sc.broadcast(B);

        List<Block> blocks = new ArrayList<>();
        for (int ib = 0; ib < grid; ib++)
            for (int jb = 0; jb < grid; jb++) blocks.add(new Block(ib, jb));

        PairFlatMapFunction<Iterator<Block>, Integer, BlockResult> fn = iter -> {
            TaskContext tc = TaskContext.get();
            int pid = tc != null ? tc.partitionId() : 0;
            int device = backend.equals("gpu") ? (pid % finalGpus) : -1;
            float[] gA = bcA.value();
            float[] gB = bcB.value();
            List<Tuple2<Integer, BlockResult>> outList = new ArrayList<>();
            while (iter.hasNext()) {
                Block b = iter.next();
                float[] ab = new float[finalBs * finalN];
                for (int r = 0; r < finalBs; r++)
                    System.arraycopy(gA, (b.ib * finalBs + r) * finalN, ab, r * finalN, finalN);
                float[] bb = new float[finalN * finalBs];
                for (int r = 0; r < finalN; r++)
                    System.arraycopy(gB, r * finalN + b.jb * finalBs, bb, r * finalBs, finalBs);
                float[] cb = new float[finalBs * finalBs];
                BlockResult br = new BlockResult();
                br.blockId = b.ib * finalGrid + b.jb;
                br.device = device;
                if (backend.equals("gpu")) {
                    long[] t = MatrixNative.gpuGemm(device, finalBs, finalBs, finalN, ab, bb, cb);
                    br.h2dNs = t[0]; br.kernelNs = t[1]; br.d2hNs = t[2];
                    br.computeNs = t[0] + t[1] + t[2];
                } else {
                    long[] t = MatrixNative.cpuGemm(finalBs, finalBs, finalN, ab, bb, cb, finalThreads);
                    br.computeNs = t[0];
                }
                double s = 0, sq = 0;
                for (float v : cb) { s += v; sq += (double) v * v; }
                br.checksumSum = s; br.checksumSq = sq;
                if (doValidate) br.cBlock = cb;
                outList.add(new Tuple2<>(b.ib * finalGrid + b.jb, br));
            }
            return outList.iterator();
        };

        JavaPairRDD<Integer, BlockResult> rdd = sc.parallelize(blocks, partitions).mapPartitionsToPair(fn, true);

        // --- warmup ---
        long w0 = nowNs();
        List<Tuple2<Integer, BlockResult>> warm = rdd.collect();
        long warmupJobNs = nowNs() - w0;
        if (warm.size() != grid * grid) throw new IllegalStateException("warmup blocks=" + warm.size());

        // --- repetitions ---
        List<Map<String, Object>> repResults = new ArrayList<>();
        List<Long> jobNsList = new ArrayList<>();
        double flops = 2.0 * n * n * (double) n;
        for (int r = 0; r < reps; r++) {
            long j0 = nowNs();
            List<Tuple2<Integer, BlockResult>> res = rdd.collect();
            long jobNs = nowNs() - j0;
            if (res.size() != grid * grid) throw new IllegalStateException("blocks=" + res.size());
            long sumCompute = 0, sumH2d = 0, sumKernel = 0, sumD2h = 0;
            double sumChk = 0, sqChk = 0;
            Map<Integer, Integer> perDev = new TreeMap<>();
            for (Tuple2<Integer, BlockResult> t : res) {
                BlockResult br = t._2;
                sumCompute += br.computeNs;
                sumH2d += br.h2dNs; sumKernel += br.kernelNs; sumD2h += br.d2hNs;
                sumChk += br.checksumSum; sqChk += br.checksumSq;
                if (br.device >= 0) perDev.merge(br.device, 1, Integer::sum);
            }
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("rep", r);
            m.put("job_ns", jobNs);
            m.put("sum_compute_ns", sumCompute);
            m.put("sum_h2d_ns", sumH2d);
            m.put("sum_kernel_ns", sumKernel);
            m.put("sum_d2h_ns", sumD2h);
            m.put("gflops_job", flops / (double) jobNs);
            m.put("gflops_compute", flops / (double) Math.max(1, sumCompute));
            m.put("checksum_sum", sumChk);
            m.put("checksum_sq", sqChk);
            m.put("blocks_per_device", perDev);
            repResults.add(m);
            jobNsList.add(jobNs);
        }

        // --- optional numerical validation (collects C blocks and compares with full CPU OpenBLAS) ---
        Map<String, Object> validation = null;
        long collectNs = 0;
        if (validate) {
            List<Tuple2<Integer, BlockResult>> res = rdd.collect();
            float[] C = new float[n * n];
            for (Tuple2<Integer, BlockResult> t : res) {
                int id = t._1;
                int ib = id / grid, jb = id % grid;
                float[] cb = t._2.cBlock;
                for (int r = 0; r < bs; r++)
                    System.arraycopy(cb, r * bs, C, (ib * bs + r) * n + jb * bs, bs);
            }
            collectNs = jobNsList.isEmpty() ? 0 : 0;
            float[] ref = new float[n * n];
            long v0 = nowNs();
            MatrixNative.cpuGemm(n, n, n, A, B, ref, refThreads);
            long refNs = nowNs() - v0;
            double maxAbs = 0, maxRel = 0, se = 0, sr = 0;
            for (int i = 0; i < C.length; i++) {
                double d = Math.abs((double) C[i] - (double) ref[i]);
                if (d > maxAbs) maxAbs = d;
                double den = Math.abs((double) ref[i]) > 1e-12 ? Math.abs((double) ref[i]) : 1e-12;
                if (d / den > maxRel) maxRel = d / den;
                se += d * d; sr += (double) ref[i] * ref[i];
            }
            validation = new LinkedHashMap<>();
            validation.put("reference", "OpenBLAS full CPU (same driver)");
            validation.put("max_abs", maxAbs);
            validation.put("max_rel", maxRel);
            validation.put("frob_err", Math.sqrt(se));
            validation.put("frob_ref", Math.sqrt(sr));
            validation.put("frob_rel", Math.sqrt(se) / Math.max(1e-300, Math.sqrt(sr)));
            validation.put("validation_compute_ns", refNs);
        }

        long totalNs = nowNs() - tProcessStart;
        String hostname = "unknown";
        try { hostname = InetAddress.getLocalHost().getHostName(); } catch (Exception ignored) {}
        int gpuVisible = -1;
        String gpuInfo = "";
        if (backend.equals("gpu")) {
            try { gpuVisible = MatrixNative.gpuCount(); gpuInfo = MatrixNative.gpuInfo(); } catch (Throwable t) { gpuInfo = "ERR:" + t; }
        }

        StringBuilder sb = new StringBuilder();
        sb.append("{\n");
        sb.append("  \"run_id\": \"").append(runId).append("\",\n");
        sb.append("  \"scenario\": \"").append(scenario).append("\",\n");
        sb.append("  \"timestamp\": \"").append(Instant.now().toString()).append("\",\n");
        sb.append("  \"hostname\": \"").append(hostname).append("\",\n");
        sb.append("  \"backend\": \"").append(backend).append("\",\n");
        sb.append("  \"gpus_requested\": ").append(gpus).append(",\n");
        sb.append("  \"gpus_visible\": ").append(gpuVisible).append(",\n");
        sb.append("  \"gpu_info\": \"").append(gpuInfo.replace("\"", "'")).append("\",\n");
        sb.append("  \"n\": ").append(n).append(",\n");
        sb.append("  \"blocks_grid\": ").append(grid).append(",\n");
        sb.append("  \"block_size\": ").append(bs).append(",\n");
        sb.append("  \"partitions\": ").append(partitions).append(",\n");
        sb.append("  \"threads\": ").append(threads).append(",\n");
        sb.append("  \"seed\": ").append(seed).append(",\n");
        sb.append("  \"reps\": ").append(reps).append(",\n");
        sb.append("  \"warmup\": ").append(warmup).append(",\n");
        sb.append("  \"spark_version\": \"").append(sc.version()).append("\",\n");
        sb.append("  \"spark_master\": \"").append(conf.get("spark.master", "?")).append("\",\n");
        sb.append("  \"java_version\": \"").append(System.getProperty("java.version")).append("\",\n");
        sb.append("  \"available_cpus\": ").append(Runtime.getRuntime().availableProcessors()).append(",\n");
        sb.append("  \"flops\": ").append(String.format(Locale.ROOT, "%.0f", flops)).append(",\n");
        sb.append("  \"times_ns\": {\"spark_init\": ").append(sparkInitNs)
          .append(", \"data_gen\": ").append(dataGenNs)
          .append(", \"warmup_job\": ").append(warmupJobNs)
          .append(", \"total\": ").append(totalNs).append("},\n");
        sb.append("  \"repetitions\": [\n");
        for (int i = 0; i < repResults.size(); i++) {
            Map<String, Object> m = repResults.get(i);
            sb.append("    {\"rep\": ").append(m.get("rep"))
              .append(", \"job_ns\": ").append(m.get("job_ns"))
              .append(", \"sum_compute_ns\": ").append(m.get("sum_compute_ns"))
              .append(", \"sum_h2d_ns\": ").append(m.get("sum_h2d_ns"))
              .append(", \"sum_kernel_ns\": ").append(m.get("sum_kernel_ns"))
              .append(", \"sum_d2h_ns\": ").append(m.get("sum_d2h_ns"));
            sb.append(String.format(Locale.ROOT, ", \"gflops_job\": %.4f, \"gflops_compute\": %.4f",
                    m.get("gflops_job"), m.get("gflops_compute")));
            sb.append(", \"checksum_sum\": ").append(String.format(Locale.ROOT, "%.9g", m.get("checksum_sum")))
              .append(", \"checksum_sq\": ").append(String.format(Locale.ROOT, "%.9g", m.get("checksum_sq")));
            sb.append(", \"blocks_per_device\": {");
            int pidx = 0;
            @SuppressWarnings("unchecked")
            Map<Integer, Integer> pm = (Map<Integer, Integer>) m.get("blocks_per_device");
            for (Map.Entry<Integer, Integer> pe : pm.entrySet()) {
                sb.append(pidx++ > 0 ? "," : "").append("\"").append(pe.getKey()).append("\":").append(pe.getValue());
            }
            sb.append("}}").append(i + 1 < repResults.size() ? "," : "").append("\n");
        }
        sb.append("  ]");
        if (validation != null) {
            sb.append(",\n  \"validation\": {\n");
            int idx = 0;
            for (Map.Entry<String, Object> e : validation.entrySet()) {
                sb.append("    \"").append(e.getKey()).append("\": ");
                Object v = e.getValue();
                if (v instanceof Double) sb.append(String.format(Locale.ROOT, "%.9g", (Double) v));
                else if (v instanceof Number) sb.append(v.toString());
                else sb.append("\"").append(v).append("\"");
                sb.append(++idx < validation.size() ? ",\n" : "\n");
            }
            sb.append("  }");
        }
        sb.append("\n}\n");

        if (outPath != null) {
            Files.write(Paths.get(outPath), sb.toString().getBytes());
        } else {
            System.out.println(sb);
        }
        System.out.println("RUN_DONE " + runId + " total_s=" + (totalNs / 1e9));
        sc.stop();
    }
}
