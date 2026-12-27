/* gen_phi.c -- shadowD6D7. The two order-5 series phi0, phi1 of the register times (q;q), modulo one prime. Integers modulo the prime only.
   phi0(q) = sum_{n>=0} q^(n^2) (-q;q^2)_n ,  phi1(q) = sum_{n>=0} q^((n+1)^2) (-q;q^2)_n  (register's definitions; phi1 starts at q^1).
   Rows written (u32, N+1 each): Q:phi0 = (q;q) phi0 ; Q:phi1 = (q;q) phi1.
   Helper routines are copied unchanged from /home/claude/agents/_shared/gen_q_series.c (read-only input).
   Check mode (argv[4] = "check"): also builds phi0(-q), phi1(-q)/q by the register generator's own routine (phi_minus) and by sign flip of
   the new series, and prints the number of coefficients that differ (must be 0), at the given N.
   Usage: gen_phi PRIME N OUTFILE [check] */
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
/* phi0(q) = sum q^(n^2) (-q;q^2)_n ;  phi1(q) = sum q^((n+1)^2) (-q;q^2)_n */
static u32 *phi_plus(int which) {
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1;
    if (which) lo = shiftq(T, lo, 1);              /* q^1 for n = 0 */
    acc(tot, T, lo, 1);
    for (long n = 1;; n++) {
        lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break;
        mul1p(T, lo, (int)(2 * n - 1)); acc(tot, T, lo, 1);
    }
    free(T); return tot;
}
/* register generator's own: phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n ;  phi1(-q)/q = - sum (-1)^n q^(n^2+2n) (q;q^2)_n */
static u32 *phi_minus(int which) {
    u32 *T = zeros(), *tot = zeros(); int lo = 0, sign = which ? -1 : 1; T[0] = 1; acc(tot, T, 0, sign);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break; mul1m(T, lo, (int)(2 * n - 1)); sign = -sign; acc(tot, T, lo, sign); }
    free(T); return tot;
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
    P = (u32)strtoul(argv[1], 0, 10); N = atoi(argv[2]);
    int check = (argc > 4 && strcmp(argv[4], "check") == 0);
    FILE *f = fopen(argv[3], "wb"); if (!f) return 3;
    for (int which = 0; which < 2; which++) {
        u32 *ph = phi_plus(which);
        if (check) {
            u32 *pm = phi_minus(which); long bad = 0;
            for (int t = 0; t <= N; t++) {
                u32 want;
                if (which == 0) want = (t & 1) ? subm(0, ph[t]) : ph[t];                     /* phi0(-q)[t] = (-1)^t phi0[t] */
                else want = (t + 1 <= N) ? (((t + 1) & 1) ? subm(0, ph[t + 1]) : ph[t + 1]) : pm[t];   /* (phi1(-q)/q)[t] = (-1)^(t+1) phi1[t+1] */
                if (want != pm[t]) bad++;
            }
            printf("check phi%d: coefficients that differ from the register generator's phi_minus: %ld of %d\n", which, bad, N + 1);
            free(pm);
        }
        u32 *q = euler_times(ph);
        fwrite(q, sizeof(u32), (size_t)N + 1, f);
        free(q); free(ph);
    }
    fclose(f);
    printf("prime %u: 2 rows (Q:phi0, Q:phi1) of %d written\n", P, N + 1);
    return 0;
}
