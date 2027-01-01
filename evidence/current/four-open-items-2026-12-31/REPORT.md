# The four open items after the mock theta series (31 December 2026)

His message of 31 Dec 2026, 23:49 UTC, asked to pursue the four open items named at the end of the pasted summary. The headings below are those four items in his order and words. Everything here is exact integers and rationals (finite fields for roots of unity), no Garner, no mixed radix, K nowhere carried. The only floating point is in files named `baseline_*`, used as judges outside the path, and every number they print is a measured baseline. Readings that are mine are marked as mine.

**Where the pasted claims live (checked).** S1 to S5 are section 26.1 and R1 to R7 are section 26.3 of `evidence/current/updated-winding-cone-lift-2026-12-29/REPORT.md` on branch `claude/updated-winding-cone-lift-2026-12-29` (head e02531d), with the run ids the paste gives. T1b is section 26.2 of the same report (spread 814 against 925 hundred-thousandths), followed up by the star-torus point pull in 32.5 and the exact Safe Basis torus potential in 33.4. The Lean lines on the Fourier completion and the seventh-order module are in the PR 40 README (head d0728ea6) and `docs/reviews/2026-11-20-seventh-order-mock-theta.md`; I located them there and did not recheck the Lean. None of that ground was rerun; this work starts from it.

**Literature read in full for this work:** Garvan, *New fifth and seventh order mock theta function identities* (arXiv 1907.04803), all 16 pages; Andersen and Anderson, *Transcendental formulas for the coefficients of Ramanujan's mock theta functions* (arXiv 2509.02777), sections 1 to 4 and appendix A, which restate Andersen's 2017 seventh-order construction (Lemma 2.5). Andersen's 2017 paper itself (Springer proceedings) was not reachable here; its Lemma 4 is used as Andersen–Anderson quote it.

---

## 1. Garvan's coefficient recursions among F0, F1, F2 as a transduction

**Result.** The three seventh-order functions are one series read on one address, and Garvan's relations are one step on that address.

- **One series.** From Garvan's Theorem 5.4 (his indefinite binary theta series in 7a² − b²) I put every coefficient on the address A = (7a² − b²)/6:
  C(A) = Σ sgn(b)(12/a)(12/b)(b/7) over a ≡ 1 mod 6, b ≡ 1, 13, 5, 19, 11, 17 mod 42, 3|b| < 7|a|, 7a² − b² = 6A.
  Then g0(n) = C(28n+1), g1(n) = −C(28n−3), g2(n) = −C(28n+9), where g_j are the coefficients of (q;q)∞F_j. Checked against the series built from Ramanujan's definitions: 0 mismatches for every n ≤ 3000, all three functions (run G2).
- **Lane 7 picks the function.** Every address with C(A) ≠ 0 is 1 mod 4 and is 1, 4 or 2 mod 7, giving F0, F1, F2 (601 nonzero addresses up to 20,000: 202, 199, 200 by class; G3). So the three functions are the lane-7 classes of one object. No separate trays are needed for them.
- **The step (proved here; Garvan omits the proof of his Theorem 5.6).** For every prime p prime to 42 with 7 not a square mod p:
  **C(p²A) = (p/7)·C(A)**, and C(A) = 0 when p divides A exactly once.
  Proof: 7a² ≡ b² mod p forces p | a and p | b, so every representation of 6p²A is p times one of 6A; the cone and the sign of b are unchanged, (12/pa)(12/pb) = (12/a)(12/b), and (pb/7) = (p/7)(b/7). The class conditions on a mod 6 and b mod 42 are met after a → −a or b → −b, under which the weight does not change ((12/·) is even and (−1/7) = −1 cancels sgn). Checked: 10,272 cases over all 24 such primes below 200 and every address up to 4000, 0 failures; 261 zero cases, 0 failures. The mutant sign (7/p) fails on all 804 of its nonzero cases.
