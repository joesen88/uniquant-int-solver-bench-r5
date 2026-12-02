import array, ctypes, os, time

lib = ctypes.CDLL(os.path.abspath("libkernel_r5.so"))
lib.step_1d_r5.argtypes = [ctypes.POINTER(ctypes.c_int64), ctypes.c_int, ctypes.c_int]
lib.step_1d_r5.restype = ctypes.c_int64
lib.step_2d_r5.argtypes = [ctypes.POINTER(ctypes.c_int64), ctypes.c_int, ctypes.c_int]
lib.step_2d_r5.restype = ctypes.c_int64

def bench_1d_r5(steps=200_000, half_n=33):
    full_n = 2 * half_n - 1
    m = array.array("d", [1000.0 + (half_n - abs(i - (half_n - 1))) * 25.0 for i in range(full_n)])
    nxt = array.array("d", m)
    a, c = 0.14285714285714285, 1.0 - 2.0 * 0.14285714285714285
    t0 = time.perf_counter()
    for _ in range(steps):
        nxt[0] = (1.0 - a) * m[0] + a * m[1]
        for i in range(1, full_n - 1): nxt[i] = a * m[i - 1] + c * m[i] + a * m[i + 1]
        nxt[full_n - 1] = a * m[full_n - 2] + (1.0 - a) * m[full_n - 1]
        m, nxt = nxt, m
    f_ms = (time.perf_counter() - t0) * 1000.0

    arr = (ctypes.c_int64 * half_n)(*[1000 + (half_n - r) * 25 for r in range(half_n)])
    init_i = arr[0] + 2 * sum(arr[1:])
    t0 = time.perf_counter()
    end_i = lib.step_1d_r5(arr, half_n, steps)
    r5_ms = (time.perf_counter() - t0) * 1000.0
    return ("1. 1D Thermal Pipe (200k)", f_ms, r5_ms, abs(end_i - init_i))

def bench_2d_r5(steps=10_000, half_n=17):
    full_n = 2 * half_n - 1
    g = [[1000.0 + (half_n - abs(x - (half_n - 1))) * 10.0 for x in range(full_n)] for _ in range(full_n)]
    a = 0.125
    t0 = time.perf_counter()
    for _ in range(steps):
        for y in range(full_n):
            gy = g[y]
            for x in range(full_n - 1): d = (gy[x] - gy[x + 1]) * a; gy[x] -= d; gy[x + 1] += d
        for y in range(full_n - 1):
            gy0, gy1 = g[y], g[y + 1]
            for x in range(full_n): d = (gy0[x] - gy1[x]) * a; gy0[x] -= d; gy1[x] += d
    f_ms = (time.perf_counter() - t0) * 1000.0

    arr = (ctypes.c_int64 * (half_n * half_n))(*[1000 + (half_n - (idx % half_n)) * 10 for idx in range(half_n * half_n)])
    init_i = arr[0] + 2 * sum(arr[1:half_n]) + 2 * sum(arr[y * half_n] for y in range(1, half_n)) + 4 * sum(sum(arr[y * half_n + 1:(y + 1) * half_n]) for y in range(1, half_n))
    t0 = time.perf_counter()
    end_i = lib.step_2d_r5(arr, half_n, steps)
    r5_ms = (time.perf_counter() - t0) * 1000.0
    return ("2. 2D Chip Heat Grid (10k)", f_ms, r5_ms, abs(end_i - init_i))

if __name__ == "__main__":
    print(f"{'Benchmark Case':<27} | {'Float64':>8} | {'R5 (-O0)':>9} | {'Speedup':>8} | {'Drift':>6}")
    print("-" * 70)
    for name, f_ms, r5_ms, d in [bench_1d_r5(), bench_2d_r5()]:
        print(f"{name:<27} | {f_ms:6.1f}ms | {r5_ms:7.2f}ms | {f_ms/r5_ms:7.2f}x | {d:>6}")
