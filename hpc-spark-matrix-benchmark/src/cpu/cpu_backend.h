#pragma once
#include <cstdint>

// Row-major C(m x n) = A(m x k) * B(k x n), FP32, OpenBLAS.
long long cpu_gemm_f32(int m, int n, int k, const float *a, const float *b, float *c,
                       int threads, const float *alpha, const float *beta);
