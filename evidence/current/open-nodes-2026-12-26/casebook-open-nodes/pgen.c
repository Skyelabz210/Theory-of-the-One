// casebookT: p(n) mod L for n = 0..N, blocked pentagonal recurrence (one lane per array).
// build: gcc -O3 -march=native -mprefer-vector-width=512 -DL=17 -o pgen_17 pgen.c
// run:   pgen_17 N out.bin       (out.bin = N+1 bytes, p(n) mod L)
// Recurrence: p[n] = sum_{k>=1} (-1)^(k+1) (p[n-g1(k)] + p[n-g2(k)]), g1 = k(3k-1)/2, g2 = k(3k+1)/2.
// Level 1 (B1): terms with g >= B1 read windows of finished blocks, uint8 adds, flushed to uint16 mod L.
// Level 2 (B2): terms with B2 <= g < B1 per sub-block. Level 3: terms with g < B2 scalar, in order.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <sys/mman.h>
#ifndef L
#error define L (the lane prime), e.g. -DL=17
#endif
#define B1 65536
#define B2 1024
#define LMAX (255 / (L - 1))

static inline void add8(uint8_t *__restrict a, const uint8_t *__restrict w, int len) {
    for (int i = 0; i < len; i++) a[i] = (uint8_t)(a[i] + w[i]);
}
static inline void flush(uint16_t *__restrict a16, uint8_t *__restrict a8, int len) {
    for (int i = 0; i < len; i++) { a16[i] = (uint16_t)((a16[i] + a8[i]) % L); a8[i] = 0; }
}

static uint8_t  acc8p[B1] __attribute__((aligned(64)));
static uint8_t  acc8n[B1] __attribute__((aligned(64)));
static uint16_t acc16p[B1] __attribute__((aligned(64)));
static uint16_t acc16n[B1] __attribute__((aligned(64)));
static uint8_t  m8p[B2] __attribute__((aligned(64)));
static uint8_t  m8n[B2] __attribute__((aligned(64)));
static uint16_t m16p[B2] __attribute__((aligned(64)));
static uint16_t m16n[B2] __attribute__((aligned(64)));

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s N out.bin\n", argv[0]); return 2; }
    long N = atol(argv[1]);
    struct timespec t0, t1; clock_gettime(CLOCK_MONOTONIC, &t0);
    size_t PAD = B1 + 64;
    size_t tot = PAD + (size_t)N + 1 + B1 + 64;
    size_t al = (size_t)1 << 21;
    size_t sz = ((tot + al - 1) / al) * al;
    uint8_t *buf = (uint8_t *)aligned_alloc(al, sz);
    if (!buf) { fprintf(stderr, "alloc failed\n"); return 3; }
    madvise(buf, sz, MADV_HUGEPAGE);
    memset(buf, 0, sz);
    uint8_t *p = buf + PAD;
    long K = 1; while (K * (3 * K - 1) / 2 <= N) K++;
    long *g1 = (long *)malloc((K + 3) * sizeof(long));
    long *g2 = (long *)malloc((K + 3) * sizeof(long));
    for (long k = 1; k < K + 3; k++) { g1[k] = k * (3 * k - 1) / 2; g2[k] = k * (3 * k + 1) / 2; }
    p[0] = 1 % L;
    for (long n0 = 0; n0 <= N; n0 += B1) {
        int len1 = (N + 1 - n0 < B1) ? (int)(N + 1 - n0) : B1;
        long last = n0 + len1 - 1;
        memset(acc8p, 0, len1); memset(acc8n, 0, len1);
        memset(acc16p, 0, (size_t)len1 * 2); memset(acc16n, 0, (size_t)len1 * 2);
        int cp = 0, cn = 0;
        for (long k = 1; k < K + 3; k++) {
            if (g1[k] > last) break;
            for (int t = 0; t < 2; t++) {
                long g = t ? g2[k] : g1[k];
                if (g > last) break;
                if (g < B1) continue;
                const uint8_t *w = p + n0 - g;
                if (k & 1) { add8(acc8p, w, len1); if (++cp == LMAX) { flush(acc16p, acc8p, len1); cp = 0; } }
                else       { add8(acc8n, w, len1); if (++cn == LMAX) { flush(acc16n, acc8n, len1); cn = 0; } }
            }
        }
        if (cp) flush(acc16p, acc8p, len1);
        if (cn) flush(acc16n, acc8n, len1);
        for (int s = 0; s < len1; s += B2) {
            int len2 = (len1 - s < B2) ? len1 - s : B2;
            long ns = n0 + s, lastS = ns + len2 - 1;
            memcpy(m16p, acc16p + s, (size_t)len2 * 2); memcpy(m16n, acc16n + s, (size_t)len2 * 2);
            memset(m8p, 0, len2); memset(m8n, 0, len2);
            int mp = 0, mn = 0;
            for (long k = 1; k < K + 3; k++) {
                if (g1[k] > lastS) break;
                for (int t = 0; t < 2; t++) {
                    long g = t ? g2[k] : g1[k];
                    if (g > lastS) break;
                    if (g < B2 || g >= B1) continue;
                    const uint8_t *w = p + ns - g;
                    if (k & 1) { add8(m8p, w, len2); if (++mp == LMAX) { flush(m16p, m8p, len2); mp = 0; } }
                    else       { add8(m8n, w, len2); if (++mn == LMAX) { flush(m16n, m8n, len2); mn = 0; } }
                }
            }
            if (mp) flush(m16p, m8p, len2);
            if (mn) flush(m16n, m8n, len2);
            for (int i = 0; i < len2; i++) {
                long idx = ns + i;
                if (idx == 0) continue;            /* p(0) = 1 is the seed, not computed */
                int v = (int)m16p[i] - (int)m16n[i];
                for (long k = 1; k < K + 3; k++) {
                    long a = g1[k];
                    if (a > idx || a >= B2) break;
                    int sum = p[idx - a];
                    long b = g2[k];
                    if (b <= idx && b < B2) sum += p[idx - b];
                    v += (k & 1) ? sum : -sum;
                }
                v %= L; if (v < 0) v += L;
                p[idx] = (uint8_t)v;
            }
        }
    }
    FILE *f = fopen(argv[2], "wb");
    if (!f) { fprintf(stderr, "open out failed\n"); return 4; }
    fwrite(p, 1, (size_t)N + 1, f); fclose(f);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double dt = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    fprintf(stderr, "L=%d N=%ld seconds=%.3f\n", L, N, dt);   // timing only, not a result path
    return 0;
}
