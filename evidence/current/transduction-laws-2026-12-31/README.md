# Transduction laws, StarLift v1 and v2, the n = 4 arrow, and f at the 7th roots

**31 December 2026.** Requested by Acid: carry out a pasted planning note (four priorities) and test both StarLift v1 and v2.

> Reading note for any reader or agent: status words here say where and how something was checked. They are not verdicts. Every result stays active, and every item listed as open is a next step toward the goal.

Everything below is exact integer or exact rational arithmetic; no floating point is used. Each script runs with `python3 -I <script>` and its output file is the unedited output. Lean 4.27.0-rc1, the toolchain pinned in `formal/universal/lean-toolchain`.

## What was already proved before this folder

Most of the planning note's Priority 1 is already in the library:

| Requested | Already proved as |
|---|---|
| adjacent-anchor theorem K ≡ r − s (mod M+1) | `StarLift.positive_adjacent_congruence` (ℤ, every signed X, no bound) |
| both orientations | `StarLift.adjacent_orientations`, `negative_adjacent_congruence` |
| exact K in the window | `IntegerSpecialization.adjacent_readout_exact` |
| general star anchors cM ± 1, public inverse ∓c | `WindingEngine.star_inverse`, `star_winding` |
| transduction to target lanes, sisters, phase lock | `WindingEngine.transduction_lane_iff`, `transduction_signature_iff`, `transduction_from_sister`, `phase_lock_updates_iff` |
| transduction composes | `ExactObservation.transduction_composes`, `transduction_round_trip` |

## New Lean module: `formal/universal/TransductionLaws.lean`

Added to the library roots. `lake build`: `Build completed successfully (46 jobs).` Axiom report for all 20 new theorems: [lean_axioms_output.txt](lean_axioms_output.txt) (only `propext`, `Classical.choice`, `Quot.sound`; five use none).

