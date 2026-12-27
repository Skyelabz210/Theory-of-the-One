"""Two additions made during the run.
1. Three integrals of paper 1 in the form the lock needs: integrate term by term with the one declared integral
   int_0^inf x^(n-1) e^(-a x) dx = (n-1)!/a^n, write zeta(n) = (2 pi)^n B_n/(2 n!) (paper 1, R01-0053), and compare
   the exact rational multipliers of the same power of pi.
2. The lock Ramanujan states for tau on 23 (paper 28), asked on every lane: the (l+1)-th power of a series that
   lives on squares reads 0 on lane l wherever the address is a non-residue of l.
Loaded after the other files; uses B, custom, theta_sq, psi_tri."""
from fractions import Fraction as Fr


def register_more(B):
    def fact(k):
        r = 1
        for i in range(2, k + 1):
            r *= i
        return r

    def integrals():
        Bn = bernoulli_ramanujan(40)
        ev = list(range(2, 41, 2))
        zeta_mult = lambda n: Fr(2 ** n) * Bn[n] / (2 * fact(n))          # zeta(n) = this times pi^n
        # (25): B_n/(2n) = int x^(n-1)/(e^(2 pi x) - 1) dx = sum_k (n-1)!/(2 pi k)^n = (n-1)! zeta(n)/(2 pi)^n: pi^0
        bad = sum(1 for n in ev if Fr(fact(n - 1), 2 ** n) * zeta_mult(n) != Bn[n] / (2 * n))
        custom(B, 'R01-0055 (25), R01-0056', 'B_n/(2n) = int_0^inf x^(n-1)/(e^(2 pi x) - 1) dx   [term by term; multipliers of pi^0, n = 2..40]', len(ev), bad, None, kind='integral, by moments')
        # R01-0057: int x^n/(e^(pi x) - e^(-pi x))^2 dx = B_n/(4 pi): 1/(e^(pi x)-e^(-pi x))^2 = sum k e^(-2 pi k x); multipliers of pi^-1
        bad = sum(1 for n in ev if Fr(fact(n), 2 ** (n + 1)) * zeta_mult(n) != Bn[n] / 4)
        custom(B, 'R01-0057', 'int_0^inf x^n/(e^(pi x) - e^(-pi x))^2 dx = B_n/(4 pi)   [term by term; multipliers of 1/pi, n = 2..40]', len(ev), bad, None, kind='integral, by moments')
        # (26): int x^(n-2) log(1 - e^(-2 pi x)) dx = -pi B_n/(n(n-1)): log(1-y) = -sum y^k/k; multipliers of pi^1
        bad = sum(1 for n in ev if -Fr(fact(n - 2), 2 ** (n - 1)) * zeta_mult(n) != -Bn[n] / (n * (n - 1)))
        custom(B, 'R01-0058 (26)', 'int_0^inf x^(n-2) log(1 - e^(-2 pi x)) dx = -pi B_n/(n(n-1))   [term by term; multipliers of pi, n = 2..40]', len(ev), bad, None, kind='integral, by moments')
        # R30-0079 against R01-0030: the constant 7709321041217 is the numerator of B_32 and 32640 = 2 . 32 . 510
        ok = (Bn[32] == Fr(7709321041217, 510)) and 32640 == 2 * 32 * 510 and (Bn[12] == Fr(691, 2730)) and 65520 == 2 * 12 * 2730
        custom(B, 'R30-0079 and R30-0015 (1.63) against R01-0030', '7709321041217 and 691 are the numerators of B_32 and B_12; 32640 = 2 . 32 . 510 and 65520 = 2 . 12 . 2730 (twice the index times the denominator)',
               2, int(not ok), None, kind='arithmetic')

    def power_locks():
        s = B.tns
        N = B.N
        lanes = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
        fam = [('phi: 1 + 2x + 2x^4 + 2x^9 + ...', theta_sq(s), lambda n: n, 'n'),
               ('psi: 1 + x + x^3 + x^6 + ...', psi_tri(s), lambda n: 8 * n + 1, '8n + 1'),
               ('f: (1-x)(1-x^2)(1-x^3)...', s.f, lambda n: 24 * n + 1, '24n + 1')]
        out = []
        for name, base, addr, addr_txt in fam:
            for l in lanes:
                res = {(a * a) % l for a in range(l)}
                t = base ** (l + 1)
                v = B.lane_view(t, l)
                idx = [n for n in range(N) if addr(n) % l not in res]
                bad = int(sum(1 for n in idx if v[n] != 0))
                live = int(np.count_nonzero(v))
                out.append((name, l, addr_txt, len(idx), bad, live))
                custom(B, f'extension of R28-0010 [{name.split(":")[0]}, lane {l}]',
                       f'the power {l + 1} of {name} reads 0 on lane {l} at every address where {addr_txt} is a non-residue of {l}   [{live} of {N} addresses read non-zero on the lane]',
                       len(idx), bad, bad, kind='lock on the non-residue classes')
        return out

    return dict(integrals=integrals, power_locks=power_locks)