- **Garvan's relations are instances.** His (1.6) to (1.8) are p = 5: 28(25n+8)+1 = 25(28n+9), and so on. On lane 7 the step sends the class r to 25r ≡ 4r mod 7, so F0 → F1 → F2 → F0, with sign (5/7) = −1 times the component signs. His full Theorem 5.6 (three cases by p mod 28) is recovered at every one of the 24 primes, n = 0..60, all true. After three steps the function returns to itself with sign (5/7)³ = −1: **g0(15625n + 558) = −g0(n)** (n = 0..40, true).
- **Composite multipliers.** C((p1p2)²A) = (p1/7)(p2/7)C(A) for the six composite multipliers tried: 1,800 checks, 0 failures.

**My reading, in CRAM terms.** This is a transduction in the sense of his record: one reading of the address, the step carries the lane-7 class to lane 7's class times p², the sign is read from lane 7 of p, and nothing is stepped through. The three functions that were treated in parallel are one recursive system with a single rule.

**Friction, measured (G7 and the follow-up).** At split primes (7 a square mod p, such as 3, 19, 29, 31, 37) the rule needs an excess: R_p(A) = C(p²A) − (p/7)C(A), the count of representations where p does not divide both a and b. It is zero on 172 to 306 of 322 addresses depending on p. **The excess is even at every address for all nine split primes tested** (0 odd of 322 each), so **mod 2 the step holds at every prime p prime to 42**. My reading of why: at a split prime each representation β of 6A gives two new ones, π²β and π'²β, each of weight ±1. That is a proof sketch, not yet written out.

## 2. Vector-valued modular interpretation binding the multi-lane state to the seventh-order mock continuum (Andersen's framework)

**Result.** The seventh-order triple is a 3-dimensional piece of the Weil representation of L(42), its components are lane readings, its Hecke eigenvalue is a character of one lane pair, and its growth toward q = 1 is read off the 3 × 3 matrix to six digits.

- **The representation, exact (W1, W2).** Built in two finite fields, p = 120121 and 600601. S² = Z and (ST)³ = Z on all 84 basis vectors. The span of Andersen's three sign patterns v0, v1, v2 is closed under T and S (the mutant without (−21/h) is not). On it, T = diag(e(−1/168), e(−25/168), e(−121/168)), and, checked entry by entry in both fields,
  S = e(−1/8)(2/√7) [[s1, −s2, −s3], [−s2, −s3, s1], [−s3, s1, −s2]], s_k = sin(πk/7).
- **Lane binding (W3).** The component index h mod 84 is read on lanes 3 and 7 and the sister tray 4 (gcd(30030, 4) = 2). The T-phase depends on lane 7 only: every h with the same |h mod 7| has the same h² mod 168. The sign is (−21/h) = (h/3)(h/7)χ₋₄(h), the only product of those three readings that fits all 24 units.
- **Hecke is the component map (W4).** For every prime p < 500 prime to 84 (92 primes), e_h → e_ph sends each v_j to ±v_j′ with j′ the lane-7 class p²·j, and the sign is **(−21/p)** at every prime. With item 1's step, the Hecke eigenvalue at inert p is **λ_p = (p/7)(−21/p) = (12/p)**, the character (12/·) that sits in Garvan's cone weight. So item 1's step and Andersen's vector are the same statement.
- **The continuum, measured against the lanes (J3, baseline).** Applying S to the principal part q^(−1/168)v0 predicts, as q = e^(−ε) → 1:
  F_j(e^(−ε)) √(ε/2π) e^(−π²/(42ε)) → (2/√7) sin(πk_j/7) e^(−c_j ε), k_j = 1, 2, 3, c_j = 1/168, 25/168, −47/168.
  Measured with exact coefficients to q^9000: at ε = 0.02 the ratio measured/predicted is 1.00000005, 0.99999854, 0.99999884 for F0, F1, F2. The three growth constants are s1, s2, s3 of the lane matrix.
- **The shadow's Eichler integral on the whole Safe Basis ring (W5).** For each component the regularized radial value L_j(z) = Σ_{m ≤ 84d} ψ_j(m)(1/2 − m/(84d)) z^((m² − a_j)/168) (ψ_j the odd weight of the shadow) is one element of the ring: a single sum over m ≤ 84·30030, reduced by U^30030 = 1, gives L_j at all 64 orders d | 30030, 0 failures of 192, and its divergent part is 0 at all 192. Nonzero coefficients: 3300, 3386, 3429 of 30,030. Values at z = 1: 0, 2, 2. The mutant with period 42d fits 1 of 159.