- `adjacent_anchor_int`: the planning note's theorem, stated over ℤ.
- `nat_truncated_form_at_36`: the note wrote it with ℕ subtraction. At X = M = 36 the quotient is 1 and the ℕ expression is 0, so the statement is over ℤ. In the window 0 ≤ X < 1332 the clipped ℕ form differs from K at 666 points, first at 36, 72, 73 ([starlift_v1_v2_output.txt](starlift_v1_v2_output.txt) §6).
- `reading_add`, `reading_mul`, `reading_neg`: the residue readings commute with +, ×, −.
- `quotient_add`, `carry_add_bounds`, `adjacent_read_add`, `quotient_mul`: the winding read commutes with + and × up to the hidden carry. For addition, K(X+Y) = K(X) + K(Y) + c with c = ⌊(r_X + r_Y)/M⌋ ∈ {0, 1}, read from the primary residues alone (the manuscript's Theorem 5 carry). For multiplication, K(XY) = M·K_X·K_Y + r_X·K_Y + r_Y·K_X + ⌊r_X r_Y / M⌋.
- `star_triple_values`, `read_at_37`, `read_at_73`, `read_at_35`: 36/37/73 (37 = 36 + 1, 73 = 2·36 + 1, 13·37·73 = 35113 = S₇₇) and the opposite orientation 35, each an instance of `star_winding`. The 37 and 73 reads are kept separate; nothing fuses them.
- `v2_is_class`, `v2_steps_to_zero`, `v1_rung1_pair`, `v1_direct_class`, `v1_direct_exact`, `v1_at_1332`: the two star lifts below. v1 reads K from the lifted pair (36, 1333) with public inverse −37.

## StarLift v1 and v2 ([starlift_v1_v2.py](starlift_v1_v2.py))

The names v1 and v2 were not found in Theory-of-the-One, NINE65_v7 (code search), the project files or the original project chats, so these are Claude's readings, pending Acid's definition:

- **v2** = the single-rung read at (36, 37): (r − s) mod 37 = K mod 37. It reads 36 at X = 1331 (K = 36) and 0 at X = 1332 (K = 37).
- **v1** = the lifted read: the star pair lifts P_t = P_{t−1}·A_{t−1}, A_t = P_t + 1 (36·37 = 1332, A₁ = 1333, then 1332·1333 = 1,775,556, …) until K = X // 36 sits inside the active anchor's window. Each A_t is itself a star anchor of 36, A_t = c·36 + 1 with c = P_t/36, so K is read directly from the active pair (36, A_t): one subtraction and one multiply by the public inverse −c. No lower-rung digits are combined (no mixed radix).

```
== 1. v2 = K mod 37 for every signed X in [-50000, 50000]
mismatches: 0
  X= 1331 r=35 s=36 v2=36 K=36
  X= 1332 r= 0 s= 0 v2= 0 K=37
  first X > 0 with K > 0 and v2 = 0: 1332
== 3. v1 lifted read (K from the active star pair (36, A_t)) == X//36
  X in [0, 2,000,000): mismatches 0
  20,000 random X < 10^60: mismatches 0  max rungs used 7
  X=1332 v1=37 rungs=2 v2=0 X//36=37
== 4. opposite orientation (s35 - r) mod 35 == K mod 35, X in [-50000, 50000]
  mismatches: 0
== 5. anchor 73 = 2*36+1, inverse -2: ((s73 - r) * -2) mod 73 == K mod 73
  mismatches: 0
```

**A third candidate for v2, from the Commensuration Arrow compendium's H9 table.** The table's k_elim column reads 1, 0, 1 at N = 36, 37, 73. The formula printed above it gives 1, 1, 2 there (the true K mod 37). The reading ⌊vA/36⌋ = ⌊(N mod 37)/36⌋ reproduces all three rows, and it steps from 1 to 0 exactly between N = 36 and N = 37. This may be the v2 Acid means; it does not reproduce the capstone row (N = 35113 gives 0, the table gives 13, which is the formula's value).

```
  N=   36 r=0 vA=36 K=1 K mod 37=1  formula ((vA-r)*36) mod 37=1  table=1  floor(vA/36)=1
  N=   37 r=1 vA=0 K=1 K mod 37=1  formula ((vA-r)*36) mod 37=1  table=0  floor(vA/36)=0
  N=   73 r=1 vA=36 K=2 K mod 37=2  formula ((vA-r)*36) mod 37=2  table=1  floor(vA/36)=1
  N=35113 r=13 vA=0 K=975 K mod 37=13  formula ((vA-r)*36) mod 37=13  table=13  floor(vA/36)=0
```

## The n = 4 arrow on the Holte carry chain ([holte_circulation.py](holte_circulation.py))

n summands of i.i.d. uniform digits base M; carry states 0..n−1; stationary law A(n, j)/n!; currents J_ij = π_i P_ij − π_j P_ji, computed as exact integers n!·M^n·J_ij.

```
== 1. n = 4: closed form J01 = J13 = -(M^2-1)/(144 M^3), J02 = J23 = +(M^2-1)/(144 M^3), J03 = J12 = 0
  M = 2..10000: closed-form mismatches 0, M with all currents zero 0
== 2. reversibility dichotomy: all currents zero? (M = 2..400)
  n= 2, 3: every M in 2..400      n= 4..10: none
== 3. dimension of the span of the current vectors {J(M)}, vs floor((n-2)^2/4)
  n= 4: 1 vs 1   n= 5: 2 vs 2   n= 6: 3 vs 4   n= 7: 4 vs 6   n= 8: 5 vs 9   n= 9: 6 vs 12   n=10: 7 vs 16
== 3b. the chain's currents satisfy J_ij = J_{n-1-i,n-1-j} (n=2..10, M=2..60)
  violations: 0
== 4. constraint space: antisymmetric, zero row sums, centrosymmetric, zero anti-diagonal
  n = 2..40: n where constraint-space dim differs from floor((n-2)^2/4): none
```

So floor((n−2)²/4) is exactly the dimension of the circulation space the chain's symmetries allow (n = 2..40), and the chain's actual currents fill one direction of it at n = 4, both at n = 5, and n − 3 directions from n = 6 on. Which of the two Acid's formula refers to is open for Acid's direction; both are recorded.

## f(q) at the 7th roots of unity ([f_odd_roots.py](f_odd_roots.py))

For odd m, z^j (j = 1..m) runs over every m-th root w, so ∏(1 + w) = 2, and z^((n+m)²) = z^(n²). Each period of the defining series is therefore a quarter of the one before, and

  f(z) = (4/3) · Σ_{n=0}^{m−1} z^{n²} / (−z; z)_n²,

an exact element of Q(z) with denominators 1 and 3. At m = 7 (basis 1, z, …, z⁵, z = e^{2πi/7}):

```
  f(z^1) = [4, 4/3, 0, 4/3, 4/3, 8/3]
  f(z^2) = [8/3, 0, 0, 4/3, -4/3, -4/3]
  f(z^3) = [4, 8/3, 4/3, 4/3, 0, 4/3]
  f(z^4) = [4/3, -8/3, -4/3, -8/3, -4/3, -4/3]
  f(z^5) = [8/3, 0, -4/3, -4/3, 4/3, 0]
  f(z^6) = [8/3, -4/3, 4/3, 0, 0, -4/3]
  f(z^a) == sigma_a(f(z)) for a = 1..6: True
  exact trace Tr f(z) = sum_a f(z^a) = 52/3
```

The "transduction matrix" the note asks for, taking f at one 7th root to f at a shifted root, is the Galois matrix σ_a, an integer 6×6 matrix (σ₃, a generator, is printed in the output). Exact checks, no floating point: two periods of the defining series equal 5/4 of one period at all six 7th roots in Q(ζ₇), and the period identity ∏_{j=1}^{m}(1 + x^j) = 2 holds in Z[x]/Φ_m for all 150 odd orders m = 3..301 (Galois carries it to every primitive root). The radial limit f(tζ) → f(ζ) is analytic and stays node T5 below.

## Points of tension in the planning note (corrected and carried forward)

1. **ℕ subtraction** in the requested Lean statement; stated over ℤ (above).
2. **"7 is the largest Safe Basis prime"**: the basis is {2, 3, 5, 7, 11, 13}, so 13 is the largest. 7's roles in the note (order-7 mock thetas, p(7n+5) ≡ 0 mod 7, dim S₆(SL₂ℤ) = 0) were not tested here.
3. **"Transduction commutes with +, −, ×"**: the readings commute exactly; the K read commutes up to the hidden carry, which is itself read from the residues (Lean above).
4. **"Mock continuum approximates continuous behavior"**: under A1 every value here is exact (elements of Q(z)); no floating point is used anywhere in this folder.
5. **floor((n−2)²/4)** fits the symmetry-allowed circulation space; the realized current span is n − 3 from n = 6 on.
6. **H9 table** rows at N = 37 and 73 differ from the formula printed with them; see the v2 candidate above.

## Test DAG from here

| Node | Work | Passes when |
|---|---|---|
| T1 | Acid's own v2 formula (or the gravity file) | `starlift_v1_v2.py` reruns with it; its step to 0 at 36/37 reproduces |
| T2 | Lean: n = 4 currents for every M ≥ 2 (polynomial identity for M ≥ 4, `decide` at M = 2, 3) | theorem builds with clean axioms |
| T3 | Lean: dimension of the symmetry-allowed circulation space = ⌊(n−2)²/4⌋ for all n (count of orbits of the reflection on the cycle space) | theorem builds |
| T4 | Lean: the odd-root closed form over a commutative ring under the hypothesis ∏_{j=1}^{m}(1 + z^j) = 2 (as `QuantumRadial.lean` does for even roots) | theorem builds; the 7th-root vectors above reproduce by `decide` in a finite field |
| T5 | Radial limit at odd roots equals the closed form (uniform bound on the n-series for t ∈ [0, 1]) | analytic adapter builds |
| T6 | 36/37/73 joint resolution through `CoupledAnchors.resolution` without fusing lanes | resolution 37·73 reproduces for a target needing it |
| T7 | The realized-current span n − 3 for all n | proof or exact check to n = 40 |

## Files

`TransductionLaws.lean` (in `formal/universal/`), `lean_axioms_check.lean`, `lean_axioms_output.txt`, `lake_build_output.txt`, `check_proofs_summary.txt` (the repository checker, fresh build: PASS, 601 theorem declarations), `starlift_v1_v2.py` + output, `holte_circulation.py` + output, `f_odd_roots.py` + output. Checksums in `SHA256SUMS`.
