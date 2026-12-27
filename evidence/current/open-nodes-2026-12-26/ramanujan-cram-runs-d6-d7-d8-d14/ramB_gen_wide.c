/* ramB_gen_wide.c -- nodes D6 and D7 of the friction table: the nine named products of Ramanujan's paper 18
   (R18-0221, R18-0229) read on ONE tray, modulus M, at addresses 0 .. N-1.
   Integers only (A1).  Every stored value is an integer in [0, M).  Every step multiplies the series on the tray by
   a sparse series with integer coefficients and reduces once, modulo M, per step:
        f(x^d)   = sum_k (-1)^k x^(d k(3k-1)/2) + (-1)^k x^(d k(3k+1)/2)         (Euler's pentagonal series, k >= 0)
        f(x^d)^3 = sum_k (-1)^k (2k+1) x^(d k(k+1)/2)                              (Jacobi)
   Sums are exact 64-bit integers (|sum| < 2^36 for M < 2^15).  No Garner, no mixed radix, no CRT, no Fermat inverse,
   nothing on the number line: the tray never sees any modulus but its own.
   Products (index: series; the series is x times the product, so address n holds the coefficient of x^n):
        0 tau      = x f^24                     1 Psi_2  = x f(x^12)^2       2 Psi_4 = x f(x^6)^4
        3 Psi_6    = x f(x^4)^6  (= chi)        4 Psi_8  = x f(x^3)^8        5 Psi_12 = x f(x^2)^12 (= Omega)
        6 P        = x f(x^2)^4 f(x^4)^4        7 chi_4  = x f(x)^4 f(x^2)^2 f(x^4)^4
        8 Theta    = x f(x)^8 f(x^2)^8
   usage: ramB_gen_wide M N OUTDIR   ->   OUTDIR/p<i>_m<M>.u16   (little-endian u16, N values, i = 0..8; needs M < 65536)
   build: gcc -O3 -march=native -o ramB_gen_wide ramB_gen_wide.c                                              */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef int32_t i32;
typedef int64_t i64;
typedef struct { int n; int *e; int *c; } Terms;
static i32 MOD;
static Terms F1, F3;

