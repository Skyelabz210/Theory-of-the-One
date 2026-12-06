# FL-THETA-2110-CONSUMER: signed adjacent-plane velocity drop

Preselected consumer on the original nonsymmetric three-plane periodic fixture is the signed velocity drop between adjacent planes 0 and 2 at output 2110: S=J0/ρ0−J2/ρ2 with ρ_i=10000·11^e+d_i. This is a local shear read (one grid spacing), not physical shear accuracy against a continuum reference. Fixture, input packet, prime, 676/1034 packed bytes and cap257/395 remain unchanged. No new digits, rounding, prefix rewind or feedback. The entire packed outgoing state still refuses at output 2109.

**Result:** packet fixes S at exactly w=6/144 digits at output 2110, one digit more than the ambiguous constituents' lowest widths. Small profile S=678464 mod 11^6. All eleven next digits occur from same-packet witnesses per profile; the first generator witness c0=1 versus c0=0 changes the unseen digit by 9 mod11 in both profiles. Independently replayed true physical-source trajectory agrees at the certified width (wide modular test only, no source data fed back).

## Complete-fiber proof

Use the preceding archived rank-one theorem for the output-2109 state, which gives its projection of the entire packet error modulo 11^(w+1) as λ b, with b=(1,−2,−1,0) and λ divisible by 11^(w−1). (Thus the reconstructed d2 difference is +λ and J2 difference +λ.) All 2109 densities are units: as confirmed at the center, ρ=(6,10,6) mod11, J=(5,0,6), and those residues cannot change in the packet. The next collision therefore has no scale bump and is a rational map with unit denominators; every output density is again a unit since the output-center densities are (3,5,3) mod11. Unit-denominator rational maps preserve input congruences and have exact first-order expansion with remainder divisible by the square of the perturbation modulus, by A^{-1}−B^{-1}=(B−A)/(AB) and the usual product rule.

For pressure g_i=J_i²/(2ρ_i), differentiate in direction b: δg_i=J_i δJ_i/ρ_i−J_i² δd_i/(2ρ_i²) gives (6,0,6) mod11. The linear streaming terms plus these pressure terms give δ(d0,d1,J0,J1)=(6,10,7,0) mod11. Complete the balanced outputs to δd2=6, δJ2=4. At output 2110 J=(9,0,2) and ρ=(3,5,3) modulo 11. The quotient derivative δu_i=δJ_i/ρ_i−J_iδd_i/ρ_i² is 0 for each of i=0 and i=2. Thus the variation of S is zero mod 11^w over the whole lifted line and higher unknown coordinates cannot matter mod 11^w. The second-order remainder is divisible by 11^(2(w−1)), enough for both w. No fitted local finite-difference assumption is used. Exact c0=0/1 witnesses establish sharpness; broader finite controls check all 11 alternatives.

## Producer

From the actual 2108 input packet form C12 at output 2109 only mod 11^(w−1): since β=1 and density1 has exact valuation 1 by previous verified status, g1=J1²/(2·(ρ1/11)) is determined mod 11^(w−1) by the w known digits. This is exact factor removal, not rounding. g2 uses a unit inverse. Choose the unavailable next digit of C12 to be zero for an arbitrary representative (not an established state). Recover 2109 representative from the five certified compensated reads plus b·C12, advance in the unit chart mod 11^w, and take this velocity drop. Every allowed member yields the same answer. The nominal arbitrary state must not be reused for any uncertified observable.


Run `node replay.cjs` and compare [receipt.json](receipt.json). Based on the [pinned two-step replay](../step-2110-target/README.md). The exact producer runs before the wide controls and never uses them as input.
