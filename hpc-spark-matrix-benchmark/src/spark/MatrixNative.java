public class MatrixNative {
    static {
        String lib = System.getenv("MATRIX_NATIVE_LIB");
        if (lib == null || lib.isEmpty()) lib = "/home/william.vianna/spack/env-skill-with-agent-mm/hpc-spark-matrix-benchmark/lib/libmatrixbench.so";
        System.load(lib);
    }

    // Returns long[]{computeNs}.
    public static native long[] cpuGemm(int m, int n, int k, float[] a, float[] b, float[] c, int threads);

    // Returns long[]{h2dNs, kernelNs, d2hNs, totalNs}.
    public static native long[] gpuGemm(int device, int m, int n, int k, float[] a, float[] b, float[] c);

    public static native int gpuCount();

    // "dev:name|bytes;dev:name|bytes"
    public static native String gpuInfo();
}
