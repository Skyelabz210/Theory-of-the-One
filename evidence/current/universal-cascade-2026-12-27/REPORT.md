# Universal Cascade Series: check and closures (27 Dec 2026)

Corrected paper: `paper/universal_cascade_corrected.md` (his headings 1 to 12 kept, corrections folded in, sections 13 to 17 added).
Scripts: `scripts/` (integers and fractions only; the analytic enclosures use integer-endpoint intervals widened outward).
Outputs: `outputs/*.json`. Lean: `lean/UniversalCascade.lean` (core Lean 4) and `lean/general/` (Mathlib 3bdc7047), both built under Lean 4.27.0-rc1; receipts in `lean/receipts/`.

## Claims that hold as printed (recomputed)
Prop 1; Thm 5; Cor 5.1 (now j <= 20); Thm 6 with Tables 1 to 3 (all 42 Table 3 entries; j <= 60 at 13 values of s);
Thm 7 (s = -3..30 at d = 12) and the s = 17 rows; Cor 7.1; Cor 7.2; Thm 8; the u(s') link and u2(9) = -12;
Thm 9 (n < 30, s = 11 and 15); Thm 10 (mod 16 law, -12 <= s < 30, j <= 60); Cor 10.1 for n <= 34;
Thm 11 (bound is the minimal period at 8 pairs); Thm 12 and the step-2 law; Prop 13 ratios;
Prop 14 numerics; section 8 items 1 to 6 as data (k4(19), k5(23) factorizations; u25(0) even; 40 and 63 at s = 15).

## Corrections
| Where | Kind | Correction |
|---|---|---|
| Abstract | wrong | A = theta^2 has weight 1, not 0 |
| Abstract | wrong | the inverses L_s^-1 do not commute (s = 9, 11, d = 12); the transfer group T_sigma does |
| Remark, sec 3 | off by one | u_j(s) is integral for all s in (1/2)Z, not only integer s; fails off it (u2(1/3) = 68/3, u3(1/4) = 1611/2) |
| Sec 5 and item 8.7 | off by one | gcd(R3..R8) = 12288 reproduced, but gcd(R3..R9) = 6144 = e1: one more residual removes the factor 2. Thm 9a: gcd R = e1 * gcd of tail u_j; tail gcd is odd for s <= 7940 (proved) and 1 for s = 5..40 (j <= 120) |
| Item 8.1 | built on | law holds at s = 1 mod 4; at s = 3 mod 4 it is (-1)^(d+1) 2^(s-7) (3^(s-1) - 1); even s laws found too; all 57 lines s = 5..61 |
| Prop 14 | [H] to [P] | proved; qA'/A = 1/(2 pi) at e^-pi enclosed to 10^-66 |
| Sec 9 first bullet | not checkable | the first report's step list is not in the text; the exact parity law replaces the count |

## Open problems (section 11) and section 10 items
1. Prop 14: proved (singularity transfer + E2 at tau = i); constant to 66 digits.
2. Extraction law: proved for every s (theta-group structure theorem); tail vanishes for all n > d; characterization: tail vanishes iff the target is a theta-group cusp form.
3. Odd steps: every odd step is 1 mod 8; exact rule rho(t) = t / psi(rho(t^8)) mod 2; S listed to 2000 (117 steps). Also u_n(0) = 0 mod 4 unless n = 1 mod 4, and = 0 mod 8 for even n.
4. Mod p: Lucas-type factorization sum u_j(s) t^j = rho(t) prod alpha(t^(p^k))^(s_k) mod p, proved, 0 mismatches (p <= 13, -30 <= s < 60, j <= 40).
5. s = 19..25 at 600 coefficients: all seven exact through q^599.
6. Lean: core instances of Thms 5 to 9 compile first try (native_decide; a one-digit mutant is refused). General forms over formal power series compile with no sorry: Toeplitz group law, L = T(A) R, det R = 1, det L = (const A)^d, unique solution for every d, q-level binomial core of Thm 6, defect split. Four proof-script fixes, all off by one; no statement changed. Not in Lean: the PowerSeries.subst forms (all-order t-expansion uniqueness, L^-1 entry formula for general s, Thm 6 for negative s).
Section 10: Eisenstein part in closed form for every s >= 3 (s = 3..61 checked); d = floor((s-1)/4) suffices for every s (proved, = ceil(s/4) - 1 in general weight); even s closed.
Gate (b): no definition of it in Theory-of-the-One main 9adefc0 or claude/focused-maxwell-me2fw6 795b5c9 (grep of .md/.tex/.lean/.py/.json for "gate (b)", "gate b", gate near bridge), in .agents/skills/cram-mock-theta-bridge, in foundations/profinite_bridge/2026-11-20, or in indexed sessions. Stated from the bridge record (my formulation) and closed: (b1) integral cascade at s in (1/2)Z, f's s = 1/2 line; (b2) CRAM residue-native run, 17 trays, controls pass (T03f 6390/6390), 3,960 of 3,960 coefficient reads, 360 boundary reads, 1,800 degree-class reads, 402 packets, 15 root evaluations, all exact (scripts/gate_b.py); (b3) modular s = 9 line stops at (24416, -256) then zeros; f's line never stops (Theorem 19, via the nonzero shadow / Bringmann-Ono).
