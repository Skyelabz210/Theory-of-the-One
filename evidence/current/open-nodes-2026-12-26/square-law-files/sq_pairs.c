/* sq_pairs.c  (agent squareFiles)
   Exact-integer enumeration of the square-law pairs (casebook B-09, ledger L-18) on one lane.
   Law: for a lane prime l (5, 7, 13), an address A = 24n - 1 in the law class ((-A/l) = -1) and a
   multiplier m with gcd(m, 6 l) = 1:   p[A m^2] = p[A] * M(A, m)  (mod l),  p[A] = p(n), p[A m^2] = p(n2),
   n2 = (A m^2 + 1)/24,   M(A, m) = prod over q^j || m of  a_q^j * ( sigma(q^j) - e_q sigma(q^(j-1)) ),
   a_q = (3/q) / q^2 (inverse taken on the lane), e_q = (-A/q) (Legendre symbol, 0 when q divides A).
   A PAIR here (Claude's reading of the casebook: see REPORT) = (A, m) with A in the law class, m >= mmin (5),
   gcd(m, 6 l) = 1 and n2 <= N (or < N). No condition on gcd(A, m): the pairs are split into three categories
   so that every variant of that condition can be read off:
      C0: no prime of m divides A      C1: some prime of m divides A, none squared      C2: some q^2 divides A (q | m)
   The multiplier is computed twice, independently: by the divisor-sum form above and by the one-prime-at-a-time
   second-order recurrence a(j+1) = gamma a(j) - a(j-1)/q^3, gamma = a_q (1 + q) (casebook B-08); the number of
   pairs on which the two differ is printed (stepdiff).
   If a table of p(n) mod l (uint16, from sq_ptable) is given, p(n2) = p(n) M (mod l) is tested for n2 <= NT.
   usage: sq_pairs l N table.bin|- NT incl mmin [perturb [clsval [SK]]]
        incl = 1: n2 <= N ; 0: n2 < N.   perturb = 1 flips the sign of e (negative control); clsval = -1 (law class,
        default) or +1 (the other class, negative control).   build: gcc -O3 -o sq_pairs sq_pairs.c
   Everything is integer arithmetic (A1). No Fermat inverse: inverses by extended Euclid, symbols by reciprocity.
*/
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned long long u64;
typedef long long i64;

