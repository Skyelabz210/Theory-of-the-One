/* sq_ptable.c  (agent squareFiles)
   Exact p(n) mod M for n = 0..N by Euler's pentagonal recurrence, integers only (A1).
   M may be any modulus up to 65535: a lane prime (5, 7, 13) or a sister (455). Each M is its own run:
   no packed number, no residues taken afterwards (lanewise).
   Written independently of the handoff bundle's src/p_mod.c (own loop layout, uint16 values, int32 sums).
   usage: sq_ptable M N out.bin        out.bin = N+1 values, uint16 little endian
   build: gcc -O3 -o sq_ptable sq_ptable.c       run: nice -n 10 ./sq_ptable 5 3000000 p5.bin
*/
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s M N out.bin\n", argv[0]); return 1; }
    long M = atol(argv[1]); long N = atol(argv[2]);
    uint16_t *p = (uint16_t *)malloc((size_t)(N + 1) * sizeof(uint16_t));
    if (!p) { fprintf(stderr, "malloc\n"); return 1; }
    long K = 0;
    while ((K + 1) * (3 * (K + 1) - 1) / 2 <= N) K++;
    int32_t *g1 = (int32_t *)malloc((size_t)(K + 2) * 4), *g2 = (int32_t *)malloc((size_t)(K + 2) * 4);
    for (long k = 1; k <= K + 1; k++) { g1[k] = (int32_t)(k * (3 * k - 1) / 2); g2[k] = (int32_t)(k * (3 * k + 1) / 2); }
    p[0] = (uint16_t)(1 % M);
    for (long n = 1; n <= N; n++) {
        int32_t accp = 0, accm = 0;
        long k = 1;
        for (; g2[k] <= n; k += 2) {            /* odd k: both pentagonals fit, sign +  */
            accp += p[n - g1[k]] + p[n - g2[k]];
            if (g2[k + 1] > n) { k += 1; goto tail; }
            accm += p[n - g1[k + 1]] + p[n - g2[k + 1]];
        }
        /* odd k with only g1 fitting */
        if (g1[k] <= n) accp += p[n - g1[k]];
        goto done;
tail:   /* even k = (k) with only g1 fitting (g2 too big) */
        if (g1[k] <= n) accm += p[n - g1[k]];
done:;
        int32_t acc = (accp - accm) % (int32_t)M;
        if (acc < 0) acc += (int32_t)M;
        p[n] = (uint16_t)acc;
    }
    FILE *f = fopen(argv[3], "wb");
    if (!f) { fprintf(stderr, "fopen\n"); return 1; }
    fwrite(p, 2, (size_t)(N + 1), f);
    fclose(f);
    return 0;
}
