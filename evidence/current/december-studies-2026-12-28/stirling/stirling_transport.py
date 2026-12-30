#!/usr/bin/env python3
"""
Stirling S(n,k): exact CRAM transport experiment.

Reading note: status words in this file and its output are not verdicts.
Every result stays active.

Rules held throughout (Acid's architecture):
  * exact integers only; no float, no '/', no rounding, truncation or normalization;
  * every tray is computed on its own; no lane value is ever combined with another
    lane value (no Garner, no CRT inside the path);
  * no prime powers as compute moduli; no Fermat inversion (public inverses are
    fixed constants precomputed once by extended Euclid, or star-anchor -eps*c);
  * the big-integer oracle is used ONLY at the check boundary, never inside a route.

Routes (each runs inside one tray modulus m, ring operations only):
  H   : h_r(1..k) by its recurrence h_r(k) = k*h_{r-1}(k) + h_r(k-1)
  HP  : coefficient of x^r in prod_{j<=k} (1 - j x)^{-1} (Cauchy product, factor by factor)
  FD  : D(n,k) = sum_j (-1)^(k-j) C(k,j) j^n, then * public inverse of k! when gcd(k!, m) = 1
Independent oracles (boundary only):
  ORACLE_S   : big-integer S(n,k)
  ORACLE_SET : literal count of set partitions of {1..n} into k blocks (n <= 10)
  ORACLE_SEL : literal sum over weakly ordered selections of products (n - k <= 8, k <= 8)
"""
import itertools, sys

S6 = (2, 3, 5, 7, 11, 13)
M = 30030                      # primary period; also read as its own sister tray
STAR_P = M + 1                 # 30031 = 59 * 509  (coprime composite, CLASS-R)
STAR_M = M - 1                 # 30029 (prime)
NMAX = 60

def is_prime_power_gt_prime(a):
    """True when a = p^e with e >= 2 (the moduli Acid keeps out of the compute path)."""
    p = 2
    x = a
    while p * p <= x:
        if x % p == 0:
            e = 0
            while x % p == 0:
                x //= p          # boundary/config arithmetic on a public modulus only
                e += 1
            return x == 1 and e >= 2
        p += 1
    return False

def egcd_inverse(a, m):
    """Public constant: inverse of a mod m by extended Euclid, computed once per (a, m)."""
    r0, r1, s0, s1 = a % m, m, 1, 0
    while r1:
        q, rr = divmod(r0, r1)
        r0, r1, s0, s1 = r1, rr, s1, s0 - q * s1
    if r0 != 1:
        return None
    return s0 % m

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

# ---------------------------------------------------------------- routes (in-tray)
def route_H(m, nmax):
    """table[n][k] = S(n,k) mod m via h_{n-k}(1..k), ring ops mod m only."""
    # h[r][k]
    h = [[0] * (nmax + 1) for _ in range(nmax + 1)]
    for k in range(nmax + 1):
        h[0][k] = 1 % m
    for r in range(1, nmax + 1):
        h[r][0] = 0
        for k in range(1, nmax + 1):
            h[r][k] = (k * h[r - 1][k] + h[r][k - 1]) % m
    return {(n, k): h[n - k][k] for n in range(nmax + 1) for k in range(n + 1)}

def route_HP(m, nmax):
    """Coefficients of prod_{j=1..k} (1 - j x)^{-1}, built factor by factor in-tray."""
    out = {}
    poly = [1 % m] + [0] * nmax            # k = 0: the constant series 1
    for n in range(nmax + 1):
        out[(n, 0)] = poly[n]
    for k in range(1, nmax + 1):
        new = [0] * (nmax + 1)
        for r in range(nmax + 1):
            acc = 0
            jp = 1 % m                      # k^i mod m
            for i in range(r + 1):
                acc = (acc + jp * poly[r - i]) % m
                jp = (jp * k) % m
            new[r] = acc
        poly = new
        for n in range(k, nmax + 1):
            out[(n, k)] = poly[n - k]
    return out

def binom_row_mod(k, m):
    row = [1 % m]
    for _ in range(k):
        row = [1 % m] + [(row[i] + row[i + 1]) % m for i in range(len(row) - 1)] + [1 % m]
    return row

def route_FD_D(m, n, k):
    """D(n,k) mod m, in-tray. Sign (-1) is the ring element m-1."""
    row = binom_row_mod(k, m)
    acc = 0
    for j in range(k + 1):
        term = (row[j] * pow(j, n, m)) % m if not (j == 0 and n == 0) else row[j] % m
        if (k - j) % 2:
            term = (m - term) % m
        acc = (acc + term) % m
    return acc

def fact(k):
    f = 1
    for i in range(2, k + 1):
        f *= i
    return f

# ---------------------------------------------------------------- oracles (boundary only)
def oracle_S(nmax):
    S = [[0] * (nmax + 2) for _ in range(nmax + 2)]
    S[0][0] = 1
    for n in range(nmax):
        for k in range(n + 2):
            S[n + 1][k + 1] = (k + 1) * S[n][k + 1] + S[n][k]
    return S

