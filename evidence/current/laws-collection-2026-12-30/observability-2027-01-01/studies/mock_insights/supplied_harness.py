#!/usr/bin/env python3
"""
Preregistered Exact-Integer Residue Test Harness:
Applying 3rd-, 5th-, and 7th-Order Ramanujan Mock Theta Functions
IN RESIDUE on the 4-Ring Dresden CRT Torus (L = 873,080).

Axioms enforced:
- A1: Exact integers only (zero float, zero rounding).
- A2: No Garner/MRC/DynCRT; componentwise lane arithmetic + fixed idempotents;
      Extended Euclid inverses only (Python pow(a, -1, m)).
"""

import hashlib
from math import gcd

# ---------------------------------------------------------------------------
# Preregistration Block
# ---------------------------------------------------------------------------
PREREG = """PREREG_4RING_MOCK_THETA_RESIDUE_V1
TORUS_RINGS = (260, 365, 584, 11960)
LANES = (8, 5, 13, 23, 73), L = 873080
CLAIMS:
  C1: 3rd-order odd 3f(z_d): inversion-free 4*W_d == Hensel-inverted 4*B_d
      and d*(4*W_d) == S4 integer-scaled sawtooth on all 5 lanes & 4 rings.
  C2: 3rd-order even compensated -4*W_k(z_{2k}): 6h*(-4*W_k) == R4 period-12h
      sawtooth on all 5 lanes & 4 rings; all coefficients divisible by 4 mod 8.
  C3: 5th-order odd f0(z_d), f1(z_d): inversion-free == Hensel-inverted on
      all 5 lanes; even psi0(z_{2k}) terminates finitely; 3rd-order Frobenius
      collapse f(q) == phi(q) (mod 2) to q^80.
  C4: Prism telemetry: lane 5 at d=5 yields exact nilpotent 4-jet in F_5[e]/(e^4);
      lane 73 at d|72 matches direct scalar root evaluations in F_73^x.
  C5: 7th-order (q)_inf F_j(q) mod L: lane-5 signed 3-cycle f1(25n+1)=f0(n),
      f2(25n-3)=-f1(n), f0(25n+8)=f2(n) AND lane-13 inert sign-flip
      f0(169n+6)=-f0(n), f1(169n-18)=-f1(n), f2(169n+54)=-f2(n) hold exactly;
      giant-n pole-depth floor-drop matches brute count and split-residue law.
  C6: Fault-injection signatures (Page-62 4160, Eclipse-23 520, Half-turn 436540)
      on mock-theta ring outputs match theoretical pairwise lock matrices.
  C7: Mandatory mutants (wrong sign, truncated lap, shifted Garvan offset,
      composite Fermat inverse) MUST fail; Class-Layer witness 97 vs 671599328497
      collides on all 4 rings + M=30030 + 36|37 while flipping (-3)^((p-1)/4) mod p.
KILL_CONDITION: Any single coefficient mismatch, lock breach, or passing mutant.
"""

LANES = (8, 5, 13, 23, 73)
LANE_PRIMES = {8: (2, 3), 5: (5, 1), 13: (13, 1), 23: (23, 1), 73: (73, 1)}
L_TORUS = 873080
RINGS = (260, 365, 584, 11960)
# Constituent prime-power factors of each Dresden ring (all sub-projections of LANES)
RING_FACTORS = {
    260: (4, 5, 13),
    365: (5, 73),
    584: (8, 73),
    11960: (8, 5, 13, 23),
}

# Precomputed fixed orthogonal idempotents mod L (no Garner cascade)
IDEMPOTENTS_L = {}
for q in LANES:
    cof = L_TORUS // q
    IDEMPOTENTS_L[q] = (cof * pow(cof, -1, q)) % L_TORUS
assert sum(IDEMPOTENTS_L.values()) % L_TORUS == 1

# Precomputed local idempotents for each of the 4 rings from its constituent lanes
RING_IDEMPOTENTS = {}
for t, facs in RING_FACTORS.items():
    RING_IDEMPOTENTS[t] = {}
    for f in facs:
        cof = t // f
        RING_IDEMPOTENTS[t][f] = (cof * pow(cof, -1, f)) % t
    assert sum(RING_IDEMPOTENTS[t].values()) % t == 1


def assemble_L(lane_vals):
    """Assemble a scalar mod L from dict {lane: val} via fixed idempotents."""
    s = 0
    for q in LANES:
        s += IDEMPOTENTS_L[q] * lane_vals[q]
    return s % L_TORUS


