/* d2_chi_by_relation.c -- node D2 of the laws register: chi0 and chi1 of order 5 two ways, modulo one prime.
   way 1 (direct):   chi0 = sum q^n / (q^(n+1);q)_n,   chi1 = sum q^n / (q^(n+1);q)_(n+1),  term by term, about 1.5 N^2 steps
   way 2 (relation): chi0(q) = 2 F0(q) - phi0(-q),     chi1(q) = 2 F1(q) + phi1(-q)/q,       about N^1.5 steps
   Integers modulo the prime only. Usage: d2 PRIME N_DIRECT N_FAST */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
typedef uint32_t u32;
static u32 P;
static int N;
static inline u32 addm(u32 a, u32 b) { u32 s = a + b; return s >= P ? s - P : s; }
static inline u32 subm(u32 a, u32 b) { return a >= b ? a - b : a + P - b; }
static void div1m(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = addm(T[t], T[t - j]); }
static void mul1m(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = subm(T[t], T[t - j]); }
static int shiftq(u32 *T, int lo, int e) {
    if (lo + e > N) return N + 1;
    memmove(T + lo + e, T + lo, (size_t)(N + 1 - lo - e) * sizeof(u32));
    memset(T + lo, 0, (size_t)e * sizeof(u32));
    return lo + e;
}
static void acc(u32 *tot, const u32 *T, int lo, int sign) {
    if (sign > 0) for (int t = lo; t <= N; t++) tot[t] = addm(tot[t], T[t]);
    else for (int t = lo; t <= N; t++) tot[t] = subm(tot[t], T[t]);
}
static u32 *zeros(void) { return (u32 *)calloc((size_t)N + 1, sizeof(u32)); }
static u32 *chi_direct(int which) {
    u32 *T = zeros(), *tot = zeros(); int lo = 0;
    T[0] = 1; if (which) div1m(T, 0, 1);
    acc(tot, T, 0, 1);
    for (int n = 1;; n++) {
        lo = shiftq(T, lo, 1); if (lo > N) break;
        mul1m(T, lo, n); div1m(T, lo, which ? 2 * n : 2 * n - 1); div1m(T, lo, which ? 2 * n + 1 : 2 * n);
        acc(tot, T, lo, 1);
    }
    free(T); return tot;
}
static u32 *bigF(int which) {
    u32 *T = zeros(), *tot = zeros(); int lo = 0;
    T[0] = 1; if (which) div1m(T, 0, 1);
    acc(tot, T, 0, 1);
    for (int n = 1;; n++) {
        lo = shiftq(T, lo, which ? 4 * n : 4 * n - 2); if (lo > N) break;
        div1m(T, lo, which ? 2 * n + 1 : 2 * n - 1);
        acc(tot, T, lo, 1);
    }
    free(T); return tot;
}
/* which = 0: phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n ;  which = 1: phi1(-q)/q = - sum (-1)^n q^(n^2+2n) (q;q^2)_n */
static u32 *phi_minus(int which) {
    u32 *T = zeros(), *tot = zeros(); int lo = 0, sign = which ? -1 : 1;
    T[0] = 1; acc(tot, T, 0, sign);
    for (int n = 1;; n++) {
        lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break;
        mul1m(T, lo, 2 * n - 1); sign = -sign;
        acc(tot, T, lo, sign);
    }
    free(T); return tot;
}
static u32 *by_relation(int which) {
    u32 *F = bigF(which), *ph = phi_minus(which), *out = zeros();
    for (int t = 0; t <= N; t++) { u32 two = addm(F[t], F[t]); out[t] = which ? addm(two, ph[t]) : subm(two, ph[t]); }
    free(F); free(ph); return out;
}
static u32 *euler_times(const u32 *A) {
    u32 *out = zeros();
    for (long k = 0;; k++) {
        long e1 = k * (3 * k - 1) / 2, e2 = k * (3 * k + 1) / 2; if (e1 > N) break;
        int neg = (int)(k & 1);
        for (int pass = 0; pass < 2; pass++) {
            long e = pass ? e2 : e1; if (e > N || (pass && k == 0)) continue;
            if (neg) for (int t = (int)e; t <= N; t++) out[t] = subm(out[t], A[t - e]);
            else for (int t = (int)e; t <= N; t++) out[t] = addm(out[t], A[t - e]);
        }
    }
    return out;
}
int main(int argc, char **argv) {
    if (argc < 4) return 2;
    P = (u32)strtoul(argv[1], 0, 10); int nd = atoi(argv[2]), nf = atoi(argv[3]);
    for (int which = 0; which < 2; which++) {
        N = nd; clock_t t0 = clock();
        u32 *d = chi_direct(which); clock_t t1 = clock();
        u32 *r = by_relation(which); clock_t t2 = clock();
        long bad = 0, nz = 0; for (int t = 0; t <= N; t++) { bad += d[t] != r[t]; nz += d[t] != 0; }
        printf("prime %u  chi%d  terms 0..%d: %ld differ (%ld nonzero);  direct %ld ms, by the relation %ld ms\n", P, which, N, bad, nz,
               (long)((t1 - t0) * 1000 / CLOCKS_PER_SEC), (long)((t2 - t1) * 1000 / CLOCKS_PER_SEC));
        u32 keep = d[N]; d[N] = addm(d[N], 1); long caught = 0; for (int t = 0; t <= N; t++) caught += d[t] != r[t]; d[N] = keep;
        printf("prime %u  chi%d  control, one coefficient of the direct series raised by 1: %ld differ\n", P, which, caught - bad);
        free(d); free(r);
        N = nf; t0 = clock(); r = by_relation(which); u32 *q = euler_times(r); t1 = clock();
        printf("prime %u  Q:chi%d by the relation to q^%d in %ld ms;  Q:chi%d at n = 1000, 100000, %d: %u %u %u\n", P, which, N,
               (long)((t1 - t0) * 1000 / CLOCKS_PER_SEC), which, N, q[1000], q[100000], q[N]);
        free(r); free(q);
    }
    return 0;
}
