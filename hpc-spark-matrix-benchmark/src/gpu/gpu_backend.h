#pragma once
#include <cstdint>
#include <cstdio>

struct GpuTimings {
    long long h2d_ns;
    long long kernel_ns;
    long long d2h_ns;
    long long total_ns;
    int device;
    int status; // 0 ok, else CUDA/cuBLAS error code
};

GpuTimings gpu_gemm_f32(int device, int m, int n, int k, const float *a, const float *b, float *c);
int gpu_device_count();
int gpu_device_info(int device, char *name, size_t name_len, size_t *total_mem_bytes);
