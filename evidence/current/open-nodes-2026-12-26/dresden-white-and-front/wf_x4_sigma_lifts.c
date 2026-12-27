/* wf_x4_sigma_lifts.c -- WF-X4 (whiteFront): the sigma route of WF-F6 at lifts 3 and up, with the Bernoulli route beside it.
 * Exact integers modulo 37^E. No floating-point types or conversions anywhere (time is read as integer nanoseconds). Inverses by extended Euclid; no Fermat inverse.
 *
 * Build:  gcc -O3 -march=native -std=c11 -Wall -Wextra -o wf_x4_sigma_lifts wf_x4_sigma_lifts.c
 * Usage:  nice -n 15 ./wf_x4_sigma_lifts E w1 [w2 ...]        modulus 37^E (2 <= E <= 6); every weight w = 12 m + 8, dimension k = m + 1
 * Output: one line per weight, "RESULT key=value ..." (all integers), plus "BUILD" and "NOTE" lines.
 *
 * The sigma route (the same linear equation as wf_f6_sigma_step.py).
 *   G = c + sum_{n>=1} sigma_(w-1)(n) q^n is modular of weight w exactly when c = -B_w/(2w). The space of weight w = 12 m + 8 has the triangular basis
 *   f_i = Delta^i E4^(3(m-i)+2) = q^i (1 + ...), i = 0..m. A form sum x_i f_i is fixed by its coefficients at q^0..q^(k-1), and the coefficient at q^k is then determined:
 *   S = sum x_i f_i[k]. With b_A = (0, sigma(1), ..., sigma(k-1)) and b_B = (1, 0, ..., 0) the closure gives S_A + c S_B = sigma_(w-1)(k), so c = (sigma(k) - S_A) / S_B.
 *   S_B must be a unit mod 37 for the route to read on lane 37 alone.
 * Differences from the Python build (both give the same matrix):
 *   - the rows are produced by one series product each: F_0 = E4^(3m+2), F_i = F_(i-1) * y with y = (Delta/q) / E4^3, where F_i[n] = f_i[n + i]; Delta/q = (sum_(j>=0) (-1)^j (2j+1) q^(j(j+1)/2))^8 (Jacobi), which needs no division;
 *   - the triangular system is eliminated row by row as the rows appear (x_i is the current residual; x_i F_i is subtracted from the later residuals), so memory is O(k);
 *   - the cost of the rows is about k^3 / 6 multiply-adds (the cube law of the brief).
 * The Bernoulli route (comparison): T_(w/2) = E_(w-1), the Euler zigzag number, by the Seidel-Entringer triangle (additions mod 37^E), B_w / w = -T / u for w = 0 mod 4, u = 2^w (2^w - 1).
 * The two are compared as full residues mod 37^E: -2c against -T u^-1.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef int64_t i64;
typedef unsigned __int128 u128;

static u64 MOD;        /* 37^E */
static u64 LAZYMAX;    /* the largest n with n (MOD-1)^2 < 2^64: dot products up to that length accumulate in uint64 without reduction */

static i64 now_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (i64)ts.tv_sec * 1000000000LL + (i64)ts.tv_nsec;
}

static void *xcalloc(size_t n, size_t sz) {
    void *p = calloc(n, sz);
    if (!p) { fprintf(stderr, "out of memory\n"); exit(2); }
    return p;
}

static u64 pow_mod(u64 b, u64 e) {
    u64 r = 1 % MOD;
    b %= MOD;
    while (e) {
        if (e & 1) r = (r * b) % MOD;
        b = (b * b) % MOD;
        e >>= 1;
    }
    return r;
}

/* extended Euclid: the inverse of a mod m, or 0 when gcd(a, m) != 1 */
static u64 inv_mod(u64 a, u64 m) {
    i64 t0 = 0, t1 = 1, r0 = (i64)m, r1 = (i64)(a % m);
    while (r1) {
        i64 q = r0 / r1, tmp = r0 - q * r1;
        r0 = r1; r1 = tmp;
        tmp = t0 - q * t1;
        t0 = t1; t1 = tmp;
    }
    if (r0 != 1) return 0;
    if (t0 < 0) t0 += (i64)m;
    return (u64)t0;
}

/* sum_{t<n} x[t] y[t] mod MOD, with x, y entries below MOD */
static inline u32 dot(const u32 *restrict x, const u32 *restrict y, int n) {
    if ((u64)n <= LAZYMAX) {
        u64 acc = 0;
        for (int t = 0; t < n; t++) acc += (u64)x[t] * y[t];
        return (u32)(acc % MOD);
    } else {                                   /* the modulus is large: accumulate in unsigned __int128 */
        u128 acc = 0;
        for (int t = 0; t < n; t++) acc += (u64)x[t] * y[t];
        return (u32)(acc % MOD);
    }
}

