# CRAM in the continuum: universal target lift, Ramanujan square laws and residue-fiber SAT

**Date:** 27 December 2026  
**Status:** Architecture synthesis and reproducible diagnostics. The generalized K-elimination and universal-lift statements are already formalized. The square-law CRAM producer and the 3-SAT integration described below remain implementation targets; this note does not mark them as completed.

## 1. The machine being deployed

This is the **Theory of the One / CRAM** continuum track. NINE65 is not the runtime architecture for this work.

The primary frame remains the ordered, immutable Safe Basis

`S6 = (2,3,5,7,11,13),  M = 30,030.`

No prime-power compute lane is introduced. Arbitrary positive composite moduli are valid as requested target moduli or dependent same-source observation moduli; they do not become new primary lanes. The distinction matters: a query modulo 49 is a legitimate target, while a new primary lane modulo 49 is not part of the CRAM design.

The working role map follows the cross-domain role taxonomy already recorded in Astrology Remastered:

| Tier / role | Primary coordinates | CRAM use in this track |
|---|---|---|
| Fabric | 2, 3 | parity, triadic structure, integrity of the observation frame |
| Measurement | 5, 7, 11 | Ramanujan congruence structure, bridge observations, shadow reading |
| Boundary | 13 | capacity and boundary observation |

The role taxonomy specifically distinguishes the partition-congruence family `{5,7,11}` from the boundary role 13. The square-law experiment also uses 13 as a target residue coordinate. Those are two different classifications: 13 can participate in the square-law target family without becoming a partition-congruence structural lane. Likewise, “13 is the boundary” is a role statement, not a statement that no primes exist after 13.

The shadow role of 11 is retained. It is not forced to imitate the same short multiplier formula used on 5, 7 and 13: the square-law evidence says the 11-family needs the whole operator treatment.

