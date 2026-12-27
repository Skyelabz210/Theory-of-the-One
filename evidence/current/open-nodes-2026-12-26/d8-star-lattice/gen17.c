/* gen17.c -- the seventeen mock theta series of Ramanujan (orders 3, 5, 7), each times (q;q)_inf (= Q:X), modulo one modulus M.
   Only additions and subtractions of residues: every division is a power-series division by 1 - q^j, 1 + q^j or 1 - q^j + q^(2j),
   which is a recurrence T[t] = T[t] +- T[t-j] (no inverse of any integer is taken, so M may be any integer, e.g. 30030 = 2.3.5.7.11.13).
   The helper routines (div1m, div1p, mul1m, mul1p, shiftq, acc, euler_times, ser_f, ser_psi, bigF, ser_G) are the ones of the recorded
   generator gen_q_series.c; new here: the four third-order series, phi0, phi1 and chi0, chi1 straight from their definitions
   (the recorded generator takes chi from the relation chi0 = 2 F0 - phi0(-q)), Watson's Lambert-type sum for Q:f, and the identity checks below.
   Rows written (u32 residues, N+1 entries each), in this order:
     0 Q:f   1 Q:phi   2 Q:psi   3 Q:chi                                                              (order 3)
     4 Q:f0  5 Q:f1  6 Q:F0  7 Q:F1  8 Q:phi0  9 Q:phi1  10 Q:psi0  11 Q:psi1  12 Q:chi0  13 Q:chi1   (order 5)
     14 Q:G0  15 Q:G1  16 Q:G2                                                                         (order 7; G0, G1, G2 = Ramanujan's F0, F1, F2)
     17 (q;q)_inf        18 Q:f by Watson's sum  1 + 4 sum_{n>=1} (-1)^n q^(n(3n+1)/2) / (1 + q^n)
   chi0, chi1 over the whole window are taken from the relations chi0 = 2 F0 - phi0(-q), chi1 = 2 F1 + phi1(-q)/q (as in the recorded generator:
   the direct definition sum q^n/(q^(n+1);q)_n has lowest degree n, so every n up to N contributes and the cost is N^2/2), and the direct
   definition is run only up to the check window NCHK (default 30000) and compared with the relations there.
   Checks printed as "CHECK name: k of n differ" (0 expected), all residues modulo M:
     C1 chi0 (definition, to NCHK) = 2 F0 - phi0(-q)     C2 chi1 (definition, to NCHK) = 2 F1 + phi1(-q)/q
     C3 f + 4 psi(-q) = theta4(q)/(-q;q)_inf      C4 2 phi(-q) - f = theta4(q)/(-q;q)_inf     (theta4(q)/(-q;q)_inf = theta4(q) (q;q^2)_inf)
     C5 4 Q:chi - Q:f = 3 theta4(q^3)^2           C6 Q:f (definition) = Q:f (Watson's sum)
     C7 phi0(q) with q -> -q equals phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n     C8 phi1(q) with q -> -q, divided by q, equals phi1(-q)/q (n < N)
   Usage: gen17 M N OUTFILE [NCHK]      (2 <= M < 2^31; the output file is 19 rows of u32, N+1 each) */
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
static void div1m(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = addm(T[t], T[t - j]); }   /* divide by 1 - q^j */
static void div1p(u32 *T, int lo, int j) { for (int t = lo + j; t <= N; t++) T[t] = subm(T[t], T[t - j]); }   /* divide by 1 + q^j */
static void div1c(u32 *T, int lo, int j) {                                                                      /* divide by 1 - q^j + q^(2j) */
    for (int t = lo + j; t <= N; t++) { u32 v = addm(T[t], T[t - j]); if (t >= 2 * j) v = subm(v, T[t - 2 * j]); T[t] = v; }
}
static void mul1m(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = subm(T[t], T[t - j]); }   /* multiply by 1 - q^j */
static void mul1p(u32 *T, int lo, int j) { for (int t = N; t >= lo + j; t--) T[t] = addm(T[t], T[t - j]); }   /* multiply by 1 + q^j */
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
static u32 *zeros(void) { u32 *z = (u32 *)calloc((size_t)N + 1, sizeof(u32)); if (!z) { fprintf(stderr, "out of memory\n"); exit(9); } return z; }