/* c = a * b truncated to L coefficients (inputs have at least L entries; c is a separate array) */
static void conv(const u32 *a, const u32 *b, u32 *c, int L) {
    u32 *br = (u32 *)xcalloc((size_t)L, sizeof(u32));
    for (int j = 0; j < L; j++) br[j] = b[L - 1 - j];
    for (int n = 0; n < L; n++) c[n] = dot(a, br + (L - 1 - n), n + 1);
    free(br);
}

/* inverse of a series with constant term 1, no scalar division */
static void series_inv(const u32 *f, u32 *inv, int L) {
    inv[0] = 1;
    for (int n = 1; n < L; n++) {
        u128 acc = 0;
        for (int j = 1; j <= n; j++) acc += (u64)f[j] * inv[n - j];
        inv[n] = (u32)((MOD - (u64)(acc % MOD)) % MOD);
    }
}

/* res = f^e truncated to L coefficients, by squaring and multiplying */
static void series_pow(const u32 *f, u64 e, u32 *res, int L) {
    u32 *base = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *tmp = (u32 *)xcalloc((size_t)L, sizeof(u32));
    memcpy(base, f, (size_t)L * sizeof(u32));
    memset(res, 0, (size_t)L * sizeof(u32));
    res[0] = 1;
    while (e) {
        if (e & 1) { conv(res, base, tmp, L); memcpy(res, tmp, (size_t)L * sizeof(u32)); }
        e >>= 1;
        if (e) { conv(base, base, tmp, L); memcpy(base, tmp, (size_t)L * sizeof(u32)); }
    }
    free(base); free(tmp);
}

/* s[n] = sigma_e(n) mod MOD for n = 1..k, by divisors; s[0] = 0 */
static void sigma_mod(int k, u64 e, u32 *s) {
    u64 *acc = (u64 *)xcalloc((size_t)k + 1, sizeof(u64));
    for (int d = 1; d <= k; d++) {
        u64 pd = pow_mod((u64)d, e);
        for (int n = d; n <= k; n += d) acc[n] += pd;
    }
    s[0] = 0;
    for (int n = 1; n <= k; n++) s[n] = (u32)(acc[n] % MOD);
    free(acc);
}

/* the Euler zigzag number E_n mod MOD by the Seidel-Entringer triangle: row r+1 = prefix sums of row r read backwards, started at 0; E_n is the last entry of row n */
static u32 euler_zigzag_mod(i64 n) {
    u32 *cur = (u32 *)xcalloc((size_t)n + 2, sizeof(u32));
    u32 *nxt = (u32 *)xcalloc((size_t)n + 2, sizeof(u32));
    cur[0] = 1;
    for (i64 r = 0; r < n; r++) {
        u64 v = 0;
        nxt[0] = 0;
        for (i64 j = 0; j <= r; j++) {
            v += cur[r - j];
            if (v >= MOD) v -= MOD;
            nxt[j + 1] = (u32)v;
        }
        u32 *t = cur; cur = nxt; nxt = t;
    }
    u32 res = cur[n];
    free(cur); free(nxt);
    return res;
}

