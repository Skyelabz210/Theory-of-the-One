/* dp_tail.c -- integer enclosure of the exact upper tail of Pearson's statistic for the multivariate hypergeometric law (latticeD8).
   Setting: a population of T positions split into p cells of sizes N_0..N_{p-1}; a sample of s positions; counts o_a in the cells have
   P(o) = prod C(N_a, o_a) / C(T, s).  Pearson statistic X2(o) = sum_a (T o_a - s N_a)^2 / (T s N_a).
   Usage: dp_tail T s D C p N_0 ... N_{p-1}
     D = grid denominator (statistic measured in steps of 1/D), C = cap (the integer ceil(D * X2_obs), at least 1).
   Output (all integers, units of 2^-63):
     FLOOR_GRID_GE  = lower bound of P( sum_a floor(D f_a(o_a)) >= C )   <= P( X2 >= C/D ) ... a lower bound for the tail at X2_obs
     CEIL_GRID_BELOW = lower bound of P( sum_a ceil(D f_a(o_a)) <= C-1 )  => tail <= 1 - CEIL_GRID_BELOW/2^63
   No floating point is used.  All probabilities are rounded DOWN at every product, so every stored number is a lower bound of the true probability.
   Requirements: the largest cell has at least s positions (always true when T/p >= s).  Cells are processed in increasing size, the largest last (its count is forced). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef uint64_t u64; typedef unsigned __int128 u128; typedef __int128 i128;
static long T; static int s, p, C; static u64 D; static long Ncell[64];
typedef struct { u64 m; int e; } sf;   /* value = m * 2^e, m in [2^62, 2^63) or 0 */
static int hibit128(u128 x) { u64 hi = (u64)(x >> 64); if (hi) return 127 - __builtin_clzll(hi); return 63 - __builtin_clzll((u64)x); }
static sf sf_norm(u128 q, int e) {
    sf r; if (q == 0) { r.m = 0; r.e = 0; return r; }
    int hb = hibit128(q);
    if (hb > 62) { int sh = hb - 62; q >>= sh; e += sh; } else if (hb < 62) { int sh = 62 - hb; q <<= sh; e -= sh; }
    r.m = (u64)q; r.e = e; return r;
}
static sf sf_mulrat(sf a, u64 num, u64 den) {            /* floor(a * num / den) */
    if (a.m == 0 || num == 0) { sf z = {0, 0}; return z; }
    return sf_norm(((u128)a.m * num) / den, a.e);
}
static u64 sf_fixed(sf a) {                              /* floor(value * 2^63), value <= 1 */
    if (a.m == 0) return 0;
    int sh = a.e + 63;
    if (sh >= 0) { if (sh >= 2) { fprintf(stderr, "value above 1\n"); exit(7); } return a.m << sh; }
    int rs = -sh; if (rs >= 64) return 0; return a.m >> rs;
}
static u64 *utab[64];          /* utab[j][r*(s+1)+o] = floor(2^63 * pmf of cell j, remaining sample r, o in cell j) */
static int *gv[2][64];         /* gv[mode][j][o]: grid value of cell j with o sample points; mode 0 floor, 1 ceil; capped at C */
static void grid_vals(int j, int omax) {
    long M = Ncell[j];
    for (int mode = 0; mode < 2; mode++) {
        gv[mode][j] = (int *)malloc((size_t)(s + 1) * sizeof(int));
        for (int o = 0; o <= s; o++) {
            if (o > omax) { gv[mode][j][o] = C; continue; }
            i128 d = (i128)T * o - (i128)s * M; i128 num = d * d * (i128)D, den = (i128)T * s * M;
            i128 q = num / den; i128 r = num % den; if (mode == 1 && r != 0) q += 1;
            gv[mode][j][o] = q > C ? C : (int)q;
        }
    }
}
static void build_table(int j, long R) {
    long M = Ncell[j], Q = R - M; size_t W = (size_t)s + 1;
    utab[j] = (u64 *)calloc(W * W, sizeof(u64));
    sf start; start.m = 1ULL << 62; start.e = -62;
    for (int r = 0; r <= s; r++) {
        sf cur = start; int omax = M < r ? (int)M : r;
        for (int o = 0; o <= omax; o++) {
            utab[j][(size_t)r * W + o] = sf_fixed(cur);
            if (o < omax) cur = sf_mulrat(cur, (u64)(M - o) * (u64)(r - o), (u64)(o + 1) * (u64)(Q - r + o + 1));
        }
        if (r < s) start = sf_mulrat(start, (u64)(Q - r), (u64)(R - r));
    }
}
static void run_dp(int mode, u64 *out_ge, u64 *out_mass) {
    size_t W = (size_t)C + 1; size_t SW = (size_t)s + 1;
    u64 *cur = (u64 *)calloc(SW * W, 8), *nxt = (u64 *)calloc(SW * W, 8);
    int *bhi = (int *)malloc(SW * sizeof(int)), *bhi2 = (int *)malloc(SW * sizeof(int));
    for (int m = 0; m <= s; m++) bhi[m] = -1;
    cur[0] = 1ULL << 63; bhi[0] = 0;
    for (int j = 0; j < p - 1; j++) {
        long M = Ncell[j];
        memset(nxt, 0, SW * W * 8); for (int m = 0; m <= s; m++) bhi2[m] = -1;
        for (int m = 0; m <= s; m++) {
            if (bhi[m] < 0) continue;
            int r = s - m, omax = M < r ? (int)M : r; u64 *row = cur + (size_t)m * W;
            for (int o = 0; o <= omax; o++) {
                u64 w = utab[j][(size_t)r * SW + o]; if (!w) continue;
                int g = gv[mode][j][o]; u64 *tgt = nxt + (size_t)(m + o) * W;
                int top = bhi[m] + g; if (top > C) top = C; if (top > bhi2[m + o]) bhi2[m + o] = top;
                for (int b = 0; b <= bhi[m]; b++) {
                    u64 v = row[b]; if (!v) continue;
                    int nb = b + g; if (nb > C) nb = C;
                    tgt[nb] += (u64)(((u128)v * w) >> 63);
                }
            }
        }
        u64 *t = cur; cur = nxt; nxt = t; int *ti = bhi; bhi = bhi2; bhi2 = ti;
    }
    u64 mass = 0, ge = 0; long Mlast = Ncell[p - 1];
    for (int m = 0; m <= s; m++) {
        if (bhi[m] < 0) continue;
        int o = s - m; if (o > Mlast) continue;
        i128 d = (i128)T * o - (i128)s * Mlast; i128 num = d * d * (i128)D, den = (i128)T * s * Mlast;
        i128 q = num / den; i128 r = num % den; if (mode == 1 && r != 0) q += 1; int g = q > C ? C : (int)q;
        u64 *row = cur + (size_t)m * W;
        for (int b = 0; b <= bhi[m]; b++) { u64 v = row[b]; if (!v) continue; int nb = b + g; if (nb > C) nb = C; mass += v; if (nb >= C) ge += v; }
    }
    *out_ge = ge; *out_mass = mass; free(cur); free(nxt); free(bhi); free(bhi2);
}
int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: dp_tail T s D C p N_0..N_{p-1}\n"); return 2; }
    T = atol(argv[1]); s = atoi(argv[2]); D = strtoull(argv[3], 0, 10); C = atoi(argv[4]); p = atoi(argv[5]);
    if (argc < 6 + p || p < 2 || p > 60 || C < 1) { fprintf(stderr, "bad arguments\n"); return 2; }
    long sum = 0; for (int i = 0; i < p; i++) { Ncell[i] = atol(argv[6 + i]); sum += Ncell[i]; }
    if (sum != T) { fprintf(stderr, "cells do not sum to T\n"); return 3; }
    for (int i = 1; i < p; i++) { long v = Ncell[i]; int k = i - 1; while (k >= 0 && Ncell[k] > v) { Ncell[k + 1] = Ncell[k]; k--; } Ncell[k + 1] = v; }
    if (Ncell[p - 1] < s) { fprintf(stderr, "largest cell smaller than s\n"); return 4; }
    long R = T;
    for (int j = 0; j < p - 1; j++) { int omax = Ncell[j] < s ? (int)Ncell[j] : s; build_table(j, R); grid_vals(j, omax); R -= Ncell[j]; }
    u64 ge0, m0, ge1, m1;
    run_dp(0, &ge0, &m0); run_dp(1, &ge1, &m1);
    printf("FLOOR_GRID_GE %llu\nCEIL_GRID_BELOW %llu\nMASS_FLOOR %llu\nMASS_CEIL %llu\n", (unsigned long long)ge0, (unsigned long long)(m1 - ge1), (unsigned long long)m0, (unsigned long long)m1);
    return 0;
}
