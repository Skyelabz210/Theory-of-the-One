/* gen_q_series.c -- the order-5 and order-7 series of the register times (q;q), and their pieces from the one series, modulo one prime.
   Rows written (u32, N+1 each): (q;q); Q:f0 f1 psi0 psi1 F0 F1 chi0 chi1 G0 G1 G2; then Q:[c q^s g(q^a; q^m)] for the same eleven.
   chi0, chi1 by the relation chi0 = 2 F0 - phi0(-q), chi1 = 2 F1 + phi1(-q)/q (checked against the direct series to 480,000 in both lanes).
   Integers modulo the prime only. Usage: gen PRIME N OUTFILE */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint32_t u32;
typedef uint64_t u64;
static u32 P;
static int N;
static inline u32 addm(u32 a, u32 b) { u32 s = a + b; return s >= P ? s - P : s; }
static inline u32 subm(u32 a, u32 b) { return a >= b ? a - b : a + P - b; }
static void div1m(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = addm(T[t], T[t - j]); }
static void div1p(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = subm(T[t], T[t - j]); }
static void mul1m(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = subm(T[t], T[t - j]); }
static void mul1p(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = addm(T[t], T[t - j]); }
static int shiftq(u32 *T, int lo, long e) {
    if ((long)lo + e > N) return N + 1;
    memmove(T + lo + e, T + lo, (size_t)(N + 1 - lo - e) * sizeof(u32));
    memset(T + lo, 0, (size_t)e * sizeof(u32));
    return lo + (int)e;
}
static void acc(u32 *tot, const u32 *T, int lo, int sign) {
    if (sign > 0) for (int t = lo; t <= N; t++) tot[t] = addm(tot[t], T[t]);
    else for (int t = lo; t <= N; t++) tot[t] = subm(tot[t], T[t]);
}
static u32 *zeros(void) { return (u32 *)calloc((size_t)N + 1, sizeof(u32)); }
static u32 *ser_f(int which) {            /* f0 = sum q^(n^2)/(-q;q)_n,  f1 = sum q^(n(n+1))/(-q;q)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 2 * n : 2 * n - 1); if (lo > N) break; div1p(T, lo, (int)n); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *ser_psi(int which) {          /* psi0 = sum q^((n+1)(n+2)/2) (-q;q)_n,  psi1 = sum q^(n(n+1)/2) (-q;q)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; if (!which) lo = shiftq(T, lo, 1); acc(tot, T, lo, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? n : n + 1); if (lo > N) break; mul1p(T, lo, (int)n); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *bigF(int which) {             /* F0 = sum q^(2n^2)/(q;q^2)_n,  F1 = sum q^(2n(n+1))/(q;q^2)_(n+1) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; if (which) div1m(T, 0, 1); acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 4 * n : 4 * n - 2); if (lo > N) break; div1m(T, lo, (int)(which ? 2 * n + 1 : 2 * n - 1)); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *phi_minus(int which) {        /* phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n ;  phi1(-q)/q = - sum (-1)^n q^(n^2+2n) (q;q^2)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0, sign = which ? -1 : 1; T[0] = 1; acc(tot, T, 0, sign);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break; mul1m(T, lo, (int)(2 * n - 1)); sign = -sign; acc(tot, T, lo, sign); }
    free(T); return tot;
}
static u32 *chi(int which) {
    u32 *F = bigF(which), *ph = phi_minus(which), *out = zeros();
    for (int t = 0; t <= N; t++) { u32 two = addm(F[t], F[t]); out[t] = which ? addm(two, ph[t]) : subm(two, ph[t]); }
    free(F); free(ph); return out;
}
static u32 *ser_G(int i) {                /* order 7: G0 = sum q^(n^2)/(q^(n+1);q)_n, G1 = sum_(n>=1) q^(n^2)/(q^n;q)_n, G2 = sum q^(n(n+1))/(q^(n+1);q)_(n+1) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; long n0 = 0; T[0] = 1;
    if (i == 1) { lo = shiftq(T, lo, 1); div1m(T, lo, 1); n0 = 1; }
    if (i == 2) div1m(T, 0, 1);
    acc(tot, T, lo, 1);
    for (long n = n0 + 1;; n++) {
        lo = shiftq(T, lo, i == 2 ? 2 * n : 2 * n - 1); if (lo > N) break;
        if (i == 0) { mul1m(T, lo, (int)n); div1m(T, lo, (int)(2 * n - 1)); div1m(T, lo, (int)(2 * n)); }
        if (i == 1) { mul1m(T, lo, (int)(n - 1)); div1m(T, lo, (int)(2 * n - 2)); div1m(T, lo, (int)(2 * n - 1)); }
        if (i == 2) { mul1m(T, lo, (int)n); div1m(T, lo, (int)(2 * n)); div1m(T, lo, (int)(2 * n + 1)); }
        acc(tot, T, lo, 1);
    }
    free(T); return tot;
}
static u32 *piece(int c, int s, int a, int m) {   /* c q^s g(q^a; q^m) */
    u32 *T = zeros(), *tot = zeros(), *out = zeros(); int lo = 0; T[0] = 1; div1m(T, 0, a); div1m(T, 0, m - a); acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2L * m * n); if (lo > N) break; div1m(T, lo, (int)(m * n + a)); div1m(T, lo, (int)(m * n + m - a)); acc(tot, T, lo, 1); }
    u32 cc = c >= 0 ? (u32)c : P - (u32)(-c);
    for (int t = s; t <= N; t++) out[t] = (u32)((u64)cc * tot[t - s] % P);
    free(T); free(tot); return out;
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
static void put(FILE *f, u32 *A, int times_euler) {
    u32 *q = times_euler ? euler_times(A) : A;
    fwrite(q, sizeof(u32), (size_t)N + 1, f);
    if (times_euler) free(q);
    free(A);
}
int main(int argc, char **argv) {
    if (argc < 4) return 2;
    P = (u32)strtoul(argv[1], 0, 10); N = atoi(argv[2]);
    FILE *f = fopen(argv[3], "wb"); if (!f) return 3;
    u32 *one = zeros(); one[0] = 1; put(f, one, 1);
    put(f, ser_f(0), 1); put(f, ser_f(1), 1); put(f, ser_psi(0), 1); put(f, ser_psi(1), 1);
    put(f, bigF(0), 1); put(f, bigF(1), 1); put(f, chi(0), 1); put(f, chi(1), 1);
    put(f, ser_G(0), 1); put(f, ser_G(1), 1); put(f, ser_G(2), 1);
    put(f, piece(-2, 2, 2, 10), 1); put(f, piece(-2, 3, 4, 10), 1); put(f, piece(1, 2, 2, 10), 1); put(f, piece(1, 3, 4, 10), 1);
    put(f, piece(1, 1, 1, 5), 1); put(f, piece(1, 1, 2, 5), 1); put(f, piece(3, 1, 1, 5), 1); put(f, piece(3, 1, 2, 5), 1);
    put(f, piece(2, 1, 1, 7), 1); put(f, piece(2, 2, 2, 7), 1); put(f, piece(2, 2, 3, 7), 1);
    fclose(f);
    printf("prime %u: 23 rows of %d written\n", P, N + 1);
    return 0;
}
