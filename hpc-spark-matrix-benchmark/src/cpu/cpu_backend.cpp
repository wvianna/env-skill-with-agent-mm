#include "cpu_backend.h"
#include <cblas.h>
#include <chrono>
#include <cstdint>
#include <cmath>
#include <mutex>

extern "C" void openblas_set_num_threads(int);

// Set the OpenBLAS thread count once per process. Calling it per task while
// other tasks are inside cblas_sgemm corrupts execution (observed wrong results).
static void cpu_set_threads_once(int threads) {
    static std::once_flag once;
    if (threads > 0) {
        std::call_once(once, [threads]() { openblas_set_num_threads(threads); });
    }
}

long long cpu_gemm_f32(int m, int n, int k, const float *a, const float *b, float *c,
                       int threads, const float *alpha, const float *beta) {
    cpu_set_threads_once(threads);
    float al = alpha ? *alpha : 1.0f;
    float be = beta ? *beta : 0.0f;
    auto t0 = std::chrono::steady_clock::now();
    cblas_sgemm(CblasRowMajor, CblasNoTrans, CblasNoTrans, m, n, k, al, a, k, b, n, be, c, n);
    auto t1 = std::chrono::steady_clock::now();
    return std::chrono::duration_cast<std::chrono::nanoseconds>(t1 - t0).count();
}
