# Continuum square-law observability — local replay receipt

**Date:** 27 December 2026  
**Branch:** `cram/continuum-squarelift-2026-12-27`  
**Scope:** Research controls only. No production CRAM producer, hardware benchmark, full continuum proof or 3-SAT integration is claimed.

## 1. Generalized K-elimination / target transport

The committed check is `tools/check_generalized_k_target_transport.py`. A local replay of its arithmetic on the fixed primary `S6={2,3,5,7,11,13}`, `M=30,030`, used 508 target moduli and thirteen signed source fixtures, including negative values and values around ±10^30.

Results:

- 6,604 target-specific projections using the sufficient same-source anchor `A=M*h_b`, where `h_b=b/gcd(M,b)`.
- 1,859 projections through the twelve currently listed star/sister anchors.
- 8,463 total projections, zero mismatches.
- 143 targets individually readable by one of the existing anchors.
- 365 targets require another authentic same-source observation under the one-anchor/no-join policy.

The target-specific observation is a composite observation modulus; it is not a new primary compute lane. The test uses only gcd, exact divisibility after gcd reduction, extended-Euclid inverse on the reduced modulus, and target-sized projection. It does not use factorization, Fermat inverse, Garner, mixed radix, stored K or a scalar source reconstruction.

For a target not covered by one existing anchor, the check constructs an alias witness: two source values agree on the primary and that anchor but differ modulo the requested target. This demonstrates why another same-source observation is required; it is not a failure of the projection theorem.

## 2. Square-law SVD diagnostic

The committed diagnostic is `tools/diagnostics/svd_square_observables.py`. It was replayed against the exact 24-row `baseline_mini_ladder.csv` snapshot.

Input matrix:
- three rows: square-law output residues modulo 5, 7 and 13;
- 24 columns: the recorded ladder samples;
- each residue is mapped to its centered representative and divided by its modulus.

Observed output:

```text
rows=24 lanes=(5, 7, 13) matrix_shape=(3, 24)
exact_first_minor=-1/455
singular_values=1.865271799,1.295970624,1.281815882
energy_share=51.1515%,24.6925%,24.1560%
diagnostic_rank=3
```

Every sister-455 value reduces to the three lane readings in these 24 rows. The exact first 3-column minor is nonzero, so this particular centered rational embedding has rank three. This is a finite-sample linear-algebra diagnostic only. The SVD is over a chosen real embedding of centered residue classes; it is not a modular-rank theorem, not an SVD of the abstract `UniversalLift` type, and not evidence that the full continuum lift has rank three. Exact modular kernel inclusion remains the proof criterion.

## 3. Ramanujan square-law integration boundary

The square-law evidence report records exact modular arithmetic on lanes 5, 7 and 13, the complete third-term correction when `q^2 | A`, and the composite 455 comparison. It explicitly records that no CRAM configuration was loaded and that the contract controls were not run. Its T16 CRAM-instance integration item remains pending.

The producer integration still needs to:
1. read the same source/event across S6 and dependent observation views;
2. execute the lane-specific square-law operators, including the third term where required;
3. keep lane 11 on its distinct whole-operator/shadow route;
4. enforce T05, T08b, O8 and T03f before accepting the heterogeneous result;
5. prove the operation-specific shared quotient/update law.

## 4. Residue-fiber 3-SAT status

No Theory-of-the-One 3-SAT residue-fiber runner is claimed by this branch. The documented next step is the exact two-copy ambiguity query

`F(x) ∧ F(y) ∧ [B(x)=B(y)] ∧ [T(x)≠T(y)]`.

SAT returns a pair of admitted states that share the current observation packet and disagree on the target; UNSAT establishes that the target is constant on each observed fiber. The Boolean circuit for `B` must be built from the actual Ramanujan square-law recurrence, with lane-specific maps. It must not use an invented substitute signature.

## 5. Reproduction commands

From the repository root:

```sh
python3 tools/check_generalized_k_target_transport.py
python3 tools/diagnostics/svd_square_observables.py
```

The SVD diagnostic requires NumPy. Neither command modifies the CRAM runtime or formal declarations.
