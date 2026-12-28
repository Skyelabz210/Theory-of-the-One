#!/usr/bin/env python3
"""sq_complete_law.py  (agent squareFiles) -- the square law with its third term, on every address of the law class.
usage: python3 sq_complete_law.py TABLE_DIR OUT_DIR
Casebook B-09 gives p[A m^2] = p[A] * M(A, m) for pairs where no prime of m has its square dividing A. Casebook B-34 gives the
whole weight -1/2 operator  T(q^2) f[A] = f[q^2 A] + (-3A/q) q^-2 f[A] + [q^2 | A] q^-3 f[A/q^2]  and says that on lanes 5, 7, 13 it acts as
one number on the law class. Written as a statement about p mod l (A in the law class, q prime, q != l, q >= 5), with
a_q = (3/q) q^-2 and lambda_q = a_q (1 + q):
        p[q^2 A] = (lambda_q - a_q e) p[A] - [q^2 | A] q^-3 p[A/q^2],      e = (-A/q)  (0 when q divides A).        (*)
Test 1: (*) on every address A of the law class with q^2 A <= 24 n - 1, n <= 3,000,000, for every prime 5 <= q <= 300, q != l.
Test 2: the pairs (A, m) with some q^2 | A (q | m), which the two uploaded files leave out, evaluated by applying (*) one prime at a time
        (a recursion that reads the table only at m = 1), against the table.
Integers only; (3/q) and (-A/q) by tables of squares; inverses by extended Euclid."""
import sys, csv, math
import numpy as np

def squares_table(q):
    leg = np.full(q, -1, dtype=np.int64); leg[0] = 0
    for i in range(1, q): leg[i * i % q] = 1
    return leg

def primes_upto(n):
    s = np.ones(n + 1, dtype=bool); s[:2] = False
    for i in range(2, math.isqrt(n) + 1):
        if s[i]: s[i * i::i] = False
    return np.nonzero(s)[0].tolist()

def main():
    tabdir, outdir = sys.argv[1:3]
    N = 3_000_000
    out = []
    def P(*a):
        s = ' '.join(str(x) for x in a); print(s, flush=True); out.append(s)
    rows = []
    for l in (5, 7, 13):
        T = np.fromfile(f'{tabdir}/p{l}.bin', dtype=np.uint16).astype(np.int64)
        legl = squares_table(l)
        tot = tot3 = bad = bad3 = bad3_without = 0
        for q in primes_upto(300):
            if q < 5 or q == l: continue
            legq = squares_table(q)
            a = (int(legq[3 % q]) * pow(q * q % l, -1, l)) % l           # (3/q) q^-2 on the lane
            lam = a * (1 + q) % l; iq3 = pow(q ** 3 % l, -1, l)
            nmax = (24 * N - 1) // (24 * q * q)                            # q^2 A <= 24 N - 1, A = 24 n - 1
            n = np.arange(1, nmax + 1, dtype=np.int64); A = 24 * n - 1
            keep = legl[(-A) % l] == -1                                   # law class: (-A/l) = -1
            n = n[keep]; A = A[keep]
            e = legq[(-A) % q]
            n2 = (q * q * A + 1) // 24
            main = ((lam - a * e) % l) * T[n] % l
            third = np.zeros_like(main); m3 = (A % (q * q)) == 0
            third[m3] = iq3 * T[(A[m3] // (q * q) + 1) // 24] % l
            pred = (main - third) % l
            neq = pred != T[n2]
            neq_wo = main % l != T[n2]
            tot += len(n); tot3 += int(m3.sum()); bad += int(neq.sum()); bad3 += int((neq & m3).sum()); bad3_without += int((neq_wo & m3).sum())
        P(f'lane {l}: single-prime relation (*) on all law-class addresses, primes 5..300 except {l}: checks {tot:,}; checks with q^2 | A {tot3:,}; mismatches of (*) {bad}; (of those with q^2 | A: {bad3}); '
          f'without the third term, mismatches among the q^2 | A checks: {bad3_without:,}')
        rows.append((l, tot, tot3, bad, bad3_without))
        # test 2: pairs with some q^2 | A, by one prime at a time with the third term
        def make(l):
            const = {}
            def getc(q):
                if q not in const:
                    leg = squares_table(q)
                    a = (int(leg[3 % q]) * pow(q * q % l, -1, l)) % l
                    const[q] = (leg, a, a * (1 + q) % l, pow(q ** 3 % l, -1, l))
                return const[q]
            return getc
        getc = make(l)
        cache = {}
        def F(A, m):
            if m == 1: return int(T[(A + 1) // 24])
            key = (A, m)
            if key in cache: return cache[key]
            q = next(d for d in range(2, m + 1) if m % d == 0)          # smallest prime factor
            m1 = m // q; A1 = A * m1 * m1
            leg, a, lam, iq3 = getc(q)
            e = int(leg[(-A1) % q])
            val = ((lam - a * e) % l) * F(A, m1)
            if A1 % (q * q) == 0:
                third = F(A, m1 // q) if m1 % q == 0 else F(A // (q * q), m1)
                val -= iq3 * third
            cache[key] = val % l
            return cache[key]
        cnt = [0, 0, 0, 0]       # C2 pairs, mismatches of the recursion; C0/C1 pairs, mismatches of the recursion against the table
        for m in range(5, 1800):
            if math.gcd(m, 6 * l) != 1: continue
            Amax = (24 * N - 1) // (m * m)
            if Amax < 23: continue
            qs = [d for d in range(2, m + 1) if m % d == 0 and all(d % k for k in range(2, math.isqrt(d) + 1))]
            for A in range(23, Amax + 1, 24):
                if legl[(-A) % l] != -1: continue
                c2 = any(A % (q * q) == 0 for q in qs)
                n2 = (A * m * m + 1) // 24
                ok = F(A, m) == int(T[n2])
                if c2: cnt[0] += 1; cnt[1] += (not ok)
                else: cnt[2] += 1; cnt[3] += (not ok)
        P(f'lane {l}: pairs by the recursion (*) one prime at a time: pairs with some q^2 | A: {cnt[0]:,}, mismatches {cnt[1]}; pairs of the uploaded files\' kind: {cnt[2]:,}, mismatches {cnt[3]}')
        rows.append((l, 'pairs', cnt[0], cnt[1], cnt[2], cnt[3]))
    open(f'{outdir}/complete_law_log.txt', 'w').write('\n'.join(out) + '\n')
    with open(f'{outdir}/complete_law_summary.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['lane', 'test', 'checks', 'checks_with_q2_dividing_A_or_pairs_C2', 'mismatches_of_full_form', 'mismatches_without_third_term_or_pairs_V3_mismatches'])
        for r in rows:
            if r[1] == 'pairs': w.writerow([r[0], 'pairs (recursion, with third term)', r[2] + r[4], r[2], r[3] + r[5], r[5]])
            else: w.writerow([r[0], 'single prime (*)', r[1], r[2], r[3], r[4]])

if __name__ == '__main__':
    main()