static int jacobi(i64 a, u64 n) {           /* n odd > 0, reciprocity (binary) algorithm */
    i64 aa = a % (i64)n; if (aa < 0) aa += (i64)n;
    u64 x = (u64)aa, y = n; int t = 1;
    while (x) {
        while ((x & 1) == 0) { x >>= 1; u64 r = y & 7; if (r == 3 || r == 5) t = -t; }
        u64 tmp = x; x = y; y = tmp;
        if ((x & 3) == 3 && (y & 3) == 3) t = -t;
        x %= y;
    }
    return y == 1 ? t : 0;
}
static int inv_mod(i64 a, int l) {          /* extended Euclid; a coprime to l */
    i64 t = 0, nt = 1, r = l, nr = ((a % l) + l) % l;
    while (nr) { i64 q = r / nr, tmp = t - q * nt; t = nt; nt = tmp; tmp = r - q * nr; r = nr; nr = tmp; }
    if (t < 0) t += l;
    return (int)t;
}
typedef struct { u64 pairs, zero, comp, checked, mism, stepdiff, largest; } Cnt;

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: %s l N table|- NT incl mmin\n", argv[0]); return 1; }
    int l = atoi(argv[1]); i64 N = atoll(argv[2]); const char *tab = argv[3]; i64 NT = atoll(argv[4]);
    int incl = atoi(argv[5]); i64 mmin = atoll(argv[6]);
    int perturb = argc > 7 ? atoi(argv[7]) : 0; int clsval = argc > 8 ? atoi(argv[8]) : -1;
    u64 SK = argc > 9 ? (u64)atoll(argv[9]) : 0;      /* SK > 0: print about 1 in SK of the pairs with n2 > NT as SAMPLE lines */
    i64 Alim = incl ? 24 * N - 1 : 24 * (N - 1) - 1;           /* A m^2 <= Alim  <=>  n2 <= N (or < N) */
    uint16_t *pt = NULL;
    if (strcmp(tab, "-") != 0) {
        FILE *f = fopen(tab, "rb"); if (!f) { fprintf(stderr, "no table\n"); return 1; }
        pt = (uint16_t *)malloc((size_t)(NT + 1) * 2);
        if (fread(pt, 2, (size_t)(NT + 1), f) != (size_t)(NT + 1)) { fprintf(stderr, "short table\n"); return 1; }
        fclose(f);
    }
    int cls[64]; for (int r = 0; r < l; r++) cls[r] = (jacobi((l - r) % l, (u64)l) == clsval);   /* (-A/l) = -1 */
    i64 MMAX = 2; while (MMAX * MMAX * 23 <= Alim) MMAX++;     /* smallest A is 23 or more */
    int *spf = (int *)calloc((size_t)MMAX + 1, sizeof(int));
    for (i64 i = 2; i <= MMAX; i++) if (!spf[i]) for (i64 j = i; j <= MMAX; j += i) if (!spf[j]) spf[j] = (int)i;
    Cnt cat[3]; memset(cat, 0, sizeof cat);
    int nb = 40; u64 octp[3][40], octz[3][40]; memset(octp, 0, sizeof octp); memset(octz, 0, sizeof octz);
    uint8_t *bm[3] = {NULL, NULL, NULL};                        /* distinct n2 forced to 0, per variant V1,V2,V3 */
    if (N <= 400000000LL) for (int v = 0; v < 3; v++) bm[v] = (uint8_t *)calloc((size_t)(N / 8 + 2), 1);
    u64 forced[3] = {0, 0, 0};
    /* per-m table for the first few m: pairs and zero reads (all categories) */
    u64 mpairs[64], mzero[64]; i64 mlist[64]; int nm = 0; memset(mpairs, 0, sizeof mpairs); memset(mzero, 0, sizeof mzero);
    for (i64 m = mmin; m <= MMAX; m++) {
        if (m % 2 == 0 || m % 3 == 0 || m % l == 0) continue;
        i64 Amax = Alim / (m * m);
        if (Amax < 23) continue;
        /* factorisation of m and the lane constants of each prime power */
        int nq = 0; i64 qq[8]; int jj[8]; i64 x = m;
        while (x > 1) { int q = spf[x]; int j = 0; while (x % q == 0) { x /= q; j++; } qq[nq] = q; jj[nq] = j; nq++; }
        int comp = !(nq == 1 && jj[0] == 1);
        int aq[8], gam[8], iq3[8]; int sg[8][40]; int sgm1[8];
        for (int i = 0; i < nq; i++) {
            i64 q = qq[i]; int three = jacobi(3, (u64)q);           /* (3/q) = +-1 */
            int iq2 = inv_mod((q % l) * (q % l) % l, l);
            aq[i] = ((three * iq2) % l + l) % l;
            gam[i] = (int)((i64)aq[i] * ((1 + q) % l) % l);
            iq3[i] = inv_mod(((q % l) * (q % l) % l) * (q % l) % l, l);
            int s = 1, pw = 1; sg[i][0] = 1 % l;                      /* sigma(q^0), sigma(q^1), ... mod l */
            for (int j = 1; j <= jj[i]; j++) { pw = (int)((i64)pw * (q % l) % l); s = (s + pw) % l; sg[i][j] = s; }
            (void)sgm1;
        }
        int rec_idx = -1; for (int i = 0; i < nm; i++) if (mlist[i] == m) rec_idx = i;
        if (rec_idx < 0 && nm < 64) { mlist[nm] = m; rec_idx = nm++; }
        for (i64 A = 23; A <= Amax; A += 24) {
            if (!cls[A % l]) continue;
            int anydiv = 0, anysq = 0; int e[8];
            for (int i = 0; i < nq; i++) {
                i64 q = qq[i]; i64 r = A % q;
                if (r == 0) { e[i] = 0; anydiv = 1; if ((A % (q * q)) == 0) anysq = 1; }
                else e[i] = jacobi(q - r, (u64)q);
            }
            if (perturb == 1) for (int i = 0; i < nq; i++) e[i] = -e[i];
            int c = anysq ? 2 : (anydiv ? 1 : 0);
            /* multiplier, divisor-sum form */
            i64 mult = 1 % l;
            for (int i = 0; i < nq; i++) {
                int j = jj[i]; i64 t = (sg[i][j] - e[i] * (j >= 1 ? sg[i][j - 1] : 0)) % l; if (t < 0) t += l;
                i64 aj = 1; for (int u = 0; u < j; u++) aj = aj * aq[i] % l;
                mult = mult * (aj * t % l) % l;
            }
            /* multiplier, one-prime-at-a-time recurrence */
            i64 mult2 = 1 % l;
            for (int i = 0; i < nq; i++) {
                int j = jj[i];
                i64 prev = 1 % l;
                i64 cur = (i64)aq[i] * (((1 + qq[i] - e[i]) % l + l) % l) % l;
                for (int u = 1; u < j; u++) {
                    i64 nxt = ((i64)gam[i] * cur - (i64)iq3[i] * prev) % l; if (nxt < 0) nxt += l;
                    prev = cur; cur = nxt;
                }
                mult2 = mult2 * cur % l;
            }
            i64 n = (A + 1) / 24, n2 = (A * m * m + 1) / 24;
            Cnt *C = &cat[c];
            C->pairs++; if (mult == 0) C->zero++; if (comp) C->comp++; if ((u64)m > C->largest) C->largest = (u64)m;
            if (mult != mult2) C->stepdiff++;
            if (SK && c <= 1 && n2 > NT) {
                u64 h = ((u64)A * 11400714819323198485ULL) ^ ((u64)m * 14029467366897019727ULL);
                h ^= h >> 29; h *= 0xbf58476d1ce4e5b9ULL; h ^= h >> 32;
                if (h % SK == 0) printf("SAMPLE %lld %lld %lld %lld %lld\n", (long long)A, (long long)m, (long long)n, (long long)n2, (long long)mult);
            }
            int b = 63 - __builtin_clzll((u64)n2); octp[c][b]++; if (mult == 0) octz[c][b]++;
            if (rec_idx >= 0 && c <= 1) { mpairs[rec_idx]++; if (mult == 0) mzero[rec_idx]++; }
            if (mult == 0) {
                int inV[3] = {1, c == 0, c <= 1};
                for (int v = 0; v < 3; v++) if (inV[v] && bm[v]) {
                    if (!(bm[v][n2 >> 3] & (1 << (n2 & 7)))) { bm[v][n2 >> 3] |= (uint8_t)(1 << (n2 & 7)); forced[v]++; }
                }
            }
            if (pt && n2 <= NT) {
                C->checked++;
                if (pt[n2] != (uint16_t)((i64)pt[n] * mult % l)) {
                    if (!C->mism) printf("FIRSTMISM cat %d A %lld m %lld n %lld n2 %lld table %d expected %lld\n", c, (long long)A, (long long)m, (long long)n, (long long)n2, (int)pt[n2], (long long)((i64)pt[n] * mult % l));
                    C->mism++;
                }
            }
        }
    }
    printf("lane %d N %lld incl %d mmin %lld MMAX %lld Alim %lld\n", l, (long long)N, incl, (long long)mmin, (long long)MMAX, (long long)Alim);
    for (int c = 0; c < 3; c++)
        printf("CAT %d pairs %llu zero %llu comp %llu largest %llu checked %llu mism %llu stepdiff %llu\n", c,
               cat[c].pairs, cat[c].zero, cat[c].comp, cat[c].largest, cat[c].checked, cat[c].mism, cat[c].stepdiff);
    printf("FORCED V1 %llu V2 %llu V3 %llu\n", forced[0], forced[1], forced[2]);
    for (int c = 0; c < 3; c++) for (int b = 0; b < nb; b++) if (octp[c][b]) printf("OCT %d %d %llu %llu\n", c, b, octp[c][b], octz[c][b]);
    for (int i = 0; i < nm; i++) printf("MROW %lld %llu %llu\n", (long long)mlist[i], mpairs[i], mzero[i]);
    return 0;
}