def oracle_set_partitions(n):
    """Count set partitions of {1..n} by number of blocks: place each element in an
    existing block or a new one (enumerates every partition once as a list of blocks)."""
    counts = [0] * (n + 1)
    def rec(i, blocks):
        if i > n:
            counts[len(blocks)] += 1
            return
        for b in blocks:
            b.append(i); rec(i + 1, blocks); b.pop()
        blocks.append([i]); rec(i + 1, blocks); blocks.pop()
    rec(1, [])
    return counts

def oracle_selection_sum(r, k):
    tot = 0
    for sel in itertools.combinations_with_replacement(range(1, k + 1), r):
        p = 1
        for x in sel:
            p *= x
        tot += p
    return tot

# ---------------------------------------------------------------- experiment
def main():
    out = []
    P = out.append
    P("Reading note: status words here are not verdicts. Every result stays active.")
    P(f"Grid: 0 <= k <= n <= {NMAX}  ({(NMAX+1)*(NMAX+2)//2} pairs)")
    trays = list(S6) + [M, STAR_P, STAR_M]
    for t in trays:
        assert not is_prime_power_gt_prime(t), t
    P(f"Trays: S6 lanes {S6}; shell tray M={M}; star sisters {STAR_P}=59*509, {STAR_M} (prime). "
      "No tray is a prime power.")
    S = oracle_S(NMAX)
    pairs = [(n, k) for n in range(NMAX + 1) for k in range(n + 1)]

    # --- 0. classical oracles agree with each other (boundary)
    P("\n[0] Classical oracles (big integers, boundary only)")
    bad = 0
    for n in range(0, 11):
        c = oracle_set_partitions(n)
        for k in range(n + 1):
            bad += (c[k] != S[n][k])
    P(f"  set-partition count == S(n,k) for n<=10: mismatches = {bad}")
    bad = 0; cnt = 0
    for k in range(0, 9):
        for r in range(0, 9):
            cnt += 1
            bad += (oracle_selection_sum(r, k) != S[r + k][k])
    P(f"  literal selection sum == S(r+k,k) for r,k<=8: {cnt} cases, mismatches = {bad}")
    bad = 0
    for n, k in pairs:
        Dn = sum((-1) ** (k - j) * c * j ** n for j, c in enumerate(binom_row_mod(k, 10 ** 200)))
        bad += (Dn != fact(k) * S[n][k])
    P(f"  k!*S(n,k) == sum_j (-1)^(k-j) C(k,j) j^n over the grid: mismatches = {bad}")
    P(f"  sample: S(10,4)={S[10][4]}, S(20,7)={S[20][7]}, S(60,30) has {len(str(S[60][30]))} digits")

    # --- 1. route H / HP per tray, compared with the oracle per tray
    P("\n[1] Route H and route HP, each tray on its own (ring ops only, no division)")
    H = {}; HP = {}
    for t in trays:
        H[t] = route_H(t, NMAX)
        HP[t] = route_HP(t, NMAX)
        mH = sum(H[t][q] != S[q[0]][q[1]] % t for q in pairs)
        mHP = sum(HP[t][q] != H[t][q] for q in pairs)
        P(f"  tray {t:>5}: H vs oracle mismatches = {mH:>3}; HP vs H mismatches = {mHP:>3}  ({len(pairs)} pairs)")

    # --- 2. route FD per tray
    P("\n[2] Route FD per tray: D in-tray, then public inverse of k! where gcd(k!, tray) = 1")
    fd_summary = {}
    for t in trays:
        unit = agree = zero_shared = nonzero_shared = 0
        inv_cache = {}
        for n, k in pairs:
            Dt = route_FD_D(t, n, k)
            f = fact(k) % t
            if gcd(f, t) == 1:
                if k not in inv_cache:
                    inv_cache[k] = egcd_inverse(f, t)
                unit += 1
                s_fd = (Dt * inv_cache[k]) % t
                agree += (s_fd == H[t][(n, k)])
            else:
                if Dt == 0:
                    zero_shared += 1
                else:
                    nonzero_shared += 1
        fd_summary[t] = (unit, agree, zero_shared, nonzero_shared)
        P(f"  tray {t:>5}: unit pairs {unit:>4}, FD==H on {agree:>4}; "
          f"shared-factor pairs {zero_shared+nonzero_shared:>4} with D==0 on {zero_shared:>4} (D!=0 on {nonzero_shared})")
    # what FD still says in a shared lane: nothing about S mod p
    P("  Shared-lane witness (lane 2, k=2): D(n,2) mod 2 and S(n,2) mod 2 for n=2..7:")
    P("    " + ", ".join(f"n={n}: D%2={route_FD_D(2,n,2)} S%2={S[n][2]%2}" for n in range(2, 8)))

    # --- 3. authenticity of the shell tray against the six lanes (reduction only)
    P("\n[3] Shell tray M=30030 read by route H; each lane checks it by reduction (s = r mod p)")
    bad = sum(H[M][q] % p != H[p][q] for q in pairs for p in S6)
    P(f"  pairs x lanes checked = {len(pairs)*6}, disagreements = {bad}  (no lanes were combined)")

    # --- 4. K-elimination: winding of S over M from adjacent-modulus evidence
    P("\n[4] Winding K = floor(S/M) from adjacent readings (StarLift), source window not required for the class")
    classP = classM = 0; exactP = exactP_ok = 0; cross_ok = cross_n = 0
    inv_cacheM = {}
    for n, k in pairs:
        r = H[M][(n, k)]
        sP = H[STAR_P][(n, k)]
        sM = H[STAR_M][(n, k)]
        KP = (r - sP) % STAR_P              # at M+1 read (r - s)
        KM = (sM - r) % STAR_M              # at M-1 read (s - r)
        K_oracle = S[n][k] // M             # boundary oracle only
        classP += (KP == K_oracle % STAR_P)
        classM += (KM == K_oracle % STAR_M)
        if S[n][k] < M * STAR_P:
            exactP += 1
            exactP_ok += (KP == K_oracle)
        # cross-representation: shell from H, sister 30029 from FD (k! is a unit mod the prime 30029)
        f = fact(k) % STAR_M
        if k not in inv_cacheM:
            inv_cacheM[k] = egcd_inverse(f, STAR_M)
        sM_fd = (route_FD_D(STAR_M, n, k) * inv_cacheM[k]) % STAR_M
        cross_n += 1
        cross_ok += (((sM_fd - r) % STAR_M) == KM)
    P(f"  K mod 30031 from (r - s+): correct class on {classP}/{len(pairs)} pairs")
    P(f"  K mod 30029 from (s- - r): correct class on {classM}/{len(pairs)} pairs")
    P(f"  integer K inside the window S < M(M+1): {exactP_ok}/{exactP} exact")
    P(f"  cross-route class (shell by H, sister 30029 by FD): agrees with H-only on {cross_ok}/{cross_n}")
    big = [(n, k) for n, k in pairs if S[n][k] >= M * STAR_P]
    P(f"  pairs outside the single-anchor window: {len(big)} (classes above stay correct; integer K needs more evidence)")
    # boundary readout (declared): integer K from both star classes, window K < 30031*30029
    R = STAR_P * STAR_M
    wP = STAR_M * egcd_inverse(STAR_M, STAR_P)          # public weights, computed once
    wM = STAR_P * egcd_inverse(STAR_P, STAR_M)
    inwin = okwin = 0
    for n, k in pairs:
        r = H[M][(n, k)]
        KP = (r - H[STAR_P][(n, k)]) % STAR_P
        KM = (H[STAR_M][(n, k)] - r) % STAR_M
        if S[n][k] < M * R:
            inwin += 1
            K_boundary = (KP * wP + KM * wM) % R        # typed boundary output, not in the path
            okwin += (K_boundary == S[n][k] // M)
    P(f"  BOUNDARY readout (direct weighted CRT of the two winding classes, declared boundary):")
    P(f"    window S < M*30031*30029: {okwin}/{inwin} exact integer windings")

    # --- 5. the k! quotient through star anchors A = c*k! + eps (public inverse -eps*c)
    P("\n[5] The 1/k! quotient: S mod A from D mod A at star anchors A = c*k! + eps (no runtime inverse)")
    rows = []
    okc = tot = exact_in = exact_ok = 0
    for k in range(2, 13):
        A = None
        for c in range(1, 50):
            for eps in (1, -1):
                cand = c * fact(k) + eps
                if cand > 1 and not is_prime_power_gt_prime(cand):
                    A, cc, ee = cand, c, eps
                    break
            if A:
                break
        pub = (-ee * cc) % A
        rows.append(f"k={k:>2}: A={A} = {cc}*{k}!{'+' if ee>0 else '-'}1, public inverse of k! = {pub}")
        for n in range(k, NMAX + 1):
            s = (route_FD_D(A, n, k) * pub) % A
            tot += 1
            okc += (s == S[n][k] % A)
            if S[n][k] < A:
                exact_in += 1
                exact_ok += (s == S[n][k])
    for rrow in rows:
        P("  " + rrow)
    P(f"  S mod A from D mod A: correct on {okc}/{tot}; S itself recovered inside S < A: {exact_ok}/{exact_in}")
    P("  Prime-power anchors skipped by the rule: 4!+1=25=5^2, 5!+1=121=11^2, 7!+1=5041=71^2 (Brocard pairs).")

    # --- 6. footprint summary
    P("\n[6] Lane footprint of the two representations in S6")
    for p in S6:
        ks = [k for k in range(NMAX + 1) if gcd(fact(k), p) == 1]
        P(f"  lane {p:>2}: H carries S mod p for every k; FD carries it only for k < {p} (k in 0..{max(ks)})")
    print("\n".join(out))

if __name__ == "__main__":
    main()
