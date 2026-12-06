# A conserved, symmetry-compatible alias in the finer pressure read

## Exact scope

Take the actual N=16 four-collision endpoint of the two-mode fixture in [the refined replay](../offaxis-refined-capacity/README.md). Keep the density at every site, the phase field, and the source grid. We exhibit an alternate **endpoint** with identical finite residue readings, exact pointwise kinetic energy, total mass/momentum, and the same inversion/shifted-swap relations, but different real stress pressure in both off-axis modes. The alternate endpoint is not claimed to be reached by evolving the fixed original launch, nor does this rule out a source-derived height or another observable. It rules out deducing the absolute scalar from these finite readings and macroscopic/range constraints alone.

## Construction

Choose the generic four-site orbit generated from site 1: sites 1, 15, 152, 120 in row-major order. Keep density fixed. At the representative rotate only its two momentum components by the rational unit circle map with tangent parameter s:
```
c = (1−s²)/(1+s²),  h = 2s/(1+s²)
(Jx,Jy) -> (c Jx−h Jy, h Jx+c Jy).
```
At other orbit sites apply the prescribed inversion and shifted-swap transforms to the rotated momentum. This preserves all orbit/stabilizer conditions, since the representative has no nonidentity stabilizer. The momentum still sums to zero by inversion. The density and each squared momentum norm stay exactly unchanged, hence pointwise and total kinetic energy also stay unchanged.

Let B=11^20·193³·998244353³·2013265921³. For any nonnegative integer k choose s=B/(1+kB). The parameter is zero modulo every listed lane period; its denominator and 1+s² are units there, so c=1 and h=0 as residue reads, including every field word, not just the target. This construction also applies to any larger finite set of admissible lane periods by taking their common multiple. The replay checks every field word at the main 11^20 cap and computes the change at 11^21. Agreement in the other listed periods follows from the displayed rational identity, not from reconstructing physical pressure independently in those rings.

## Exact pressure change

For either mode let X=q·J and Y=q_y Jx−q_x Jy at the representative. The change in squared directional momentum is
```
X_new² − X² = 4s(Y−sX)(X+sY)/(1+s²)².
```
The oracle-free unit test uses exact lane values: X, Y, the original density, and the cosine are all units at prime 11 here. Thus s has valuation exactly 20 and the two other factors are units. The pressure coefficient receives four copies of the orbit contribution, with the same fixed phase and density. The stress multiplier is also a unit at 11. Therefore the pressure changes at precisely the first unread base-11 digit in both modes. The independent full-grid pressure sum in the replay confirms the four coefficient deltas (2,3,3,2) and (8,6,2,9) at that digit. These are the coefficients of (pressure change)/11^20 modulo 11 in the published quartic phase chart.

Taking k arbitrarily large makes s arbitrarily small without changing these conclusions. Because the original endpoint and the tested outgoing equilibrium populations have strict positivity on the fixture, sufficiently small rotations stay in that positive open set. Each original pressure scalar has quartic degree; no rational endpoint of a directed dyadic enclosure can equal it. The nonzero perturbations can therefore be taken small enough that **both exact pressures still lie inside the same published real enclosures**. The same argument applies simultaneously to the finitely many conjugate enclosures in the independent separable run: conjugate an exact algebraic perturbation, take its same rational s small enough in every real embedding, and use strict interior here because each pressure conjugate is also degree four. A finite high-accuracy interval plus fixed-lane residues and conserved quantities is still not an exact lift without source-binding/height restrictions.

Run `node energy-alias.cjs` for the four test parameters and exact digit receipts.
