/* gen_extra.c -- the rows the register's generator does not write, exact integers modulo one prime.
   Operations: add, subtract, shift, and the exact division by 4 done on small integers before reduction. No floating point.
   Reads rows 0 (q;q), 5 Q:F0, 6 Q:F1, 7 Q:chi0, 8 Q:chi1 of a shared array file (23 rows x (NFILE+1) u32, little endian; first N+1 entries of each row used).
   Writes 8 rows of N+1 u32:
     0 Q:phi0 by the relation phi0(-q) = 2 F0 - chi0      (divide by (q;q) by the pentagonal recurrence, q -> -q, multiply by (q;q))
     1 Q:phi1 by the relation phi1(-q) = q (chi1 - 2 F1)   (same steps)
     2 Q:phi0 direct from the definition  phi0(q) = sum_n q^(n^2) (-q;q^2)_n
     3 Q:phi1 direct from the definition  phi1(q) = sum_n q^((n+1)^2) (-q;q^2)_n
     4 Q:f   (order 3) direct from  f(q) = sum_n q^(n^2) / (-q;q)_n^2
     5 Q:psi (order 3) direct from  psi(q) = sum_(n>=1) q^(n^2) / (q;q^2)_n
     6 Q:f   (order 3) from Watson's form  (q;q) f(q) = 1 + 4 sum_(m>=1) (-1)^m q^(m(3m+1)/2) / (1 + q^m)
     7 Q:psi (order 3) from f(q) + 4 psi(-q) = theta4(q)^2/(q;q), i.e. (q;q) psi(-q) = (theta4(q)^2 - Q:f)/4, exact in the integers
   Prints the number of differing coefficients for the pairs of rows (0,2) (1,3) (4,6) (5,7) and the number of coefficients at which
   theta4^2 - Q:f is not divisible by 4.
   Usage: gen_extra PRIME N SHARED.bin NFILE OUT.bin */
