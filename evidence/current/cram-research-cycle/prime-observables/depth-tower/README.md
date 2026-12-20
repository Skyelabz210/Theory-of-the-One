# All finite widths of the reflected prime-11 clock

On the archived balanced reflected launch, after a certified entry with public exponent e >= m, the authenticated normalized phase H=(b_e-x)/(11j) modulo 11^m determines exactly when the paired side pole has depth at least m+1. The return clock is one cycle of length 11^m. On this reflected path a return is three physical input steps. This is not a fixed-capacity advance of the full collision state.

## Classical proof

For the named real launch d=(2x,-x,-x), J=(0,j,-j), x=1, j=0, set S=x+j and A=x-j. The unscaled update gives S_next=A and A_next=j²/(10000-x). The box |S|,|A|<=1 implies |x|,|j|<=1 and is invariant; side densities are at least 9999 and the center density at least 9998. Thus the reflected physical trajectory is admitted, not merely a formal rational map. The existing reflected return law proves successive returns three steps apart with a positive bump, so e eventually reaches any specified m. A finite exact modular prefix can authenticate that width's entry; this does not provide a uniform raw-register bound.

Put p=11 and φ(u)=(u²-u-1)/(u²-u+1). The three homogeneous substeps follow 0 → -1 → 1/3 → 0 modulo p with unit denominators. At a pole write u=x/j, v=b_e/j, v-u=pH, and A=(u-1)(v-u). At e>=m, substituting u=v-pH shows the difference from the homogeneous A=(-1-pH)pH is exactly vpH, which vanishes modulo p^(m+1). The positive bump makes the new e at least m+1, so the following two unit steps and the next v may be replaced at that same modulus. Therefore the exact projected return is F(H)=-φ³(-pH)/p modulo p^m. This argument uses the prior reflected return and unit-momentum law, not a universal chart for arbitrary data. Entry must still be read from authentic R mod p^(m+1) and unit j mod p^m (or an authentic combined reading of H). At m=1 the input-5 exceptional prefix is itself a qualifying hit.

Writing φ³=N/D gives ascending coefficients

    N = (-11,-4,14,-32,47,-40,18,-4,1)
    D = (7,-4,26,-56,61,-48,30,-12,3).

After substitution the numerator of F is integrally divisible by p and the denominator reduces to a constant unit. Work in the localization of Z_p[H] by polynomials with constant nonzero reduction mod p; these rational maps compose, and congruences here are coefficientwise after clearing unit denominators. One obtains F = H+8+p(4-H²) mod p². Summing 4-(H+8i)² for i=0,...,10 gives zero mod p, so F^p = H+8p mod p².

Inductively let G=F^(p^k)=id+p^k A with A=8 mod p, k>=1. Rational Taylor expansion in the same localization gives, for fixed j,
    G^j = id+j p^k A+binom(j,2)p^(2k) A'A mod p^(3k).
This follows by substituting the previous increment into A and retaining the terms of order below p^(3k); the denominators stay units. For j=p, the quadratic term vanishes mod p^(k+2) because p divides binom(p,2) and 2k+1>=k+2. The remainder vanishes since 3k>=k+2. Consequently F^(p^(k+1)) = id+8 p^(k+1) mod p^(k+2). At the preceding level F is already transitive, while each return to a fixed lower phase translates its next digit by 8. Starting with F=H+8 mod p proves a single cycle at every width. This proves spacing, not a width-independent entry phase.

| Target pole depth at least | Entry input / exponent / H | First qualifying input | Exact spacing |
|---:|:---|---:|---:|
| 5 | 14 / 4 / 5447 | 21,521 | 43,923 |
| 6 | 17 / 5 / 107942 | 416,828 | 483,153 |

`node replay.cjs` builds the composed numerator and denominator, cross-checks direct three-step substitution, enumerates complete modular orbits at widths 1–5, and compares to a separate four-coordinate exact prefix through input 200 without feeding its later readings into the clock. It checks the exceptional prefixes and the authenticated entries. No full-state replay to the late hits, no Lean build, no continuum or indefinite full-state capacity claim.
