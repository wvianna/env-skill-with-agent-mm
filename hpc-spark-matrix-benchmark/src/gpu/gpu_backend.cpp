#include "gpu_backend.h"
#include <cuda_runtime.h>
#include <cublas_v2.h>
#include <map>
#include <cstring>

static cublasHandle_t handle_for(int device, int *status) {
    static std::map<int, cublasHandle_t> handles;
    auto it = handles.find(device);
    if (it != handles.end()) return it->second;
    cudaSetDevice(device);
    cublasHandle_t h = nullptr;
    cublasStatus_t st = cublasCreate(&h);
    if (st != CUBLAS_STATUS_SUCCESS) { *status = 1000 + (int)st; return nullptr; }
    handles[device] = h;
    *status = 0;
    return h;
}

int gpu_device_count() {
    int n = 0;
    if (cudaGetDeviceCount(&n) != cudaSuccess) return -1;
    return n;
}

int gpu_device_info(int device, char *name, size_t name_len, size_t *total_mem_bytes) {
    cudaDeviceProp p;
    if (cudaGetDeviceProperties(&p, device) != cudaSuccess) return -1;
    std::strncpy(name, p.name, name_len - 1);
    name[name_len - 1] = '\0';
    if (total_mem_bytes) *total_mem_bytes = p.totalGlobalMem;
    return 0;
}

// Row-major C(m x n) = A(m x k) * B(k x n) on one GPU, with CUDA-event timings.
GpuTimings gpu_gemm_f32(int device, int m, int n, int k, const float *a, const float *b, float *c) {
    GpuTimings t{0, 0, 0, 0, device, 0};
    int st = 0;
    cublasHandle_t handle = handle_for(device, &st);
    if (!handle) { t.status = st; return t; }

    size_t sa = (size_t)m * k, sb = (size_t)k * n, sc = (size_t)m * n;
    float *da = nullptr, *db = nullptr, *dc = nullptr;
    if (cudaMalloc(&da, sa * sizeof(float)) != cudaSuccess ||
        cudaMalloc(&db, sb * sizeof(float)) != cudaSuccess ||
        cudaMalloc(&dc, sc * sizeof(float)) != cudaSuccess) {
        t.status = 2001;
        if (da) cudaFree(da); if (db) cudaFree(db); if (dc) cudaFree(dc);
        return t;
    }
    cudaStream_t stream = nullptr;
    cudaStreamCreate(&stream);
    cublasSetStream(handle, stream);

    cudaEvent_t e0, e1, e2, e3;
    cudaEventCreate(&e0); cudaEventCreate(&e1); cudaEventCreate(&e2); cudaEventCreate(&e3);

    cudaEventRecord(e0, stream);
    cudaMemcpyAsync(da, a, sa * sizeof(float), cudaMemcpyHostToDevice, stream);
    cudaMemcpyAsync(db, b, sb * sizeof(float), cudaMemcpyHostToDevice, stream);
    cudaEventRecord(e1, stream);

    // Row-major m x k times k x n == column-major (n x k) * (k x m) -> n x m.
    const float alpha = 1.0f, beta = 0.0f;
    cublasStatus_t cs = cublasSgemm(handle, CUBLAS_OP_N, CUBLAS_OP_N,
                                    n, m, k, &alpha,
                                    db, n, da, k, &beta, dc, n);
    cudaEventRecord(e2, stream);
    if (cs != CUBLAS_STATUS_SUCCESS) {
        t.status = 1000 + (int)cs;
        cudaEventDestroy(e0); cudaEventDestroy(e1); cudaEventDestroy(e2); cudaEventDestroy(e3);
        cudaStreamDestroy(stream); cudaFree(da); cudaFree(db); cudaFree(dc);
        return t;
    }
    cudaMemcpyAsync(c, dc, sc * sizeof(float), cudaMemcpyDeviceToHost, stream);
    cudaEventRecord(e3, stream);
    cudaEventSynchronize(e3);

    float ms = 0;
    cudaEventElapsedTime(&ms, e0, e1); t.h2d_ns = (long long)(ms * 1e6f);
    cudaEventElapsedTime(&ms, e1, e2); t.kernel_ns = (long long)(ms * 1e6f);
    cudaEventElapsedTime(&ms, e2, e3); t.d2h_ns = (long long)(ms * 1e6f);
    cudaEventElapsedTime(&ms, e0, e3); t.total_ns = (long long)(ms * 1e6f);

    cudaEventDestroy(e0); cudaEventDestroy(e1); cudaEventDestroy(e2); cudaEventDestroy(e3);
    cudaStreamDestroy(stream);
    cudaFree(da); cudaFree(db); cudaFree(dc);
    t.status = 0;
    return t;
}
