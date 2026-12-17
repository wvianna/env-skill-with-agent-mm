#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <chrono>
#include "../common/matrix_gen.h"
#include "cpu_backend.h"
#include "../gpu/gpu_backend.h"

static double now_s() {
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

int main(int argc, char **argv) {
    std::string backend = "cpu";
    int n = 512, threads = 1, device = 0, reps = 3, warmup = 1;
    unsigned seed = 42;
    bool validate = false;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto val = [&]() -> const char * { return (i + 1 < argc) ? argv[++i] : ""; };
        if (a == "--backend") backend = val();
        else if (a == "--n") n = atoi(val());
        else if (a == "--threads") threads = atoi(val());
        else if (a == "--device") device = atoi(val());
        else if (a == "--reps") reps = atoi(val());
        else if (a == "--warmup") warmup = atoi(val());
        else if (a == "--seed") seed = (unsigned)atoi(val());
        else if (a == "--validate") validate = true;
    }
    size_t nn = (size_t)n * n;
    std::vector<float> A(nn), B(nn), C(nn);
    double t0 = now_s();
    gen_matrix(A.data(), nn, seed);
    gen_matrix(B.data(), nn, seed * 2654435761u + 1u);
    double t1 = now_s();

    double flops = 2.0 * (double)n * (double)n * (double)n;
    printf("{\"backend\":\"%s\",\"n\":%d,\"threads\":%d,\"device\":%d,\"seed\":%u,\"data_s\":%.6f,",
           backend.c_str(), n, threads, device, seed, t1 - t0);
    printf("\"compute_ns\":[");
    bool first = true;
    double best_gflops = 0;
    for (int r = 0; r < warmup + reps; ++r) {
        bool record = r >= warmup;
        if (backend == "cpu") {
            long long ns = cpu_gemm_f32(n, n, n, A.data(), B.data(), C.data(), threads, nullptr, nullptr);
            if (record) { printf("%s%lld", first ? "" : ",", ns); first = false;
                double g = flops / ((double)ns * 1.0) ; if (g > best_gflops) best_gflops = g; }
        } else {
            GpuTimings t = gpu_gemm_f32(device, n, n, n, A.data(), B.data(), C.data());
            if (t.status != 0) { fprintf(stderr, "gpu error status=%d\n", t.status); return 2; }
            if (record) { printf("%s%lld", first ? "" : ",", t.total_ns); first = false;
                double g = flops / (double)t.total_ns; if (g > best_gflops) best_gflops = g; }
        }
    }
    printf("],\"requests\":[");
    // GPU detailed timings (one request for JSON).
    if (backend == "gpu") {
        GpuTimings t = gpu_gemm_f32(device, n, n, n, A.data(), B.data(), C.data());
        printf("{\"h2d_ns\":%lld,\"kernel_ns\":%lld,\"d2h_ns\":%lld,\"total_ns\":%lld,\"device\":%d}",
               t.h2d_ns, t.kernel_ns, t.d2h_ns, t.total_ns, t.device);
    }
    printf("],\"flops\":%.0f", flops);
    if (validate && n <= 1024) {
        std::vector<double> ref(nn);
        gemm_ref_double(n, n, n, A.data(), B.data(), ref.data());
        ErrorStats e = compare_double(n, n, C.data(), ref.data());
        printf(",\"validate\":{\"max_abs\":%.9g,\"max_rel\":%.9g,\"frob_err\":%.9g,\"frob_ref\":%.9g,\"frob_rel\":%.9g}",
               e.max_abs, e.max_rel, e.frob_err, e.frob_ref, e.frob_err / (e.frob_ref > 0 ? e.frob_ref : 1));
    }
    printf("}\n");
    return 0;
}