static Terms terms_f(long maxe) {            /* exponents < maxe, ascending: 0, 1, 2, 5, 7, 12, 15, ... signs (-1)^k */
    Terms t; int cap = 8; t.e = malloc(cap * sizeof(int)); t.c = malloc(cap * sizeof(int)); t.n = 0;
    for (long k = 0;; k++) {
        long e1 = k * (3 * k - 1) / 2, e2 = k * (3 * k + 1) / 2;
        if (e1 >= maxe) break;
        for (int w = 0; w < 2; w++) {
            long e = w ? e2 : e1;
            if ((w && k == 0) || e >= maxe) continue;
            if (t.n == cap) { cap *= 2; t.e = realloc(t.e, cap * sizeof(int)); t.c = realloc(t.c, cap * sizeof(int)); }
            t.e[t.n] = (int)e; t.c[t.n] = (k & 1) ? -1 : 1; t.n++;
        }
    }
    return t;
}
static Terms terms_f3(long maxe) {           /* exponents k(k+1)/2 < maxe, coefficients (-1)^k (2k+1) */
    Terms t; int cap = 8; t.e = malloc(cap * sizeof(int)); t.c = malloc(cap * sizeof(int)); t.n = 0;
    for (long k = 0;; k++) {
        long e = k * (k + 1) / 2;
        if (e >= maxe) break;
        if (t.n == cap) { cap *= 2; t.e = realloc(t.e, cap * sizeof(int)); t.c = realloc(t.c, cap * sizeof(int)); }
        t.e[t.n] = (int)e; t.c[t.n] = ((k & 1) ? -1 : 1) * (int)(2 * k + 1); t.n++;
    }
    return t;
}
#define BLK 8192
/* a <- a * T(x^d), truncated to L terms, in place: blocks from the top down, each block written after it is summed */
static void mul_step(i32 *a, int L, const Terms *T, int d) {
    static i64 acc[BLK];
    int nblk = (L + BLK - 1) / BLK;
    for (int b = nblk - 1; b >= 0; b--) {
        int t0 = b * BLK, t1 = t0 + BLK; if (t1 > L) t1 = L;
        int w = t1 - t0;
        for (int i = 0; i < w; i++) acc[i] = 0;
        for (int j = 0; j < T->n; j++) {
            long e = (long)d * T->e[j];
            if (e >= t1) break;
            int ts = (int)(t0 > e ? t0 : e);
            i32 c = T->c[j];
            const i32 *src = a + (ts - e);
            i64 *dst = acc + (ts - t0);
            int cnt = t1 - ts;
            for (int i = 0; i < cnt; i++) dst[i] += (i64)c * (i64)src[i];
        }
        for (int i = 0; i < w; i++) { i64 v = acc[i] % MOD; if (v < 0) v += MOD; a[t0 + i] = (i32)v; }
    }
}
static i32 *init_from(int L, const Terms *T, int d) {   /* the first factor, written directly */
    i32 *a = calloc((size_t)L + 1, sizeof(i32));
    for (int j = 0; j < T->n; j++) {
        long e = (long)d * T->e[j]; if (e >= L) break;
        i64 v = T->c[j] % MOD; if (v < 0) v += MOD; a[e] = (i32)v;
    }
    return a;
}
/* steps: pairs (d, kind) with kind 1 = f, 3 = f^3 */
static i32 *run_steps(int L, const int *st, int ns) {
    i32 *a = init_from(L, st[1] == 3 ? &F3 : &F1, st[0]);
    for (int i = 1; i < ns; i++) mul_step(a, L, st[2 * i + 1] == 3 ? &F3 : &F1, st[2 * i]);
    return a;
}
static int NN;
static void write_product(const char *dir, int idx, i32 M, const i32 *a, int L, int dil) {
    uint16_t *out = calloc((size_t)NN, sizeof(uint16_t));
    for (int j = 0; j < L; j++) { long n = 1 + (long)dil * j; if (n < NN) out[n] = (uint16_t)a[j]; }
    char path[1024]; snprintf(path, sizeof path, "%s/p%d_m%d.u16", dir, idx, (int)M);
    FILE *fo = fopen(path, "wb"); if (!fo) { perror(path); exit(3); }
    fwrite(out, sizeof(uint16_t), (size_t)NN, fo); fclose(fo); free(out);
}
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s M N OUTDIR\n", argv[0]); return 2; }
    MOD = (i32)atoi(argv[1]); NN = atoi(argv[2]); const char *dir = argv[3];
    if (MOD < 2 || MOD >= 65536) { fprintf(stderr, "M must be in [2, 65535]\n"); return 2; }
    F1 = terms_f(NN); F3 = terms_f3(NN);
    int L; i32 *a;
    { int st[] = {1,3, 1,3, 1,3, 1,3, 1,3, 1,3, 1,3, 1,3}; L = NN - 1; a = run_steps(L, st, 8); write_product(dir, 0, MOD, a, L, 1); free(a); }       /* tau: (f^3)^8 */
    { int st[] = {1,1, 1,1}; L = (NN - 2) / 12 + 1; a = run_steps(L, st, 2); write_product(dir, 1, MOD, a, L, 12); free(a); }                       /* f^2 at x^12 */
    { int st[] = {1,3, 1,1}; L = (NN - 2) / 6 + 1; a = run_steps(L, st, 2); write_product(dir, 2, MOD, a, L, 6); free(a); }                         /* f^4 at x^6 */
    { int st[] = {1,3, 1,3}; L = (NN - 2) / 4 + 1; a = run_steps(L, st, 2); write_product(dir, 3, MOD, a, L, 4); free(a); }                         /* f^6 at x^4 */
    { int st[] = {1,3, 1,3, 1,1, 1,1}; L = (NN - 2) / 3 + 1; a = run_steps(L, st, 4); write_product(dir, 4, MOD, a, L, 3); free(a); }             /* f^8 at x^3 */
    { int st[] = {1,3, 1,3, 1,3, 1,3}; L = (NN - 2) / 2 + 1; a = run_steps(L, st, 4); write_product(dir, 5, MOD, a, L, 2); free(a); }             /* f^12 at x^2 */
    { int st[] = {2,3, 2,1, 4,3, 4,1}; L = NN - 1; a = run_steps(L, st, 4); write_product(dir, 6, MOD, a, L, 1); free(a); }                        /* f(x^2)^4 f(x^4)^4 */
    { int st[] = {1,3, 1,1, 2,1, 2,1, 4,3, 4,1}; L = NN - 1; a = run_steps(L, st, 6); write_product(dir, 7, MOD, a, L, 1); free(a); }             /* f^4 f(x^2)^2 f(x^4)^4 */
    { int st[] = {1,3, 1,3, 1,1, 1,1, 2,3, 2,3, 2,1, 2,1}; L = NN - 1; a = run_steps(L, st, 8); write_product(dir, 8, MOD, a, L, 1); free(a); }  /* f^8 f(x^2)^8 */
    printf("tray %d: 9 products of %d addresses written to %s\n", (int)MOD, NN, dir);
    return 0;
}
