#include <jni.h>
#include <vector>
#include <cstdio>
#include "../cpu/cpu_backend.h"
#include "../gpu/gpu_backend.h"

static jlongArray make_longs(JNIEnv *env, const std::vector<jlong> &v) {
    jlongArray arr = env->NewLongArray((jsize)v.size());
    if (arr) env->SetLongArrayRegion(arr, 0, (jsize)v.size(), v.data());
    return arr;
}

extern "C" {

JNIEXPORT jlongArray JNICALL Java_MatrixNative_cpuGemm(
    JNIEnv *env, jclass, jint m, jint n, jint k,
    jfloatArray aArr, jfloatArray bArr, jfloatArray cArr, jint threads) {
    jfloat *a = (jfloat *)env->GetPrimitiveArrayCritical(aArr, nullptr);
    jfloat *b = (jfloat *)env->GetPrimitiveArrayCritical(bArr, nullptr);
    jfloat *c = (jfloat *)env->GetPrimitiveArrayCritical(cArr, nullptr);
    if (!a || !b || !c) {
        jclass oom = env->FindClass("java/lang/OutOfMemoryError");
        if (oom) env->ThrowNew(oom, "critical array null");
        if (a) env->ReleasePrimitiveArrayCritical(aArr, a, JNI_ABORT);
        if (b) env->ReleasePrimitiveArrayCritical(bArr, b, JNI_ABORT);
        if (c) env->ReleasePrimitiveArrayCritical(cArr, c, 0);
        return nullptr;
    }
    long long ns = cpu_gemm_f32(m, n, k, a, b, c, threads, nullptr, nullptr);
    env->ReleasePrimitiveArrayCritical(aArr, a, JNI_ABORT);
    env->ReleasePrimitiveArrayCritical(bArr, b, JNI_ABORT);
    env->ReleasePrimitiveArrayCritical(cArr, c, 0);
    return make_longs(env, {(jlong)ns});
}

JNIEXPORT jlongArray JNICALL Java_MatrixNative_gpuGemm(
    JNIEnv *env, jclass, jint device, jint m, jint n, jint k,
    jfloatArray aArr, jfloatArray bArr, jfloatArray cArr) {
    jfloat *a = (jfloat *)env->GetPrimitiveArrayCritical(aArr, nullptr);
    jfloat *b = (jfloat *)env->GetPrimitiveArrayCritical(bArr, nullptr);
    jfloat *c = (jfloat *)env->GetPrimitiveArrayCritical(cArr, nullptr);
    if (!a || !b || !c) {
        jclass oom = env->FindClass("java/lang/OutOfMemoryError");
        if (oom) env->ThrowNew(oom, "critical array null");
        if (a) env->ReleasePrimitiveArrayCritical(aArr, a, JNI_ABORT);
        if (b) env->ReleasePrimitiveArrayCritical(bArr, b, JNI_ABORT);
        if (c) env->ReleasePrimitiveArrayCritical(cArr, c, 0);
        return nullptr;
    }
    GpuTimings t = gpu_gemm_f32(device, m, n, k, a, b, c);
    env->ReleasePrimitiveArrayCritical(aArr, a, JNI_ABORT);
    env->ReleasePrimitiveArrayCritical(bArr, b, JNI_ABORT);
    env->ReleasePrimitiveArrayCritical(cArr, c, 0);
    if (t.status != 0) {
        char msg[128];
        std::snprintf(msg, sizeof msg, "gpu_gemm_f32 failed status=%d device=%d", t.status, device);
        jclass re = env->FindClass("java/lang/RuntimeException");
        if (re) env->ThrowNew(re, msg);
        return nullptr;
    }
    return make_longs(env, {(jlong)t.h2d_ns, (jlong)t.kernel_ns, (jlong)t.d2h_ns, (jlong)t.total_ns});
}

JNIEXPORT jint JNICALL Java_MatrixNative_gpuCount(JNIEnv *, jclass) {
    return gpu_device_count();
}

JNIEXPORT jstring JNICALL Java_MatrixNative_gpuInfo(JNIEnv *env, jclass) {
    // Returns "name|total_bytes" per visible device, separated by ';'.
    char buf[4096] = {0};
    size_t used = 0;
    int n = gpu_device_count();
    for (int i = 0; i < n && used + 256 < sizeof buf; ++i) {
        char name[256] = {0};
        size_t mem = 0;
        if (gpu_device_info(i, name, sizeof name, &mem) == 0) {
            used += (size_t)std::snprintf(buf + used, sizeof buf - used, "%s%d:%s|%zu", i ? ";" : "", i, name, mem);
        }
    }
    return env->NewStringUTF(buf);
}

}
