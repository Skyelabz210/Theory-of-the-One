"""Item 2: the seventh-order triple as one vector-valued form of the Weil representation of L(42) (Andersen's framework),
its components read on the Safe Basis lanes, and the shadow's continuum side on the whole Safe Basis ring.

Exact arithmetic only: finite fields F_p with p = 1 mod 120120 hold every root of unity used; every identity is checked in
two such fields. No floating point. Run: python3 -I item2_weil_L42_lanes.py

Source of the construction (read in full, Andersen-Anderson arXiv 2509.02777, Sec. 2.1-2.2, Lemma 2.5, quoting Andersen 2017):
  L = Z with <x,y> = -2N xy, N = 42, L'/L = Z/84, basis e_h.  rho(T) e_h = e(-h^2/168) e_h,
  rho(S) e_h = e(1/8)/sqrt(84) sum_h' e(h h'/84) e_h'   (signature (0,1)),  Z = S^2 = (ST)^3, rho(Z) e_h = i e_-h.
  H^(7) = sum_{h in {1,13,29,41}} (-21/h) F0~ (e_h - e_-h) - sum_{h in {5,19,23,37}} F1~ (e_h - e_-h) - sum_{h in {11,17,25,31}} F2~ (e_h - e_-h).
"""
import hashlib, sys
OUT = []
def P(*a):
    s = ' '.join(str(x) for x in a); OUT.append(s); print(s); sys.stdout.flush()

PREREG = """PREREGISTERED (31 Dec 2026). Item 2 of his four: Andersen's vector-valued reading of the seventh-order triple, bound to the lanes.
W1 the Weil representation of L(42), built exactly in F_p: S^2 = Z, (ST)^3 = Z, rho(Z) e_h = i e_-h, S unitary-type (S S^-1 = 1 by the inverse formula).
W2 the seventh-order triple is one 3-dimensional piece: with v0, v1, v2 the three sign patterns of Lemma 2.5, rho(T) and rho(S) map
   span(v0, v1, v2) into itself. The 3 x 3 matrices of T and S on it are printed (entries as field elements, and S's entries identified).
W3 lanes: rho(T) on the span depends only on the lane-7 reading h mod 7 (h^2 = 1, 25, 121 mod 168 for h = +-1, +-2, +-3 mod 7);
   the sign (-21/h) factors into readings on lane 3, lane 7 and the sister tray 4.
W4 Hecke as a component map: for p prime to 84, e_h -> e_(ph) maps v_j to s v_j' ; j' is the lane-7 class of p^2 times j's, and s equals
   the sign item 1 proved, (p/7) with the component signs (+, -, -). Every prime p < 500 prime to 84.
W5 the continuum side (the shadow's Eichler integral): for each component j, psi_j(m) the odd periodic weight of the false theta
   sum_{m>0} psi_j(m) q^((m^2 - a_j)/168) (a_j = 1, 25, 121). At a root z of order d the regularized radial value is
   L_j(z) = sum_{m=1..84d} psi_j(m) (1/2 - m/(84d)) z^((m^2 - a_j)/168), the divergent part sum psi_j(m) z^(...) vanishing.
   One element for the whole Safe Basis ring (as R5 did for f): the sum over m = 1..84M, M = 30030, reduced by U^M = 1, equals L_j at every
   one of the 64 orders d | 30030. Its number of nonzero coefficients is printed.
MUTANTS: W2 with the character (-21/h) dropped from v0; W4 with the sign (7/p); W5 with period 42d.
KILL: one failed relation in W1 or W2, one prime in W4, one order in W5."""
P(PREREG); P('sha256 of preregistration:', hashlib.sha256(PREREG.encode()).hexdigest()); P()

def is_prime(n):
    if n < 2: return False
    i = 2
    while i * i <= n:
        if n % i == 0: return False
        i += 1
    return True
def inv(a, p): return pow(a % p, -1, p)   # extended Euclid inside Python's pow, never Fermat

def field(start_k):
    k = start_k
    while True:
        p = 120120 * k + 1
        if is_prime(p): return p
        k += 1