Sources: [Astrology Remastered role taxonomy](https://github.com/Skyelabz210/astrology_remastered/blob/main/project/src/core/safe-basis.js) · [shadow/closure axes](https://github.com/Skyelabz210/astrology_remastered/blob/main/project/src/core/shadow-spine.js) · [fixed-primary CRAM winding contract](https://github.com/Skyelabz210/Theory-of-the-One/blob/main/docs/WINDING_ENGINE.md).

## 2. Generalized K-elimination is the target-read engine

Let the source be represented by authentic same-source readings

`r = X mod M`, `s = X mod A`.

Set

`d = gcd(M,A)`, `a = A/d`, `m = M/d`.

The overlap gives `d | (s-r)`; after dividing by the full gcd, `gcd(m,a)=1). Therefore the only inverse required is the ordinary Euclidean inverse of `m` modulo `a`:

`K mod a = ((s-r)/d) * inverse(M/d, A/d) mod (A/d).`

This covers adjacent, star, coprime, non-coprime and composite anchors. There is no Fermat inverse and no prime-only assumption. The adjacent case `A=M+1` collapses to one subtraction because `M ≡ -1 mod (M+1)`.

For a requested target modulus `b`, define

`h_b = b/gcd(M,b).`

The source target is read directly by the fifth operator:

`X mod b = (r mod b + (M mod b) * (K mod h_b)) mod b.`

The target is readable from one anchor exactly when `h_b` divides that anchor's reduced precision `A/gcd(M,A)`. A sufficient observation for every individual target is `A=M*h_b`; then `gcd(M,A)=M` and the quotient observation gives `K mod h_b` directly. This is a **dependent composite observation**, not an additional compute lane.

An exact integer winding is a separate, stronger query. A finite residue class determines `K mod a`; it determines the integer `K` only when a declared interval/window selects one representative. A fixed pair of finite moduli cannot decode an unbounded integer quotient for every integer. Arbitrary precision therefore means: for each finite target/precision request, obtain the corresponding authentic same-source view and answer that finite query exactly. It does not mean one finite frame somehow contains every unbounded digit.

The Lean sources already state these distinctions:
- `IntegerSpecialization.query_quotient_congruence`, `nonunit_query_of_decomposition`, `nonunit_chart_target_lane_transport`, and `target_projection_of_period_dvd`.
- `WindingEngine.transduction_lane_iff`, `transduction_from_sister`, and `selected_target_accessible`.
- `CoupledAnchors.combined_kernel` gives the exact observation kernel for an anchor collection.
- `IntegerSpecialization.no_unbounded_pair_quotient_decoder` proves the finite-pair limitation.

The producer still has to bind source/event and preserve phase relations. Theorems about the projection formula do not authenticate an arbitrary live stream.

## 3. UniversalLift supplies the reduction criterion

The central theorem is not “reconstruct the whole lift.” It is:

> A requested target is observable from the current observations exactly when every ambiguity invisible to those observations is also invisible to that target.

For observation map `B` and target map `C`, the criterion is

`ker(B) ⊆ ker(C).`

Equivalently, every pair of admissible source states with equal observations must have equal target values. Full lift recovery is just the special case where the target is the entire source coordinate.

This makes the execution order target-first:
1. name the requested output;
2. determine which source differences the current packet cannot distinguish;
3. check whether those differences can change the requested output;
4. if not, project the target immediately;
5. if yes, use a witness to request the next observation that separates the target.

The current `UniversalLift.lean` proves the abstract kernel/factorization criterion. It does not yet define a finite coefficient matrix, a matrix norm, or an SVD. A concrete observation map must be chosen before a matrix decomposition is meaningful.

## 4. Ramanujan's square-law family is a candidate lift operator

The 26 December square-law record defines the law class by `(-A/l) = -1` and follows the square-preserving address move `A -> q^2 A`. For lanes 5, 7 and 13, one multiplier formula applies across the specified law class. The 11-family is different: the report says it needs the whole operator, not the same one-multiplier shortcut.

For the multiplier `m`, the full recurrence multiplies the contributions of its prime-power factors. The important correction is the third term when `q^2 | A`. The recorded complete-law tests show:

| Lane | Full single-prime checks | Cases with `q² | A` | Full-law mismatches | Mismatches without the third term |
|---:|---:|---:|---:|---:|---:|
| 5 | 60,800 | 658 | 0 | 550 |
| 7 | 90,322 | 2,228 | 0 | 1,855 |
| 13 | 117,325 | 2,926 | 0 | 2,720 |

The corresponding recursive pair checks are 63,365 / 95,437 / 124,536 with zero full-law mismatches. The 14-rung ladder file was reproduced in its reported columns, and one-prime-at-a-time stepping matched both forward and reverse order on its recorded rungs.

**Important boundary:** the square-law report explicitly says no CRAM configuration was run, no contract module was loaded, and the four admission controls were not shown. Its CRAM-instance node T16 is still pending. It is exact lane-wise evidence for the square-law arithmetic; it is not yet a CRAM producer-to-consumer deployment result. Most large direct partition-number comparisons are also beyond the available exact tables or use a labelled Rademacher numerical baseline.

Sources: [square-law report](https://github.com/Skyelabz210/Theory-of-the-One/blob/main/evidence/current/open-nodes-2026-12-26/square-law-files/REPORT.md) · [full-law summary](https://github.com/Skyelabz210/Theory-of-the-One/blob/main/evidence/current/open-nodes-2026-12-26/square-law-files/complete_law_summary.csv) · [registered test nodes, including pending T16](https://github.com/Skyelabz210/Theory-of-the-One/blob/main/evidence/current/open-nodes-2026-12-26/square-law-files/test_nodes.csv).

## 5. SVD diagnostic: three modes remain visible in the sample

The abstract UniversalLift file has no finite matrix to decompose. To make an initial diagnostic, I formed a 3-by-24 matrix from the tracked `baseline_mini_ladder.csv` sample:

- rows: the exact square-law output residues modulo 5, 7 and 13;
- columns: its 24 recorded multiplier/address samples;
- embedding: centered residue representatives, divided by their lane modulus, so each row lies in `[-1/2,1/2]`.

The diagnostic gives:

| Mode | Singular value | Share of squared singular mass |
|---:|---:|---:|
| 1 | 1.8652718 | 51.1515% |
| 2 | 1.2959706 | 24.6925% |
| 3 | 1.2818159 | 24.1560% |

The first three sample columns also have the exact rational determinant `-1/455` in this centered embedding. Thus this particular 24-point matrix has rank three over the rationals; it does not collapse to one common numerical mode. The three target lanes remain independently visible in this sample.

This is a diagnostic, not an exact modular-rank theorem. Centered representatives define a chosen real chart of residue classes; another lift of those classes can change an ordinary real SVD. The CRAM proof step is still the exact kernel test in each declared modulus (or an exact integer/module presentation such as Smith normal form). The SVD can suggest a candidate fit or ordering of observations, but it cannot decide modular equality, invertibility, or target observability.

Reproduce with:

`python3 tools/diagnostics/svd_square_observables.py`

The exact input snapshot, SVD output and interpretation boundary are also recorded in [the replay receipt](../evidence/current/continuum-squarelift-observability-2026-12-27/REPLAY.md).

## 6. Residue-fiber 3-SAT: use SAT to find what the packet cannot see

The Theory repository does not yet contain a deployed 3-SAT residue-fiber runner. The proposed continuum integration is different from routing the existing NINE65 gate implementation.

Let `F(x)` be the admissibility formula for a construct, `B(x)` its current CRAM observation packet, and `T(x)` one requested target variable or target expression. Build the two-copy witness formula

`F(x) ∧ F(y) ∧ [B(x)=B(y)] ∧ [T(x)≠T(y)].`

- **UNSAT:** no two admissible states share the current observations while disagreeing on the target. The target is determined and can be projected without reconstructing the full state.
- **SAT:** the solver returns two explicit admissible states with identical observations and different target values. That pair is the exact ambiguity witness. Use the witness and the UniversalLift kernel criterion to select the next observation.

For the square-law branch, the observation circuit must be built from the actual `A -> q²A` recurrence, including the third term when required, and the lane-specific operator family. The 5/7/13 multiplier rule is used only on its proved law class; 11 uses its separate whole-operator map; 2/3 preserve the fabric constraints; 13 retains its boundary role. Modular constraints are encoded exactly and converted to 3-CNF with Tseitin variables. No invented quadratic-index signature is substituted for the Ramanujan law.

The performance experiment must avoid materializing the whole assignment set. It should ask target queries early, propagate residue constraints, and instantiate additional observations only on SAT collision witnesses. Record formula count, target queries, satisfying assignments or search nodes, residue-operator calls, fallback observations, exact oracle agreement and wall-clock time against an exhaustive baseline. An UNSAT result proves the target is determined on the encoded domain; it does not by itself prove a speedup.

## 7. Zeta and the continuum boundary

The repository already gives a useful zeta connection: exact residue addresses route the Dirichlet series into finite residue classes and Hurwitz-zeta components in its domain of convergence. The same-source mod-17 reading supplies the order-34 address. That is exact arithmetic routing.

It is not yet a statement that the nearby residue-zero classes are the nontrivial zeros of `ζ(s)`, nor does it prove analytic continuation or identify critical-line zeros. Those require a separate analytic map from the CRAM observables to the complex zeta function. Keep the zeta-zero interpretation as a research hypothesis until that map is constructed and checked.

## 8. Reproducible checks added on this branch

- `tools/check_generalized_k_target_transport.py`: fixed S6 primary, signed source values, arbitrary target moduli, same-source composite anchors, generalized gcd reduction, target projection, and explicit unreadable-target alias witnesses. No source integer or full winding enters the projection helper.
- `tools/diagnostics/svd_square_observables.py`: the offline 24-point SVD diagnostic above. It is quarantined outside the CRAM runtime and formal proof path.

The exact K test is designed to check both directions: a readable target projects correctly; an unreadable target has two source representatives with the same current anchor observations and different target residues. The target-specific universal anchor `A=M*h_b` supplies a single composite observation sufficient for any finite positive target.

A local exact-integer replay of the committed check logic on the fixed S6 frame checked **6,604** target-specific projections across **508** distinct target moduli, plus **1,859** projections through the twelve existing star/sister anchors: **8,463 total projections, zero mismatches**. Of those targets, 143 were individually readable from the existing anchor inventory and 365 required another same-source observation under the strict one-anchor policy. The checked-in script asserts these counts; the detailed run scope is recorded in [the replay receipt](../evidence/current/continuum-squarelift-observability-2026-12-27/REPLAY.md).

## 9. Closure sequence

1. Run the generalized target test and retain its exact receipt.
2. Implement the Ramanujan square-law producer over the unchanged S6 roles, with lane-specific operators and one atomic same-source/event observation packet. Do not treat the current square-law tables as already passing CRAM T16.
3. Add T05 overlap, T08b all-view update, O8 source/event, and T03f defect controls to the square-law producer. The full 5/7/13 target results and the 11 shadow operator must be produced as one declared heterogeneous state.
4. Add the two-copy residue-fiber 3-SAT witness path for target queries, using the exact square-law circuit.
5. Use SVD only to rank candidate real-valued sample fits; verify every claimed lift, factorization and target read with exact modular kernels.
6. Benchmark the target-first solver against exhaustive enumeration on the same generated corpus before claiming orders-of-magnitude improvement.

This makes the continuum path concrete: exact observation, target-specific transduction, exact ambiguity detection, and only then additional lift. The remaining open work is producer construction and execution benchmarking, not the generalized K-elimination identity.
