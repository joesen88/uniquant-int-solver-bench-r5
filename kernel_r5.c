#include <stdint.h>

int64_t step_1d_r5(int64_t *st, int half_n, int steps) {
    for (int s = 0; s < steps; s++) {
        int64_t d0 = (st[0] - st[1]) >> 3;
        st[0] -= 2 * d0;
        st[1] += d0;
        for (int r = 1; r < half_n - 1; r++) {
            int64_t d = (st[r] - st[r + 1]) >> 3;
            st[r] -= d;
            st[r + 1] += d;
        }
    }
    int64_t tot = st[0];
    for (int r = 1; r < half_n; r++) tot += 2 * st[r];
    return tot;
}

int64_t step_2d_r5(int64_t *q, int half_n, int steps) {
    for (int s = 0; s < steps; s++) {
        for (int y = 0; y < half_n; y++) {
            int base = y * half_n;
            int64_t d0 = (q[base] - q[base + 1]) >> 3;
            q[base] -= 2 * d0;
            q[base + 1] += d0;
            for (int x = 1; x < half_n - 1; x++) {
                int64_t d = (q[base + x] - q[base + x + 1]) >> 3;
                q[base + x] -= d;
                q[base + x + 1] += d;
            }
        }
        for (int x = 0; x < half_n; x++) {
            int64_t d0 = (q[x] - q[half_n + x]) >> 3;
            q[x] -= 2 * d0;
            q[half_n + x] += d0;
            for (int y = 1; y < half_n - 1; y++) {
                int idx = y * half_n + x;
                int64_t d = (q[idx] - q[idx + half_n]) >> 3;
                q[idx] -= d;
                q[idx + half_n] += d;
            }
        }
    }
    int64_t tot = q[0];
    for (int x = 1; x < half_n; x++) tot += 2 * q[x];
    for (int y = 1; y < half_n; y++) {
        tot += 2 * q[y * half_n];
        for (int x = 1; x < half_n; x++) tot += 4 * q[y * half_n + x];
    }
    return tot;
}