/* ---------------------------------------------------------------- order 3 (new) */
static u32 *ser_f3(void) {                /* f(q) = sum q^(n^2) / ((-q;q)_n)^2 */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1p(T, lo, (int)n); div1p(T, lo, (int)n); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *ser_phi3(void) {              /* phi(q) = sum q^(n^2) / (-q^2;q^2)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1p(T, lo, (int)(2 * n)); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *ser_psi3(void) {              /* psi(q) = sum_{n>=1} q^(n^2) / (q;q^2)_n */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1;
    lo = shiftq(T, lo, 1); div1m(T, lo, 1); acc(tot, T, lo, 1);
    for (long n = 2;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1m(T, lo, (int)(2 * n - 1)); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *ser_chi3(void) {              /* chi(q) = sum q^(n^2) / prod_{k=1..n} (1 - q^k + q^(2k)) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; acc(tot, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1c(T, lo, (int)n); acc(tot, T, lo, 1); }
    free(T); return tot;
}

/* ---------------------------------------------------------------- order 5 */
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
static u32 *ser_phi(int which) {          /* phi0 = sum q^(n^2) (-q;q^2)_n,  phi1 = sum q^((n+1)^2) (-q;q^2)_n   (at q, not -q) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; if (which) lo = shiftq(T, lo, 1); acc(tot, T, lo, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break; mul1p(T, lo, (int)(2 * n - 1)); acc(tot, T, lo, 1); }
    free(T); return tot;
}
static u32 *ser_chi(int which) {          /* chi0 = sum q^n/(q^(n+1);q)_n,  chi1 = sum q^n/(q^(n+1);q)_(n+1)  (direct) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0; T[0] = 1; if (which) div1m(T, 0, 1); acc(tot, T, 0, 1);
    for (long n = 1;; n++) {
        lo = shiftq(T, lo, 1); if (lo > N) break;
        mul1m(T, lo, (int)n);
        if (which) { div1m(T, lo, (int)(2 * n)); div1m(T, lo, (int)(2 * n + 1)); }
        else { div1m(T, lo, (int)(2 * n - 1)); div1m(T, lo, (int)(2 * n)); }
        acc(tot, T, lo, 1);
    }
    free(T); return tot;
}

static u32 *phi_minus(int which) {        /* phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n ;  phi1(-q)/q = - sum (-1)^n q^(n^2+2n) (q;q^2)_n   (as in the recorded generator) */
    u32 *T = zeros(), *tot = zeros(); int lo = 0, sign = which ? -1 : 1; T[0] = 1; acc(tot, T, 0, sign);
    for (long n = 1;; n++) { lo = shiftq(T, lo, which ? 2 * n + 1 : 2 * n - 1); if (lo > N) break; mul1m(T, lo, (int)(2 * n - 1)); sign = -sign; acc(tot, T, lo, sign); }
    free(T); return tot;
}

/* ---------------------------------------------------------------- order 7 */
static u32 *ser_G(int i) {                /* G0 = sum q^(n^2)/(q^(n+1);q)_n, G1 = sum_(n>=1) q^(n^2)/(q^n;q)_n, G2 = sum q^(n(n+1))/(q^(n+1);q)_(n+1) */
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

/* ---------------------------------------------------------------- products, thetas */
static u32 *euler_times(const u32 *A) {   /* (q;q)_inf * A by the pentagonal number theorem */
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
static u32 *flip(const u32 *A) { u32 *o = zeros(); for (int t = 0; t <= N; t++) o[t] = (t & 1) ? subm(0, A[t]) : A[t]; return o; }   /* A(-q) */
static u32 *watson_f(void) {              /* 1 + 4 sum_{n>=1} (-1)^n q^(n(3n+1)/2) / (1 + q^n) */
    u32 *T = zeros(), *tot = zeros(); tot[0] = 1 % P;
    u32 four = 4 % P, mfour = subm(0, 4 % P);
    for (long n = 1;; n++) {
        long e = n * (3 * n + 1) / 2; if (e > N) break;
        memset(T, 0, (size_t)(N + 1) * sizeof(u32));
        T[e] = (n & 1) ? mfour : four;
        div1p(T, (int)e, (int)n);
        for (int t = (int)e; t <= N; t++) tot[t] = addm(tot[t], T[t]);
    }
    free(T); return tot;
}
static u32 *theta4_times_qq2(void) {      /* theta4(q) (q;q^2)_inf, with (q;q^2)_inf = sum (-1)^n q^(n^2)/(q^2;q^2)_n */
    u32 *T = zeros(), *W = zeros(), *H = zeros(); int lo = 0; int sign = 1; T[0] = 1; acc(W, T, 0, 1);
    for (long n = 1;; n++) { lo = shiftq(T, lo, 2 * n - 1); if (lo > N) break; div1m(T, lo, (int)(2 * n)); sign = -sign; acc(W, T, lo, sign); }
    free(T);
    for (int t = 0; t <= N; t++) H[t] = W[t];                                  /* n = 0 term of theta4: 1 */
    for (long n = 1; n * n <= N; n++) {
        long e = n * n;
        if (n & 1) for (int t = (int)e; t <= N; t++) H[t] = subm(subm(H[t], W[t - e]), W[t - e]);
        else       for (int t = (int)e; t <= N; t++) H[t] = addm(addm(H[t], W[t - e]), W[t - e]);
    }
    free(W); return H;
}
static u32 *theta4_q3_squared(void) {     /* theta4(q^3)^2 = sum_{a,b in Z} (-1)^(a+b) q^(3(a^2+b^2)) */
    u32 *o = zeros(); long L = 0; while (3 * (L + 1) * (L + 1) <= N) L++;
    for (long a = -L; a <= L; a++) for (long b = -L; b <= L; b++) {
        long e = 3 * (a * a + b * b); if (e > N) continue;
        long par = ((a < 0 ? -a : a) + (b < 0 ? -b : b)) & 1;
        o[e] = par ? subm(o[e], 1 % P) : addm(o[e], 1 % P);
    }
    return o;
}
static void check(const char *name, const u32 *A, const u32 *B, int n) {   /* compares A[0..n-1] with B[0..n-1] */
    long bad = 0, first = -1;
    for (int t = 0; t < n; t++) if (A[t] != B[t]) { if (first < 0) first = t; bad++; }
    printf("CHECK %s: %ld of %d differ%s", name, bad, n, bad ? " (first at n = " : "\n");
    if (bad) printf("%ld)\n", first);
    fflush(stdout);
}
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: gen17 M N OUTFILE [NCHK]\n"); return 2; }
    P = (u32)strtoul(argv[1], 0, 10); N = atoi(argv[2]);
    int NCHK = argc > 4 ? atoi(argv[4]) : 30000; if (NCHK > N) NCHK = N;
    if (P < 2 || P >= (1u << 31)) { fprintf(stderr, "M out of range\n"); return 2; }
    FILE *f = fopen(argv[3], "wb"); if (!f) return 3;
    u32 *raw[17], *rows[19];
    raw[0] = ser_f3(); raw[1] = ser_phi3(); raw[2] = ser_psi3(); raw[3] = ser_chi3();
    raw[4] = ser_f(0); raw[5] = ser_f(1); raw[6] = bigF(0); raw[7] = bigF(1); raw[8] = ser_phi(0); raw[9] = ser_phi(1);
    raw[10] = ser_psi(0); raw[11] = ser_psi(1);
    raw[14] = ser_G(0); raw[15] = ser_G(1); raw[16] = ser_G(2);
    u32 *pm0 = phi_minus(0), *pm1 = phi_minus(1);
    raw[12] = zeros(); raw[13] = zeros();
    for (int t = 0; t <= N; t++) { raw[12][t] = subm(addm(raw[6][t], raw[6][t]), pm0[t]); raw[13][t] = addm(addm(raw[7][t], raw[7][t]), pm1[t]); }
    printf("series built: modulus %u, N = %d, NCHK = %d\n", P, N, NCHK); fflush(stdout);
    /* C1, C2: the direct definitions of chi0, chi1 (cost N^2/2, so only up to NCHK) against the relations used over the whole window */
    {
        int Nfull = N; N = NCHK;
        u32 *d0 = ser_chi(0), *d1 = ser_chi(1);
        N = Nfull;
        check("C1 chi0 (definition, to NCHK) = 2 F0 - phi0(-q)", d0, raw[12], NCHK + 1);
        check("C2 chi1 (definition, to NCHK) = 2 F1 + phi1(-q)/q", d1, raw[13], NCHK + 1);
        free(d0); free(d1);
    }
    /* C7, C8: phi0, phi1 at q (rows of the seventeen) against the (-q) forms used by the relations */
    {
        u32 *p0m = flip(raw[8]), *p1m = flip(raw[9]), *s1 = zeros();
        for (int t = 0; t < N; t++) s1[t] = p1m[t + 1];
        check("C7 phi0(q) -> phi0(-q) = sum (-1)^n q^(n^2) (q;q^2)_n", p0m, pm0, N + 1);
        check("C8 phi1(q) -> phi1(-q), /q = -sum (-1)^n q^(n^2+2n) (q;q^2)_n", s1, pm1, N);
        free(p0m); free(p1m); free(s1);
    }
    free(pm0); free(pm1);
    /* C3, C4: Watson's third-order relations, on the raw series */
    {
        u32 *H = theta4_times_qq2(), *psim = flip(raw[2]), *phim = flip(raw[1]), *l3 = zeros(), *l4 = zeros();
        for (int t = 0; t <= N; t++) {
            u32 v = raw[0][t]; v = addm(v, psim[t]); v = addm(v, psim[t]); v = addm(v, psim[t]); v = addm(v, psim[t]); l3[t] = v;
            u32 w = addm(phim[t], phim[t]); l4[t] = subm(w, raw[0][t]);
        }
        check("C3 f + 4 psi(-q) = theta4(q)/(-q;q)", l3, H, N + 1);
        check("C4 2 phi(-q) - f = theta4(q)/(-q;q)", l4, H, N + 1);
        free(H); free(psim); free(phim); free(l3); free(l4);
    }
    for (int i = 0; i < 17; i++) { rows[i] = euler_times(raw[i]); free(raw[i]); }
    { u32 *one = zeros(); one[0] = 1 % P; rows[17] = euler_times(one); free(one); }
    rows[18] = watson_f();
    printf("Euler products and Watson sum done\n"); fflush(stdout);
    /* C5, C6 */
    {
        u32 *th = theta4_q3_squared(), *l5 = zeros();
        for (int t = 0; t <= N; t++) {
            u32 v = addm(rows[3][t], rows[3][t]); v = addm(v, v); v = subm(v, rows[0][t]); l5[t] = v;
            u32 w = addm(th[t], th[t]); th[t] = addm(w, th[t]);     /* 3 theta4(q^3)^2 */
        }
        check("C5 4 Q:chi - Q:f = 3 theta4(q^3)^2", l5, th, N + 1);
        free(th); free(l5);
    }
    check("C6 Q:f (definition) = Q:f (Watson's sum)", rows[0], rows[18], N + 1);
    for (int i = 0; i < 19; i++) fwrite(rows[i], sizeof(u32), (size_t)N + 1, f);
    fclose(f);
    printf("modulus %u: 19 rows of %d written\n", P, N + 1);
    return 0;
}
