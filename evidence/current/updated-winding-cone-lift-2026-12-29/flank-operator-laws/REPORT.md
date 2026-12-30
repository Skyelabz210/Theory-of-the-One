# Flank operator laws: two reports checked, corrected and formalized

29 December 2026 · intake and audit of two pasted reports from other agents · Claude, using the cram-lens-harvest route

## Results first

- **Report 1** ("Profinite Lorentzian Operator Algebra"). The algebra under its three patches holds once the small errors in the table below are corrected, and every corrected statement is an exact theorem; its physical readings are kept as its readings. Its stress-test script fails as written on the gravity test (the box is not reduced mod V); the corrected copy passes all three tests. Of its two Lean directives, the first is true and is reproved in core Lean; the second (`arrow_inter_flank_shear`) is false for c ≥ 2, and is replaced by its exact form (it holds exactly when c = 1) and by the statement true for every c (base B = cM).
- **Report 2** (the exact-arithmetic pass on Tests 1 to 6). Correct apart from one sign (the upper-flank congruence is M(L + cI) ≡ ML − I, not ML + I) and one statement about where L₊ − I/V turns indefinite. Its two lost Test 4 formulas are restored. Its script passes as given.
- **Formalization.** `FlankSpacetime.lean`: 38 theorems in core Lean 4.27.0-rc1 with no Mathlib, pinned like his `formal/universal`. His own `check_proofs.py`, run on a copy of `formal/universal` with the module added, passes: 619 declarations, axioms only `propext`, `Classical.choice`, `Quot.sound`.
- **Exact checks.** `verify_patches.py` (26 preregistered claims, two seeds) and `extra_checks.py` (8 claims): KILL 0 on every run.
- **Two findings beyond the corrections (Claude's).** On the Safe Basis torus the exponent of the distance law is the number of lanes still longer than the box, minus one, so "inverse square" is the one radius with three open lanes (r = 2: lanes 7, 11, 13). And his record's "mass 3/4" is exactly the Schrödinger effective mass of the Pythagorean coin walk, whose band near θ = 0 is ω₀ + (2/3)θ² − (19/54)θ⁴ + … .

In order: `verify_patches.py` at seeds 3081855710 and 2644483625, `extra_checks.py`, report 1's script as given, its corrected copy, report 2's script as given, and his `check_proofs.py` with the module added.
```
KILL conditions hit: 0 []   (5456 ms)
KILL conditions hit: 0 []   (5131 ms)
KILL conditions hit: 0 []   (1239 ms)
$ python3 -I next_phase_stress_tests.py   (exit 1; sha256 of the script eeb3a69e58a6dad3)
AssertionError: Gravity Patch 2 Failed
$ python3 -I next_phase_stress_tests_corrected.py   (exit 0)
$ python3 -I verify_replacement.py   (exit 0; sha256 of the script 1eddfcbe19fefa45)
ALL PREREGISTERED CHECKS PASSED; KILL CONDITIONS HIT: 0
  "status": "PASS",
  "theorem_declarations": 619,
    "FlankSpacetime": 38,
```

### The corrections at a glance

| # | Where | As written | Corrected | Checks |
|---|---|---|---|---|
| 1 | R1 §1, the light-cone | the shell M "is the invariant interval g² − K²" | the interval is uv = g² − K², the product of the two flank reads u = g + K, v = g − K | C1; `interval` |
| 2 | R1 patch A | the inverse square is "the count of open boundary edges 2d(2r+1)^(d−1)" | E(r) = 2d_u(2r+1)^(d_u−1)·∏_{p ≤ 2r+1} p, with d_u the lanes longer than the box; the printed count holds only at r = 0 on the Safe Basis | A4, X3, X4 |
| 3 | R1 patch A | "Euler characteristic defect" | the zero-mode obstruction of the Fredholm alternative: ker L = the constants, b₀ = 1 | A3, X3 |
| 4 | R1 patch A | λ = 1/V "the uniform background charge" for "the Bianchi identity" | two constants: the background density 1/V (makes δ₀ − 1/V solvable) and a screening λ (makes L₋ − λ invertible, mean φ = −1/(Vλ)) | A3, S5 |
| 5 | R1 patch B, §4 | the test's sum Σ_w C(2k, k + d + wN) | the sign (−1)^(d+wN) is needed; the text has it, the code drops it and passes only because N, d are even | Q1 |
| 6 | R1 patch B | (U + U⁻¹)^k = (U^M + U^−M)^k as "the Schrödinger equation" | holds on flank fields (Z/(M − 1), Z/(M + 1)), and only for c = 1 | Q2, Q4; `wave_law_flank_fields` |
| 7 | R1 patch C | q_ij(M) in J_ij = (M² − 1)q_ij(M)/(n!M^(n−1)) | q_ij are polynomials with rational coefficients, degree ≤ n − 3 (n = 4: q = ±1/6 or 0) | E2 |
| 8 | R1 patch C | the n = 4 threshold "is the exact dimension of the circulation space" | the threshold is the first n with a complement-invariant circulation: d_n = 0, 0, 1 at n = 2, 3, 4 | E3; Lean §9 |
| 9 | R1 patch C | "the flanks see M ≡ ±1/c, so the current vanishes on the flanks" | it vanishes on the base's own flanks M ∓ 1 when n! is prime to them; on the upper flank of cM with c ≥ 2, M² − 1 ≢ 0 (on the lower, unless c = M) | E4, X2 |
| 10 | R1 deep pattern 2 | λ = 1/V "sits strictly in the spectral gap" | true on the Safe Basis torus and on every square torus; on a single ring only for V ≤ 39 | X5, X6, S2, S3 |
| 11 | R1 deep pattern 3 | "exactly matching the Proca mass gap" | a Dirac-type walk: cos ω = (4/5) cos θ; its Schrödinger effective mass is exactly 3/4 | Q3, X7; Lean §8 |
| 12 | R1 deep pattern 3 | the product ring Z/(c²M² − 1) | one tray exactly when cM is even | F2; Lean §11 |
| 13 | R1 deep pattern 4 | "entropy production is exactly" log₂ of the fiber size | log₂ n is his shadow entropy of the dropped carry, a different exact quantity from the current | E5 |
| 14 | R1 §4 script | `B = set(range(-r, r + 1))` | B = {x mod V}: as written the flux is 48/37, not 30/37 | A1; corrected script |
| 15 | R1 §5 Lean | `arrow_inter_flank_shear` for all c | holds exactly when c = 1; the form true for every c uses B = cM | F4, X2; Lean §2 |
| 16 | R2 Test 3 | L₊ − I/V "crosses μ₁ at V ≥ 40 (becoming indefinite)" | indefinite for every V; its negative index rises 1 → 3 at V = 40, → 5 at 158, → 7 at 356 | S2, X5 |
| 17 | R2 Test 5 | M(L ∓ cI) ≡ ML ∓ I (mod cM ∓ 1) | ≡ ML − I on both flanks | F3; Lean §10 |
| 18 | R2 Test 4 | two formulas lost in the paste | (L₋ − λ)ψ = L₋G: every nonzero mode of ψ is G's mode times μ/(μ + λ) | S5 |

## Readings I used (mine; say if any is wrong)

1. The flanks of a shell multiple cM are the trays cM − 1 (lower) and cM + 1 (upper). Flank fields are the fields F(X mod (M − 1)) + H(X mod (M + 1)), with c = 1.
2. Report 1's "lanewise Laplacian" is L f(x) = Σ_p [f(x + e_p) + f(x − e_p) − 2f(x)] on the Safe Basis torus Z/2 × Z/3 × Z/5 × Z/7 × Z/11 × Z/13. This uses unit weights w_p = 1 (the report leaves w_p free; the Fredholm and Gauss statements carry over to any positive weights by the same proofs, and the edge count does not depend on them). Sites are residue tuples. A box is an L∞ box: every lane within cyclic distance r of the centre.
3. L₋ is the negative semidefinite ring Laplacian (neighbour sum − 2I) and L₊ = −L₋, as in report 2.
4. Report 2's Test 4 formulas did not survive the paste. I restored them from the surviving text and from the identity its own script checks.
5. Labels. F1 to S5 are the checks of `verify_patches.py`, and X1 to X8 those of `extra_checks.py`; each has its preregistered claim and short proof in the script. "Record node S1" and the like are open nodes of his OP2 winding record: S1 the distance law at points, S4 the error bound of the coin walk's Schrödinger limit. They are not the same as check S1.
6. The carry chain is Holte's: n numbers are added digit by digit in base b, and the state is the carry, 0 to n − 1.

## Rules that bind this (his words, compact)

- **A1.** "Exact integers/rationals only": every check is in `int` or `Fraction`, and the two statements about sines are decided by rational enclosures of sin and π.
- **A2.** No "Garner, mixed radix, or any system or construct that may introduce synthetic emission into residue space". Every inverse here is a multiplier read off by inspection (Mc = cM = (cM − 1) + 1), or extended Euclid. The Safe Basis sites are residue tuples, never combined into one index.
- **K is derived, never carried.** The reads compute K from one flank reading with one subtraction (`lower_flank_read`, `upper_flank_read`).
- **The Safe Basis {2, 3, 5, 7, 11, 13} stays unbroken.** The gravity statements are checked on the full 30030-site torus. The shell 210 appears only as an other shell, where the exact potential is small enough to solve.
- **Test to find out why, not to close doors.** Each "as written" failure below is followed by what it showed and by the corrected statement.
- **Plain words.** The reports' readings (Lorentzian, Bianchi, Archimedean place, Schrödinger) stay theirs, with the exact statement under each.

## Report 1: "Profinite Lorentzian Operator Algebra", corrected and formalized

### 1. The Axiomatic Reset: Profinite Lorentzian Operator Algebra

**Definition 1.1 (the cylinder).** Every integer X is X = g + MK, with g = X mod M (the reading) and K = ⌊X/M⌋ (the winding, derived at the read). The pair (g, K) runs over Z/M × Z: report 1's cylinder Z × Z/M. The report's reading, that the phase is space and the winding K is "Archimedean time", stays the report's.

**The Metric.**

*Theorem 1.2 (the Descartes form).* On n + 2 curvatures, Q_n(k) = (Σk)² − nΣk² has signature (1, n + 1). For n = 2 (four circles in the plane), every Apollonian quadruple is a null vector, and each Apollonian reflection k_i ↦ 2Σ_{j≠i} k_j − k_i preserves Q₂.

*Proof.* Q_n = J − nI with J the all-ones matrix: eigenvalue (n + 2) − n = 2 on the all-ones vector, −n on its (n + 1)-dimensional complement. The reflection gives the other root of Q₂ = 0 read as a quadratic in k_i.

*Lean:* `descartes_reflection`, `descartes_root_null` (n = 2). *Check C2:*
```
signature (1, n + 1) with eigenvectors 1 (eigenvalue 2) and e_0 - e_1 (eigenvalue -n), n = 1..12: 12 of 12
2000 Apollonian quadruples from (-1, 2, 2, 3): Q_2 = 0 on 2000; mutant reflection keeps Q_2 = 0 on 429 (it is an involution, so walks whose mutant steps cancel return to a null vector)
```
*Grade:* PROVED; AUDITED. *Kept as report 1's reading:* "the Safe Basis curvatures are the discrete coordinates". The report gives no map from Safe Basis readings to curvatures; that map is open node DS-1. *Mirror (RECALL):* the Lorentzian signature of the Descartes form is classical (Lagarias, Mallows and Wilks, "Beyond the Descartes circle theorem", 2002). What is new here is report 1's reading that ties it to the Safe Basis.

**The Light-Cone (corrected).** As written, the shell M "is the invariant interval g² − K²".

*Theorem 1.3 (the flank reads are null coordinates).* Let X = g + MK with 0 ≤ K ≤ g and g + K ≤ M − 2 (the window). Then u = X mod (M − 1) = g + K and v = X mod (M + 1) = g − K. So the interval is uv = g² − K², and the two flank readings alone give g = (u + v)/2 and K = (u − v)/2.

*Proof.* X = (g + K) + K(M − 1) = (g − K) + K(M + 1), with 0 ≤ g + K ≤ M − 2 and 0 ≤ g − K ≤ M − 2.

*Lean:* `null_coordinates`, `interval`, `midpoint`. *Check C1* (every window point of every shell 3..60 of both parities, 20000 points at 30030, and the two blind sets computed as sets):
```
window points of every shell 3..60: 18444; u = g + K, v = g - K, uv = g^2 - K^2, g = (u+v)/2, K = (u-v)/2 on 18444; M = 30030: 20000 of 20000
outside the window: u misses exactly on {g + K >= M - 1}: True; v misses exactly on {g < K}: True; mutant 'interval = M' true on 38 of 18444
```
*Corrected:* the flanks carry the two null coordinates, and the interval is their product g² − K². The shell M is not the interval: the mutant "interval = M" holds on only 38 of 18444 points, where the values happen to coincide. *Grade:* PROVED; AUDITED.

*Theorem 1.4 (the flank inverses and reads; report 1's `flank_lorentzian_signature`).* For all integers c and M: M·c ≡ 1 (mod cM − 1) and M·(−c) ≡ 1 (mod cM + 1). For X = g + MK: K ≡ c(s − g) (mod cM − 1) with s = X mod (cM − 1), and K ≡ c(g − s) (mod cM + 1) with s = X mod (cM + 1).

*Proof.* cM = (cM − 1) + 1 and −cM = −(cM + 1) + 1. Then c(s − g) ≡ c·MK ≡ K on the lower flank, and the same on the upper.

*Lean:* `lower_flank_inverse`, `upper_flank_inverse`, `lower_flank_read`, `upper_flank_read`, for every c and M, with no hypotheses. *Check F1:*
```
4876 flank cases (M = 2..200 with c = 1..12; M = 30030 with c = 1..50): M c = 1 on cM - 1 and M (-c) = 1 on cM + 1 off on 0
```
*Exact content of "the flank duality is the Lorentzian signature" (Claude's reading; deep pattern 1 below):* the two reads carry the multipliers +c and −c because they run along the two null directions u and v of the form uv = g² − K², which has signature (1, 1).

### 2. The Three Algebraic Patches

#### Patch A: Gravity as the Discrete Fredholm Alternative (T1, N4, N15)

**Definition A.1.** On the Safe Basis torus T (V = 30030 sites), L f(x) = Σ_p [f(x + e_p) + f(x − e_p) − 2f(x)]. This is report 1's lanewise Laplacian with w_p = 1, in the negative semidefinite sign; on lane 2 the steps +1 and −1 are two parallel edges, matching the coefficient 2 in 2 − U^(e₂) − U^(−e₂). For a set B of sites, the outward flux of f is Σ_{x ∈ B, y ∉ B, y ~ x} (f(y) − f(x)), and E(B) is the number of such boundary edges.

**Theorem A.2 (the Fredholm alternative; replaces "Euler characteristic defect").** 1ᵀL = 0, so Lφ = δ₀ has no solution. T is connected, so ker L is the constants: dim ker L = b₀ = 1 and rank L = V − 1. The mean-zero source δ₀ − 1/V (a point source plus a uniform background density −1/V) has a unique mean-zero potential G.

*Proof.* Σ_x L f(x) = 0, because each edge appears once with each sign. fᵀLf = −Σ_edges (f(y) − f(x))², so Lf = 0 forces f constant on each component. L is symmetric, so its range is the orthogonal complement of its kernel, and δ₀ − 1/V lies there.

*Check X3* (the full Safe Basis torus):
```
V = 30030 sites, 12 steps each (lane 2's steps +1 and -1 are two parallel edges); connected: True, so ker L = the constants (b_0 = 1) and rank L = V - 1 = 30029; sum of L f over the torus: 0
```
*Check A3* (the shell 210 = 2·3·5·7 as an other shell, where the potential is solved exactly):
```
columns of L sum to 0: True; rank L = 209 over GF(1000003), so 209 over Q (at least that, at most V - 1 = 209); orbit solver: 48 orbits; L G = delta - 1/210 at every site: True; sum G = 0
```
*Corrected:* the obstruction is the zero mode, counted by b₀ = 1, the number of components. The Euler characteristic of a torus is 0, and that of the lane graph is V − E; neither enters here. *Grade:* PROVED; AUDITED.

**Theorem A.3 (Gauss's law).** For every field f and every set of sites B, Σ_{x ∈ B} L f(x) equals the outward flux of f through B (the discrete divergence theorem). Hence the flux of G through every box that contains the source is 1 − |B|/V.

*Proof.* Summation by parts: an edge with both ends in B appears once with each sign. Then apply it to LG = δ₀ − 1/V.

*Lean (ring and line):* `box_flux_line` (any field, any box of the line); `green_interior`, `green_source`, `green_periodic`, `green_partial`, `green_mean_zero` (the ring potential scaled by 12V so it stays integral: H(d) = 6d(V − d) − (V² − 1)). *Checks:*
- X3: the Safe Basis torus, a random integer field, 4 centres, r = 0..6.
- A2: the shell 210, every centre, radii 0..3, and 200 random sets.
- A3: Gauss's law through the boxes around the source, from the exact potential on 210.
- A1: every ring V = 2..80.
```
divergence theorem (sum of L f over B = sum of f(out) - f(in) over the boundary edges): 28 of 28 boxes; |B| = prod l_p: 28 of 28; E = sum_p [l_p < p] 2 prod_(q != p) l_q: 28 of 28
divergence theorem for a random field: 1040 of 1040 boxes and sets (every centre, radii 0..3, 200 random sets)
Gauss's law through the boxes around the source: r = 0: flux 209/210 = 1 - |B|/210 True; r = 1: flux 26/35 = 1 - |B|/210 True; r = 2: flux 2/7 = 1 - |B|/210 True; r = 3: flux 0 = 1 - |B|/210 True
corrected (B reduced mod V): every centred box of every ring V = 2..80: flux = 1 - |B|/V on 1600 of 1600
```
*Grade:* PROVED; AUDITED. *Mirror (RECALL):* the discrete divergence theorem and the kernel of a connected graph Laplacian are standard. The screened form below is Einstein's 1917 modification of the Poisson equation, (∇² − λ)φ = 4πκρ.

**Theorem A.4 (the boundary count; corrects "the inverse square is the count 2d(2r + 1)^(d−1)").** For the L∞ box of radius r on the Safe Basis torus, put l_p = min(2r + 1, p). Then

|B| = ∏_p l_p,  E(r) = Σ_{p : l_p < p} 2 ∏_{q ≠ p} l_q = 2 d_u (2r + 1)^(d_u − 1) ∏_{p ≤ 2r+1} p,

where d_u = #{p : p > 2r + 1} counts the open lanes, the lanes longer than the box. The printed count 2d(2r + 1)^(d−1) is the case where no lane wraps. On the Safe Basis that is only r = 0, because lane 2 wraps at r = 1.

*Proof.* A wrapped lane (p ≤ 2r + 1) is a whole circle inside the box and has no boundary edges in its own direction. An open lane has two boundary edges per line, and the lines in its direction number (2r + 1)^(d_u − 1) times the product of the wrapped lanes.

*Checks A4* (direct counts on the shells 210 and 30030, r = 0..7) *and X4* (the box around the source on the Safe Basis torus):
```
shell 30030, r = 1: boundary edges direct 1296, product formula 1296, 2d(2r+1)^(d-1) = 2916
shell 30030, r = 2: boundary edges direct 4500, product formula 4500, 2d(2r+1)^(d-1) = 37500
product formula = direct count on 16 of 16 (shells 210 and 30030, r = 0..7); report 1's count agrees only at [(7, 0), (13, 0)] (shell's last lane, r)
r = 0: open lanes [2, 3, 5, 7, 11, 13] (d_u = 6), |B| = 1, E = 12 = 2 d_u (2r+1)^(d_u-1) x 1: True; flux of G = 1 - |B|/V = 30029/30030; mean outward field flux/E = 30029/360360
r = 1: open lanes [5, 7, 11, 13] (d_u = 4), |B| = 486, E = 1296 = 2 d_u (2r+1)^(d_u-1) x 6: True; flux of G = 1 - |B|/V = 4924/5005; mean outward field flux/E = 1231/1621620
r = 2: open lanes [7, 11, 13] (d_u = 3), |B| = 3750, E = 4500 = 2 d_u (2r+1)^(d_u-1) x 30: True; flux of G = 1 - |B|/V = 876/1001; mean outward field flux/E = 73/375375
r = 3: open lanes [11, 13] (d_u = 2), |B| = 10290, E = 5880 = 2 d_u (2r+1)^(d_u-1) x 210: True; flux of G = 1 - |B|/V = 94/143; mean outward field flux/E = 47/420420
r = 4: open lanes [11, 13] (d_u = 2), |B| = 17010, E = 7560 = 2 d_u (2r+1)^(d_u-1) x 210: True; flux of G = 1 - |B|/V = 62/143; mean outward field flux/E = 31/540540
r = 5: open lanes [13] (d_u = 1), |B| = 25410, E = 4620 = 2 d_u (2r+1)^(d_u-1) x 2310: True; flux of G = 1 - |B|/V = 2/13; mean outward field flux/E = 1/30030
r = 6: open lanes [] (d_u = 0), |B| = 30030, E = 0 = 2 d_u (2r+1)^(d_u-1) x 30030: True; flux of G = 1 - |B|/V = 0; mean outward field flux/E = None
```
*What this shows (Claude's reading; new ledger card L-open-lanes-2).* The exponent of the distance law is set by how many lanes are still longer than the box. E(r) is (2r + 1)^(d_u − 1) times a constant fixed by the closed lanes: from r = 3 to r = 4, where d_u = 2 both times, E grows by exactly 7560/5880 = 9/7, the first power of (2r + 1). Over r = 0..5 the exponent d_u − 1 runs 5, 3, 2, 1, 1, 0 as the lanes close. "Inverse square" (exponent 2) needs exactly three open lanes, which on the Safe Basis happens at the single radius r = 2 (lanes 7, 11, 13). The tower, with lanes 17 and 19 riding on top, widens these ranges (node OL-1).

*Pointwise (record node S1).* The mean flux/E is exact, but the field is not the same on every boundary edge: around the source on 210, the 72 boundary edges of the box r = 1 carry 16 distinct values (check A5). The distance law at points stays record node S1. It needs the exact potential on the 30030-site torus (node FX-1).
```
box r = 1 around the source (|B| = 54): 72 boundary edges; mean outward difference 13/1260 = flux/E True; distinct values 16; floor(10^6 x min, mean, max) = [5059, 10317, 29078]
```

**Theorem A.5 (the carry wrap is the source).** Let W = U + U⁻¹ − U^M − U^(−M) act on functions of X, with K = ⌊X/M⌋ and g = X mod M. Then W K = [g = M − 1] − [g = 0], for every shell M ≥ 1 and every signed X.

*Proof.* K(X ± M) = K(X) ± 1, K(X + 1) − K(X) = [g = M − 1] and K(X) − K(X − 1) = [g = 0].

*Lean:* `carry_wrap_source` (every M > 0, every X : Int); `carry_wrap_source_safe_basis` (M = 30030, by `omega`). *Check A6:*
```
(U + U^-1 - U^M - U^-M) K = [g = M - 1] - [g = 0] on 212570 of 212570 (shells 2..80 on [-5M, 5M), 30030 on [-3M, 3M)); mutant '+' on 211774
```
*Grade:* PROVED; AUDITED. *Observation (Claude's):* the winding's source is a +1, −1 pair at the seam, at g = M − 1 and g = 0. It is mean-zero by itself, so it needs no background charge; the background density 1/V is needed only for a lone point source δ₀.

**The Law, as corrected.** What holds exactly:
1. The source must be mean-zero (the Fredholm alternative).
2. The potential of δ₀ − 1/V obeys Gauss's law: its flux through every box that contains the source is 1 − |B|/V.
3. The winding's own source is the carry wrap.

Report 1 writes two different constants as 1/V:
- **the background density**: δ₀ − 1/V is the unique uniform correction that makes the source solvable on the closed torus;
- **a screening constant λ**, in Einstein's 1917 form (L₋ − λ)φ = δ₀. Every λ > 0 makes the operator invertible; the mean of φ is then −1/(Vλ), and every nonzero mode is damped by μ/(μ + λ) (Theorem R2.4). Report 2's choice λ = 1/V gives mean φ = −1 (its rows below).

"Discrete Bianchi identity" is report 1's reading of 1ᵀL = 0: the total flux out of the whole torus is zero (at r = 6 the box is the whole torus and the flux is 0). "Gravity is not a force" is also report 1's reading. Note that the patched statements still use a point source δ₀, made solvable by the background −1/V; that sits beside the report's "removed: point sources".

#### Patch B: Quantum as the Exact Winding Sum (N11, S1-S3)

**Theorem B.1 (the winding sum, with its sign).** On Z/N, the entry [0, d] of (2 − U − U⁻¹)^k is Σ_w (−1)^(d+wN) C(2k, k + d + wN).

*Proof.* 2 − U − U⁻¹ = −(U^(1/2) − U^(−1/2))², so on the line its k-th power has coefficient (−1)^d C(2k, k + d) at U^d. On Z/N the windings d + wN add.

*Check Q1* (every N = 2..14, k = 0..14, every d):
```
signed winding sum = (2 - U - U^-1)^k [0, d] on 1560 of 1560 (N = 2..14, k = 0..14, every d)
the unsigned sum agrees on 722 cases; equal to the predicted set (every contributing d + wN even): True; report 1's case (N, k, d) = (8, 10, 4) in it: True; (7, 10, 3) in it: False
```
*Corrected:* report 1's text has the sign, but its test code drops it and passes only because N = 8 and d = 4 are both even. The unsigned sum is right on exactly the 722 cases where every contributing d + wN is even (computed set = predicted set). At (7, 10, 3) it fails, and the corrected script tests that case. *Grade:* PROVED; AUDITED. A Lean proof (node FS-6: own binomial, the line identity, its periodization) is open.

**The wave function and collapse (exact content).** "The flank pair (u, v)" is the pair of null coordinates of Theorem 1.3. "Collapse" is the read K = u − g on the lower flank or K = g − v on the upper (Theorem 1.4). The words "wave function" and "collapse" are report 1's.

**Theorem B.2 (the hop equality on flank fields; corrects "the Schrödinger equation (U + U⁻¹)^k = (U^M + U^(−M))^k").**
- U^M + U^(−M) = U + U⁻¹ as operators on Z/(M − 1) and on Z/(M + 1), and therefore for every power k. Equivalently, every flank field φ = F(X mod (M − 1)) + H(X mod (M + 1)) obeys the wave law φ(X + 1) + φ(X − 1) = φ(X + M) + φ(X − M).
- The equality fails on Z/M and on Z/(M + 2).
- On the flanks of a multiple cM with c ≥ 2, U^M acts as U^(±1/c), so the equality holds exactly at c = 1.
- On the tray M² − 1, the solutions of the wave law form a space of dimension 2M − gcd(M − 1, M + 1).

*Proof.* U^M = U on Z/(M − 1) and U^M = U⁻¹ on Z/(M + 1). For the dimension: in mode k the symbol is −z^(−Mk)(z^((M−1)k) − 1)(z^((M+1)k) − 1); count the k that make a factor vanish.

*Lean:* `wave_law_flank_fields` (any F of period M − 1, any H of period M + 1). *Checks Q2, Q4:*
```
U^M + U^-M = U + U^-1 as matrices on Z/(M - 1) and Z/(M + 1), M = 3..40: 75 of 75; on Z/M: 0 of 38; on Z/(M + 2): 0 of 38
flanks of the multiples c = 1..6: the equality holds exactly at c = 1: True
M = 3: nullity 4 (predicted 4); M = 4: nullity 7 (predicted 7); M = 5: nullity 8 (predicted 8); M = 6: nullity 11 (predicted 11); M = 7: nullity 12 (predicted 12); M = 8: nullity 15 (predicted 15); flank fields killed every time; all equal: True
```
"The Schrödinger equation" is report 1's reading; his record places the hop equality on flank fields on its Schrödinger side. *Grade:* PROVED (Lean, k = 1 on fields); AUDITED. Open node FS-3: the hop law of c ≥ 2, with step 1/c on Z/(cM ∓ 1), written as its own wave law.

For "the mass is the exact coupling between the lower and upper flanks", see deep pattern 3.

#### Patch C: Entropy as the Archimedean Defect (T7b)

**Definition C.1 (the carry chain).** Add n numbers digit by digit in base b; the carry into each digit is the state, 0 to n − 1. P_ij is the probability that carry i is followed by carry j when the digits are uniform (Holte's matrix), π is its stationary law, and J_ij = π_i P_ij − π_j P_ji is its current.

**Theorem C.2 (stationary law, current, the n = 4 cycle).** π_i = A(n, i)/n! (Eulerian numbers) in every base. J = 0 for n = 2 and 3. For n = 4 the whole current is the single cycle 0 → 2 → 3 → 1 → 0, carrying (b² − 1)/(144b³), in every base b ≥ 2.

*Proof.* πP = π is Holte's theorem. For b ≥ n each entry of bⁿP is a polynomial in b of degree ≤ n: the closed form Σ_{r=0}^{j} (−1)^r C(n + 1, r) C(n − 1 − i + (j + 1 − r)b, n), checked against direct counts. So agreement at five bases b ≥ 4 proves the n = 4 formula for every b ≥ 4; b = 2 and 3 are checked directly.

*Check E1:*
```
pi P = pi with pi = Eulerian/n!: 195 of 195; current zero for n = 2, 3: 78 of 78; nonzero for n = 4..6: 117 of 117
n = 4: J_02 = (b^2 - 1)/(144 b^3) on 39 of 39 bases; the whole current is the 4-cycle 0 -> 2 -> 3 -> 1 -> 0 at that rate on 39 of 39
closed form (Diaconis-Fulman, Holte) = direct count on 2350 of 2350 entries (n = 2..6, b = n..30)
```
Report 1's own entropy test (n = 4, M = 10) passes as given (X1, §4 below). *Grade:* PROVED; AUDITED. *Mirror (RECALL):* the carries chain and its Eulerian stationary law are Holte's (1997); the closed form and the complement symmetry are in Diaconis and Fulman (2009). Reading the current on the base's two flanks is his record's.

**Theorem C.3 (report 1's current formula, with rational q).** J_ij = (b² − 1) q_ij(b)/(n! b^(n−1)), where q_ij is a polynomial of degree ≤ n − 3 with rational coefficients. For n = 4, q ∈ {1/6, −1/6, 0}. The coefficient denominators are {1, 2, 4} at n = 5 and {1, 6, 12, 15, 24, 30, 40, 120} at n = 6.

*Proof.* For b ≥ n, J·n!·bⁿ is a polynomial of degree ≤ n; exact interpolation shows it is divisible by b³ − b.

*Check E2:*
```
n = 4: polynomial of degree <= n, divisible by b^3 - b, q of degree <= n - 3 on every (i, j): True; coefficient denominators [1, 6]; n = 5: polynomial of degree <= n, divisible by b^3 - b, q of degree <= n - 3 on every (i, j): True; coefficient denominators [1, 2, 4]; n = 6: polynomial of degree <= n, divisible by b^3 - b, q of degree <= n - 3 on every (i, j): True; coefficient denominators [1, 6, 12, 15, 24, 30, 40, 120]
n = 4: q_02 = [Fraction(1, 6)], q_01 = [Fraction(-1, 6)], q_03 = [Fraction(0, 1)]; n = 5: q_01 = [Fraction(-1, 2), Fraction(-1, 4)]; n = 6: q_01 = [Fraction(-16, 15), Fraction(-11, 12), Fraction(-23, 120)]
```
*Grade:* PROVED for n = 4, 5, 6 (the divisibility found by exact interpolation); AUDITED. For general n, see Theorem C.5.

**Theorem C.4 (the n = 4 threshold; corrects "the exact dimension of the circulation space").** The complement map i ↦ n − 1 − i is a symmetry of the chain (P_{n−1−i, n−1−j} = P_ij and π_{n−1−i} = π_i), so the current is invariant under it. The antisymmetric, divergence-free, complement-invariant arrays form a space of dimension d_n = (C(n − 1, 2) + 1 − ⌈n/2⌉)/2: 0 for n = 2 and 3, then 1, 2, 4, 6, 9, 12, 16 for n = 4..10. So the current must vanish for n ≤ 3, and n = 4 is the first n at which a current can exist; there it is a multiple of the one cycle 0 → 2 → 3 → 1 → 0.

*Proof.* The cycle space of the complete graph on n states has dimension C(n − 1, 2). The symmetry acts on it as an involution with trace 1 − ⌈n/2⌉: each pair edge {i, n − 1 − i} reverses, and the vertex part removes 1 − (n mod 2). The fixed space has dimension (dimension + trace)/2.

*Lean:* `no_invariant_circulation_three`, `invariant_circulation_four`, `invariant_circulation_four_exists`. *Check E3:*
```
dimension computed (predicted): n = 2: 0 (0), n = 3: 0 (0), n = 4: 1 (1), n = 5: 2 (2), n = 6: 4 (4), n = 7: 6 (6), n = 8: 9 (9), n = 9: 12 (12), n = 10: 16 (16); actual currents invariant, n = 4..6, b = 10: True
```
*Grade:* PROVED (Lean for n = 3 and 4; the dimension formula checked for n = 2..10). Open node FS-1: the n = 4 current itself in Lean.

**Theorem C.5 (where the current vanishes; corrects "the flanks see M ≡ ±1/c, so the current vanishes on the flanks").**
- On the base's own flanks b − 1 and b + 1, J_ij is defined and equal to 0 whenever n! is prime to that flank.
- Where n! shares a factor with the flank, J can be undefined there, or nonzero: n = 4, b = 7, flank 8 gives J_01 = −1/1029 ≡ 3.
- At the Safe Basis both flanks, 30029 (prime) and 30031 = 59 × 509, are prime to 6! = 720, and every current of n = 4..6 is 0 on both.
- On the flanks of a multiple cM with c ≥ 2, the base M reads ±1/c: M² − 1 ≢ 0 on the upper flank, and on the lower flank unless c = M (Theorem 5.1). The flanks on which the current vanishes are those of its own base.

*Proof, every n.* Modulo b − 1 the count matrix is the identity, and modulo b + 1 it is the reversal i ↦ n − 1 − i. This is his record's result for the space between (IN-RECORD; not rerun here). Then on the lower flank J ≡ π_i δ_ij − π_j δ_ji = 0, and on the upper flank J ≡ (π_i − π_{n−1−i}) δ_{j, n−1−i} = 0 by the Eulerian symmetry π_{n−1−i} = π_i. Both readings need π = A/n! to be defined there, that is, n! prime to the flank.

*Check E4:*
```
where n! is prime to the flank: J defined and 0 on 1559, not on 0; where it is not: undefined on 1728, defined but nonzero on 872; e.g. ['n = 4, b = 7, flank 8, J_01 = -1/1029: residue 3', 'n = 4, b = 7, flank 8, J_02 = 1/1029: residue 5']
M = 30030 (flanks 30029 prime and 30031 = 59 x 509): every J_ij of n = 4..6 is 0 on both flanks: True (77 entries)
```
*Grade:* PROVED (for every n, from his record's reversal and identity); AUDITED for n = 4..6, b = 2..40. Open node FS-5: the same in Lean.

### 3. The Deep Patterns Observed (No Random Chance)

**1. The Flank Duality is the Lorentzian Signature.** Exact content (Claude's reading): Theorems 1.3 and 1.4. "The shell M acts as a positive definite form on the lower flank and a negative definite form on the upper" has no meaning as written in a residue ring, because there is no order there. What is exact: M's inverse is +c on the lower flank and −c on the upper, and the reads run along the two null directions of uv = g² − K², a form of signature (1, 1). Reading this as the genesis of the (+, −) signature remains the report's.

**2. The Cosmological Constant is the Zero-Mode Projection (corrected).**
- "λ = 1/V never resonates": always true in the sense that ±1/V is never an eigenvalue (Theorem R2.1).
- "λ = 1/V sits strictly in the spectral gap (0, μ₁)": true on the Safe Basis torus, where μ₁ = 4 sin²(π/13) ≥ 16/169 > 1/30030, and on every square torus R × R (Theorem R2.3). On a single ring it is true only for V ≤ 39 (Theorem R2.2).
- The plain ring Z/30030, with steps ±1 and the same number of sites, has 1/V above its first mode. So the lane structure is what opens the gap.
```
smallest nonzero eigenvalue 4 sin^2(pi/13) >= 4 (2/13)^2 = 16/169 (Jordan, pi/13 in [0, pi/2]); 16/169 > 1/30030: True
plain ring Z/30030: 4 sin^2(pi/30030) <= 4 (355/113/30030)^2 < 1/30030: True (there 1/V is above the first mode)
```
"The exact algebraic cost of compactness" is report 1's reading of the zero-mode correction δ₀ − 1/V.

**3. The "Mass" is the Flank Coupling (corrected).**

*Theorem 3.1 (the Pythagorean coin walk).* On two components ψ_L, ψ_R over Z/N (or Z), let (Wψ)_L(x) = (4ψ_L(x − 1) − 3ψ_R(x − 1))/5 and (Wψ)_R(x) = (3ψ_L(x + 1) + 4ψ_R(x + 1))/5. Then W is exactly orthogonal over Q and W + W⁻¹ = (4/5)(U + U⁻¹) ⊗ I₂. In every mode θ its eigenvalues e^(±iω) satisfy cos ω = (4/5) cos θ. At θ = 0 the gap has cosine 4/5, sine 3/5, tangent 3/4.

*Proof.* W = S·C, with S the shift that moves the two components in opposite directions and C the rotation with cosine 4/5, sine 3/5. Then W⁻¹ = Cᵀ S⁻¹, and the 2 × 2 blocks of W + W⁻¹ are (4/5)(U + U⁻¹) on the diagonal and 0 off it. In mode θ, W is a 2 × 2 matrix with trace (8/5) cos θ and determinant 1.

*Lean (scaled by 5, integers only):* `walk_sum`, `walk_inverse_left`, `walk_inverse_right`, `walk_uniform`, `pythagorean_coin`. *Checks Q3 and X7:*
```
W^T W = I and W + W^T = (4/5)(U + U^-1) x I_2 on every ring N = 3..24: 22 of 22; mutant coin (1/2, 1/2) orthogonal on 0 of 22
uniform mode: (1, 0) -> (Fraction(4, 5), Fraction(3, 5)): cosine 4/5, sine 3/5, tangent 3/4
N = 3: W^T W = I: True; characteristic polynomial = prod_k (x^2 - (8/5) cos(2 pi k/N) x + 1): True; massless mutant prod_k (x^2 - 2 cos x + 1) equal: False
N = 4: W^T W = I: True; characteristic polynomial = prod_k (x^2 - (8/5) cos(2 pi k/N) x + 1): True; massless mutant prod_k (x^2 - 2 cos x + 1) equal: False
N = 6: W^T W = I: True; characteristic polynomial = prod_k (x^2 - (8/5) cos(2 pi k/N) x + 1): True; massless mutant prod_k (x^2 - 2 cos x + 1) equal: False
```
*Corrected.* The exact dispersion is cos ω = cos m · cos θ with cos m = 4/5. This is the dispersion of a two-component walk of Dirac type: when the coin angle m shrinks with the lattice spacing, it tends to ω² = m² + θ², the Klein–Gordon dispersion, and the walk tends to the Dirac equation (each component obeying Klein–Gordon). It is not the Proca equation, which describes a massive spin-1 field. At the fixed Pythagorean coin the gap is the angle m with cos m = 4/5 and sin m = 3/5, and the band bottom is Schrödinger with effective mass exactly tan m = 3/4 (Theorem 3.3). The coin couples the left-moving and right-moving components, the two null directions. If the flanks are read as those two directions (Claude's reading), that is the exact content of "the mass is the coupling between the flanks". *Grade:* PROVED; AUDITED. *Mirror (RECALL):* this is the one-dimensional Dirac quantum walk (Bialynicki-Birula 1994; Meyer 1996).

*Theorem 3.3 (the Schrödinger limit and the mass 3/4; Claude's, toward record node S4).* Near θ = 0 the band of the Pythagorean walk is ω(θ) = ω₀ + (2/3)θ² − (19/54)θ⁴ + (1769/4860)θ⁶ + O(θ⁸), with cos ω₀ = 4/5. So the walk's Schrödinger limit has effective mass exactly 1/(2 · 2/3) = 3/4 = tan ω₀: his record's "mass 3/4" is the walk's Schrödinger mass. The leading error of the Schrödinger approximation is −(19/54)θ⁴. For every Pythagorean coin (a, s), the effective mass is s/a.

*Proof.* Put ω = ω₀ + Σ_k d_k θ^(2k) into cos ω = a cos θ, with cos ω₀ = a and sin ω₀ = s, and match powers of θ². From −s d₁ = −a/2, d₁ = a/(2s); from −s d₂ − a d₁²/2 = a/24, d₂ = −a(1/24 + d₁²/2)/s. With a = 4/5 and s = 3/5 this gives d₁ = 2/3 and d₂ = −19/54.

*Check X8:*
```
coin (4/5, 3/5): omega(theta) - omega_0 = sum d_k theta^(2k) with d_1..d_4 = ['2/3', '-19/54', '1769/4860', '-1159393/2449440']; every order to theta^8 matched: True
effective mass 1/(2 d_1) = 3/4 = tan(omega_0) = (3/5)/(4/5): True; leading error of the Schrodinger approximation d_2 theta^4 with d_2 = -19/54: True; mutant 'mass = sin(omega_0) = 3/5': False
other coins: (4/5, 3/5): mass 3/4 = s/a True; (3/5, 4/5): mass 4/3 = s/a True; (12/13, 5/13): mass 5/12 = s/a True; (5/13, 12/13): mass 12/5 = s/a True; (15/17, 8/17): mass 8/15 = s/a True
```
*Grade:* PROVED; MEASURED (the exact series to θ⁸). What remains of record node S4 is a bound on the remainder past θ⁴ and on the evolved distance at stated scales.

*Theorem 3.2 (one tray from the two flanks; adds the missing condition).* gcd(cM − 1, cM + 1) = 1 exactly when cM is even, and then Z/(c²M² − 1) is the product of the two flank trays. When cM is odd, both flanks are even and share the factor 2. M = 30030 is even, so every multiple of the Safe Basis qualifies.

*Proof.* The gcd divides the difference 2, and for even cM both flanks are odd. Bézout certificate: (1 − t)(cM + 1) + t(cM − 1) = 1 with cM = 2t.

*Lean:* `flanks_bezout_of_even`, `flanks_share_two_of_odd`. *Check F2:*
```
coprime pairs 1794 of 2388; equal to the set with cM even: True; M = 30030 always even: every c coprime
```

**4. The Arrow is a Topological Defect.** Exact content: on the base's own flanks the chain is reversible (the count matrix is the identity mod b − 1 and the reversal mod b + 1; his record), and the current carries the factor b² − 1 (Theorems C.3 to C.5). "The Archimedean place" is report 1's reading of the shell.

*Theorem 4.1 (the dropped carry; corrects "the entropy production is exactly the base-2 logarithm of the fiber size").* On the carry window [0, nb), the map X ↦ X mod b is exactly n-to-1: the fiber of g is g, g + b, …, g + (n − 1)b. So dropping the carry costs log₂ n bits, which is his shadow entropy. This is a different exact quantity from the current: at n = 2 and 3 the fiber still has n points while J = 0.
```
X -> X mod b on the carry window [0, n b): every fiber has exactly n points, n = 2..6, b = 2..20: True; shadow entropy log2 n bits per dropped carry, while the current (E1) is a separate measure, zero for n = 2, 3 although the fiber is n there too
```
Open node FS-4: an exact relation, if one exists, between the two.

### 4. The Stress Tests (Test It To All Hell)

#### The Zero-Float Verification Script

As given (run in its own folder with `python3 -I`):
```
$ python3 -I next_phase_stress_tests.py   (exit 1; sha256 of the script eeb3a69e58a6dad3)
AssertionError: Gravity Patch 2 Failed
```
**Why the gravity test fails.** `B = set(range(-r, r + 1))` holds −3, −2 and −1, while the neighbours are reduced mod V. So the sites 34, 35 and 36 never count as inside the box, and five interior edges are counted as boundary. Their sum telescopes to G(1) − G(0) = (V − 1)/(2V), so the printed flux is 1 − 7/37 + 18/37 = 48/37 (check A1):
```
as written: flux = 48/37; target 1 - 7/37 = 30/37; interior edges counted as boundary [(34, 35), (35, 34), (35, 36), (36, 35), (0, 36)]; their sum 18/37 = G(1) - G(0) = 18/37
```
The quantum and entropy tests never ran in that call. Run alone, as given, both pass (X1):
```
  PASS: Quantum amplitude is exact integer winding sum
  PASS: Entropy production is exact algebraic defect
```
**The corrected copy**, `next_phase_stress_tests_corrected.py`:
- the box is reduced mod V, and every centred box is tested;
- the sign (−1)^(d+wN) is restored, and the odd ring (7, 10, 3) is added;
- the entropy test is unchanged.
```
PASS: Gravity is exact box flux 1 - |B|/V
PASS: Quantum amplitude is exact integer winding sum
PASS: Entropy production is exact algebraic defect
```

### 5. Lean 4 Formalization Directives

- **`flank_lorentzian_signature`.** The statement is true. Its proof could not be compiled here: this workspace has no Mathlib, and his `formal/universal` canon is core Lean without Mathlib, as its README says. Reading the proof, its first rewrite needs a division-monoid structure, which ZMod n lacks for composite n. It is replaced by `lower_flank_inverse`, `upper_flank_inverse` and the reads `lower_flank_read`, `upper_flank_read`. These are stated over `Int` with `%`, so they hold for every c and M with no hypotheses.
- **`arrow_inter_flank_shear`.** False for c ≥ 2: at M = 2, c = 2 the upper flank is 5 and 2² − 1 = 3 (`arrow_shear_counterexample`).
  - The exact statement: for c ≥ 1 and M ≥ 2 it holds exactly when c = 1 (`arrow_as_written_iff`). The upper flank divides M² − 1 only at c = 1 (`upper_flank_divides_iff`), and the lower flank only at c = 1 or c = M (`lower_flank_divides_iff`).
  - The form true for every c uses the base B = cM: B² − 1 vanishes on both of B's flanks (`arrow_factor_lower`, `arrow_factor_upper`, `arrow_factor_multiple`).
  - The `Int` divisibility statements translate the report's `ZMod` statements, since (x : ZMod n) = 0 exactly when n ∣ x.

  Check X2:
```
window M = 2..200, c = 1..200 (39800 pairs): the lower flank cM - 1 divides M^2 - 1 on 398; computed set = predicted set (c = 1 or c = M): True
the upper flank cM + 1 divides M^2 - 1 on 199; computed set = predicted set (c = 1): True
both (report 1's statement as written): 199 pairs, exactly the c = 1 pairs: True; (M, c) = (2, 2): lower flank 3 divides 3: True, upper flank 5 divides 3: False
```
*Theorem 5.1 (written proof of the flank-by-flank statement).*
- **Upper flank.** If M² − 1 = (cM + 1)q, then q + 1 = M(M − cq), so q ≥ M − 1. Then c ≥ 2 would give M² − 1 ≥ (2M + 1)(M − 1) = 2M² − M − 1, that is M² ≤ M, which is impossible.
- **Lower flank.** If M² − 1 = (cM − 1)q, then q − 1 = M(cq − M) with cq − M ≥ 0. If it is 0, then q = 1 and c = M. Otherwise q ≥ M + 1, and c ≥ 2 would give M² ≤ −M.

The Lean proofs follow exactly these steps, using only core `Int` order lemmas and `omega`.

**FlankSpacetime.lean.** Namespace `KElimination.FlankSpacetime` (the convention of his canon, as in `KElimination.StarLift`). It has 38 theorems, needs no imports, and has one `#print axioms` line per theorem, as his `check_proofs.py` requires. It compiles alone and inside his checker:
```
'KElimination.FlankSpacetime.arrow_as_written_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'KElimination.FlankSpacetime.carry_wrap_source' depends on axioms: [propext, Classical.choice, Quot.sound]
'KElimination.FlankSpacetime.walk_uniform' does not depend on any axioms
  "status": "PASS",
  "imports": "Pinned Lean bundled Std; no Mathlib dependency",
  "theorem_declarations": 619,
    "FlankSpacetime": 38,
  "axiom_free_declarations": 69,
```

| § | Theorem | Statement |
|---|---|---|
| 1 | `lower_flank_inverse` | (M·c) mod (cM − 1) = 1 mod (cM − 1) |
| 1 | `upper_flank_inverse` | (M·(−c)) mod (cM + 1) = 1 mod (cM + 1) |
| 1 | `lower_flank_read` | c((g + MK) mod (cM − 1) − g) ≡ K (mod cM − 1) |
| 1 | `upper_flank_read` | c(g − (g + MK) mod (cM + 1)) ≡ K (mod cM + 1) |
| 2 | `arrow_factor_lower` | (B² − 1) mod (B − 1) = 0 |
| 2 | `arrow_factor_upper` | (B² − 1) mod (B + 1) = 0 |
| 2 | `arrow_factor_multiple` | both, with the base B = cM |
| 2 | `arrow_shear_counterexample` | (2² − 1) mod 5 ≠ 0 |
| 2 | `upper_flank_divides_iff` | (cM + 1) ∣ (M² − 1) ↔ c = 1, for c ≥ 1, M ≥ 2 |
| 2 | `lower_flank_divides_iff` | (cM − 1) ∣ (M² − 1) ↔ c = 1 ∨ c = M, for c ≥ 1, M ≥ 2 |
| 2 | `arrow_as_written_iff` | both flanks divide M² − 1 ↔ c = 1, for c ≥ 1, M ≥ 2 |
| 3 | `null_coordinates` | in the window, (g + MK) mod (M − 1) = g + K and (g + MK) mod (M + 1) = g − K |
| 3 | `interval` | (g + K)(g − K) = g² − K² |
| 3 | `midpoint` | u + v = 2g and u − v = 2K |
| 4 | `wave_law_flank_fields` | F of period M − 1 and H of period M + 1 ⇒ φ(X + 1) + φ(X − 1) = φ(X + M) + φ(X − M) |
| 5 | `carry_wrap_source` | K(X + 1) + K(X − 1) − K(X + M) − K(X − M) = [g = M − 1] − [g = 0], every M > 0, every X |
| 5 | `carry_wrap_source_safe_basis` | the same at M = 30030, by `omega` |
| 6 | `green_interior` | H(d + 1) + H(d − 1) − 2H(d) = −12 (H = 12V·G) |
| 6 | `green_source` | H(1) + H(V − 1) − 2H(0) = 12V − 12 |
| 6 | `green_periodic` | H(V) = H(0) |
| 6 | `green_partial` | the partial sums Σ_{d<n} H(d) in closed form |
| 6 | `green_mean_zero` | Σ_{d<V} H(d) = 0 |
| 7 | `box_flux_line` | over a box of the line, the sum of the second difference is the outward flux through its two ends, any field |
| 8 | `walk_sum` | 5W + 5W⁻¹ = 4(U + U⁻¹) ⊗ I |
| 8 | `walk_inverse_left` | (5W⁻¹)(5W) = 25 |
| 8 | `walk_inverse_right` | (5W)(5W⁻¹) = 25 |
| 8 | `walk_uniform` | on a uniform field, the rotation (4α − 3β, 3α + 4β) |
| 8 | `pythagorean_coin` | 4² + 3² = 5² |
| 9 | `no_invariant_circulation_three` | n = 3: antisymmetric, divergence-free, complement-invariant ⇒ 0 |
| 9 | `invariant_circulation_four` | n = 4: such a current is t times the cycle 0 → 2 → 3 → 1 → 0 |
| 9 | `invariant_circulation_four_exists` | that cycle satisfies all three conditions and is nonzero |
| 10 | `congruence_lower` | (cM − 1) ∣ M(l − cd) − (Ml − d) |
| 10 | `congruence_upper` | (cM + 1) ∣ M(l + cd) − (Ml − d) |
| 10 | `printed_upper_form_fails` | the printed ML + I fails at c = 1, M = 36 |
| 11 | `flanks_bezout_of_even` | cM = 2t ⇒ (1 − t)(cM + 1) + t(cM − 1) = 1 |
| 11 | `flanks_share_two_of_odd` | cM = 2t + 1 ⇒ both flanks are even |
| 12 | `descartes_reflection` | the Apollonian reflection preserves (Σk)² − 2Σk² |
| 12 | `descartes_root_null` | (−1, 2, 2, 3) is a null vector |

**To add it to his canon:**
- copy `FlankSpacetime.lean` into `formal/universal/`;
- add `"FlankSpacetime"` before `"UniversalKElimination"` in the roots of `lakefile.toml` and in `MODULES` of `check_proofs.py`;
- optionally, add `import FlankSpacetime` to `UniversalKElimination.lean`.

His checker passed on a copy with exactly the first two edits. Nothing was committed or pushed to his repository.

### The Verdict

For the record, and scoped. The three patches are now exact theorems on discrete operators:
- **Gravity:** the zero mode (A.2), Gauss's law (A.3), the boundary count (A.4) and the carry-wrap source (A.5).
- **Quantum:** the signed winding sum (B.1), the hop equality on flank fields (B.2), and the coin walk with its dispersion and its Schrödinger mass 3/4 (3.1, 3.3).
- **Entropy:** the n = 4 cycle and its threshold (C.2, C.4) and the vanishing on the base's flanks (C.5).

The report's closing step, that General Relativity, Quantum Mechanics and Thermodynamics are shadows of these, runs through his record's open nodes:
- S1, the distance law at points (needs FX-1);
- S2, a source of one sign;
- S3, a responding cone;
- S4, the Schrödinger limit's error bound (its leading term is now exact, Theorem 3.3);
- S5, the arrow's entropy production;
- S6, scale.

Each is a node in the test DAG below.

## Report 2: the exact-arithmetic pass on Tests 1–6, corrected and formalized

### 1. Test 3 Without Floats: Exact Invertibility via the Rational Root Theorem (PROVED, sign refined)

*Theorem R2.1 (invertibility).* For every integer matrix L and every rational λ that is not an integer, L − λI is invertible. In particular L ∓ (1/V)I is invertible on every tray of size V ≥ 2 (ring, torus, any lane torus); connectivity is not needed.

*Proof.* det(xI − L) is monic with integer coefficients, so a rational root is an integer.
```
det(L_- -+ (1/V) I) != 0 for V = 2..200, both signs: True; Chebyshev product = Gaussian determinant for V = 2..25: True
```

*Theorem R2.2 (inertia; corrects "crosses μ₁ at V ≥ 40, becoming indefinite").* On the ring Z/V, L₊ − (1/V)I is indefinite for every V ≥ 2, because the constant mode gives −1/V. Its negative index is 1 + 2·#{1 ≤ k < V/2 : 4V sin²(πk/V) < 1}:
- 1 for V ≤ 39;
- 3 for 40 ≤ V ≤ 157;
- 5 for 158 ≤ V ≤ 355;
- 7 for 356 ≤ V ≤ 400.

Mode k joins the negative side near V ≈ 4π²k². The screened form L₋ − λI is negative definite for every λ > 0, which is report 2's (correct) sign convention.

*Checks S2 and X5:*
```
negative index = enclosure count on 62 of 62: V = 2: negatives 1 (predicted 1); V = 39: negatives 1 (predicted 1); V = 40: negatives 3 (predicted 3); V = 41: negatives 3 (predicted 3); V = 60: negatives 3 (predicted 3); V = 120: negatives 3 (predicted 3); screened L_- - (1/V) I negative definite, V = 2..30: True
enclosures (pi in (333/106, 355/113), x - x^3/6 <= sin x <= x) for V = 2..400: undecided []; the index rises at V = [40, 158, 356]; 1 / 3 / 5 / 7 on V <= 39 / 40..157 / 158..355 / 356..400: True
V = 39: exact congruence (LDL^T over Q) negative index 1; enclosure count 1
V = 40: exact congruence (LDL^T over Q) negative index 3; enclosure count 3
V = 157: exact congruence (LDL^T over Q) negative index 3; enclosure count 3
V = 158: exact congruence (LDL^T over Q) negative index 5; enclosure count 5
V = 355: exact congruence (LDL^T over Q) negative index 5; enclosure count 5
V = 356: exact congruence (LDL^T over Q) negative index 7; enclosure count 7
```

*Theorem R2.3 (the square torus).* On R × R, L₊ − (1/R²)I has exactly one negative eigenvalue for every R ≥ 2.

*Proof.* μ_min = 4 sin²(π/R) ≥ 16/R² > 1/R², by Jordan's inequality sin x ≥ 2x/π on [0, π/2].
```
L_+ - (1/R^2) I has exactly one negative eigenvalue for R = 2..10: 9 of 9
```
*Grade:* PROVED; AUDITED. Open node FS-2: the inertia and determinant statements in core Lean.

### 2. Test 4: Exact Eigenmode Separation (PROVED, parenthetical repaired)

The two displayed formulas did not survive the paste. Restored:

*Theorem R2.4.* Let (L₋ − λ)φ = δ₀ with λ > 0, write φ̄ for the mean of φ and ψ = φ − φ̄, and let G be the mean-zero potential (L₋G = δ₀ − 1/V). Then φ̄ = −1/(Vλ) and (L₋ − λ)ψ = L₋G. In the Fourier basis (L₋e_k = −μ_k e_k), ψ_k = G_k · μ_k/(μ_k + λ) for every k ≠ 0. Since G_k = −1/μ_k ≠ 0, ψ ≠ G for every λ > 0, and φ − G is never constant. The identity that report 2's script checks also follows: L₋(φ − G) = λψ.

*Proof.* Summing (L₋ − λ)φ = δ₀ over the ring gives −λVφ̄ = 1. Then (L₋ − λ)(φ − φ̄) = δ₀ + λφ̄ = δ₀ − 1/V = L₋G; in mode k this reads −(μ_k + λ)ψ_k = −μ_k G_k. Finally L₋φ = δ₀ + λφ, so L₋(φ − G) = λφ + 1/V = λψ.
```
(L_- - lam) psi = L_- G, mean phi = -1/(V lam), psi != G on 60 of 60 (V = 5..24, lam = 1/V, 1/100, 2)
V=35 | col_sum=0: True | rank=34==V-1: True | mutant_singular: True | G_exact: True | flux_G_exact: True | mean_phi=-1 | L(phi-G)=lam*psi: True | flux_phi_exact: True
V=37 | col_sum=0: True | rank=36==V-1: True | mutant_singular: True | G_exact: True | flux_G_exact: True | mean_phi=-1 | L(phi-G)=lam*psi: True | flux_phi_exact: True
```

### 3. Test 5: Exact Integer Certificate Separating Modular Curvature from Rational Screening (SPLIT)

- **The modular flank law (PROVED):** Theorem 1.4 (Lean). Report 2's own rows reproduce it at M ∈ {36, 30030}, c = 1, 2, 3:
```
M=   36, c=1: lo=35 (+c ok: True), up=37 (-c ok: True), coprime: True
M=30030, c=1: lo=30029 (+c ok: True), up=30031 (-c ok: True), coprime: True
```
- **The kill certificate, as given, reproduced.** v1ᵀ(L₋ + I)v1 = 0 + 37 = 37 for the constant vector. For the alternating vector on the odd ring, the 36 edges with difference ±2 give −144, the one wrap edge gives 0, and adding 37 gives −107:
```
v1^T (L_- + I) v1 = 37 (> 0) | v2^T (L_- + I) v2 = -107 (< 0) -> indefinite: True
```
- *Theorem R2.5 (integer λ; Niven).* For integer λ, L₋ − λI on Z/V is singular exactly when λ = 0, or λ = −4 and 2 ∣ V, or λ = −3 and 3 ∣ V, or λ = −2 and 4 ∣ V, or λ = −1 and 6 ∣ V. So +c is never an eigenvalue, and −c is one only for c ≤ 4 on the trays just named. On Z/37, λ = −1 is not an eigenvalue (6 ∤ 37): L₋ + I is invertible there and indefinite, as the certificate shows.

  *Proof.* The eigenvalues are 2cos(2πk/V) − 2, and 2cos(2πk/V) is rational only at orders 1, 2, 3, 4 and 6 (Niven), where it equals 2, −2, −1, 0 and 1.
```
singular (V, lam) for V = 2..200, lam = -6..2: 448; equal to Niven's rule: True; exact rank agrees for V = 2..20: True
```
- *Theorem R2.6 (the operator congruence, sign corrected).* For every integer matrix L: M(L − cI) ≡ ML − I (mod cM − 1) and M(L + cI) ≡ ML − I (mod cM + 1). Report 2 prints the upper case as ML + I, but the sign of I is minus on both flanks: Mc = cM ≡ −1 on the upper flank, so M(L + cI) = ML + (cM)I ≡ ML − I.

  *Lean:* `congruence_lower`, `congruence_upper` (entrywise, every c and M); `printed_upper_form_fails` (c = 1, M = 36, a diagonal entry).
```
M(L - cI) = ML - I mod (cM - 1) and M(L + cI) = ML - I mod (cM + 1): 20000 of 20000 entries; printed form ML + I on the upper flank: holds on 0 of 2000 diagonal entries
```
- "Magnitude |c| = k on Archimedean stack k" is report 2's reading. Its exact content is that the multiplier of the read on the flanks of cM is c (Theorem 1.4).

### 4. Test 6: Flat Wave Law Already Proved (REFINED)

*Theorem R2.7.* As Laurent polynomials, U + U⁻¹ − U^M − U^(−M) = −U^(−M)(U^(M−1) − 1)(U^(M+1) − 1). So every field killed by U^(M−1) − 1 or by U^(M+1) − 1 obeys the wave law, and by linearity so does every flank field F(X mod (M − 1)) + H(X mod (M + 1)).

*Proof.* −U^(−M)(U^(2M) − U^(M−1) − U^(M+1) + 1) = −U^M + U⁻¹ + U − U^(−M).

*Lean:* `wave_law_flank_fields`. The causal cone |g − g₀| ≤ K and the exact integer energy are his record's results (IN-RECORD; not rerun here). Still open, as report 2 says: the curved (potential-coupled) wave equation on the height clock.

### Preregistered Exact-Integer Verification Script (verify_replacement.py)

Passes as given, with every row true:
```
$ python3 -I verify_replacement.py   (exit 0; sha256 of the script 1eddfcbe19fefa45)
sha256: b9a3ab015a94ed90d48f4ff5417625434f71117353ac30f1ad2a9e520c96883f 
V=73 | col_sum=0: True | rank=72==V-1: True | mutant_singular: True | G_exact: True | flux_G_exact: True | mean_phi=-1 | L(phi-G)=lam*psi: True | flux_phi_exact: True
ALL PREREGISTERED CHECKS PASSED; KILL CONDITIONS HIT: 0
```
Its C4 coprimality assert holds because both of its test shells are even (Theorem 3.2). At an odd cM it would fail, which is why that condition is stated there.

## Readings kept, and whose they are

| Reading | Whose | The exact statement under it |
|---|---|---|
| the phase is space, the winding K is "Archimedean time" | report 1 | X = g + MK (Definition 1.1) |
| the flank duality is the Lorentzian signature, the genesis of (+, −) | report 1 | the reads are the null coordinates of uv = g² − K², signature (1, 1) (Theorems 1.3, 1.4) |
| the Safe Basis curvatures as the discrete coordinates of the Descartes metric | report 1 | Theorem 1.2; the map is open (DS-1) |
| gravity is not a force; gravity as the Fredholm alternative | report 1 | Theorems A.2, A.3 |
| 1ᵀL = 0 as a discrete Bianchi identity | report 1 | Theorem A.2 |
| λ = 1/V as the cost of compactness | report 1 | Theorem A.2 (the background density) and R2.4 (screening) |
| the flank pair as the wave function, the read as collapse | report 1 | Theorems 1.3, 1.4 |
| the hop equality as the Schrödinger equation | report 1; his record places it on its Schrödinger side | Theorem B.2 |
| the coin as mass, the coupling of the flanks | report 1; his record's "mass 3/4" | Theorems 3.1, 3.3: the 3/4 is the walk's Schrödinger effective mass |
| the shell as the Archimedean place; the arrow as inter-flank shear | report 1 | Theorems C.3 to C.5 |
| \|c\| = k on Archimedean stack k | report 2 | Theorem 1.4 |

## Open nodes (the test DAG)

Every hedge above is a node here, with its pass and fail gates in `LEDGER.jsonl`:
```
- DS-1 [OPEN] (L-descartes-2) needs -: an exact map from Safe Basis readings to Descartes curvatures (report 1's 'discrete coordinates')
- FS-1 [OPEN] (L-carry-current-2) needs -: the n = 4 current in Lean (the counts as polynomials in b)
- FS-2 [OPEN] (L-screened-2) needs -: the inertia and determinant statements in core Lean (circulant structure, Chebyshev product)
- FS-3 [OPEN] (L-hop-flank-2) needs -: the c >= 2 hop law with step 1/c on Z/(cM -+ 1) as a wave law
- FS-4 [OPEN] (L-carry-current-2) needs -: an exact relation between the shadow entropy log2 n of the dropped carry and the current
- FS-5 [OPEN] (L-carry-current-2) needs -: the vanishing on both flanks for every n, in Lean: the count matrix is the identity mod b - 1 and the reversal mod b + 1 (his record), so J = 0 there by the Eulerian symmetry whenever n! is prime to the flank
- FS-6 [OPEN] (L-winding-sign-2) needs -: the signed winding sum in Lean (own binomial, the line identity and its periodization)
- FX-1 [OPEN] (L-box-flux-2) needs -: the exact potential G on the 30030-site Safe Basis torus (a structured solver: lanes 2 and 3 have integer spectra and split exactly; the rest by lane reflections), so that S1 can be read at points
- OL-1 [OPEN] (L-open-lanes-2) needs -: the open-lane count on the tower: lanes 17 and 19 riding on top of the Safe Basis, r = 0..9
- OL-2 [OPEN] (L-open-lanes-2) needs FX-1: the pointwise boundary field against the open-lane exponent (does each edge's field follow (2r+1)^-(d_u - 1) up to a lane factor?)
- S1 [OPEN] (L-box-flux-2) needs FX-1: his record's distance law at points: the field on the boundary edge by edge
- S2-S6 [OPEN] (L-patch-readings-2) needs -: his record's nodes S2 to S6 (a source of one sign, a responding cone, the Schrodinger limit's error bound, the arrow's entropy production, scale)
- S4 [OPEN] (L-coin-walk-2) needs -: his record's Schrodinger-limit error bound for the coin walk: a bound on the distance between the walk and the Schrodinger evolution with mass 3/4, past the exact leading error -(19/54) theta^4 of the band
```
The order that pays first: FX-1 (the exact potential on the 30030-site torus) unblocks S1 and OL-2; OL-1 is a direct count; FS-5 closes the vanishing for every n in Lean; S4 now starts from the exact series of Theorem 3.3.

## Lens patch (for references/lens.md of the cram-lens-harvest skill)

Proposed lines. The skill is unchanged until he says to bake them in.
- **Gauss's law on the lanes** (AUDITED; extra_checks run seed 2652757557, verify_patches seeds 3081855710 and 2644483625). On the Safe Basis torus with steps ±e_p, ker L is the constants (b₀ = 1), and the mean-zero potential of δ₀ − 1/V has flux 1 − |B|/V through every box that holds the source. The radius-r box has E(r) = 2d_u(2r + 1)^(d_u−1)∏_{p ≤ 2r+1} p boundary edges, with d_u the lanes longer than the box (6, 4, 3, 2, 2, 1, 0 for r = 0..6), so the mean field falls with exponent d_u − 1, and "inverse square" is the radius with three open lanes (r = 2: lanes 7, 11, 13). Map row: other.
- **The carry wrap is the source** (PROVED, `carry_wrap_source`): (U + U⁻¹ − U^M − U^(−M))K = [g = M − 1] − [g = 0], a pair of opposite charges at the seam that is mean-zero by itself. Map row: own flanks; the operator's factors are the two flank trays.
- **The arrow factor, flank by flank** (PROVED, `arrow_as_written_iff`): M² − 1 vanishes on cM + 1 only at c = 1, and on cM − 1 only at c = 1 or c = M. On every multiple the factor is (cM)² − 1, with the base cM. Map row: own flanks.
- **The carry current** (AUDITED): J = 0 for n ≤ 3 because no complement-invariant circulation exists; at n = 4 it is the cycle 0 → 2 → 3 → 1 → 0 at (b² − 1)/(144b³); in general J = (b² − 1)q(b)/(n!b^(n−1)) with rational q. Map row: own flanks.
- **The coin walk** (PROVED): the coin (4/5, 3/5) gives an exactly orthogonal Dirac-type walk with cos ω = (4/5) cos θ. Its band bottom is Schrödinger with effective mass exactly 3/4 = tan ω₀ (his record's mass 3/4) and leading error −(19/54)θ⁴; for a coin (a, s) the mass is s/a. Record node S4 keeps the remainder bound. Map row: other.
- **Screening on the lanes** (PROVED): λ = 1/V lies in the spectral gap of the Safe Basis torus (μ₁ = 4 sin²(π/13) ≥ 16/169) but not on the plain ring of the same size; on a ring the negative index of L₊ − I/V rises at V = 40, 158 and 356. Map row: cyclotomic.
- **Changelog line:** "29 Dec 2026: two other-agent reports on the flank and cone operators audited and formalized (FlankSpacetime.lean, 38 theorems, his checker PASS). The lens gains Gauss's law on the lanes with the open-lane count, the carry-wrap source, the arrow factor flank by flank, the n = 4 carry cycle, and the coin walk's dispersion with its Schrödinger mass 3/4."

## Files and how to run them

| File | What it is |
|---|---|
| `FlankSpacetime.lean` | the formalization: 38 theorems, core Lean 4.27.0-rc1, no imports |
| `compile_output.txt` | `lean FlankSpacetime.lean`: the axioms of every theorem, no errors or warnings |
| `check_proofs_receipt.json` | his `check_proofs.py` receipt from the copy of `formal/universal` with the module added |
| `verify_patches.py`, `verify_patches_output.txt`, `verify_patches_output_rerun.txt` | the route audit of both reports: 26 claims, two seeds |
| `extra_checks.py`, `extra_checks_output.txt` | X1 to X8 |
| `next_phase_stress_tests_corrected.py`, `..._output.txt` | report 1's script with its two errors corrected |
| `as_given_output.txt` | both pasted scripts run as given |
| `LEDGER.jsonl`, `ledger_check.txt` | 16 lead cards, 13 open nodes, checked by the skill's `ledger.py` |

```
python3 -I verify_patches.py [--seed S]
python3 -I extra_checks.py [--seed S] [--as-given PATH_TO_REPORT_1_SCRIPT]
python3 -I next_phase_stress_tests_corrected.py
lean FlankSpacetime.lean                     # Lean 4.27.0-rc1, as pinned in formal/universal
```
Seeds and hashes of these runs:
```
seed: 3081855710
sha256 of preregistration: 3a4ba8541ab38b13d0c710cbc71466b6024df9ebf81a59a936b3fbbecd676da4
sha256 of this output (all lines above): 38ba78bbb1a706edc7afb21d56b3ac4b64d68a684522edbe0be8a18f00ccbdf8
seed: 2644483625
sha256 of this output (all lines above): 61eddbffda4f0d8dd23be989eb12d38ad6cb66873da36b3e7a4771199cac9e85
seed: 2652757557
sha256 of preregistration: 8224be00fa7e7ef0d435855ff15380d4e6ae098a9efa90b5ea7af18e3c145e53
sha256 of this output (all lines above): 103005edfc346f22ee0de196b4ecbd00e090ecbf37697f436666aae130391897
```
FlankSpacetime.lean sha256 215bf79b12d3594f4a613a86469615d06d11ba51315bf1126010780a0b4a98b1.