#define _FILE_OFFSET_BITS 64
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
typedef uint32_t u32;
typedef uint64_t u64;
typedef int64_t i64;
static u32 P;
static int N;
static long ms(void) { return (long)(clock() / (CLOCKS_PER_SEC / 1000)); }
static inline u32 addm(u32 a, u32 b) { u32 s = a + b; return s >= P ? s - P : s; }
static inline u32 subm(u32 a, u32 b) { return a >= b ? a - b : a + P - b; }
static void div1m(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = addm(T[t], T[t - j]); }   /* divide by (1 - q^j) */
static void div1p(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = subm(T[t], T[t - j]); }   /* divide by (1 + q^j) */
static void mul1m(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = subm(T[t], T[t - j]); }   /* multiply by (1 - q^j) */
static void mul1p(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = addm(T[t], T[t - j]); }   /* multiply by (1 + q^j) */
static int shiftq(u32 *T, int lo, long e) {
    if ((long)lo + e > N) return N + 1;
    memmove(T + lo + e, T + lo, (size_t)(N + 1 - lo - e) * sizeof(u32));
    memset(T + lo, 0, (size_t)e * sizeof(u32));
    return lo + (int)e;
}
static void acc(u32 *tot, const u32 *T, int lo) { for (int t = lo; t <= N; t++) tot[t] = addm(tot[t], T[t]); }
static u32 *zeros(void) { return (u32 *)calloc((size_t)N + 1, sizeof(u32)); }
static u32 *euler_times(const u32 *A) {            /* multiply by (q;q) = sum (-1)^k q^(k(3k-+1)/2) */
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
static u32 *euler_div(const u32 *A) {              /* divide by (q;q): R[n] = A[n] + sum_k (-1)^(k+1) (R[n-k(3k-1)/2] + R[n-k(3k+1)/2]); sums of at most ~3300 residues stay far below 2^64 */
    u32 *R = (u32 *)malloc(((size_t)N + 1) * sizeof(u32));
    for (long n = 0; n <= N; n++) {
        u64 pos = 0, neg = 0;
        for (long k = 1;; k++) {
            long e1 = k * (3 * k - 1) / 2; if (e1 > n) break;
            u64 s = R[n - e1]; long e2 = e1 + k; if (e2 <= n) s += R[n - e2];
            if (k & 1) pos += s; else neg += s;
        }
        R[n] = (u32)(((u64)A[n] + pos % P + (u64)P - neg % P) % P);
    }
    return R;
}
static u32 *rd(const char *path, int row, long nfile) {
    FILE *f = fopen(path, "rb"); if (!f) { perror("open shared"); exit(3); }
    u32 *A = (u32 *)malloc(((size_t)N + 1) * sizeof(u32));
    if (fseeko(f, (off_t)row * (off_t)(nfile + 1) * 4, SEEK_SET)) exit(4);
    if (fread(A, 4, (size_t)N + 1, f) != (size_t)N + 1) exit(5);
    fclose(f); return A;
}
static u32 *signflip(const u32 *U) {                /* q -> -q on a coefficient list */
    u32 *V = zeros();
    for (int t = 0; t <= N; t++) V[t] = (t & 1) ? subm(0, U[t]) : U[t];
    return V;
}
static long ndiff(const u32 *a, const u32 *b) { long c = 0; for (int t = 0; t <= N; t++) c += (a[t] != b[t]); return c; }
static u32 *ser_phi_direct(int which) {             /* phi0 = sum q^(n^2) (-q;q^2)_n ;  phi1 = sum q^((n+1)^2) (-q;q^2)_n, then times (q;q) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0;
    if (which) { T[1] = 1; lo = 1; } else T[0] = 1;
    acc(tot, T, lo);
    for (long n = 1;; n++) {
        lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break;
        mul1p(T, lo, (int)(2 * n - 1)); acc(tot, T, lo);
    }
    free(T); u32 *q = euler_times(tot); free(tot); return q;
}
static u32 *ser_f3(void) {                           /* f = sum q^(n^2)/(-q;q)_n^2 */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; acc(tot, T, 0);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1p(T, lo, (int)n); div1p(T, lo, (int)n); acc(tot, T, lo); }
    free(T); u32 *q = euler_times(tot); free(tot); return q;
}
static u32 *ser_psi3(void) {                         /* psi = sum_(n>=1) q^(n^2)/(q;q^2)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1;
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1m(T, lo, (int)(2 * n - 1)); acc(tot, T, lo); }
    free(T); u32 *q = euler_times(tot); free(tot); return q;
}
static u32 red(i64 x) { i64 r = x % (i64)P; if (r < 0) r += P; return (u32)r; }
int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: gen_extra PRIME N SHARED.bin NFILE OUT.bin\n"); return 2; }
    P = (u32)strtoul(argv[1], 0, 10); N = atoi(argv[2]); const char *sh = argv[3]; long nfile = atol(argv[4]);
    FILE *fo = fopen(argv[5], "wb"); if (!fo) return 3;
    long t0 = ms();
    /* rows 0, 1: the relations */
    u32 *F0 = rd(sh, 5, nfile), *X0 = rd(sh, 7, nfile), *F1 = rd(sh, 6, nfile), *X1 = rd(sh, 8, nfile);
    u32 *A0 = zeros(), *A1 = zeros();
    for (int t = 0; t <= N; t++) { A0[t] = subm(addm(F0[t], F0[t]), X0[t]); }                           /* (q;q) phi0(-q) */
    for (int t = 0; t < N; t++) { A1[t + 1] = subm(X1[t], addm(F1[t], F1[t])); }                          /* (q;q) phi1(-q) = q (Q:chi1 - 2 Q:F1) */
    u32 *U0 = euler_div(A0), *U1 = euler_div(A1);
    u32 *V0 = signflip(U0), *V1 = signflip(U1);
    u32 *r0 = euler_times(V0), *r1 = euler_times(V1);
    free(F0); free(X0); free(F1); free(X1); free(A0); free(A1); free(U0); free(U1); free(V0); free(V1);
    fprintf(stderr, "relation rows done %ld ms\n", ms() - t0);
    /* rows 2, 3: direct */
    u32 *d0 = ser_phi_direct(0), *d1 = ser_phi_direct(1);
    fprintf(stderr, "direct phi rows done %ld ms\n", ms() - t0);
    /* rows 4, 5: order 3 direct */
    u32 *f3 = ser_f3();
    fprintf(stderr, "f order 3 direct done %ld ms\n", ms() - t0);
    u32 *p3 = ser_psi3();
    fprintf(stderr, "psi order 3 direct done %ld ms\n", ms() - t0);
    /* row 6: Watson's form for Q:f, exact integers */
    i64 *fcl = (i64 *)calloc((size_t)N + 1, sizeof(i64));
    fcl[0] = 1;
    for (long m = 1;; m++) { long e = m * (3 * m + 1) / 2; if (e > N) break; for (long k = 0; e + k * m <= N; k++) fcl[e + k * m] += (((m + k) & 1) ? -4 : 4); }
    u32 *f3c = zeros(); for (int t = 0; t <= N; t++) f3c[t] = red(fcl[t]);
    /* row 7: theta4^2 = sum (-1)^(a+b) q^(a^2+b^2) */
    i64 *th2 = (i64 *)calloc((size_t)N + 1, sizeof(i64));
    long A = 0; while ((A + 1) * (A + 1) <= N) A++;
    for (long a = -A; a <= A; a++) for (long b = -A; b <= A; b++) { long n = a * a + b * b; if (n <= N) th2[n] += (((a + b) & 1) ? -1 : 1); }
    long notdiv4 = 0; u32 *S = zeros();
    for (int t = 0; t <= N; t++) { i64 v = th2[t] - fcl[t]; if (v % 4) notdiv4++; S[t] = red(v / 4); }      /* (q;q) psi(-q) */
    u32 *W = euler_div(S), *W2 = signflip(W); u32 *p3c = euler_times(W2);
    free(S); free(W); free(W2); free(fcl); free(th2);
    fprintf(stderr, "closed forms done %ld ms\n", ms() - t0);
    printf("prime %u N %d: rows differing  relation vs direct phi0: %ld, phi1: %ld;  f direct vs Watson: %ld;  psi direct vs theta4^2 identity: %ld;  coefficients with theta4^2 - Q:f not divisible by 4: %ld\n",
           P, N, ndiff(r0, d0), ndiff(r1, d1), ndiff(f3, f3c), ndiff(p3, p3c), notdiv4);
    u32 *rows[8] = {r0, r1, d0, d1, f3, p3, f3c, p3c};
    for (int i = 0; i < 8; i++) fwrite(rows[i], sizeof(u32), (size_t)N + 1, fo);
    fclose(fo);
    printf("prime %u: 8 rows of %d written, %ld ms\n", P, N + 1, ms() - t0);
    return 0;
}