def center_L(x):
    """Signed centered lift into (-L/2, L/2] ONLY for final human-readable check."""
    x %= L_TORUS
    return x - L_TORUS if x > L_TORUS // 2 else x


def assemble_ring(t, lane_vals):
    """Read ring t directly from its constituent lanes (no global L reconstruction)."""
    s = 0
    for f in RING_FACTORS[t]:
        lane_src = 8 if f == 4 else f
        s += RING_IDEMPOTENTS[t][f] * (lane_vals[lane_src] % f)
    return s % t


# ---------------------------------------------------------------------------
# Exact Cyclotomic Polynomials Phi_d(x) over Z
# ---------------------------------------------------------------------------
_PHI_CACHE = {}


def poly_div_exact_Z(num, den):
    """Exact integer division of num by monic den (ascending powers)."""
    rem = list(num)
    d_deg = len(den) - 1
    assert den[-1] == 1
    if len(rem) - 1 < d_deg:
        assert all(c == 0 for c in rem)
        return [0]
    quot = [0] * (len(rem) - d_deg)
    for i in range(len(rem) - 1, d_deg - 1, -1):
        c = rem[i]
        quot[i - d_deg] = c
        if c != 0:
            for j in range(d_deg + 1):
                rem[i - d_deg + j] -= c * den[j]
    assert all(c == 0 for c in rem), "Non-exact division in cyclotomic build"
    while len(quot) > 1 and quot[-1] == 0:
        quot.pop()
    return quot


def cyclotomic_poly(d):
    if d in _PHI_CACHE:
        return _PHI_CACHE[d]
    # x^d - 1
    p = [0] * (d + 1)
    p[0] = -1
    p[d] = 1
    for k in range(1, d):
        if d % k == 0:
            p = poly_div_exact_Z(p, cyclotomic_poly(k))
    _PHI_CACHE[d] = tuple(p)
    return _PHI_CACHE[d]