static void run_weight(u64 w) {
    if (w % 12 != 8 || w < 20) { printf("NOTE weight %llu is not 12 m + 8\n", (unsigned long long)w); return; }
    int m = (int)((w - 8) / 12), k = m + 1, L = k + 1;
    i64 t0 = now_ns();
    u32 *sg = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *s3 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *e4 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *jj = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *t1 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *t2 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *delta = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *e43 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *inv3 = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *y = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *yr = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *row = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *nrow = (u32 *)xcalloc((size_t)L, sizeof(u32));
    sigma_mod(k, w - 1, sg);
    sigma_mod(k, 3, s3);
    e4[0] = 1;
    for (int n = 1; n <= k; n++) e4[n] = (u32)((240 * (u64)s3[n]) % MOD);
    for (int j = 0;; j++) {                              /* Jacobi: prod (1 - q^n)^3 = sum_(j>=0) (-1)^j (2j+1) q^(j(j+1)/2) */
        long long t = (long long)j * (j + 1) / 2;
        if (t > k) break;
        u64 c = (u64)(2 * j + 1) % MOD;
        jj[t] = (u32)((j & 1) ? (MOD - c) % MOD : c);
    }
    conv(jj, jj, t1, L);                                  /* J^2 */
    conv(t1, t1, t2, L);                                  /* J^4 */
    conv(t2, t2, delta, L);                               /* J^8 = Delta / q = prod (1 - q^n)^24 */
    conv(e4, e4, t1, L);
    conv(t1, e4, e43, L);                                 /* E4^3 */
    series_inv(e43, inv3, L);
    conv(delta, inv3, y, L);                              /* y = (Delta / q) / E4^3 */
    for (int j = 0; j < L; j++) yr[j] = y[L - 1 - j];
    series_pow(e4, (u64)(3 * (u64)m + 2), row, L);        /* F_0 = E4^(3m+2) */
    i64 t_series = now_ns();

    /* the elimination, row by row */
    u32 *rA = (u32 *)xcalloc((size_t)L, sizeof(u32));
    u32 *rB = (u32 *)xcalloc((size_t)L, sizeof(u32));
    for (int n = 1; n <= k - 1; n++) rA[n] = sg[n];
    rB[0] = 1;
    for (int i = 0; i < k; i++) {
        u64 xA = rA[i], xB = rB[i];
        for (int n = i + 1; n <= k; n++) {
            u64 f = row[n - i];
            rA[n] = (u32)((rA[n] + MOD - (xA * f) % MOD) % MOD);
            rB[n] = (u32)((rB[n] + MOD - (xB * f) % MOD) % MOD);
        }
        if (i + 1 < k) {
            int len = k - i;                              /* the next row F_(i+1) has k - i coefficients */
            for (int np = 0; np < len; np++) nrow[np] = dot(row, yr + (k - np), np + 1);
            u32 *t = row; row = nrow; nrow = t;
        }
    }
    u64 SA = (MOD - rA[k]) % MOD, SB = (MOD - rB[k]) % MOD;
    i64 t_rows = now_ns();
    int sbunit = (SB % 37) != 0;
    u64 c = 0, vsig = 0;
    if (sbunit) {
        c = (u64)(((u128)((sg[k] + MOD - SA) % MOD) * inv_mod(SB, MOD)) % MOD);
        vsig = (MOD - (2 * c) % MOD) % MOD;               /* -2c = B_w / w */
    }
    /* the Bernoulli route */
    u64 T = euler_zigzag_mod((i64)w - 1);
    u64 pw = pow_mod(2, w);
    u64 u = (pw * ((pw + MOD - 1) % MOD)) % MOD;
    u64 uinv = inv_mod(u, MOD);
    u64 vb = uinv ? (u64)(((u128)((MOD - T) % MOD) * uinv) % MOD) : 0;   /* B_w / w = -T / u */
    i64 t_bern = now_ns();
    int equal = (sbunit && uinv) ? (vsig == vb) : -1;
    printf("RESULT w=%llu m=%d k=%d mod=%llu SA=%llu SB=%llu sigmak=%llu sbunit=%d c=%llu vsigma=%llu T=%llu u=%llu uunit=%d vbern=%llu equal=%d ms_series=%lld ms_rows=%lld ms_bern=%lld\n",
           (unsigned long long)w, m, k, (unsigned long long)MOD, (unsigned long long)SA, (unsigned long long)SB, (unsigned long long)sg[k], sbunit,
           (unsigned long long)c, (unsigned long long)vsig, (unsigned long long)T, (unsigned long long)u, uinv != 0, (unsigned long long)vb, equal,
           (long long)((t_series - t0) / 1000000), (long long)((t_rows - t_series) / 1000000), (long long)((t_bern - t_rows) / 1000000));
    fflush(stdout);
    free(sg); free(s3); free(e4); free(jj); free(t1); free(t2); free(delta); free(e43); free(inv3); free(y); free(yr); free(row); free(nrow); free(rA); free(rB);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s E w1 [w2 ...]\n", argv[0]); return 1; }
    int E = atoi(argv[1]);
    if (E < 2 || E > 6) { fprintf(stderr, "E must be 2..6\n"); return 1; }
    MOD = 1;
    for (int i = 0; i < E; i++) MOD *= 37;
    LAZYMAX = 0xFFFFFFFFFFFFFFFFULL / ((MOD - 1) * (MOD - 1));
    printf("BUILD modulus 37^%d = %llu, uint64 accumulation up to %llu terms, unsigned __int128 beyond\n", E, (unsigned long long)MOD, (unsigned long long)LAZYMAX);
    for (int a = 2; a < argc; a++) run_weight((u64)strtoull(argv[a], NULL, 10));
    return 0;
}
