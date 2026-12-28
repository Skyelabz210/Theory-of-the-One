#!/usr/bin/env python3
"""
Stirling S(n,k), prime-power sister variant (scoped exception, 2026-12-13).

Reading note: status words here are not verdicts. Every result stays active.

Acid authorised prime-power sister trays for this challenge version only.
Everything else is unchanged: exact integers, no float, no '/', no truncation,
no lane fusing, no Fermat inversion (unit inverses are public constants by
extended Euclid), big-integer oracle only at the check boundary.

Route FD-PP, lane p, any k:
  v   = v_p(k!) by Legendre's formula  sum_{i>=1} floor(k / p^i)
  d   = p^v,  u = k!/d (a unit mod p),  inv = public inverse of u mod p
  sister tray N = p^(v+1): read D mod N in-tray (ring ops mod N only)
  authenticity: D mod N is divisible by d
  S mod p = ((D mod N) div d) * inv  mod p        (exact division, zero remainder)
"""
import sys, importlib.util, os
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("base", os.path.join(here, "..", "stirling_transport.py"))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)

S6, NMAX = base.S6, base.NMAX

def legendre(k, p):
    v, q = 0, p
    while q <= k:
        v += k // q          # public configuration arithmetic (k, p are public)
        q *= p
    return v

def main():
    out = []; P = out.append
    P("Reading note: status words here are not verdicts. Every result stays active.")
    P("Scope: prime-power sister trays enabled for this challenge version only.")
    S = base.oracle_S(NMAX)
    pairs = [(n, k) for n in range(NMAX + 1) for k in range(n + 1)]
    H = {p: base.route_H(p, NMAX) for p in S6}

    P(f"\n[A] FD carried into every S6 lane through the minimal sister p^(v_p(k!)+1), grid n<=k<=... n<={NMAX}")
    tot_ok = tot = 0
    for p in S6:
        ok = auth = 0
        for n, k in pairs:
            v = legendre(k, p)
            d = p ** v
            f = base.fact(k)
            q, rem = divmod(f, d)                      # public: k! = d*u
            assert rem == 0 and q % p != 0
            inv = base.egcd_inverse(q % p, p)
            N = d * p
            Dn = base.route_FD_D(N, n, k)              # in-tray reading at the sister
            qq, rr = divmod(Dn, d)
            auth += (rr == 0)                          # sister authenticity: d | reading
            s = (qq * inv) % p
            ok += (s == H[p][(n, k)])
        tot += len(pairs); tot_ok += ok
        P(f"  lane {p:>2}: S mod p from FD through p^(v+1) agrees with route H on {ok}/{len(pairs)}; "
          f"authenticity (d | reading) on {auth}/{len(pairs)}")
    P(f"  total {tot_ok}/{tot}")

    P("\n[B] Sister depth needed (Legendre): v_p(k!)+1 per lane")
    P("   k | " + " | ".join(f"lane {p:>2}" for p in S6))
    for k in (2, 5, 10, 13, 20, 30, 40, 50, 60):
        P(f"  {k:>2} | " + " | ".join(f"{p}^{legendre(k,p)+1:<3}".rjust(7) for p in S6))

    P("\n[C] One power less is blind: sister p^v reads 0 for every n; S mod p still varies")
    for p in S6:
        k = max(p, 2)
        while len({S[n][k] % p for n in range(k, NMAX + 1)}) < 2:
            k += 1
        v = legendre(k, p)
        d = p ** v
        reads = {base.route_FD_D(d, n, k) for n in range(k, NMAX + 1)}
        svals = sorted({S[n][k] % p for n in range(k, NMAX + 1)})
        P(f"  lane {p:>2}, k={k}: readings at {p}^{v} over n={k}..{NMAX}: {sorted(reads)};  S mod {p} takes {svals}")

    P("\n[D] Non-minimal sister k!*p (floor_drop_fact): (D mod k!p) div k! == S mod p")
    ok = tot = 0
    for p in S6:
        for n, k in pairs:
            f = base.fact(k)
            Dn = base.route_FD_D(f * p, n, k)
            qq, rr = divmod(Dn, f)
            tot += 1; ok += (rr == 0 and qq == H[p][(n, k)])
    P(f"  agrees with route H (and remainder 0) on {ok}/{tot}")

    P("\n[E] Worked example for the write-up: S(20,7) = %d" % S[20][7])
    n, k = 20, 7
    for p in S6:
        v = legendre(k, p); d = p ** v; N = d * p
        f = base.fact(k); u = f // d; inv = base.egcd_inverse(u % p, p)
        Dn = base.route_FD_D(N, n, k)
        P(f"  lane {p:>2}: v={v}, sister {p}^{v+1}={N}, D mod N={Dn}, /{d}={Dn//d}, u={u}, inv(u mod {p})={inv}"
          f" -> S mod {p} = {(Dn//d*inv)%p}  (oracle {S[n][k]%p})")
    print("\n".join(out))

if __name__ == "__main__":
    main()