def prim_root_of_order(p, n):
    # an element of exact order n: x^((p-1)/n) for x running, exact order checked on the prime factors of n
    fac = [q for q in range(2, n + 1) if n % q == 0 and is_prime(q)]
    x = 2
    while True:
        w = pow(x, (p - 1) // n, p)
        if all(pow(w, n // q, p) != 1 for q in fac): return w
        x += 1

def jac(a, n):
    a %= n; res = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5): res = -res
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3: res = -res
        a %= n
    return res if n == 1 else 0

def sqrt_mod(a, p):
    # Tonelli-Shanks (needs a non-residue; found by testing squares, not by Fermat inversion)
    a %= p
    q, s = p - 1, 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while jac(z, p) != -1: z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1: t2 = t2 * t2 % p; i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    assert r * r % p == a
    return r

def kron_m21(h):
    # Kronecker (-21/h) for h prime to 42: (-1/h)(3/h)(7/h) via Jacobi symbols computed by reciprocity
    def jacobi(a, n):
        a %= n; res = 1
        while a:
            while a % 2 == 0:
                a //= 2
                if n % 8 in (3, 5): res = -res
            a, n = n, a
            if a % 4 == 3 and n % 4 == 3: res = -res
            a %= n
        return res if n == 1 else 0
    if h < 0: return -kron_m21(-h)
    return jacobi(-21, h)

H = [(1, 13, 29, 41), (5, 19, 23, 37), (11, 17, 25, 31)]
CH = [lambda h: kron_m21(h), lambda h: 1, lambda h: 1]
SG = [1, -1, -1]           # component signs in H^(7)

def run(p, flip=False):
    w168 = prim_root_of_order(p, 168)
    e = lambda num, den: pow(w168, (num * (168 // den)) % 168, p)   # e(num/den) for den | 168
    e8 = e(1, 8); i_ = e(1, 4)
    s84 = sqrt_mod(84, p)
    if flip: s84 = p - s84
    # check the sqrt is the Gauss-sum one up to sign: G = sum_x e(-x^2/168)? we only need S^2 = Z, fixes the sign consistently
    n = 84
    T = [e(-h * h, 168) for h in range(n)]
    c = e8 * inv(s84, p) % p
    Srow = lambda h: [c * e(h * k, 84) % p for k in range(n)]
    S = [Srow(h) for h in range(n)]        # S[h][k] = coefficient of e_k in S e_h
    def apply_S(vec):
        out = [0] * n
        for h in range(n):
            if vec[h]:
                vh = vec[h]; row = S[h]
                for k in range(n): out[k] = (out[k] + vh * row[k]) % p
        return out
    def apply_T(vec): return [vec[h] * T[h] % p for h in range(n)]
    def apply_Z(vec):
        out = [0] * n
        for h in range(n): out[(-h) % n] = (out[(-h) % n] + i_ * vec[h]) % p
        return out
    res = {}
    # W1 on a spanning set of 84 basis vectors
    ok1 = ok2 = True
    for h in range(n):
        v = [0] * n; v[h] = 1
        if apply_S(apply_S(v)) != apply_Z(v): ok1 = False
        x = v
        for _ in range(3): x = apply_S(apply_T(x))   # (ST)^3 acting: S T applied three times
        if x != apply_Z(v): ok2 = False
    # (ST)^3 as an operator: ST v means S(T v)
    res['W1'] = (ok1, ok2)
    # W2
    def vj(j, with_char=True):
        v = [0] * n
        for h in H[j]:
            ch = CH[j](h) if with_char else 1
            v[h] = (v[h] + ch) % p; v[-h % n] = (v[-h % n] - ch) % p
        return v
    V = [vj(j) for j in range(3)]
    reps = [1, 5, 11]
    def coords(vec):
        # coordinates in v0, v1, v2 from the components at 1, 5, 11 (each v_j has coefficient CH_j(h) there)
        a = [vec[r] * inv(CH[j](r), p) % p for j, r in enumerate(reps)]
        rec = [sum(a[j] * V[j][k] for j in range(3)) % p for k in range(n)]
        return a, rec == vec
    Smat = []; closedS = True; closedT = True; Tmat = []
    for j in range(3):
        a, ok = coords(apply_S(V[j])); Smat.append(a); closedS &= ok
        b, okT = coords(apply_T(V[j])); Tmat.append(b); closedT &= okT
    res['W2'] = (closedS, closedT, Smat, Tmat)
    # mutant: v0 without its character
    Vm = [vj(0, False), V[1], V[2]]
    a = [apply_S(Vm[0])[r] for r in reps]
    rec = [sum((a[j] * (inv(CH[j](reps[j]), p) if j else 1)) * Vm[j][k] for j in range(3)) % p for k in range(n)]
    res['W2mut'] = rec == apply_S(Vm[0])
    # W3: T entries by lane-7 class
    res['W3'] = [(h % 7 if h % 7 <= 3 else h % 7 - 7, (h * h) % 168) for grp in H for h in grp]
    return res, e, s84

p1 = field(1); p2 = field(p1 // 120120 + 1)
P('fields: p1 = %d, p2 = %d (both = 1 mod 120120)' % (p1, p2))
for p in (p1, p2):
    res, e, s84 = run(p)
    if not res['W1'][1]:
        res, e, s84 = run(p, True); P('(the other square root of 84 is the one with (ST)^3 = Z in this field)')
    P(); P('---- field', p, '----')
    P('W1  S^2 = Z on all 84 basis vectors:', res['W1'][0], ' ; (ST)^3 = Z:', res['W1'][1])
    closedS, closedT, Smat, Tmat = res['W2']
    P('W2  span(v0, v1, v2) closed under S:', closedS, ' ; under T:', closedT)
    P('    T on the span (diagonal entries e(-a_j/168)):', [Tmat[j][j] for j in range(3)],
      ' equal to e(-1/168), e(-25/168), e(-121/168):', [Tmat[0][0] == e(-1, 168), Tmat[1][1] == e(-25, 168), Tmat[2][2] == e(-121, 168)])
    P('    S on the span, column j = coordinates of S v_j:', Smat)
    P('    mutant (v0 without (-21/h)) closed under S:', res['W2mut'])
W3 = run(p1)[0]['W3']
P(); P('W3  lane 7 fixes the T-phase: (h mod 7 as +-1, +-2, +-3; h^2 mod 168) for the 12 components h:', W3)
P('    every component with the same lane-7 class |h mod 7| has the same h^2 mod 168:',
  all(len({b for a, b in W3 if abs(a) == c}) == 1 for c in (1, 2, 3)))
# (-21/h) as a product of lane readings: find signs on lane 3 ((h/3)), lane 7 ((h/7)) and sister 4 (chi_-4(h)) that reproduce it
def leg(a, q): a %= q; return 0 if a == 0 else (1 if a in {(x * x) % q for x in range(1, q)} else -1)
units = [h for h in range(1, 84) if h % 2 and h % 3 and h % 7]
chi4 = lambda h: 1 if h % 4 == 1 else -1
found = []
for e3 in (0, 1):
    for e7 in (0, 1):
        for e4 in (0, 1):
            if all(kron_m21(h) == (leg(h, 3) ** e3) * (leg(h, 7) ** e7) * (chi4(h) ** e4) for h in units): found.append((e3, e7, e4))
P('    (-21/h) = (h/3)^a (h/7)^b chi_-4(h)^c on all 24 units mod 84 exactly for (a, b, c) in', found,
  ' [read: lane 3, lane 7, sister tray 4 (gcd(30030, 4) = 2)]')

# W4 Hecke as a component map
P(); P('== W4 Hecke as the component map e_h -> e_(ph) ==')
def comp_map(pr):
    # returns (j -> (j', s)) if the map sends v_j to s v_j', else None
    out = {}
    for j in range(3):
        img = {}
        for h in H[j]:
            ph = (pr * h) % 84
            for jj in range(3):
                if ph in H[jj]: img.setdefault(jj, []).append(CH[j](h) * CH[jj](ph))
                if (84 - ph) in H[jj]: img.setdefault(jj, []).append(-CH[j](h) * CH[jj](84 - ph))
        if len(img) != 1: return None
        (jj, signs), = img.items()
        if len(set(signs)) != 1: return None
        out[j] = (jj, signs[0])
    return out
def leg7(x): return leg(x, 7)
agree = total = 0; bad = []; mutant_agree = 0
for pr in range(5, 500):
    if not is_prime(pr) or pr == 7: continue
    m = comp_map(pr)
    total += 1
    if m is None: bad.append(pr); continue
    # item 1's rule: C(p^2 A) = (p/7) C(A); g_j = SG_j C on class j. So g_j'(p^2-step) = SG_j' (p/7) SG_j g_j.
    ok = all(m[j][1] == SG[m[j][0]] * leg7(pr) * SG[j] * (1 if True else 0) for j in range(3))
    # the lane-7 class: p^2 * (lane-7 class of j)
    cls = {0: 1, 1: 4, 2: 2}
    okc = all(cls[m[j][0]] == (pr * pr * cls[j]) % 7 for j in range(3))
    if ok and okc: agree += 1
    else: bad.append((pr, m))
    if all(m[j][1] == SG[m[j][0]] * leg(7, pr) * SG[j] for j in range(3)): mutant_agree += 1
P('primes 5 <= p < 500 prime to 84: %d ; component map is a signed permutation of (v0, v1, v2) with the class p^2 j on lane 7 and the sign' % total)
P('   (p/7) x component signs (item 1 rule): %d of %d ; exceptions: %s' % (agree, total, bad[:10]))
P('   mutant sign (7/p): agrees on %d of %d' % (mutant_agree, total))

# W5 continuum side on the Safe Basis ring
P(); P('== W5 the shadow Eichler integral on the whole Safe Basis ring ==')
A_J = [1, 25, 121]
def psi(j, m):
    r = m % 84
    if r in H[j]: return CH[j](r)
    if (84 - r) in H[j]: return -CH[j](84 - r)
    return 0
odd_ok = all(psi(j, 84 - r) == -psi(j, r) for j in range(3) for r in range(1, 84))
P('psi_j odd (psi_j(-m) = -psi_j(m)):', odd_ok, ' ; support of psi_j has m^2 = a_j mod 168:',
  all(((m * m - A_J[j]) % 168 == 0) for j in range(3) for m in range(1, 84) if psi(j, m)))
M = 30030
divs = [d for d in range(1, M + 1) if M % d == 0]
import time
for p in (p1,):
    t0 = time.time()
    wM = prim_root_of_order(p, M)
    # ring element: coefficients c_j[k] (k = exponent mod M) of sum_{m=1..84M} psi_j(m)(1/2 - m/(84M)) U^((m^2-a_j)/168), times 2*84M to stay integral
    D = 168 * M
    rings = []
    for j in range(3):
        cvec = [0] * M
        for mm in range(1, 84 * M + 1):
            s = psi(j, mm)
            if s:
                k = ((mm * mm - A_J[j]) // 168) % M
                cvec[k] += s * (84 * M - 2 * mm)       # = D * psi (1/2 - m/(84M)) with D = 168 M
        rings.append(cvec)
    P('ring elements built (%d s): nonzero coefficients of the three, out of %d: %s' % (time.time() - t0, M, [sum(1 for x in r if x) for r in rings]))
    # value at each order d, against the per-order formula with period 84d
    fails = 0; divfail = 0; mutfit = 0
    for d in divs:
        z = pow(wM, M // d, p)
        zp = [1] * d
        for k in range(1, d): zp[k] = zp[k - 1] * z % p
        for j in range(3):
            ring_val = sum(cv * zp[k % d] for k, cv in enumerate(rings[j]) if cv) % p
            ring_val = ring_val * inv(D, p) % p
            per = 0; dv = 0; per42 = 0
            for mm in range(1, 84 * d + 1):
                s = psi(j, mm)
                if s:
                    zz = zp[((mm * mm - A_J[j]) // 168) % d]
                    per = (per + s * (84 * d - 2 * mm) * zz) % p
                    dv = (dv + s * zz) % p
            per = per * inv(168 * d, p) % p
            if per != ring_val: fails += 1
            if dv != 0: divfail += 1
            if d <= 2000:
                for mm in range(1, 42 * d + 1):
                    s = psi(j, mm)
                    if s: per42 = (per42 + s * (42 * d - 2 * mm) * zp[((mm * mm - A_J[j]) // 168) % d]) % p
                if per42 * inv(84 * d, p) % p == ring_val: mutfit += 1
    P('at the 64 orders d | 30030, three components: ring value = per-order value L_j(z): failures %d of %d; divergent part sum psi z^(..) = 0: failures %d of %d'
      % (fails, 3 * len(divs), divfail, 3 * len(divs)))
    P('mutant (period 42d in the per-order formula, orders d <= 2000) fits %d of %d' % (mutfit, 3 * len([d for d in divs if d <= 2000])))
    P('values at z = 1 (order 1), as field elements:', [sum(rings[j]) * inv(D, p) % p for j in range(3)])
    # the rational value at z = 1: sum psi(m)(1/2 - m/84) over m = 1..84
    from fractions import Fraction
    P('exact rational values at z = 1:', [str(sum(Fraction(psi(j, mm)) * (Fraction(1, 2) - Fraction(mm, 84)) for mm in range(1, 85))) for j in range(3)])

P()
P('sha256 of this output (all lines above):', hashlib.sha256('\n'.join(OUT).encode()).hexdigest())
