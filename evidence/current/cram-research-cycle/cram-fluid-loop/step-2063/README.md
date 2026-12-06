# FL-THETA-2063: one missing direction at the first chart refusal

Baseline: `prime-observables/bundle/chart.py` (blob `9b4c99dc086acca080edde42d8563a7e9924dd35`). This is the balanced three-plane integer-residue chart, not the earlier plain 320-digit chart or the pressure-pair chart. Plane labels below are zero-based.

| Capacity / target | Step 2050 | Step 2053 | Step 2062 | Step 2063 |
|---|---:|---:|---:|---:|
| 252 / 6 | 6 | 6 | 6 | 5 (refusal) |
| 390 / 144 | 144 | 144 | 144 | 143 (refusal) |

Both fields and pressure contrasts have the displayed depths. The original pulse is advanced once per profile, with no trace fed back, no capacity growth, no rounding and no full-fraction reconstruction. The readout refuses the requested last digit, not the entire output.

## Which digit is missing

In independent coordinates `(d0,d1,J0,J1)`, both carried uncertainty modules at input 2062 are
```
11^a (span{(1,1166,9038,8866), (0,1331,2662,2662)} + 11^4 Z_11^4),
```
where `a=6` or `144`. The scale tag is 502. Density valuations are `(1,0,0)`, momentum valuations are `(0,0,0)`, and the next scale bump is 1. The pole is at plane 0. Adding the first generator times `11^a` leaves the full carried packet's admissible coset and valuation tags unchanged in the sense that both sources belong to the same coset. Its exact next-output difference, in units of `11^(a−1)` modulo 11, is
```
(d0,d1,J0,J1,g0−g2,g1−g2): (1,5,0,5,5,0).
```
The second generator and all four trailing-module axes have zero difference in this digit. The two sources therefore agree on all the lower output digits. This is a rank-one ambiguity in the **full carried enclosure**, not just an alias in a scalar residue and not merely a conservative refusal threshold.

## Why the alias is exact

Let `rho0=11*u`, with `u` a unit, and use the scaled pole flux `G0=11*J0^2/(2*rho0)`. For an admitted shift `δrho0=11^a*t`, the change of its denominator unit is `11^(a−1)*t`. For unit `u`, the identity
```
(u+h)^(-1) − u^(-1) = −h/(u*(u+h))
```
makes the change of `G0`, divided by `11^(a−1)` and reduced mod 11, equal to `−J0^2*t/(2*u^2)`. Perturbations of `J0` have depth at least `a`, so they do not enter this output digit. The other two fluxes have unit densities and also cannot change it. The exact local modular evaluator gives `−J0^2/(2*u^2)=5 mod 11` on both centers. The update applies coefficients `(−2,1,0,1,1,0)` to that pole flux in the reported field/contrast coordinates. Thus the difference direction is the same throughout the coset, as its source-unit reads and leading flux coefficient are unchanged there. The first generator gives `t=1`, and the remaining generators have `t=0 mod 11`. This proves that one digit, namely the first generator's coefficient mod 11, is necessary and sufficient **locally**. It can equally be read as the unknown digit of `d0` at depth `a` relative to the chosen center.

The alias need not rely on nonphysical giant integer representatives. For either finite modular witness, divide its four coordinates by a sufficiently large positive unit of the form `1+11^B`, with `B >= cap`, then apply the common physical scale `11^(−502)`. The represented state remains balanced and has arbitrarily small perturbations of the positive background density. The unit preserves all reads through `cap`; the output still separates by the same local calculation. These are admissible local inputs, not two continuations from the same exact seed.

## What can still be read

At target width the chart can distinguish all linear contrasts annihilating this vector. Examples are `J0`, `g1−g2`, and `d1−5*d0` modulo the target power. It cannot recover the full-width field from this packet alone. A same-capacity producer would have to preserve the missing source digit before it was discarded (or prove the exact seeded trajectory excludes the alias by an additional invariant). No producer or indefinite fixed-memory result is established here.

The independent integer evaluator uses the two component update equations explicitly and divides out the known powers of 11 before taking unit inverses. It uses the chosen chart center only for the local witness, never as a substitute for an exact physical full state. Run `python3 replay.py` in this directory (the script loads the adjacent archived chart). No general Navier–Stokes claim.
