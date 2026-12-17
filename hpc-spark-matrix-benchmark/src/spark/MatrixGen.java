// Deterministic generator identical to src/common/matrix_gen.h (C++).
public class MatrixGen {
    public static float[] generate(long count, int seed) {
        float[] out = new float[(int) count];
        int s = seed == 0 ? 1 : seed;
        for (int i = 0; i < out.length; i++) {
            s ^= s << 13;
            s ^= s >>> 17;
            s ^= s << 5;
            long u = s & 0xffffffffL;
            out[i] = (float) (u / 4294967295.0 * 2.0 - 1.0);
        }
        return out;
    }

    public static int seedB(int seedA) {
        return seedA * 0x9E3779B1 + 1;
    }
}