## 3. Indefinite binary theta series representations evaluated directly on the profinite cylinder

**Result.** On the cylinder, the radial value of each indefinite theta series (q;q)∞F_j at a root of unity is a sum over the residue cells (a, b) mod 84d, each cell weighted by the constant term of its cone sum. Carried out at all 15 orders d | 30030 with d ≤ 30, in two fields: **every divergent part and every value is exactly 0**, at both cell periods 84d and 168d.

- **The formula (mine).** Each of the four cone pieces (generators (±3, ±7) and (±1, 0)) has Q = 14u² + 42uv + 7v² in its own coordinates. Euler–Maclaurin in both directions gives the constant term Z0(x1, x2) = B1(x1)B1(x2) + (3/4)B2(x2) + (3/2)B2(x1) for a cell at fractional position (x1, x2), with a 1/ε part Σw and two 1/√ε parts Σw B1(x1), Σw B1(x2).
- **The method is not vacuous.** Each piece alone is nonzero: for F0's weight at z = 1 the four pieces give Z = 5/6, −1/6, 1/6, −5/6 and 1/√ε parts −14, 14, 14, −14; they cancel in pairs. Direct summation over the lattice points of one piece (baseline J2) converges to the predicted constant at the expected √ε rate: piece K1 gives 0.8036 at ε = 0.005 against 5/6; piece K2 gives −0.1363 against −1/6.
- **The zero is right (baseline J1).** |g_j(tz)| falls below 4·10⁻¹⁶ (the floating-point floor) at z = 1 by t = 0.98, and toward 0 at z = −1 and z = e(1/3). It agrees with growth: (q;q)∞ ~ e^(−π²/(6ε)) and F_j ~ e^(π²/(42ε)) (item 2), so g_j ~ e^(−π²/(7ε)) at q → 1.

**What this means (my reading).** The cone sum is zero at every tested root of unity to every power of ε. So its value there is 0, and the whole of the seventh-order content at a root lives in F_j = g_j/(q;q)∞, a ratio of two quantities that both vanish, whose size item 2 reads off the lane matrix. My first control (the weight without (12/a)) was vacuous on the full cone, because it cancels between pieces too. I replaced it with the piece-by-piece check above.

## 4. The pointwise potential far from the boundary in the gravity context (T1b)

**Result.** Far from the boundary the pull at a point is inverse-square with the lattice's own correction. On a cube of side 1024 the axis pull matches the lattice law to 1.3 parts in 100,000 at r = 64, inside proved two-sided bounds.

- **Oracle first (Q0).** The enclosures reproduce the record's star-torus values (section 32.5, 36 × 37 × 73, r = 3..8) to all nine printed digits.
- **Growing the torus (sides 32 to 1024, background form, every cosine enclosed over 2^160).** 4π(r + ½)²F(r) at side 1024: 1.0657 at r = 4, 1.0148 at r = 8, 1.0037 at r = 16, 1.0008 at r = 32, 0.9992 at r = 64. The point pull over the prediction F_pred = (lattice expansion 1/(4πr) + 1/(16πr³)) − (background pull (2r+1)/(6V)) is 1.000834 at r = 8, 1.000050 at r = 16, 1.000002 at r = 32, and 0.999987 at r = 64.
- **Why T1b failed (Q1).** T1b predicted that the spread of N(r) = r(r+1)(G(r) − G(r+1)) over r = 2..5 would shrink as the boundary moved out. On tori it does shrink, 0.011645 → 0.010169 → 0.009997 → 0.009976 → 0.009974 → 0.009973 from side 32 to 1024, but toward a limit that is not 0. That limit spread is the lattice's own near-source structure, predicted by the lattice expansion (0.00849 to order r⁻³; the rest is the r⁻⁵ term). On the pinned box of half-side 10 and 12 the boundary was still inside that structure. Off by one, not wrong: the law holds, and the test needed distances where the lattice term is small.
- **The boundary's share falls (Q3).** The change in F(8) is 1.0008·10⁻⁵ from side 64 to 128 and 1.20·10⁻⁶ from 128 to 256, against the background's −(17/6)/V prediction of 9.46·10⁻⁶ and 1.18·10⁻⁶.

