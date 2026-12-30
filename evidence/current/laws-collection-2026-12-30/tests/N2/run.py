# N2 run.py: Phase 2, prime powers p^k as a compute modulus (negative control) and as a dependent sister.
# Mixed file. PART 0 and node N2.4 are a CRAM run (S6 and sisters loaded through the unchanged contract module).
# Nodes N2.1, N2.2, N2.3, N2.5, N2.6 are offline exact-integer batches (not a CRAM run).
# Exact integers and Fractions only. No float, no logarithm, no random module. The Fermat power exists only in
# mutant_fermat_inverse (MUTANT). The only reference inverse is extended Euclid pow(a, -1, m).
import re
import sys
import time
from collections import Counter
from fractions import Fraction
from math import gcd, lcm

sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/tests")
import cram_preflight as cp  # noqa: E402

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
M = 30030
S6 = (2, 3, 5, 7, 11, 13)
T_START = time.monotonic_ns()
RES = {}          # node -> list of (gate, ok)
NODE_MS = {}


def out(s=""):
    print(s, flush=True)


def fr(n, N):
    return "%s/%s" % (format(n, ","), format(N, ","))


def G(node, name, ok, text):
    RES.setdefault(node, []).append((name, bool(ok)))
    out("  GATE %s%s %s: %s" % (node, name, "PASS" if ok else "FAIL", text))


def node_begin(title):
    out("")
    out("=" * 100)
    out(title)
    out("=" * 100)
    return time.monotonic_ns()


def node_end(node, t0):
    ms = (time.monotonic_ns() - t0) // 10**6
    NODE_MS[node] = ms
    out("  [%s elapsed %d ms]" % (node, ms))


def prime_power(m):
    p = next(q for q in range(2, m + 1) if m % q == 0)
    k, t = 0, m
    while t % p == 0:
        t //= p
        k += 1
    return (p, k) if t == 1 else (None, None)


def phi_count(m):
    return sum(1 for a in range(1, m + 1) if gcd(a, m) == 1)


def mutant_fermat_inverse(a, m):
    """MUTANT. The Fermat power a^(m-2) mod m offered as an inverse. Wrong on non-prime moduli; used only to be measured."""
    return pow(a, m - 2, m)


def order_of(a, m):
    x, t = a % m, 1
    while x != 1:
        x = (x * a) % m
        t += 1
    return t


# =====================================================================================================
# PART 0 (CRAM run): contract preflight on four configurations, before any data
# =====================================================================================================
out("N2 run.py: Phase 2, prime powers as a compute modulus (negative control) and as a dependent sister")
out("Part labels: PART 0 and N2.4 are a CRAM run; N2.1, N2.2, N2.3, N2.5, N2.6 are offline exact-integer batches (not a CRAM run).")
out("")
out("=" * 100)
out("PART 0 (CRAM run): contract preflight, four configurations, setup and the four controls before any data")
out("=" * 100)
PF = {}
PFCFG = {}


def run_pf(label, sisters, reads):
    try:
        Cm, cfg = cp.preflight(label, sisters=sisters, reads=reads)
        PF[label] = True
        PFCFG[label] = cfg
        return Cm
    except BaseException as e:  # SystemExit included: a failed preflight is reported, never improvised around
        PF[label] = False
        out("PREFLIGHT FAILED for %s: %r" % (label, e))
        return None


READS = ("K_overlap of sisters 121 and 242; transduce to targets 121 and 242 (N2.4f); boundary_X (N2.4g)",)
C = run_pf("C_main = (260,365,584,819,242,121)", (260, 365, 584, 819, 242, 121), READS)
C_ = run_pf("C_121first = (121,260,365,584,819,242)", (121, 260, 365, 584, 819, 242), READS)
C_ = run_pf("C_242first = (242,260,365,584,819,121)", (242, 260, 365, 584, 819, 121), READS)
C_ = run_pf("C_pp = (4,9,25,49,121,169), every lane guarded by one prime-power sister", (4, 9, 25, 49, 121, 169),
            ("transduce(p^2) and K_overlap(p^2) for p in S6 (N2.4h)",))
if C is None:
    C = cp.load_contract()          # module for the offline-labelled parts that need only constants
CONTRACT_OK = all(PF.values()) and len(PF) == 4


