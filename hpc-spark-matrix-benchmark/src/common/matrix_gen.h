#pragma once
#include <cstdint>
#include <cstddef>
#include <cmath>
#include <vector>

// Deterministic generator shared with the Java side (MatrixGen.java).
inline uint32_t xs32(uint32_t &s) {
    s ^= s << 13; s ^= s >> 17; s ^= s << 5;
    return s;
}

inline void gen_matrix(float *out, size_t n, uint32_t seed) {
    uint32_t s = seed ? seed : 1u;
    for (size_t i = 0; i < n; ++i) {
        uint32_t v = xs32(s);
        out[i] = (float)((double)v / 4294967295.0 * 2.0 - 1.0);
    }
}

// Independent reference: naive triple loop in double precision.
inline void gemm_ref_double(int m, int n, int k, const float *a, const float *b, double *c) {
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < n; ++j) {
            double sum = 0.0;
            for (int p = 0; p < k; ++p) sum += (double)a[(size_t)i * k + p] * (double)b[(size_t)p * n + j];
            c[(size_t)i * n + j] = sum;
        }
}

struct ErrorStats {
    double max_abs;
    double max_rel;
    double frob_err;
    double frob_ref;
};
inline ErrorStats compare_double(int m, int n, const float *c, const double *ref) {
    ErrorStats e{0, 0, 0, 0};
    double se = 0, sr = 0;
    for (size_t i = 0; i < (size_t)m * n; ++i) {
        double d = std::fabs((double)c[i] - ref[i]);
        if (d > e.max_abs) e.max_abs = d;
        double denom = std::fabs(ref[i]) > 1e-12 ? std::fabs(ref[i]) : 1e-12;
        if (d / denom > e.max_rel) e.max_rel = d / denom;
        se += d * d; sr += ref[i] * ref[i];
    }
    e.frob_err = std::sqrt(se);
    e.frob_ref = std::sqrt(sr);
    return e;
}