All preregistered claims passed: Q0, Q1, Q2 (the 0.98..1.03 band at r = 6..16 and the corrected 0.995..1.005 band at r = 8..16 on side 256), and Q3.

---

## Next tests each item opens

| Node | Claim | Test | Pass | Fail |
|---|---|---|---|---|
| N1.1 | The mod-2 step at every prime | Write the π²β / π′²β pairing proof; check the excess is ≡ 0 mod 2 for all split p < 500, A ≤ 10⁵ | proof and 0 odd | one odd excess |
| N1.2 | The split-prime excess is a map on cylinder cells | Express R_p(A) as Σ over cells of w(π²·cell) with the cone re-seated by the unit 8 + 3√7 | exact match on A ≤ 4000 | a mismatch |
| N1.3 | Same step for the fifth order | Run item 1 on Garvan's Theorem 5.3 (5a² − b², χ0 and χ1) | C(p²A) = ε_p C(A) at every inert p | a failure |
| N1.4 | Lean | The inert step as a theorem on the cone sums in `MockThetaSeventh.lean` | compiles with the allowed axioms | a new axiom is needed |
| N2.1 | Hecke as Galois | e_h → e_ph intertwines ρ with its conjugate under ζ₁₆₈ → ζ₁₆₈^(p²), exactly in F_p | all p < 500 | one p |
| N2.2 | Growth at every root | At q → e(k/c), the growth constants equal entries of ρ(γ) on the span (Andersen–Anderson's Kloosterman sums A_c) | baseline ratio → 1 at c = 2, 3, 5, 7 | a ratio off by more than its ε-trend |
| N2.3 | What L_j measures | Find the compensated quantity of F_j at roots of unity whose value is W5's L_j (the seventh-order analogue of R4 and R5) | equality at all 64 orders | none found among the tested forms |
| N3.1 | Zero at every order | Prove the piece-pair cancellation for every d, not only d ≤ 30 | a proof checked at d ≤ 30 | a nonzero order |
| N3.2 | The rate of the zero | |g_j(tζ)| ~ e^(−c_ζ/ε) with c_ζ read from ρ(γ) and the (q;q)∞ rate at ζ | measured slope matches | mismatch |
| N3.3 | The piece constants | Relate the piece values (5/6, −1/6, ...) to W5's false-theta values L_j | an exact relation | none |
| N4.1 | The seated lift's range | Point pull at half-sides 254..1519 (three open directions on the seated lift) on tori of side ≥ 3040, by a one-dimensional reduction or compiled code | ratio to F_pred within 10⁻⁵ | outside |
| N4.2 | The next term | Fit the r⁻⁵ coefficient from the side-1024 residuals and predict r = 64..200 | residual shrinks as predicted | grows |
| N4.3 | Safe Basis underneath | The nine-direction torus 36 × 37 × 73 × (2, 3, 5, 7, 11, 13) through its marginal (33.5 item 3) at r ≥ 6 | equals the long torus's pull | differs |
| N4.4 | T1b's own box | The same Q1 on the pinned box of half-side 10..64 | box spread converges to the same 0.00997 limit | another limit |

## Files

- `item1_garvan_transduction/`: `item1_seventh_order_one_series.py` and `item1_out.txt` (G1 to G7), `item1_split_explore.py` and its output (the even excess).
- `item2_andersen_vector/`: `item2_weil_L42_lanes.py` and `item2_out.txt` (W1 to W5), `item2_identify.py` and its output (S entries, λ_p), `baseline_item2_name_S.py`, `baseline_item2_growth_corrected.py` (measured baselines).
- `item3_indefinite_theta_cylinder/`: `item3_cylinder_radial.py` and `item3_out.txt` (Y1 to Y3), `item3_control_exact.py`, `item3_piece_sums.py` and their outputs, `baseline_item23_judge.py` (J1, J3) and `baseline_item3_piece_judge.py` (J2), all with outputs.
- `item4_far_field_potential/`: `item4_far_field.py`, `item4_out.txt` (Q0 to Q3), `item4_enclosures.json` (the integer enclosures).
- Every script preregisters its claims and prints the preregistration's sha256 before running, and ends with the sha256 of its own output. `SHA256SUMS` lists every file.

Nothing has been pushed to GitHub. That waits for his yes and his choice of repository.