# =====================================================================================================
# N2.1 (Test 2A): prime power as a compute modulus
# =====================================================================================================
def node21():
    t0 = node_begin("N2.1 (Test 2A, Expected FAIL): prime power as a compute modulus collapses fibers, traps iteration in the ideal "
                    "[offline exact-integer batch, not a CRAM run]")
    out("  Window: m in {4,9,25,49,121}; all u in [0,m), all x in [0,m): %s evaluations of u*x mod m; orbits of every non-unit u and x0, t = 1..m" %
        format(sum(m * m for m in (4, 9, 25, 49, 121)), ","))
    out("  H_shadow(u) > 0 is read as fiber size > 1 (log2 f > 0 iff f > 1); no logarithm is computed.")
    ok = {k: True for k in "abcdef"}
    stated_phi = {4: 2, 9: 6, 25: 20, 49: 42, 121: 110}
    for m in (4, 9, 25, 49, 121):
        p, k = prime_power(m)
        fib, img = {}, {}
        for u in range(m):
            c = Counter((u * x) % m for x in range(m))
            fib[u] = set(c.values())
            img[u] = set(c)
        units_search = {u for u in range(m) if any((u * v) % m == 1 for v in range(m))}
        units_gcd = {u for u in range(m) if gcd(u, m) == 1}
        units_fib = {u for u in range(m) if fib[u] == {1}}
        a_ok = units_search == units_gcd == units_fib and len(units_search) == stated_phi[m] == phi_count(m)
        b_ok = all(fib[u] == {gcd(u, m)} and len(img[u]) == m // gcd(u, m) for u in range(m))
        nonunits = set(range(m)) - units_search
        ideal = {p * t for t in range(p)}
        c_ok = nonunits == ideal and len(nonunits) == p
        c_ok = c_ok and all(fib[p * t] == {p} and img[p * t] == ideal and len(img[p * t]) == m // p for t in range(1, p))
        c_ok = c_ok and fib[0] == {m} and img[0] == {0}
        # trap: iterate the map x -> u*x
        trap_ok, orbits, max_steps = True, 0, 0
        for u in sorted(nonunits):
            for x0 in range(m):
                x, reach0 = x0, None
                for t in range(1, m + 1):
                    x = (u * x) % m
                    if x in units_search:
                        trap_ok = False
                    if x == 0 and reach0 is None:
                        reach0 = t
                orbits += 1
                if reach0 is not None:
                    max_steps = max(max_steps, reach0)
        clos = all(((a * b) % m) in nonunits for a in ideal for b in range(m))
        clos = clos and all(((a + b) % m) in ideal and ((a - b) % m) in ideal for a in ideal for b in ideal)
        d_ok = trap_ok and clos and (p * p) % m == 0 and (7 * 7) % 49 == 0
        # controls: the prime lanes of S6 are fields
        # (checked once below, outside this loop)
        # mutants that must be refused
        mis_i = len(nonunits - {0})
        mis_ii = sum(1 for u in range(m) if gcd(u, p) != next(iter(fib[u])))
        ret_unit = 0
        for u in sorted(nonunits):
            for x0 in range(m):
                x = x0
                for t in range(1, m + 1):
                    x = (u * x + 1) % m
                    if x in units_search:
                        ret_unit += 1
                        break
        f_ok = mis_i == p - 1 and mis_i > 0 and mis_ii == 1 and ret_unit > 0
        pairs = sum(1 for a in range(1, m) for b in range(1, m) if (a * b) % m == 0)
        tv0 = Fraction(1, 2) * sum(abs(Fraction(cnt, m) - Fraction(1, m)) for cnt in Counter((0 * x) % m for x in range(m)).values()) \
            + Fraction(1, 2) * (m - 1) * Fraction(1, m)
        cpt = Counter((p * x) % m for x in range(m))
        tvp = Fraction(1, 2) * (sum(abs(Fraction(cnt, m) - Fraction(1, m)) for cnt in cpt.values()) + (m - len(cpt)) * Fraction(1, m))
        out("  m = %-3d = %d^%d: units %d (stated phi %d), non-units %d = multiples of %d; u=p*t: fiber %d, image %d = p^(k-1); u=0: fiber %d, image {0}"
            % (m, p, k, len(units_search), stated_phi[m], len(nonunits), p, p, len(img[p]), m))
        out("      orbits %d (non-unit u, x0), longest steps to reach 0 = %d (recorded); TV distance from uniform: u=0 -> %s, u=p*t -> %s (recorded, Fractions)"
            % (orbits, max_steps, tv0, tvp))
        out("      ordered pairs (a,b), both nonzero, a*b = 0: %d (recorded; (p-1)^2 = %d)" % (pairs, (p - 1) ** 2))
        out("      mutants: field-assumption classifier mislabels %d nonzero non-units (p-1 = %d); gcd(u,p) fiber predictor disagrees at %d value(s); "
            "affine x -> u*x+1 returns to a unit for %d (u,x0) pairs" % (mis_i, p - 1, mis_ii, ret_unit))
        for key, v in zip("abcdf", (a_ok, b_ok, c_ok, d_ok, f_ok)):
            ok[key] = ok[key] and v
        if not all((a_ok, b_ok, c_ok, d_ok, f_ok)):
            out("      WITNESS: a=%s b=%s c=%s d=%s f=%s" % (a_ok, b_ok, c_ok, d_ok, f_ok))
    e_ok = True
    for p in S6:
        fibs = {u: set(Counter((u * x) % p for x in range(p)).values()) for u in range(p)}
        nu = {u for u in range(p) if not any((u * v) % p == 1 for v in range(p))}
        zd = [(a, b) for a in range(1, p) for b in range(1, p) if (a * b) % p == 0]
        e_ok = e_ok and nu == {0} and all(fibs[u] == {1} for u in range(1, p)) and not zd
    out("  controls: prime lanes 2,3,5,7,11,13: only non-unit 0, all fibers of every u in [1,p-1] have size 1, no nonzero zero divisor: %s" % e_ok)
    G("N2.1", "a", ok["a"], "units: search = gcd-criterion = fiber-1 set, counts phi = 2, 6, 20, 42, 110")
    G("N2.1", "b", ok["b"], "fiber law: every fiber of f_u has size gcd(u,m), image m/gcd(u,m), for every u in [0,m)")
    G("N2.1", "c", ok["c"], "non-units are the multiples of p; u = p*t: fiber p > 1 (H_shadow > 0), image pZ/mZ of size p^(k-1); u = 0: fiber m, image {0}")
    G("N2.1", "d", ok["d"], "trap: 1,834 orbits of 1..m iterates stay non-units; ideal closed under *, +, -; 7*7 = 0 mod 49")
    G("N2.1", "e", e_ok, "prime lanes are fields (only non-unit 0, fibers 1, no zero divisor)")
    G("N2.1", "f", ok["f"], "mutants refused: field-assumption classifier mislabels p-1 > 0; gcd(u,p) predictor disagrees at u = 0 only; affine map returns to a unit")
    node_end("N2.1", t0)


# =====================================================================================================
# N2.2: the Fermat-inverse mutant against extended Euclid
# =====================================================================================================
def node22():
    t0 = node_begin("N2.2: the Fermat-inverse MUTANT a^(m-2) mod m against extended Euclid [offline exact-integer batch, not a CRAM run]")
    out("  MUTANT lines below measure the Fermat power as a mutant; it is not used as an inverse anywhere in this script.")
    nine = [9, 25, 49, 121, 4, 8, 16, 27, 125]
    brief = {9: (4, 6), 25: (16, 20), 49: (36, 42), 121: (100, 110)}
    second = {4: (1, 2), 8: (3, 4), 16: (7, 8), 27: (16, 18), 125: (96, 100)}
    Wc, info = {}, {}
    c_ok = d_ok = e_ok = g_ok = h_ok = True
    for m in nine:
        p, k = prime_power(m)
        units = [a for a in range(1, m) if gcd(a, m) == 1]
        ee = {a: pow(a, -1, m) for a in units}
        bf = {a: next(v for v in range(1, m) if (a * v) % m == 1) for a in units}
        e_ok = e_ok and ee == bf
        mut = {a: mutant_fermat_inverse(a, m) for a in units}
        wi = {a for a in units if mut[a] != ee[a]}
        wii = {a for a in units if (a * mut[a]) % m != 1}
        wiii = {a for a in units if pow(a, m - 1, m) != 1}
        c_ok = c_ok and wi == wii == wiii
        Wc[m] = len(wi)
        ords = {a: order_of(a, m) for a in units}
        good = {a for a in units if (p - 1) % ords[a] == 0}
        phi = len(units)
        d_ok = d_ok and good == set(units) - wi and len(good) == p - 1 and gcd(m - 1, phi) == p - 1 and phi == phi_count(m)
        # silence
        raised_m = 0
        for a in range(m):
            try:
                mutant_fermat_inverse(a, m)
            except Exception:
                raised_m += 1
        raised_e = {a for a in range(m) if _raises(a, m)}
        g_ok = g_ok and raised_m == 0 and raised_e == {a for a in range(m) if gcd(a, m) > 1} and len(raised_e) == m // p
        # order statements
        h_ok = h_ok and all(pow(a, phi, m) == 1 for a in units) and ({a for a in units if pow(a, p - 1, m) != 1} == wi)
        info[m] = (sorted(good), len(set(mut.values())) == len(units), max(ords.values()), phi, len(raised_e), raised_m)
        out("  MUTANT m = %-3d = %d^%d: wrong inverse on %s of %s units (silent: MUTANT raised %d exceptions on [0,m); extended Euclid raised ValueError on %d non-units); "
            "formula (p-1)(p^(k-1)-1) = %d" % (m, p, k, format(len(wi), ","), format(phi, ","), raised_m, len(raised_e), (p - 1) * (p ** (k - 1) - 1)))
    ctrl_ok = True
    for q in (2, 3, 5, 7, 11, 13, 101):
        units = [a for a in range(1, q)]
        w = sum(1 for a in units if mutant_fermat_inverse(a, q) != pow(a, -1, q))
        ctrl_ok = ctrl_ok and w == 0 and all(pow(a, q - 1, q) == 1 for a in units)
    out("  MUTANT controls: prime moduli 2,3,5,7,11,13,101: Fermat power is a correct inverse on every unit (W = 0): %s" % ctrl_ok)
    a_ok = all((Wc[m], phi_count(m)) == brief[m] for m in brief)
    out("  MUTANT brief counts (stated / observed): 4 of 6 / %s; 16 of 20 / %s; 36 of 42 / %s; 100 of 110 / %s" %
        tuple(fr(Wc[m], phi_count(m)) for m in (9, 25, 49, 121)))
    b_ok = all((Wc[m], phi_count(m)) == second[m] for m in second) and all(
        Wc[m] == (prime_power(m)[0] - 1) * (prime_power(m)[0] ** (prime_power(m)[1] - 1) - 1) for m in nine)
    out("  MUTANT second list (stated by the closed form / observed): m = 4, 8, 16, 27, 125: %s" % ", ".join(fr(Wc[m], phi_count(m)) for m in (4, 8, 16, 27, 125)))
    f_ok = True
    forms = {"(p-1)p^(k-1) - 1": lambda p, k: (p - 1) * p ** (k - 1) - 1,
             "(p-1)(p^(k-1)-1) + 1": lambda p, k: (p - 1) * (p ** (k - 1) - 1) + 1,
             "p^(k-1) - 1": lambda p, k: p ** (k - 1) - 1}
    for name, fn in forms.items():
        dis = [m for m in nine if fn(*prime_power(m)) != Wc[m]]
        out("  formula mutant %-22s disagrees with the exhaustive MUTANT counts on %d of 9 moduli (%s)" % (name, len(dis), dis))
        f_ok = f_ok and len(dis) > 0
    for m in (9, 25, 49, 121):
        out("  MUTANT recorded m = %d: good units (Fermat power happens to be the inverse) %s; MUTANT map is a bijection of the units: %s; max unit order %d of phi %d (cyclic: %s)"
            % (m, info[m][0], info[m][1], info[m][2], info[m][3], info[m][2] == info[m][3]))
    for m in (4, 8, 16, 27, 125):
        out("  MUTANT recorded m = %d: MUTANT map is a bijection of the units: %s; max unit order %d of phi %d (cyclic: %s)" % (m, info[m][1], info[m][2], info[m][3], info[m][2] == info[m][3]))
    G("N2.2", "a", a_ok, "the brief's four counts W = 4/6, 16/20, 36/42, 100/110 (MUTANT)")
    G("N2.2", "b", b_ok, "closed form on 4, 8, 16, 27, 125: 1/2, 3/4, 7/8, 16/18, 96/100 and (p-1)(p^(k-1)-1) on all nine (MUTANT)")
    G("N2.2", "c", c_ok, "three wrongness criteria (mutant != Euclid; a*mutant != 1; a^(m-1) != 1) give the same unit set on every unit of every modulus (MUTANT)")
    G("N2.2", "d", d_ok, "good units = {ord(a) | p-1}, p-1 of them, gcd(m-1, phi(m)) = p-1 (MUTANT)")
    G("N2.2", "e", e_ok and ctrl_ok, "extended Euclid = brute-force inverse on every unit; prime control moduli W = 0 (MUTANT)")
    G("N2.2", "f", f_ok, "three formula mutants disagree with the exhaustive counts")
    G("N2.2", "g", g_ok, "silence: MUTANT raises nothing on [0,m); extended Euclid raises ValueError exactly on the p^(k-1) non-units")
    G("N2.2", "h", h_ok, "order statements hold (a^phi(m) = 1 on all units; a^(p-1) != 1 exactly on the MUTANT failures)")
    node_end("N2.2", t0)


def _raises(a, m):
    try:
        pow(a, -1, m)
        return False
    except ValueError:
        return True


# =====================================================================================================
# N2.3 (Test 2B): prime power as a dependent sister on an unbroken S6 (offline)
# =====================================================================================================
def build_E():
    E = {}
    for p in S6:
        q = M // p
        E[p] = next(k * q for k in range(p) if (k * q) % p == 1)       # scan the p multiples of M/p, no inverse
    return E


def pattern_str(det):
    return ", ".join("%d: %s" % (p, fr(det[p], M * (p - 1))) for p in S6)


def lane_sweep(A, window):
    """Detection counts per lane of the T05 lock s = r' (mod d) for sister A over X in [0,window), exhaustive."""
    d = gcd(M, A)
    det = {p: 0 for p in S6}
    E = ENV["E"]
    for X in range(window):
        r, s = X % M, X % A
        for p in S6:
            Ep = E[p]
            for delta in range(1, p):
                if (s - (r + delta * Ep) % M) % d:
                    det[p] += 1
    return det


ENV = {}


def node23():
    t0 = node_begin("N2.3 (Test 2B, Expected PASS for Depth Only): prime power as a dependent sister on an unbroken S6 "
                    "[offline exact-integer batch, not a CRAM run]")
    E = build_E()
    ENV["E"] = E
    tuples = {}
    for X in range(M):
        tuples[tuple(X % q for q in S6)] = X
    out("  oracle setup: %s distinct six-tuples over [0,30030); E_p (=1 mod p, =0 mod M/p, found by scanning) = %s"
        % (format(len(tuples), ","), E))
    e_oracle = len(tuples) == M and all(E[p] % p == 1 and all(E[p] % q == 0 for q in S6 if q != p) for p in S6)
    out("  E_p oracle: %s" % e_oracle)
    # ---- a: arithmetic
    ar = {}
    for A in (121, 242, 11, 22):
        d = gcd(M, A)
        ar[A] = (d, A // d)
    primes_of = lambda n: {q for q in range(2, n + 1) if n % q == 0 and all(q % r for r in range(2, q))}
    a_ok = ar[121] == (11, 11) and ar[242] == (22, 11) and primes_of(121) == {11} and primes_of(242) == {2, 11} \
        and primes_of(121) <= set(S6) and primes_of(242) <= set(S6) \
        and {q for q in S6 if ar[242][0] % q == 0} == {2, 11} and {q for q in S6 if ar[121][0] % q == 0} == {11}
    out("  N2.3a: d(121) = %d, a(121) = %d; d(242) = %d, a(242) = %d; prime factors of 121 = %s, of 242 = %s (inside S6)"
        % (ar[121][0], ar[121][1], ar[242][0], ar[242][1], sorted(primes_of(121)), sorted(primes_of(242))))
    # ---- b, d, e, f: one exhaustive pass over [0,30030) x 35 faults, many sisters at once
    SIS = [242, 121, 11, 22, 289, 30031, 30029, 30030, 726, 260, 365, 584, 819]
    DD = {A: gcd(M, A) for A in SIS}
    det = {A: {p: 0 for p in S6} for A in SIS}
    mutA = {121: {p: 0 for p in S6}, 242: {p: 0 for p in S6}}
    oracle_bad = pred_bad = 0
    sch = {"base": 0, "no242": 0, "121instead": 0, "plus121": 0}
    l11_no242 = 0
    trials = 0
    for X in range(M):
        tup = [X % q for q in S6]
        sv = {A: X % A for A in SIS}
        for idx, p in enumerate(S6):
            Ep = E[p]
            for delta in range(1, p):
                rp = (X + delta * Ep) % M
                trials += 1
                t2 = list(tup)
                t2[idx] = (t2[idx] + delta) % p
                if tuples[tuple(t2)] != rp:
                    oracle_bad += 1
                fl = {}
                for A in SIS:
                    f = (sv[A] - rp) % DD[A] != 0
                    fl[A] = f
                    if f:
                        det[A][p] += 1
                    if f != (DD[A] % p == 0):
                        pred_bad += 1
                for A in (121, 242):
                    if (sv[A] - rp) % A:
                        mutA[A][p] += 1
                base = fl[260] or fl[365] or fl[584] or fl[819]
                if base or fl[242]:
                    sch["base"] += 1
                if base:
                    sch["no242"] += 1
                if base or fl[121]:
                    sch["121instead"] += 1
                if base or fl[242] or fl[121]:
                    sch["plus121"] += 1
                if p == 11 and base:
                    l11_no242 += 1
    out("  N2.3d: trials %s (= 30,030 x 35); table-lookup r' differs from arithmetic r' in %d trials; detection differs from [p | gcd(M,A)] in %d (sister, trial) pairs over 13 sisters"
        % (format(trials, ","), oracle_bad, pred_bad))
    d_ok = trials == 1051050 and oracle_bad == 0 and pred_bad == 0 and e_oracle
    tot = lambda A: sum(det[A].values())
    b_ok = (det[242] == {2: 30030, 3: 0, 5: 0, 7: 0, 11: 300300, 13: 0} and tot(242) == 330330
            and det[121] == {2: 0, 3: 0, 5: 0, 7: 0, 11: 300300, 13: 0} and tot(121) == 300300)
    out("  N2.3b A = 242 (d = 22, a = 11): detected by lane  %s; total %s, missed %s" % (pattern_str(det[242]), fr(tot(242), trials), format(trials - tot(242), ",")))
    out("  N2.3b A = 121 (d = 11, a = 11): detected by lane  %s; total %s, missed %s" % (pattern_str(det[121]), fr(tot(121), trials), format(trials - tot(121), ",")))
    out("        stated in the source for A = 11 (T30): 750,750 of 1,051,050 missed; observed for A = 11: %s missed (detects lane 11 only: %s)"
        % (format(trials - tot(11), ","), pattern_str(det[11])))
    # ---- c: depth over the window [0, 330330)
    W = 330330
    c_ok = True
    for A in (121, 242, 11, 22):
        d, a = ar[A]
        pairs = set()
        khat_ok = 0
        inv = pow(M // d, -1, a) if a > 1 else 0
        for X in range(W):
            r, K, s = X % M, X // M, X % A
            pairs.add((r, s))
            if a > 1 and ((((s - r) // d) * inv) % a) == K % a == K:
                khat_ok += 1
        per_r = {len({(r + M * K) % A for K in range(A)}) for r in range(M)}
        if a > 1:
            ok_here = khat_ok == W and len(pairs) == W and per_r == {11}
            out("  N2.3c A = %d: K_hat = K on %s; distinct (X mod M, X mod A) pairs over [0,330,330): %s; distinct readings over the K-orbit for every r in [0,30030): %s"
                % (A, fr(khat_ok, W), format(len(pairs), ","), sorted(per_r)))
        else:
            ok_here = len(pairs) == M and per_r == {1}
            out("  N2.3c control A = %d (a = 1, duplicates the existing lane): distinct pairs over [0,330,330): %s (only 30,030); distinct readings per r: %s (zero added depth)"
                % (A, format(len(pairs), ","), sorted(per_r)))
        c_ok = c_ok and ok_here
    # ---- e: controls and mutants
    e_ok = True
    for A in (289, 30031, 30029):
        z = tot(A) == 0
        out("  N2.3e(i) sister %d coprime to M (d = 1): detected %s (guards no lane; ADMITTED BY THE LOCK: %s)" % (A, fr(tot(A), trials), format(trials - tot(A), ",")))
        e_ok = e_ok and z
    out("  N2.3e(i) note: 289 = 17^2 adds the new prime 17 outside S6 with depth a = 289; 121 and 242 add depth 11 with no new prime")
    e_ok = e_ok and tot(30030) == trials and tot(726) == 390390 and {p for p in S6 if det[726][p]} == {2, 3, 11}
    out("  N2.3e(ii) sister 30,030 (d = M): detected %s" % fr(tot(30030), trials))
    out("  N2.3e(iii) sister 726 = 2*3*11^2 (d = 66): detected %s on lanes %s" % (fr(tot(726), trials), pattern_str(det[726])))
    pred = {242: {2, 11}, 121: {11}}
    obs = lambda A: {p for p in S6 if det[A][p] == M * (p - 1)}
    r1 = obs(726) ^ pred[242]
    r2 = obs(242) ^ pred[121]
    out("  N2.3e(iii) pattern predicted for 242 {2,11} is refused by sister 726 at lanes %s; pattern predicted for 121 {11} is refused by sister 242 at lanes %s"
        % (sorted(r1), sorted(r2)))
    e_ok = e_ok and r1 == {3} and r2 == {2}
    # (iv) lock modulo A instead of modulo d: false alarms on clean addresses
    fa = {}
    for A in (121, 242):
        d = gcd(M, A)
        good = bad = 0
        for X in range(W):
            r, s = X % M, X % A
            good += (s - r) % d != 0
            bad += (s - r) % A != 0
        fa[A] = (good, bad)
        out("  N2.3e(iv) clean addresses X in [0,330,330) for A = %d: correct lock (mod d) false alarms %s; MUTANT lock mod A false alarms %s"
            % (A, fr(good, W), fr(bad, W)))
        e_ok = e_ok and good == 0 and bad == 300300
    out("  N2.3e recorded: lock-mod-A mutant on [0,30030) detects (A = 121) %s and (A = 242) %s of 1,051,050 faults" % (format(sum(mutA[121].values()), ","), format(sum(mutA[242].values()), ",")))
    # ---- f: schedule level
    f_ok = sch["base"] == 1051050 and sch["no242"] == 750750 and l11_no242 == 0 and sch["121instead"] == 1051050 and sch["plus121"] == 1051050
    out("  N2.3f schedule (260,365,584,819,242): detected by at least one sister %s; with 242 dropped %s (lane 11: %s of 300,300); with 121 in place of 242 %s; with 121 added %s"
        % (fr(sch["base"], trials), fr(sch["no242"], trials), format(l11_no242, ","), fr(sch["121instead"], trials), fr(sch["plus121"], trials)))
    # ---- g: extension window
    g_ok = True
    for A in (242, 121):
        det_w = lane_sweep(A, W)
        tw = sum(det_w.values())
        expect = {p: det[A][p] * 11 for p in S6}
        out("  N2.3g A = %d over X in [0,330,330) (%s trials): detected by lane %s; total %s" % (
            A, format(W * 35, ","), ", ".join("%d: %s" % (p, fr(det_w[p], W * (p - 1))) for p in S6), fr(tw, W * 35)))
        g_ok = g_ok and det_w == expect and tw == 11 * tot(A)
    out("  N2.3g periodicity: both readings have period lcm(M,A) = 330,330 (lcm(30030,121) = %d, lcm(30030,242) = %d), so the window covers every integer X, signed included"
        % (lcm(M, 121), lcm(M, 242)))
    g_ok = g_ok and lcm(M, 121) == 330330 and lcm(M, 242) == 330330
    G("N2.3", "a", a_ok, "d(121) = 11, a = 11; d(242) = 22, a = 11; primes inside S6; guarded lanes = primes of d")
    G("N2.3", "b", b_ok, "242: lane 2 30,030/30,030, lane 11 300,300/300,300, others 0, total 330,330/1,051,050; 121: lane 11 only, 300,300/1,051,050")
    G("N2.3", "c", c_ok, "depth: K_hat = K on 330,330/330,330, 330,330 distinct pairs, 11 readings per r for 121 and 242; controls 11 and 22 add nothing")
    G("N2.3", "d", d_ok, "oracle: table-lookup r' = arithmetic r' on 1,051,050 trials; detection = [p | gcd(M,A)] on every (sister, trial) pair")
    G("N2.3", "e", e_ok, "controls: coprime sisters 0 detected; 30,030 detects all; 726 detects 2, 3, 11 (patterns for 242 and 121 refused); lock-mod-A mutant 300,300 false alarms")
    G("N2.3", "f", f_ok, "schedule level: full; without 242 -> 750,750 and lane 11 0/300,300; 121 instead of 242 and 121 added -> full")
    G("N2.3", "g", g_ok, "window [0,330,330): counts equal 11 x those of [0,30,030)")
    node_end("N2.3", t0)
    return det


# =====================================================================================================
# N2.4 (CRAM run): the same sisters through the contract module
# =====================================================================================================
def classify(st):
    try:
        st.admit()
    except C.ContractViolation as e:
        m = str(e)
        if m.startswith("gate 4 (O8)"):
            return "O8", None
        if m.startswith("gate 4 (T05): lane "):
            return "LANE", None
        if m.startswith("gate 4 (T05): sisters "):
            return "PAIR", None
        if m.startswith("gate 4 (T05): sister "):
            return "LOCK", int(m.split()[4])
        if m.startswith("gate 4 (T05): lifted"):
            return "LIFT", None
        if m.startswith("gate 4 (T03f)"):
            return "T03F", int(m.split("D_")[1].split()[0])
        return "OTHER", m
    return "ADMITTED", None


def fault_sweep(cfg, subsets):
    names = list(subsets)
    E = ENV["E"]
    cnt = {n: {p: Counter() for p in S6} for n in names}
    first_lock = {n: {p: Counter() for p in S6} for n in names}
    first_def = {n: {p: Counter() for p in S6} for n in names}
    for X in range(M):
        base = C.State.ingest(cfg, X, "n2", 0)
        sis_sub = {n: {a: base.sis[a] for a in subsets[n]} for n in names}
        for p in S6:
            Ep = E[p]
            for delta in range(1, p):
                rp = (X + delta * Ep) % M
                g = C.Reading(M, rp, "n2", 0)
                lanes = {q: C.Reading(q, rp, "n2", 0) for q in S6}
                for n in names:
                    cls, mod = classify(base.but(g=g, lanes=lanes, sis=sis_sub[n]))
                    cnt[n][p][cls] += 1
                    if cls == "LOCK":
                        first_lock[n][p][mod] += 1
                    elif cls == "T03F":
                        first_def[n][p][mod] += 1
    return cnt, first_lock, first_def


def print_sweep(cnt, first_lock, first_def, names):
    admitted = 0
    for n in names:
        row = []
        tl = tp = tt = ta = 0
        for p in S6:
            c = cnt[n][p]
            N = M * (p - 1)
            tl += c["LOCK"]
            tp += c["PAIR"]
            tt += c["T03F"]
            ta += c["ADMITTED"]
            other = sum(v for k, v in c.items() if k not in ("LOCK", "T03F", "ADMITTED"))
            row.append("lane %d: T05-lock %s, T03f %s, admitted %d, other %d" % (p, fr(c["LOCK"], N), fr(c["T03F"], N), c["ADMITTED"], other))
        out("   subset %-22s T05 sister lock %s, T05 pairwise %d, T03f %s, ADMITTED %d" % (n, fr(tl, 1051050), tp, fr(tt, 1051050), ta))
        for r in row:
            out("       " + r)
        fl = {p: dict(first_lock[n][p]) for p in S6 if first_lock[n][p]}
        fd = {p: dict(first_def[n][p].most_common(3)) for p in S6 if first_def[n][p]}
        if fl:
            out("       recorded: first sister to flag the lock, by lane: %s" % fl)
        if fd:
            out("       recorded: first defect modulus flagged by T03f (top 3), by lane: %s" % fd)
        admitted += ta
    return admitted


def node24():
    t0 = node_begin("N2.4 (CRAM run): the same sisters through the contract module (State.ingest, admit, transduce, K_overlap, boundary_X)")
    G("N2.4", "a", CONTRACT_OK, "four preflights completed without exception (C_main, C_121first, C_242first, C_pp); each printed its setup and the four controls above")
    if C is None or not CONTRACT_OK:
        out("  BLOCKED: a preflight failed, so the CRAM parts of N2.4 do not run (fail closed).")
        node_end("N2.4", t0)
        return
    # ---- b: coverage probes
    b_ok = True

    def probe(s):
        try:
            return "ACCEPTED", C.Config(s)
        except C.ContractViolation as e:
            return "REFUSED", str(e)
    exp = [((260, 365, 584, 819), "missing [11]"), ((121,), "missing [2, 3, 5, 7, 13]"), ((242,), "missing [3, 5, 7, 13]")]
    for s, frag in exp:
        k, v = probe(s)
        out("  N2.4b Config%s -> %s: %s" % (s, k, v))
        b_ok = b_ok and k == "REFUSED" and frag in v
    for s in ((260, 365, 584, 819, 121), (260, 365, 584, 819, 242), (260, 365, 584, 819, 11)):
        k, v = probe(s)
        out("  N2.4b Config%s -> %s%s" % (s, k, (" guarded %s, lanes 2 and 11 hooked" % v.guarded) if k == "ACCEPTED" else ": " + str(v)))
        b_ok = b_ok and k == "ACCEPTED"
    pp = (4, 9, 25, 49, 121, 169)
    for i, a in enumerate(pp):
        s = pp[:i] + pp[i + 1:]
        p = prime_power(a)[0]
        k, v = probe(s)
        out("  N2.4b C_pp without %d -> %s: %s" % (a, k, v))
        b_ok = b_ok and k == "REFUSED" and ("missing [%d]" % p) in v
    G("N2.4", "b", b_ok, "coverage-gate probes: (260,365,584,819) missing [11]; (121,) and (242,) refused; 121, 242, 11 completions accepted; C_pp drop-one refused naming that prime")
    # ---- configs
    cfg_main = C.Config((260, 365, 584, 819, 242, 121))
    cfg_no121 = C.Config((260, 365, 584, 819, 242))
    cfg121 = C.Config((260, 365, 584, 819, 121))
    cfg242 = C.Config((260, 365, 584, 819, 242))
    cfg_pp = C.Config((4, 9, 25, 49, 121, 169))
    # ---- c: admission and unchanged S6 readings
    adm = same = sisok = 0
    for X in range(M):
        try:
            st = C.State.ingest(cfg_main, X, "n2", 0)
            adm += 1
        except C.ContractViolation:
            continue
        s0 = C.State.ingest(cfg_no121, X, "n2", 0)
        if st.g.val == s0.g.val == X % M and all(st.lanes[p].val == s0.lanes[p].val == X % p for p in S6):
            same += 1
        if st.sis[121].val == X % 121 and st.sis[242].val == X % 242:
            sisok += 1
    out("  N2.4c under C_main every X in [0,30030) is admitted: %s; S6 readings (g and six lanes) equal X mod M, X mod p and those of the state without 121: %s; sister readings equal X mod 121, X mod 242: %s"
          % (fr(adm, M), fr(same, M), fr(sisok, M)))
    G("N2.4", "c", adm == M and same == M and sisok == M, "30,030/30,030 admitted; attaching 121 changes no S6 reading (30,030/30,030)")
    # ---- d: fault sweeps
    out("  N2.4d fault sweeps through admit(): 1,051,050 single-lane faults per subset, faulty primary consistent (g and six lanes of r'), true sisters, adjacent and low readings")
    subsets = {"{242}": (242,), "{121}": (121,), "all six": (260, 365, 584, 819, 242, 121), "six without 121": (260, 365, 584, 819, 242),
               "six without 242": (260, 365, 584, 819, 121), "six without both": (260, 365, 584, 819)}
    cnt, fl, fd = fault_sweep(cfg_main, subsets)
    admitted = print_sweep(cnt, fl, fd, list(subsets))
    d_ok = admitted == 0
    expect_lock = {}
    for n, sub in subsets.items():
        guarded = set()
        for a in sub:
            guarded |= {q for q in S6 if gcd(M, a) % q == 0}
        expect_lock[n] = {p: (M * (p - 1) if p in guarded else 0) for p in S6}
    for n in subsets:
        for p in S6:
            c = cnt[n][p]
            d_ok = d_ok and c["LOCK"] == expect_lock[n][p] and c["PAIR"] == 0 and c["LANE"] == 0 and c["O8"] == 0 and c["OTHER"] == 0 \
                and c["T03F"] == M * (p - 1) - expect_lock[n][p]
    out("  N2.4d predicted T05 counts (offline N2.3): {242}: lanes 2 and 11 only (330,330); {121}: lane 11 only (300,300); six / without 121 / without 242: all 1,051,050; without both: lanes 2,3,5,7,13 (750,750), lane 11 0/300,300")
    out("  N2.4d total ADMITTED over all six subsets: %d" % admitted)
    G("N2.4", "d", d_ok, "T05 lock counts equal the offline counts for every subset; T05 pairwise, lane-shell, O8 = 0; ADMITTED = 0 (the lock misses are refused by T03f)")
    # ---- e: mutants on the sister readings
    dist = Counter()
    mut_total = adm_mut = 0
    sp_o8 = ev_o8 = sp_total = 0
    for i in range(310):
        X = 97 * i
        base = C.State.ingest(cfg_main, X, "n2", 0)
        for a, nd in ((121, 120), (242, 241)):
            s0 = base.sis[a].val
            for dl in range(1, nd + 1):
                mut_total += 1
                cls, _ = classify(base.but(sis={**base.sis, a: C.Reading(a, s0 + dl, "n2", 0)}))
                dist[cls] += 1
                adm_mut += cls == "ADMITTED"
            other = C.State.ingest(cfg_main, X + 1, "foreign", 0)
            sp_total += 1
            sp_o8 += classify(base.but(sis={**base.sis, a: other.sis[a]}))[0] == "O8"
            ev_o8 += classify(base.but(sis={**base.sis, a: C.Reading(a, s0, "n2", 1)}))[0] == "O8"
    out("  N2.4e sister-reading mutants at X = 97*i, i = 0..309 under C_main: %s mutants (310 x 361); gate distribution %s; ADMITTED %d"
        % (format(mut_total, ","), dict(dist), adm_mut))
    out("  N2.4e foreign-source splices of 121 / 242 refused at O8: %s; event-tag (Lane 1) mutants refused at O8: %s" % (fr(sp_o8, sp_total), fr(ev_o8, sp_total)))
    e_ok = mut_total == 111910 and adm_mut == 0 and dist["LOCK"] == 105710 and dist["PAIR"] == 6200 and sum(dist.values()) == 111910 \
        and sp_total == 620 and sp_o8 == 620 and ev_o8 == 620
    G("N2.4", "e", e_ok, "111,910 sister mutants: ADMITTED 0, T05 sister lock 105,710, T05 pairwise 6,200; splices and event-tag mutants 620/620 refused at O8")
    # ---- f: depth through the contract on the signed window
    f_ok = True
    for label, cfg, srcs in (("C_121only", cfg121, (121,)), ("C_242only", cfg242, (242,)), ("C_main", cfg_main, (121, 242))):
        res = {}
        for lo, hi, tag in ((0, 330330, "[0,330,330)"), (-330330, 0, "[-330,330,0)")):
            bad = kbad = n = ing_bad = 0
            omit = {121: 0, 242: 0}
            for X in range(lo, hi):
                try:
                    st = C.State.ingest(cfg, X, "n2", 0)
                except C.ContractViolation:
                    ing_bad += 1
                    continue
                n += 1
                for b in (121, 242):
                    if st.transduce(b) != X % b:
                        bad += 1
                    if st.g.val % b != X % b:
                        omit[b] += 1
                K11 = (X // M) % 11
                for a in srcs:
                    if st.K_overlap(a) != (K11, 11):
                        kbad += 1
            res[tag] = (n, bad, kbad, omit, ing_bad)
            out("  N2.4f %-9s window %-14s admitted %s; transduce(121), transduce(242) wrong in %d of %s; K_overlap%s != K mod 11 in %d; "
                "omitted-K mutant wrong for target 121 in %s and for 242 in %s; ingest refusals %d"
                % (label, tag, format(n, ","), bad, format(2 * n, ","), srcs, kbad, fr(omit[121], n), fr(omit[242], n), ing_bad))
            f_ok = f_ok and n == 330330 and bad == 0 and kbad == 0 and omit[121] == 300300 and omit[242] == 300300 and ing_bad == 0
    cfg11 = C.Config((260, 365, 584, 819, 11))
    st11 = C.State.ingest(cfg11, 30031, "n2", 0)
    refused = None
    try:
        st11.transduce(242)
    except C.ContractViolation as e:
        refused = str(e)
    out("  N2.4f under (260,365,584,819,11): readable(121) = %s, readable(242) = %s, sister_for(242) = %d; transduce(242) -> %s" % (cfg11.readable(121), cfg11.readable(242), C.sister_for(242), refused))
    f_ok = f_ok and not cfg11.readable(121) and not cfg11.readable(242) and C.sister_for(242) == 121 and refused is not None \
        and "gate 3 readability" in refused and "declare a sister at 121" in refused
    stw = C.State.ingest(cfg121, 30031, "n2", 0)
    worked = (stw.g.val, stw.sis[121].val, stw.K_overlap(121), stw.transduce(242))
    out("  N2.4f worked call of docs/WINDING_ENGINE.md line 38: X = 30,031, shell %d, sister 121 reads %d, K_overlap %s, transduce(242) = %d (stated: shell 1, 23, class 1, result 23)" % (worked[0], worked[1], worked[2], worked[3]))
    f_ok = f_ok and worked == (1, 23, (1, 11), 23)
    G("N2.4", "f", f_ok, "signed window [-330,330, 330,330) under C_121only, C_242only, C_main: transduce and K_overlap exact; omitted-K wrong 300,300/330,330 per half; readability refusal; worked call reproduced")
    # ---- g: sampled large and lifted windows
    st_ = [20261230]

    def nxt():
        st_[0] = (6364136223846793005 * st_[0] + 1442695040888963407) % (1 << 64)
        return st_[0]
    samples = []
    for _ in range(2000):
        u1 = nxt()
        k = u1 % 193
        neg = (u1 >> 32) & 1
        v = (nxt() << 128) | (nxt() << 64) | nxt()
        mag = v >> (192 - k)
        samples.append(-mag if neg else mag)
    for h in (15014, 15015):
        for e in (0, -1):
            samples += [h * M + e, -(h * M + e)]
    g_bad = {}
    lifted = sum(1 for x in samples if not (-15015 < x // M < 15015))
    for label, cfg, srcs in (("C_121only", cfg121, (121,)), ("C_242only", cfg242, (242,)), ("C_main", cfg_main, (121, 242))):
        bad = 0
        for X in samples:
            try:
                st = C.State.ingest(cfg, X, "n2", 0)
                ok = st.transduce(121) == X % 121 and st.transduce(242) == X % 242 and st.boundary_X() == X \
                    and all(st.K_overlap(a) == ((X // M) % 11, 11) for a in srcs)
            except C.ContractViolation:
                ok = False
            bad += not ok
        g_bad[label] = bad
    out("  N2.4g sample: seed 20261230, 2,000 LCG integers (0..192 bits, either sign) + 8 boundary values = %d integers, %d of them past the first rung (lifted); "
        "failures under C_121only %d, C_242only %d, C_main %d" % (len(samples), lifted, g_bad["C_121only"], g_bad["C_242only"], g_bad["C_main"]))
    G("N2.4", "g", len(samples) == 2008 and lifted > 0 and sum(g_bad.values()) == 0, "2,008 large and lifted integers: admitted, transduce/K_overlap exact, boundary_X = X under all three configs")
    # ---- h: prime-power schedule
    pp_all = (4, 9, 25, 49, 121, 169)
    sub_pp = {"all six p^2": pp_all}
    for a in pp_all:
        sub_pp["without %d" % a] = tuple(x for x in pp_all if x != a)
    out("  N2.4h prime-power sister schedule C_pp = (4,9,25,49,121,169): fault sweeps")
    cnt2, fl2, fd2 = fault_sweep(cfg_pp, sub_pp)
    adm2 = print_sweep(cnt2, fl2, fd2, list(sub_pp))
    h_ok = adm2 == 0
    flag_expect = {2: 4, 3: 9, 5: 25, 7: 49, 11: 121, 13: 169}
    for p in S6:
        h_ok = h_ok and cnt2["all six p^2"][p]["LOCK"] == M * (p - 1) and dict(fl2["all six p^2"][p]) == {flag_expect[p]: M * (p - 1)}
    for a in pp_all:
        pa = prime_power(a)[0]
        n = "without %d" % a
        for p in S6:
            want = 0 if p == pa else M * (p - 1)
            h_ok = h_ok and cnt2[n][p]["LOCK"] == want and cnt2[n][p]["T03F"] == M * (p - 1) - want and cnt2[n][p]["PAIR"] == 0
    tl = {a: sum(cnt2["without %d" % a][p]["LOCK"] for p in S6) for a in pp_all}
    out("  N2.4h T05 lock totals for the drop-one subsets (without 4/9/25/49/121/169): %s (predicted 1,021,020 / 990,990 / 930,930 / 870,870 / 750,750 / 690,690)"
        % " / ".join(format(tl[a], ",") for a in pp_all))
    h_ok = h_ok and [tl[a] for a in pp_all] == [1021020, 990990, 930930, 870870, 750750, 690690]
    tr_bad = k_bad = tr_n = 0
    for p in S6:
        b = p * p
        for X in range(M * p):
            st = C.State.ingest(cfg_pp, X, "n2", 0)
            tr_n += 1
            tr_bad += st.transduce(b) != X % b
            k_bad += st.K_overlap(b) != ((X // M) % p, p)
    capacity = lcm(*[a // gcd(M, a) for a in pp_all])
    out("  N2.4h transduce(p^2) = X mod p^2 and K_overlap(p^2) = K mod p over X in [0, M*p) for p in S6: %s X, wrong %d, K_overlap wrong %d; joint capacity lcm(a_i) = %s"
        % (format(tr_n, ","), tr_bad, k_bad, format(capacity, ",")))
    h_ok = h_ok and tr_bad == 0 and k_bad == 0 and tr_n == M * sum(S6) and capacity == 30030
    G("N2.4", "h", h_ok, "C_pp: 1,051,050/1,051,050 locked, first flags 4, 9, 25, 49, 121, 169; drop-one T05 totals as predicted; ADMITTED 0; transduce(p^2) exact; capacity 30,030")
    # ---- i: depth only, joint capacity
    ra = lambda s: lcm(*[a // gcd(M, a) for a in s])
    base_s = (260, 365, 584, 819, 242)
    vals = [ra(base_s), ra(base_s + (121,)), ra((260, 365, 584, 819, 121)), ra((260, 365, 584, 819, 11))]
    Rs = [PFCFG[k].R for k in PFCFG if k.startswith(("C_main", "C_121first", "C_242first"))]
    want_R = 9636 * 30031 * 30029
    out("  N2.4i joint capacity lcm(a_i): (260,365,584,819,242) = %d, M x that = %s; with 121 appended = %d; 121 in place of 242 = %d; 11 in place of 242 = %d (the factor 11 is lost)"
        % (vals[0], format(M * vals[0], ","), vals[1], vals[2], vals[3]))
    out("  N2.4i Config.R printed by the module for C_main, C_121first, C_242first: %s; 9,636 x 30,031 x 30,029 = %s" % (Rs, format(want_R, ",")))
    i_ok = vals == [9636, 9636, 9636, 876] and M * vals[0] == 289369080 and Rs == [want_R] * 3 and want_R == 8689753462764
    G("N2.4", "i", i_ok, "depth only: lcm(a_i) = 9,636 and L = 289,369,080 unchanged by 121; 876 with 11; Config.R = 9,636 x 30,031 x 30,029")
    node_end("N2.4", t0)


# =====================================================================================================
# N2.5: the same laws on the other prime powers of the lanes (offline)
# =====================================================================================================
def prime_powers_upto(limit, kmin):
    res = []
    for p in S6:
        k = kmin
        while p ** k <= limit:
            res.append(p ** k)
            k += 1
    return sorted(res)


def node25():
    t0 = node_begin("N2.5: the same laws on the other prime powers of the lanes [offline exact-integer batch, not a CRAM run]")
    # ---- a
    ms = prime_powers_upto(3200, 2)
    out("  N2.5a Test 2A law on %d moduli p^k <= 3,200 (k >= 2): %s" % (len(ms), ms))
    a_ok = len(ms) == 27
    mut_all = True
    for m in ms:
        p, k = prime_power(m)
        ok_m = True
        mut_cnt = 0
        for u in range(m):
            c = Counter((u * x) % m for x in range(m))
            g = gcd(u, m)
            if set(c.values()) != {g} or len(c) != m // g:
                ok_m = False
            if g > 1:
                v = 0
                t = u
                while t % p == 0 and t != 0:
                    t //= p
                    v += 1
                if u != 0 and v < k and set(c) != set(range(0, m, p ** v)):
                    ok_m = False
                if u != 0 and v < k and len(c) != p ** (k - v):
                    ok_m = False
                if len(c) != p ** (k - 1):
                    mut_cnt += 1
        nonunits = {u for u in range(m) if gcd(u, m) > 1}
        ok_m = ok_m and nonunits == set(range(0, m, p))
        mut_all = mut_all and mut_cnt > 0
        a_ok = a_ok and ok_m
        out("      m = %-5d = %d^%-2d fiber/image law %s; non-units = multiples of p (%d); mutant 'image size p^(k-1) for every non-unit' fails for %d of %d non-units"
            % (m, p, k, "holds" if ok_m else "FAILS", len(nonunits), mut_cnt, len(nonunits)))
    a_ok = a_ok and mut_all
    out("  N2.5a mutant 'image of size p^(k-1) for every non-unit' fails on every one of the %d moduli: %s" % (len(ms), mut_all))
    # ---- b
    ms2 = prime_powers_upto(30030, 2)
    b_ok = len(ms2) == 36
    for m in ms2:
        p, k = prime_power(m)
        ker = [x for x in range(m) if (p * x) % m == 0]
        im = {(p * x) % m for x in range(m)}
        fibs = set(Counter((p * x) % m for x in range(m)).values())
        b_ok = b_ok and ker == [j * p ** (k - 1) for j in range(p)] and im == set(range(0, m, p)) and len(im) == p ** (k - 1) and fibs == {p}
    out("  N2.5b Lemma 7.2 on %d moduli p^k <= 30,030 (k >= 2): kernel of x -> p*x = {j p^(k-1)} of size p, image = pZ/mZ of size p^(k-1), p-to-one: %s" % (len(ms2), b_ok))
    # ---- c
    ms3 = prime_powers_upto(30030, 1)
    c_ok = len(ms3) == 42
    wrong_nonzero = 0
    for m in ms3:
        p, k = prime_power(m)
        units = [a for a in range(1, m) if gcd(a, m) == 1]
        w = sum(1 for a in units if mutant_fermat_inverse(a, m) != pow(a, -1, m))
        c_ok = c_ok and w == (p - 1) * (p ** (k - 1) - 1) and len(units) == p ** (k - 1) * (p - 1)
        wrong_nonzero += w > 0
    out("  MUTANT N2.5c closed form W = (p-1)(p^(k-1)-1) for the Fermat MUTANT on %d moduli p^k <= 30,030 (k >= 1): holds on all %s; %d moduli with W > 0 (the 36 with k >= 2), the 6 primes give 0"
        % (len(ms3), c_ok, wrong_nonzero))
    c_ok = c_ok and wrong_nonzero == 36
    # ---- d: dependent sisters
    d_ok = True
    for A in (4, 9, 25, 49, 169, 8, 27, 125, 343, 1331, 2197):
        p, k = prime_power(A)
        dd = gcd(M, A)
        a = A // dd
        det = lane_sweep(A, M)
        depth = {len({(r + M * K) % A for K in range(A)}) for r in range(A)}
        ok_A = dd == p and a == p ** (k - 1) and p in S6 and depth == {a} \
            and all(det[q] == (M * (q - 1) if q == p else 0) for q in S6)
        d_ok = d_ok and ok_A
        out("      sister %-5d = %d^%d: d = %d, a = %d, depth readings per r %s; detection by lane %s -> %s"
            % (A, p, k, dd, a, sorted(depth), ", ".join("%d: %s" % (q, fr(det[q], M * (q - 1))) for q in S6), "holds" if ok_A else "FAILS"))
    # ---- e
    e_ok = True
    for A, want in ((121, (11, 11, 121)), (1331, (121, 121, 1331))):
        got = []
        for P in (30030, 9699690, 881790):
            cap = len({(P * K) % A for K in range(A)})
            got.append(cap)
            e_ok = e_ok and cap == A // gcd(P, A)
        out("  N2.5e capacity of sister %d on P = 30,030 / 9,699,690 / 881,790: %s (predicted %s)" % (A, got, list(want)))
        e_ok = e_ok and tuple(got) == want
    e_ok = e_ok and 2 * 3 * 5 * 7 * 11 * 13 * 17 * 19 == 9699690 and 2 * 3 * 5 * 7 * 13 * 17 * 19 == 881790
    out("  N2.5e: 9,699,690 = 2*3*5*7*11*13*17*19 contains 11 once, so the 121-sister has capacity 11 there, not 121 (U04-prime-family:0076 friction); the 11-free payload 881,790 gives 121")
    G("N2.5", "a", a_ok, "Test 2A law on 27 prime powers <= 3,200; mutant (image p^(k-1) for every non-unit) fails on every modulus")
    G("N2.5", "b", b_ok, "Lemma 7.2 on 36 prime powers <= 30,030")
    G("N2.5", "c", c_ok, "closed form W on 42 moduli (MUTANT)")
    G("N2.5", "d", d_ok, "dependent sisters 4, 9, 25, 49, 169, 8, 27, 125, 343, 1331, 2197: d = p, a = p^(k-1), 100% on lane p, 0% on the other five, depth a")
    G("N2.5", "e", e_ok, "capacity of 121 and 1331 on P = 30,030, 9,699,690, 881,790")
    node_end("N2.5", t0)


# =====================================================================================================
# N2.6: cross-check against the register and the repository
# =====================================================================================================
def census(m):
    merged = worst = 0
    least = m
    for a in range(1, m):
        c = Counter((a * x) % m for x in range(m))
        f = max(c.values())
        if f > 1:
            merged += 1
            worst = max(worst, f)
            least = min(least, len(c))
    worst = max(worst, 1)
    dead = 0
    for a in range(1, m):
        y = a
        for _ in range(64):
            if y == 0:
                dead += 1
                break
            y = (y * a) % m
    return merged, worst, least, dead


def fermat_stats(m):
    units = [u for u in range(1, m) if gcd(u, m) == 1]
    img = Counter(mutant_fermat_inverse(u, m) for u in units)
    right = sum(1 for u in units if (u * mutant_fermat_inverse(u, m)) % m == 1)
    return len(units), len(img), max(img.values()), right


def altered_flagged(pairs):
    """Control: every comparison, repeated with the stated tuple altered by +1 in its first number, must be unequal."""
    return sum(1 for act, stated in pairs if act != (stated[0] + 1,) + tuple(stated[1:])), len(pairs)


def node26():
    t0 = node_begin("N2.6: cross-check against statements already in the register and the repository [offline exact-integer batch, not a CRAM run]")
    pairs = []
    CENSUS = S + "/emission_census_zip/emission-census-2026-12-28/census/census_output.txt"
    EV = REPO + "/evidence/current/cram-architecture-walkthrough-2026-12-15/01_prime_powers/"
    # ---- a
    stated_a = {11: (10, 0, 0), 13: (12, 0, 0), 4: (2, 1, 1), 8: (4, 3, 3), 9: (6, 4, 0), 25: (20, 16, 0), 36: (12, 11, 9), 121: (110, 100, 0),
                169: (156, 144, 0), 484: (220, 219, 165), 1332: (432, 431, 378), 30031: (29464, 29460, 0)}
    parsed = {}
    for line in open(CENSUS, encoding="utf-8", errors="replace"):
        mt = re.match(r"^\s*lane\s+(\d+) units\s+(\d+) \| Fermat G1 (\w+)(?: \((\d+) output collisions\))?.*? G4 (\w+) \((\d+) mismatches\)", line)
        if mt:
            parsed[int(mt.group(1))] = (int(mt.group(2)), int(mt.group(6)), int(mt.group(4) or 0))
    a_ok = parsed == stated_a and len(parsed) == 12
    for m, st in stated_a.items():
        units, imgn, big, right = fermat_stats(m)
        mine = (units, units - right, units - imgn)
        a_ok = a_ok and mine == st
        pairs.append((mine, st))
        out("  MUTANT N2.6a lane %-6d (units, mismatches, output collisions): census file %s, stated here %s, recomputed %s" % (m, parsed.get(m), st, mine))
    # ---- b
    nil121 = [a for a in range(1, 121) if any(pow(a, j, 121) == 0 for j in (1, 2, 3))]
    b_ok = nil121 == list(range(11, 121, 11)) and len(nil121) == 10 and all(
        not [a for a in range(1, p) if any(pow(a, j, p) == 0 for j in (1, 2, 3))] for p in S6)
    out("  N2.6b nonzero nilpotents of Z/121: %d %s ...; none for the primes 2,3,5,7,11,13: %s" % (len(nil121), nil121[:3], b_ok))
    pairs.append(((len(nil121),), (10,)))
    # ---- c
    img11 = {(11 * x) % 121 for x in range(121)}
    inj2 = len({(2 * x) % 121 for x in range(121)}) == 121 and all((61 * ((2 * x) % 121)) % 121 == x for x in range(121)) and (2 * 61) % 121 == 1
    comp = [(r, s) for r in range(66) for s in range(121) if (s - r) % 11 == 0]
    kout = {}
    for r, s in comp:
        q = ((s - r) // 11 * pow(66 // 11, -1, 11)) % 11
        kout.setdefault(q, 0)
        kout[q] += 1
    c_ok = len(img11) == 11 and 121 - len(img11) == 110 and inj2 and len(comp) == 726 == 66 * 121 // 11 and len(kout) == 11 and len(comp) - len(kout) == 715 \
        and 4 // gcd(M, 4) == 2 and 121 // gcd(M, 121) == 11
    out("  N2.6c lane 121 under x -> 11x: 121 inputs, %d outputs, %d collisions; x -> 2x injective with inverse 61x: %s; sister 121 next to shell 66: %d compatible pairs, %d outputs K mod 11, %d collisions; reduced periods 4 -> %d, 121 -> %d"
        % (len(img11), 121 - len(img11), inj2, len(comp), len(kout), len(comp) - len(kout), 4 // gcd(M, 4), 121 // gcd(M, 121)))
    pairs += [((len(img11), 110), (11, 110)), ((len(comp), 715), (726, 715))]
    # ---- d
    z1m = [2, 4, 8, 3, 9, 27, 5, 25, 125, 7, 49, 343, 11, 121, 13, 169]
    z2m = [6, 30, 39, 143, 210]
    rows1, rows2, rows3 = {}, {}, {}
    sec = None
    for line in open(EV + "five_tools_run_output.txt", encoding="utf-8", errors="replace"):
        if line.startswith("Z1"):
            sec = 1
        elif line.startswith("Z2"):
            sec = 2
        elif line.startswith("C1"):
            sec = 3
        mt = re.match(r"^\s{4}(\d+)\s+(\d+) of (\d+)\s+(\d+)-to-1\s+(\d+) of (\d+) values\s+(\d+)\s*$", line)
        if mt and sec in (1, 2):
            v = tuple(int(x) for x in mt.groups())
            (rows1 if sec == 1 else rows2)[v[0]] = (v[1], v[2], v[3], v[4], v[5], v[6])
        mc = re.match(r"^\s{4}(\S+)\s+(\d+)\s+(\d+) of (\d+)\s+\[(\d+(?:, \d+)*)\]\s*$", line)
        if mc and sec == 3:
            rows3[mc.group(1)] = (int(mc.group(2)), int(mc.group(3)), int(mc.group(4)), [int(x) for x in mc.group(5).split(", ")])
    d_ok = len(rows1) == 16 and len(rows2) == 5 and len(rows3) == 8
    for rows, ml in ((rows1, z1m), (rows2, z2m)):
        for m in ml:
            mg, worst, least, dead = census(m)
            mine = (mg, m - 1, worst, least, m, dead)
            d_ok = d_ok and rows.get(m) == mine
            pairs.append((mine, rows.get(m, (-1,) * 6)))
    out("  N2.6d five_tools_run_output.txt: Z1 rows parsed %d, Z2 rows parsed %d, C1 rows parsed %d; Z1/Z2 equal the census recomputed for all %d moduli: %s"
        % (len(rows1), len(rows2), len(rows3), len(z1m) + len(z2m), d_ok))
    for key in ("4", "9", "25", "49", "121", "169", "1331", "M+1"):
        lane = M + 1 if key == "M+1" else int(key)
        step = M % lane
        hit = Counter((K * step) % lane for K in range(lane))
        mine = (step, len(hit), lane, sorted(set(hit.values())))
        dd = gcd(M, lane)
        d_ok = d_ok and rows3.get(key) == mine and len(hit) == lane // dd and sorted(set(hit.values())) == [dd if key != "M+1" else 1]
    out("  N2.6d C1 block (step s = M mod lane, values of the lane hit, windings per value) for lanes 4, 9, 25, 49, 121, 169, 1331, M+1 equals the depth recomputed (hit = A/gcd(M,A)): %s" % d_ok)
    # ---- e
    ct = open(EV + "CODE_TRACE.md", encoding="utf-8", errors="replace").read()
    ik = open(EV + "item1_checks_output.txt", encoding="utf-8", errors="replace").read()
    sentences = ["Tray 484: 220 units land on 55 values (largest fiber 4), and dividing by u then multiplying back returns the value for 1 of 220 units.",
                 "Tray 65536: 32,768 units on 8,192 values, 1 of 32,768.",
                 "Tray 36: 12 units on 3 values.",
                 "Tray 30030: 5,760 units on 45 values (largest fiber 128), 1 of 5,760.",
                 "Tray 121: one-to-one, and the inverse for 10 of 110.",
                 "Tray 30031: one-to-one, and the inverse for 4 of 29,464.",
                 "4 of 29,464 units (tray 30031), 16 of 56,512 (tray 60061), 10 of 110 (tray 121), 1 of 220 (tray 484), 1 of 32,768 (tray 65536)."]
    found = [sent in ct for sent in sentences]
    out("  N2.6e sentences located verbatim in CODE_TRACE.md (7 stated): %s -> %d of 7" % (found, sum(found)))
    # block A of item1_checks_output.txt: right on r of u units
    stated_A = {30031: (29464, 4), 60061: (56512, 16), 121: (110, 10), 484: (220, 1), 65536: (32768, 1), 36: (12, 1), 30030: (5760, 1)}
    rowsA = {}
    for line in ik.splitlines():
        mA = re.match(r"^\s+tray\s+(\d+)\s+\(.*?\):\s+right on\s+(\d+) of\s+(\d+) units\s*$", line)
        if mA:
            rowsA[int(mA.group(1))] = (int(mA.group(3)), int(mA.group(2)))
    # block K4: images and largest fiber
    stated_K4 = {484: (220, 55, 4, 1), 65536: (32768, 8192, 4, 1), 36: (12, 3, 4, 1), 30030: (5760, 45, 128, 1), 121: (110, 110, 1, 10), 30031: (29464, 29464, 1, 4)}
    k4 = re.findall(r"tray (\d+)\s*:\s*(\d+) units ->\s*(\d+) images, largest fiber (\d+) ;.*?for (\d+) of (\d+) units", ik)
    k4d = {int(a): (int(b), int(c), int(d), int(e)) for a, b, c, d, e, f in k4}
    e_ok = all(found) and len(rowsA) >= 7 and len(k4d) == 6
    for m in (484, 65536, 36, 30030, 121, 30031, 60061):
        units, imgn, big, right = fermat_stats(m)
        okA = rowsA.get(m) == stated_A[m] == (units, right)
        okK = True if m == 60061 else (k4d.get(m) == stated_K4[m] == (units, imgn, big, right))
        e_ok = e_ok and okA and okK
        pairs.append(((units, right), stated_A[m]))
        if m != 60061:
            pairs.append(((units, imgn, big, right), stated_K4[m]))
        out("  MUTANT N2.6e tray %-6d (units, right on): file %s, recomputed %s; (units, images, largest fiber, right on): file %s, recomputed %s%s"
            % (m, rowsA.get(m), (units, right), None if m == 60061 else k4d.get(m), (units, imgn, big, right),
               "  [images and fiber of 60061 are not stated in the files: recorded]" if m == 60061 else ""))
    for m in (37, 1333):
        units, imgn, big, right = fermat_stats(m)
        out("  MUTANT N2.6e recorded, not gated: tray %d file row %s, recomputed %s" % (m, rowsA.get(m), (units, right)))
    s1 = {}
    for line in open(EV + "run_output.txt", encoding="utf-8", errors="replace"):
        ms_ = re.match(r"^\s*lane\s+(\d+)\s+= (\d+)\^(\d+) : right on (\d+) of (\d+) units", line)
        if ms_:
            s1[int(ms_.group(1))] = tuple(int(x) for x in ms_.groups()[1:])
    s1_ok = len(s1) == 11
    for m, (p, k, right, units) in s1.items():
        mine = fermat_stats(m)
        s1_ok = s1_ok and (p, k) == prime_power(m) and mine[3] == right and mine[0] == units and right == p - 1
        pairs.append(((mine[0], mine[3]), (units, right)))
    out("  MUTANT N2.6e run_output.txt block S1: %d lanes parsed (%s), each 'right on p-1 of p^(k-1)(p-1)' equal to the recomputation: %s" % (len(s1), sorted(s1), s1_ok))
    e_ok = e_ok and s1_ok
    # ---- f
    ords = (order_of(2, 11), order_of(4, 11), order_of(4, 121), order_of(81, 121))
    f_ok = ords == (10, 5, 55, 5)
    out("  N2.6f ledger row U04-prime-family:0122: ord_11(2), ord_11(4), ord_121(4), ord_121(81) = %s (stated 10, 5, 55, 5)" % (ords,))
    pairs.append(((ords[0],) + ords[1:], (10, 5, 55, 5)))
    flagged, total = altered_flagged(pairs)
    out("  N2.6 altered-number control: %s comparisons repeated with the stated number raised by 1 are all flagged unequal" % fr(flagged, total))
    ctrl = flagged == total
    G("N2.6", "a", a_ok, "12 census Fermat rows (units, mismatches, collisions) equal the file, the register text and the recomputation (MUTANT)")
    G("N2.6", "b", b_ok, "Z/121 has 10 nonzero nilpotents 11..110; none on the primes")
    G("N2.6", "c", c_ok, "H1 110 collisions; H2 injective with inverse 61x; H4 726 pairs, 11 outputs, 715 collisions; reduced periods 2 and 11")
    G("N2.6", "d", d_ok, "repo blocks Z1 (16 rows), Z2 (5 rows), C1 (8 rows) equal the census and the depth recomputed here")
    G("N2.6", "e", e_ok, "CODE_TRACE and item1_checks numbers on trays 484, 65536, 36, 30030, 121, 30031, 60061 and run_output S1 equal the recomputation (MUTANT)")
    G("N2.6", "f", f_ok, "ord_11(2) = 10, ord_11(4) = 5, ord_121(4) = 55, ord_121(81) = 5")
    G("N2.6", "g", ctrl, "altered-number controls all flagged")
    node_end("N2.6", t0)


# =====================================================================================================
def main():
    only = set(sys.argv[1:])
    run = lambda name, fn: fn() if (not only or name in only) else None
    run("N2.1", node21)
    run("N2.2", node22)
    run("N2.3", node23)
    if not only or "N2.4" in only or "N2.5" in only:
        if "E" not in ENV:
            ENV["E"] = build_E()
    run("N2.4", node24)
    run("N2.5", node25)
    run("N2.6", node26)
    out("")
    out("=" * 100)
    out("NODE TABLE (PASS = every gate of the node observed exactly; for N2.1 and N2.2 the predicted failure of the prime-power compute lane)")
    out("=" * 100)
    allok = True
    for node in ("N2.1", "N2.2", "N2.3", "N2.4", "N2.5", "N2.6"):
        gl = RES.get(node, [])
        ok = bool(gl) and all(v for _, v in gl)
        allok = allok and ok
        kind = "CRAM run" if node == "N2.4" else "offline exact-integer batch"
        out("  %s %-4s %s/%s gates  (%s, %s ms)" % (node, "PASS" if ok else "FAIL" if gl else "NOT_RUN", sum(1 for _, v in gl if v), len(gl), kind, NODE_MS.get(node, "-")))
        for name, v in gl:
            if not v:
                out("        failed gate: %s%s" % (node, name))
    out("  preflights passed: %s" % PF)
    out("  total run time %d ms" % ((time.monotonic_ns() - T_START) // 10**6))
    out("  OVERALL: %s" % ("every gate passed" if allok else "at least one gate failed (read the witness lines above)"))
    sys.exit(0 if allok else 1)


main()
