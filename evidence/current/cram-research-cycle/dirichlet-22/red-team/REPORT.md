# Mod-22 Dirichlet checkpoint | adversarial review

Reviewed draft commit `2e5a7631c722297db1d257528e5f40e3e991a3fb`, directory `evidence/current/cram-research-cycle/dirichlet-22`. Its proof dependencies use Theory main `a22121a76928ad361c9dfc333c6b1db7348b7dd6`, Lean 4.27.0-rc1 (`2fcce7258eeb6e324366bc25f9058293b04b7547`) and Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`. The original evidence is retained at that immutable commit.

## One false conclusion

The original replay printed “Completion projector vanishes on 1,3,4,5,9.” This does not follow from the Lean statement. In the notation of `Compare22.lean` (declaration `KElimination.Dirichlet22.completion_mask`), the identically zero function is ξ₁⁄₂(Pᵣ f̂). The earlier prose allowed a reader to omit the derivative. In fact all five Pᵣ f̂ are nonzero at the same point.

| Sector r | First index n | Fourier exponent 24n−1 | Coefficient |
|---:|---:|---:|---:|
| 1 | 1 | 23 | +1 |
| 3 | 2 | 47 | −2 |
| 4 | 8 | 191 | −6 |
| 5 | 3 | 71 | +3 |
| 9 | 5 | 119 | +3 |

**Classical proof.** Write Q=exp(2πiz). The holomorphic part is Q⁻¹f(Q²⁴). A monomial with exponent k survives Pᵣ precisely when k≡r mod 11, by the finite geometric sum over translations. The repository's convergent nonholomorphic terms have horizontal frequencies −m². Their amplitudes depend only on the height. Horizontal projection commutes with the convergent sum at positive height, and no negative square modulo 11 is in the five listed sectors. Thus the entire projected correction in those five sectors is zero. The first possible n in each remaining holomorphic series is the unique n in [0,10] with 24n−1≡r mod 11. Its coefficient in f follows directly by expanding the defining summands q^(j²)/∏_{h=1}^j(1+q^h)² up to n. The independent replay also enumerates all signed ranks of partitions through n=10.

To verify a value rather than just its leading coefficient, take z=i log(2)/(2π), so Q=1/2. Write aₙ=[qⁿ]f(q). At radius 1/2 the absolute coefficient mass is bounded by ∑ⱼ 2^(−j²)4^j. Each inverse-square factor has absolute coefficient mass (1−2^(−h))⁻²≤4. The first three majorants are 1, 2, 1; the fourth is 1/8, with successive ratios thereafter at most 1/32. Their sum is less than 5. Therefore |aₙ|≤5·2ⁿ. After factoring Q^(24n₀−1), a sector with first index n₀ has residual tail at most 5·2^(n₀)∑_{j≥1}2^(−253j)=5·2^(n₀)/(2^253−1)<1. This proves nonvanishing since each leading magnitude is at least one. This common-point argument is classical. New Lean proofs certify the five coefficients and labels, and the literal positive-frequency projection at exponent 23. The original Lean differential-shadow equivalence is retained.

Source dependencies: `adapters/MockThetaAnalytic/MockCompletion.lean` (normalization and ξ-equivalence), `ShadowMode.lean` (signed Fourier mode), `ShadowInfinite.lean` (summability), `ShadowProjection.lean` (projector on each monomial), and `MockHolomorphic.lean` (defining f-sum on the disk).

## One blind spot in the Fourier tests

Replace the Fourier helper's k by uk for each unit u modulo 22. All ten units pass all original assertions. For u=1,3,5,9,15 the complete original stdout matches the archived receipt byte for byte. The four nonidentity units in this set are quadratic residues modulo 11, and every unit preserves parity. Consequently reindexing by them fixes the tested character packets. The transcript's signed vectors do catch a reversal (u=21), although the original assertions alone accept it.

A single test separates u=3 from the specified orientation. Send in the impulse supported at index 1 at frequency 1 mod 22. The correct answer is t while the relabeled transform gives t³. At t=5 in the field of 23 elements these are 5 and 10. The repair tests all 11²+22²=605 impulse/frequency pairs against generator powers obtained by an independent companion recurrence in the exact cyclotomic power basis. It rejects every nonidentity unit. A separate finite-field replay checks all 605 pairs again. In Lean `packet_impulse` holds for any commutative ring and a<q. In the defining sum only index a contributes, with value zᵃ. The theorem concerns the symbolic packet. The Python tests check the transform implementation. The original Gauss identities themselves survive, including the sign-sensitive equality at compatible roots.

## One unguarded input domain

The original reference issuer returns authentic event objects even for x=Fraction(1,2). Reading the six emitted lanes returns 1/2 as a putative residue modulo 22. This is a real counterexample to enforcing an integer-only API. The mathematical routing theorem assumes signed integer sources throughout. The revised reference accepts built-in Python integers for the source, residue and modulus and checks canonical ranges. Six invalid fixtures are rejected, including a genuine fractional source, a boolean and values equal to integers through Python's cross-type equality. All 30,030 signed primary addresses still pass. Producer trust remains an explicit hypothesis. Event identity is an in-process test for accidental mixing; a party able to manufacture arbitrary lane data with the accepted token can choose the residues.

## What survived

The primitive/induced first moments are −11 and −44. The exact values obtained through the continued Hurwitz formula are 1 and 2. Independently the rational generating functions obey Gψ(X)=Gχ(X)+Gχ(X²); canceling their factors of 1−X gives the Abel limits 1 and 2. This last computation is a cross-check. The identification with analytically continued L(0) uses the cited Hurwitz identity in the original proof. Both compatible Gauss-sum squares are −11, and the mod-22 route uses only the primary's 2 and 11 lanes. Consequently this experiment cannot test the acquisition of a winding class that requires a sister.

The original 30-module/23-declaration clean rebuild reproduced both original receipts byte for byte. The corrected clean rebuild checked 31 modules and 26 named transitive axiom reports. Only propext, Classical.choice and Quot.sound appear. The new coefficient theorem uses propext and Quot.sound. Each build used pinned compiled external libraries and freshly rebuilt project modules with warnings as errors. No rebuild of Mathlib itself is claimed. The three added theorem types and all axiom lists appear in corrected/receipts/lean.log. See adversarial.log for the actual counterexamples.

## Reproduction

With Python 3.10 or later, export the `dirichlet-22` directories from the original and corrected revisions to `original` and `corrected`, then run:

```sh
python3 -IB corrected/replay.py
python3 -IB red_team.py original corrected
```

To repeat a clean Lean build, supply the immutable Theory baseline checkout, the pinned Lean executable, an adapter with its pinned external package cache, and a new build directory:

```sh
python3 -I corrected/verify.py "$THEORY_BASE" "$LEAN" "$ADAPTER_CACHE" "$EMPTY_BUILD"
```

Both evidence directories suffice for the offline tests.