# ---------------------------------------------------------------------------
# Exact Ring Arithmetic in (Z/mZ)[x] / (Phi_d(x))
# ---------------------------------------------------------------------------
class CyclotomicResidueRing:
    def __init__(self, d, mod):
        self.d = d
        self.mod = mod
        self.phi = cyclotomic_poly(d)
        self.deg = len(self.phi) - 1
        self.phi_mod = [c % mod for c in self.phi]

    def zero(self):
        return [0] * self.deg

    def one(self):
        v = [0] * self.deg
        v[0] = 1 % self.mod
        return v

    def const(self, c):
        v = [0] * self.deg
        v[0] = c % self.mod
        return v

    def add(self, a, b):
        m = self.mod
        return [(x + y) % m for x, y in zip(a, b)]

    def sub(self, a, b):
        m = self.mod
        return [(x - y) % m for x, y in zip(a, b)]

    def scale(self, c, a):
        m = self.mod
        c %= m
        return [(c * x) % m for x in a]

    def reduce(self, poly):
        m = self.mod
        deg = self.deg
        pm = self.phi_mod
        buf = [c % m for c in poly]
        if len(buf) < deg:
            buf.extend([0] * (deg - len(buf)))
        for i in range(len(buf) - 1, deg - 1, -1):
            c = buf[i] % m
            if c:
                for j in range(deg + 1):
                    buf[i - deg + j] = (buf[i - deg + j] - c * pm[j]) % m
        return buf[:deg]

    def mul(self, a, b):
        deg = self.deg
        m = self.mod
        prod = [0] * (2 * deg - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    if bj:
                        prod[i + j] = (prod[i + j] + ai * bj) % m
        return self.reduce(prod)

    def x_pow(self, e):
        """Return x^(e mod d) reduced mod Phi_d(x)."""
        r = e % self.d
        buf = [0] * (r + 1)
        buf[r] = 1 % self.mod
        return self.reduce(buf)

    def inv_prime_power(self, a, p, e):
        """Exact polynomial inverse in (Z/p^e Z)[x]/(Phi_d(x)) via EEA mod p + Hensel lift."""
        assert p ** e == self.mod

        # Trim helper over F_p
        def trim(v):
            w = [c % p for c in v]
            while len(w) > 1 and w[-1] == 0:
                w.pop()
            return w

        def p_divmod(u, v):
            u = trim(u)
            v = trim(v)
            dv = len(v) - 1
            inv_lv = pow(v[-1], -1, p)
            if len(u) - 1 < dv or (len(u) == 1 and u[0] == 0):
                return [0], u
            q = [0] * (len(u) - dv)
            for i in range(len(u) - 1, dv - 1, -1):
                c = (u[i] * inv_lv) % p
                q[i - dv] = c
                if c:
                    for j in range(dv + 1):
                        u[i - dv + j] = (u[i - dv + j] - c * v[j]) % p
            return trim(q), trim(u)

        def p_mul(u, v):
            res = [0] * (len(u) + len(v) - 1)
            for i, x in enumerate(u):
                if x:
                    for j, y in enumerate(v):
                        res[i + j] = (res[i + j] + x * y) % p
            return trim(res)

        def p_sub(u, v):
            n = max(len(u), len(v))
            res = [((u[i] if i < len(u) else 0) - (v[i] if i < len(v) else 0)) % p for i in range(n)]
            return trim(res)

        # EEA over F_p: find s*a + t*Phi_d = 1
        r0, r1 = trim([c % p for c in self.phi]), trim(a)
        s0, s1 = [0], [1]
        while not (len(r1) == 1 and r1[0] == 0):
            q, r2 = p_divmod(r0, r1)
            s2 = p_sub(s0, p_mul(q, s1))
            r0, r1 = r1, r2
            s0, s1 = s1, s2
        if len(r0) != 1 or r0[0] == 0:
            raise ZeroDivisionError(f"Non-unit in F_{p}[x]/(Phi_{self.d})")
        inv_g = pow(r0[0], -1, p)
        u = [(c * inv_g) % p for c in s0]
        if len(u) < self.deg:
            u.extend([0] * (self.deg - len(u)))
        u = self.reduce(u)

        # Hensel / Newton lift: u <- u * (2 - a*u) mod p^(2^k)
        cur_mod = p
        while cur_mod < self.mod:
            cur_mod = min(cur_mod * cur_mod, self.mod)
            ring_tmp = CyclotomicResidueRing(self.d, cur_mod)
            au = ring_tmp.mul([c % cur_mod for c in a], [c % cur_mod for c in u])
            two_minus_au = ring_tmp.sub(ring_tmp.const(2), au)
            u = ring_tmp.mul([c % cur_mod for c in u], two_minus_au)

        assert self.mul(a, u) == self.one(), "Hensel inverse verification failed"
        return u


# ---------------------------------------------------------------------------
# Mock Theta Evaluators (All Pure Residue, Zero Floats)
# ---------------------------------------------------------------------------
def chi6(m):
    r = m % 6
    return 1 if r == 1 else (-1 if r == 5 else 0)


def eval_W_lap(ring, steps):
    """Inversion-free unified lap sum W_steps(z) = sum_{m=0}^{steps-1} z^{m+1} prod_{j=1}^m (1+z^j)^2."""
    total = ring.zero()
    prod_sq = ring.one()
    one = ring.one()
    for m in range(steps):
        term = ring.mul(ring.x_pow(m + 1), prod_sq)
        total = ring.add(total, term)
        fac = ring.add(one, ring.x_pow(m + 1))
        prod_sq = ring.mul(prod_sq, ring.mul(fac, fac))
    return total


def eval_3f_odd_direct_hensel(ring, p, e):
    """Independent Route 2: 4 * sum_{n=0}^{d-1} z^{n^2} / prod_{j=1}^n (1+z^j)^2 via Hensel inverse."""
    total = ring.zero()
    denom = ring.one()
    one = ring.one()
    for n in range(ring.d):
        inv_den = ring.inv_prime_power(denom, p, e)
        total = ring.add(total, ring.mul(ring.x_pow(n * n), inv_den))
        fac = ring.add(one, ring.x_pow(n + 1))
        denom = ring.mul(denom, ring.mul(fac, fac))
    return ring.scale(4, total)


def eval_S4_odd_sawtooth(ring):
    """Independent Route 3: sum_{m=1}^{6d} chi(m)*(3d - m)*z^(-(m^2-1)/24) == d*(3f(z_d))."""
    d = ring.d
    total = ring.zero()
    for m in range(1, 6 * d + 1):
        c = chi6(m)
        if c:
            exp = -((m * m - 1) // 24)
            weight = c * (3 * d - m)
            total = ring.add(total, ring.scale(weight, ring.x_pow(exp)))
    return total


def eval_R4_even_sawtooth(ring):
    """Independent Route 2 for even h=2k: sum_{m=1}^{12h} chi(m)*(6h - m)*z^(-(m^2-1)/24) == 6h*(-4*W_k)."""
    h = ring.d
    total = ring.zero()
    for m in range(1, 12 * h + 1):
        c = chi6(m)
        if c:
            exp = -((m * m - 1) // 24)
            weight = c * (6 * h - m)
            total = ring.add(total, ring.scale(weight, ring.x_pow(exp)))
    return total


def eval_5th_f0_f1_odd(ring, p, e):
    """5th-order f0(z_d), f1(z_d) at odd d via BOTH inversion-free and Hensel-inverted routes."""
    d = ring.d
    one = ring.one()
    # Route 1: inversion-free
    f0_free, f1_free = ring.zero(), ring.zero()
    prod = ring.one()
    for m in range(d):
        e0 = ((m + 1) * (m + 2)) // 2
        e1 = (m * (m + 1)) // 2
        f0_free = ring.add(f0_free, ring.mul(ring.x_pow(e0), prod))
        f1_free = ring.add(f1_free, ring.mul(ring.x_pow(e1), prod))
        prod = ring.mul(prod, ring.add(one, ring.x_pow(m + 1)))
    f0_free = ring.scale(2, f0_free)
    f1_free = ring.scale(2, f1_free)

    # Route 2: direct Hensel inversion
    f0_dir, f1_dir = ring.zero(), ring.zero()
    denom = ring.one()
    for n in range(d):
        inv_den = ring.inv_prime_power(denom, p, e)
        f0_dir = ring.add(f0_dir, ring.mul(ring.x_pow(n * n), inv_den))
        f1_dir = ring.add(f1_dir, ring.mul(ring.x_pow(n * n + n), inv_den))
        denom = ring.mul(denom, ring.add(one, ring.x_pow(n + 1)))
    f0_dir = ring.scale(2, f0_dir)
    f1_dir = ring.scale(2, f1_dir)
    return (f0_free, f0_dir), (f1_free, f1_dir)


def eval_5th_psi0_even(ring):
    """5th-order psi0(z_{2k}) terminates finitely at n = k-1 (zero inversions)."""
    k = ring.d // 2
    one = ring.one()
    total = ring.zero()
    prod = ring.one()
    for n in range(k):
        exp = ((n + 1) * (n + 2)) // 2
        total = ring.add(total, ring.mul(ring.x_pow(exp), prod))
        prod = ring.mul(prod, ring.add(one, ring.x_pow(n + 1)))
    # Verify termination: next factor is 1 + z^k == 0 in Phi_{2k}
    assert prod == ring.zero(), "psi0 termination factor did not vanish!"
    return total


# ---------------------------------------------------------------------------
# 4-Ring Lock Verification on Polynomial Coefficient Vectors
# ---------------------------------------------------------------------------
def build_and_verify_4ring_tuple(lane_vecs, deg):
    """Assemble 4 Dresden ring polynomial vectors from 5 lanes and check all 6 pairwise CRT locks."""
    ring_vecs = {t: [] for t in RINGS}
    L_vec = []
    for idx in range(deg):
        lv = {q: lane_vecs[q][idx] for q in LANES}
        L_vec.append(assemble_L(lv))
        for t in RINGS:
            ring_vecs[t].append(assemble_ring(t, lv))

    # Verify all 6 pairwise locks coefficient-by-coefficient
    for i in range(len(RINGS)):
        for j in range(i + 1, len(RINGS)):
            t1, t2 = RINGS[i], RINGS[j]
            g = gcd(t1, t2)
            for c1, c2 in zip(ring_vecs[t1], ring_vecs[t2]):
                assert (c1 - c2) % g == 0, f"Pairwise lock failed ({t1}, {t2}) mod {g}"
    return ring_vecs, L_vec


# ---------------------------------------------------------------------------
# 7th-Order q-Series In Residue (Zero Inversions!)
# ---------------------------------------------------------------------------
def euler_pentagonal_mul_mod(series, N, mod):
    """Multiply series by (q)_inf mod (mod, q^N) using exact pentagonal numbers."""
    pent = []
    k = 0
    while True:
        e1 = k * (3 * k - 1) // 2
        e2 = k * (3 * k + 1) // 2
        sign = 1 if (k % 2 == 0) else -1
        if k == 0:
            pent.append((0, 1))
        else:
            if e1 < N:
                pent.append((e1, sign))
            if e2 < N:
                pent.append((e2, sign))
            if e1 >= N and e2 >= N:
                break
        k += 1

    out = [0] * N
    for e, sgn in pent:
        if sgn == 1:
            for i in range(e, N):
                out[i] = (out[i] + series[i - e]) % mod
        else:
            for i in range(e, N):
                out[i] = (out[i] - series[i - e]) % mod
    return out


def seventh_order_stripped_mod(N, mod):
    """Compute (q)_inf * F_j(q) mod (mod, q^N) purely via additive recurrence (no inversions)."""
    F0 = [0] * N
    F1 = [0] * N
    F2 = [0] * N
    # F0 = sum_{k>=0} q^{k^2} / prod_{j=k+1}^{2k} (1 - q^j)
    k = 0
    while k * k < N:
        term = [0] * N
        term[k * k] = 1
        for j in range(k + 1, 2 * k + 1):
            for i in range(j, N):
                term[i] = (term[i] + term[i - j]) % mod
        for i in range(N):
            F0[i] = (F0[i] + term[i]) % mod
        k += 1

    # F1 = sum_{k>=1} q^{k^2} / prod_{j=k}^{2k-1} (1 - q^j)
    k = 1
    while k * k < N:
        term = [0] * N
        term[k * k] = 1
        for j in range(k, 2 * k):
            for i in range(j, N):
                term[i] = (term[i] + term[i - j]) % mod
        for i in range(N):
            F1[i] = (F1[i] + term[i]) % mod
        k += 1

    # F2 = sum_{k>=0} q^{k^2+k} / prod_{j=k+1}^{2k+1} (1 - q^j)
    k = 0
    while k * k + k < N:
        term = [0] * N
        term[k * k + k] = 1
        for j in range(k + 1, 2 * k + 2):
            for i in range(j, N):
                term[i] = (term[i] + term[i - j]) % mod
        for i in range(N):
            F2[i] = (F2[i] + term[i]) % mod
        k += 1

    return (
        euler_pentagonal_mul_mod(F0, N, mod),
        euler_pentagonal_mul_mod(F1, N, mod),
        euler_pentagonal_mul_mod(F2, N, mod),
    )


def third_order_f_phi_mod2(N):
    """Compute f(q) and phi(q) mod (2, q^N) via pure additive recurrences."""
    f_ser = [0] * N
    phi_ser = [0] * N
    k = 0
    while k * k < N:
        # Mod 2: 1 + q^j == 1 - q^j
        tf = [0] * N
        tf[k * k] = 1
        for j in range(1, k + 1):
            for _ in range(2):  # squared factor
                for i in range(j, N):
                    tf[i] ^= tf[i - j]
        tphi = [0] * N
        tphi[k * k] = 1
        for j in range(1, k + 1):
            step = 2 * j
            for i in range(step, N):
                tphi[i] ^= tphi[i - step]
        for i in range(N):
            f_ser[i] ^= tf[i]
            phi_ser[i] ^= tphi[i]
        k += 1
    return f_ser, phi_ser


# ---------------------------------------------------------------------------
# Main Execution
# ---------------------------------------------------------------------------
def main():
    digest = hashlib.sha256(PREREG.encode("utf-8")).hexdigest()
    print(PREREG.strip())
    print(f"PREREG_SHA256 = {digest}\n")

    # =======================================================================
    # SUITE 1: 3rd-order f(z_d) odd & even natively on the 4-ring CRT torus
    # =======================================================================
    odd_orders = [3, 5, 7, 9, 11, 13, 15, 21, 25, 35]
    even_orders = [2, 4, 6, 8, 10, 12, 16, 20, 24]
    saved_d7_rings = None

    for d in odd_orders:
        lane_W = {}
        for q in LANES:
            p, e = LANE_PRIMES[q]
            ring = CyclotomicResidueRing(d, q)
            r1 = ring.scale(4, eval_W_lap(ring, d))
            r2 = eval_3f_odd_direct_hensel(ring, p, e)
            r3 = eval_S4_odd_sawtooth(ring)
            assert r1 == r2, f"Odd d={d} lane={q}: W != B"
            assert ring.scale(d, r1) == r3, f"Odd d={d} lane={q}: d*4W != S4"
            if q == 8:
                assert all(c % 4 == 0 for c in r1), f"Odd d={d}: 4 | 3f failed on lane 8"
            lane_W[q] = r1
        ring_vecs, L_vec = build_and_verify_4ring_tuple(lane_W, len(cyclotomic_poly(d)) - 1)
        if d == 7:
            saved_d7_rings = ring_vecs
            assert [center_L(c) for c in L_vec] == [12, 4, 0, 4, 4, 8]
    print(f"[PASS] Suite 1a (3rd-order odd 3f): {len(odd_orders)} orders x 5 lanes x 3 independent routes + 4-ring locks")

    for h in even_orders:
        k = h // 2
        lane_C = {}
        for q in LANES:
            ring = CyclotomicResidueRing(h, q)
            r1 = ring.scale(-4, eval_W_lap(ring, k))
            r2 = eval_R4_even_sawtooth(ring)
            assert ring.scale(6 * h, r1) == r2, f"Even h={h} lane={q}: 6h*(-4W) != R4"
            if q == 8:
                assert all(c % 4 == 0 for c in r1), f"Even h={h}: 4 | C failed on lane 8"
            lane_C[q] = r1
        _, L_vec = build_and_verify_4ring_tuple(lane_C, len(cyclotomic_poly(h)) - 1)
        if h == 2:
            assert [center_L(c) for c in L_vec] == [4]
        elif h == 4:
            assert [center_L(c) for c in L_vec] == [0, 4]
        elif h == 6:
            assert [center_L(c) for c in L_vec] == [0, -4]
    print(f"[PASS] Suite 1b (3rd-order even compensated): {len(even_orders)} orders x 5 lanes x 2 routes + 4-ring locks")

    # =======================================================================
    # SUITE 2: 5th-order f0, f1, psi0 + Frobenius collapse + Prism Telemetry
    # =======================================================================
    for d in [3, 5, 7, 9, 11, 13, 15]:
        lf0, lf1 = {}, {}
        for q in LANES:
            p, e = LANE_PRIMES[q]
            ring = CyclotomicResidueRing(d, q)
            (f0_a, f0_b), (f1_a, f1_b) = eval_5th_f0_f1_odd(ring, p, e)
            assert f0_a == f0_b and f1_a == f1_b, f"5th-order mismatch d={d} lane={q}"
            if q == 8:
                assert all(c % 2 == 0 for c in f0_a) and all(c % 2 == 0 for c in f1_a)
            lf0[q], lf1[q] = f0_a, f1_a
        build_and_verify_4ring_tuple(lf0, len(cyclotomic_poly(d)) - 1)
        build_and_verify_4ring_tuple(lf1, len(cyclotomic_poly(d)) - 1)

    for h in [2, 4, 6, 8, 10, 12]:
        lpsi = {}
        for q in LANES:
            ring = CyclotomicResidueRing(h, q)
            lpsi[q] = eval_5th_psi0_even(ring)
        build_and_verify_4ring_tuple(lpsi, len(cyclotomic_poly(h)) - 1)

    # Frobenius collapse f == phi (mod 2) to q^80
    f_m2, phi_m2 = third_order_f_phi_mod2(80)
    assert f_m2 == phi_m2, "Frobenius collapse f == phi (mod 2) failed!"

    # Prism telemetry 1: Lane 5 at d=5 -> nilpotent 4-jet F_5[eps]/(eps^4), x = 1 + eps
    r5 = CyclotomicResidueRing(5, 5)
    v3f_d5 = r5.scale(4, eval_W_lap(r5, 5))  # polynomial in x
    # Convert p(x) to p(1 + eps) mod (5, eps^4)
    jet = [0, 0, 0, 0]
    binom = [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]
    for deg_i, coeff in enumerate(v3f_d5):
        for j in range(deg_i + 1):
            jet[j] = (jet[j] + coeff * binom[deg_i][j]) % 5
    # Verify independent evaluation directly in F_5[eps]/(eps^4): 4 * sum_{m=0}^4 (1+e)^{m+1} prod(2+e...)^2
    def jet_mul(a, b):
        res = [0, 0, 0, 0]
        for i in range(4):
            for j in range(4 - i):
                res[i + j] = (res[i + j] + a[i] * b[j]) % 5
        return res
    def jet_pow_1pe(k):
        res, base = [1, 0, 0, 0], [1, 1, 0, 0]
        for _ in range(k):
            res = jet_mul(res, base)
        return res
    jet_direct = [0, 0, 0, 0]
    psq = [1, 0, 0, 0]
    for m in range(5):
        t = jet_mul(jet_pow_1pe(m + 1), psq)
        jet_direct = [(jet_direct[i] + t[i]) % 5 for i in range(4)]
        fac = jet_pow_1pe(m + 1)
        fac[0] = (fac[0] + 1) % 5
        psq = jet_mul(psq, jet_mul(fac, fac))
    jet_direct = [(4 * c) % 5 for c in jet_direct]
    assert jet == jet_direct, "Lane-5 nilpotent 4-jet mismatch!"

    # Prism telemetry 2: Lane 73 completely split at d = 9 (9 | 72)
    r73 = CyclotomicResidueRing(9, 73)
    poly_73 = r73.scale(4, eval_W_lap(r73, 9))
    # Find primitive 9th roots in F_73^x (g=5 is primitive mod 73, so 5^8 has order 9)
    z9 = pow(5, 8, 73)
    assert pow(z9, 9, 73) == 1 and pow(z9, 3, 73) != 1
    for k in [1, 2, 4, 5, 7, 8]:
        z = pow(z9, k, 73)
        # Evaluate polynomial at scalar z
        val_poly = sum(c * pow(z, i, 73) for i, c in enumerate(poly_73)) % 73
        # Direct scalar W_9(z) in F_73
        val_sc, ps = 0, 1
        for m in range(9):
            val_sc = (val_sc + pow(z, m + 1, 73) * ps) % 73
            f_sc = (1 + pow(z, m + 1, 73)) % 73
            ps = (ps * f_sc * f_sc) % 73
        val_sc = (4 * val_sc) % 73
        assert val_poly == val_sc, f"Lane-73 split scalar mismatch at k={k}"
    print(f"[PASS] Suite 2 (5th-order + Frobenius mod 2 + Lane-5 4-jet {jet} + Lane-73 split)")

    # =======================================================================
    # SUITE 3: 7th-Order Inert-Prime Transduction (Lanes 5 & 13) + Pole Depths
    # =======================================================================
    N_SER = 200
    lane_f0, lane_f1, lane_f2 = {}, {}, {}
    for q in LANES:
        lane_f0[q], lane_f1[q], lane_f2[q] = seventh_order_stripped_mod(N_SER, q)

    f0_L = [assemble_L({q: lane_f0[q][i] for q in LANES}) for i in range(N_SER)]
    f1_L = [assemble_L({q: lane_f1[q][i] for q in LANES}) for i in range(N_SER)]
    f2_L = [assemble_L({q: lane_f2[q][i] for q in LANES}) for i in range(N_SER)]

    # Lane-5 signed 3-cycle mod L_TORUS
    cnt_l5 = 0
    for n in range(N_SER):
        if 25 * n + 1 < N_SER:
            assert f1_L[25 * n + 1] == f0_L[n], f"Lane-5 f0->f1 failed at n={n}"
            cnt_l5 += 1
        if 1 <= n and 25 * n - 3 < N_SER:
            assert f2_L[25 * n - 3] == (-f1_L[n]) % L_TORUS, f"Lane-5 f1->-f2 failed at n={n}"
            cnt_l5 += 1
        if 25 * n + 8 < N_SER:
            assert f0_L[25 * n + 8] == f2_L[n], f"Lane-5 f2->f0 failed at n={n}"
            cnt_l5 += 1

    # NEW Lane-13 inert diagonal sign-flip mod L_TORUS
    cnt_l13 = 0
    for n in range(N_SER):
        if 169 * n + 6 < N_SER:
            assert f0_L[169 * n + 6] == (-f0_L[n]) % L_TORUS, f"Lane-13 f0 flip failed at n={n}"
            cnt_l13 += 1
        if 1 <= n and 169 * n - 18 < N_SER:
            assert f1_L[169 * n - 18] == (-f1_L[n]) % L_TORUS, f"Lane-13 f1 flip failed at n={n}"
            cnt_l13 += 1
        if 169 * n + 54 < N_SER:
            assert f2_L[169 * n + 54] == (-f2_L[n]) % L_TORUS, f"Lane-13 f2 flip failed at n={n}"
            cnt_l13 += 1

    # 7th-order pole depths via Fifth-Operator floor-drop at giant n > 10^100
    n_giant = 10**105 + 97265
    for d in [3, 5, 7, 13, 23, 37, 73, 12, 20]:
        # Split-residue law check across all r in [0, d-1]
        splits = []
        for r in range(d):
            d0 = (2 * r) // d
            d1 = (2 * r - 1) // d - (r - 1) // d
            d2 = (2 * r + 1) // d
            if not (d0 == d1 == d2):
                splits.append((r, d0, d1, d2))
        expected_r = (d - 1) // 2 if d % 2 == 1 else d // 2
        assert len(splits) == 1 and splits[0][0] == expected_r, f"Split law failed at d={d}"

        # Residue-only floor-drop mod each of the 4 rings (zero global quotient of n_giant!)
        r_d = n_giant % d
        k_true = n_giant // d
        for t in RINGS:
            # Fifth-Operator floor-drop: floor(n/d) mod t == floor((n mod (d*t)) / d)
            k_res = (n_giant % (d * t)) // d
            assert k_res == k_true % t
            d0_res = (k_res + (2 * r_d) // d) % t
            d1_res = (k_res + (2 * r_d - 1) // d - (r_d - 1) // d) % t
            d2_res = (k_res + (2 * r_d + 1) // d) % t
            # Oracle check outside compute path
            d0_ora = (k_true + (2 * r_d) // d) % t
            d1_ora = (k_true + (2 * r_d - 1) // d - (r_d - 1) // d) % t
            d2_ora = (k_true + (2 * r_d + 1) // d) % t
            assert (d0_res, d1_res, d2_res) == (d0_ora, d1_ora, d2_ora)
    print(f"[PASS] Suite 3 (7th-order): Lane-5 3-cycle ({cnt_l5} checks) + Lane-13 flip ({cnt_l13} checks) + giant-n pole depths")

    # =======================================================================
    # SUITE 4: 4-Ring Fault Injection on Live d=7 Mock-Theta Vectors
    # =======================================================================
    def tripped_locks(ring_vecs_mut):
        tripped = []
        for i in range(len(RINGS)):
            for j in range(i + 1, len(RINGS)):
                t1, t2 = RINGS[i], RINGS[j]
                g = gcd(t1, t2)
                if any((a - b) % g != 0 for a, b in zip(ring_vecs_mut[t1], ring_vecs_mut[t2])):
                    tripped.append((t1, t2, g))
        return tripped

    # 4a: Page-62 fault (+4160 on ring 260 only -> invisible to 260 itself since 4160=0 mod 260;
    #     injected on ring 365 as +4160 -> trips locks with 260? 4160%5=0, trips (365,584) mod 73!)
    m_p62 = {t: list(v) for t, v in saved_d7_rings.items()}
    m_p62[365][0] = (m_p62[365][0] + 4160) % 365
    assert tripped_locks(m_p62) == [(365, 584, 73)], f"Unexpected Page-62 trip: {tripped_locks(m_p62)}"

    # 4b: Eclipse-23 isolated fault (+520 on ring 11960 only -> ZERO pairwise locks trip!)
    m_e23 = {t: list(v) for t, v in saved_d7_rings.items()}
    m_e23[11960][0] = (m_e23[11960][0] + 520) % 11960
    assert tripped_locks(m_e23) == [], "Eclipse-23 step 520 must be invisible to other 3 rings!"

    # 4c: Hidden half-turn (+436540 = L/2 applied to rings 584 & 11960 simultaneously -> ZERO locks trip!)
    m_ht = {t: list(v) for t, v in saved_d7_rings.items()}
    m_ht[584][0] = (m_ht[584][0] + 436540) % 584
    m_ht[11960][0] = (m_ht[11960][0] + 436540) % 11960
    assert tripped_locks(m_ht) == [], "Simultaneous top-bit flip on 584 & 11960 preserves all 6 locks!"
    assert m_ht[584][0] != saved_d7_rings[584][0] and m_ht[11960][0] != saved_d7_rings[11960][0]
    print("[PASS] Suite 4 (4-ring fault telemetry): Page-62 (73-lock), Eclipse-23 (blind), Half-turn (8-bit flip)")

    # =======================================================================
    # SUITE 5: Mandatory Mutants (MUST FAIL) & Class-Layer Boundary Witness
    # =======================================================================
    # Mutant 1: Flip sign on odd 3f (-4*W instead of +4*W)
    r7_l13 = CyclotomicResidueRing(7, 13)
    assert r7_l13.scale(-4, eval_W_lap(r7_l13, 7)) != eval_3f_odd_direct_hensel(r7_l13, 13, 1)

    # Mutant 2: Truncate W_7 by 1 step
    assert r7_l13.scale(4, eval_W_lap(r7_l13, 6)) != eval_3f_odd_direct_hensel(r7_l13, 13, 1)

    # Mutant 3: Wrong sign on Lane-13 inert flip (+f0 instead of -f0 at n=0)
    assert f0_L[6] != f0_L[0]

    # Mutant 4: Composite Fermat inverse pow(3, L-2, L) MUST fail to invert 3 mod 873080
    assert (3 * pow(3, L_TORUS - 2, L_TORUS)) % L_TORUS != 1
    assert (3 * pow(3, -1, L_TORUS)) % L_TORUS == 1

    # Class-Layer boundary witness: pA = 97 vs pB = 671,599,328,497
    pA, pB = 97, 671599328497
    for mod_check in (260, 365, 584, 11960, 30030, 36, 37, 873080):
        assert pA % mod_check == pB % mod_check, f"Collision check failed mod {mod_check}"
    uA = pow(-3, (pA - 1) // 4, pA)
    uB = pow(-3, (pB - 1) // 4, pB)
    assert uA == pA - 1 and uB == 1, "Quartic class flip failed!"
    print("[PASS] Suite 5 (Mutants killed + Class-Layer witness): 4/4 mutants refused; 97 vs 671599328497 flips (-1 vs +1)")
    print("\nALL SUITES PASSED — ZERO FLOATS, ZERO GARNER, ZERO MISMATCHES.")


if __name__ == "__main__":
    main()
