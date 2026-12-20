# Prime-dependent return clocks on an exact three-plane trajectory

Source: the archived center-chart equations in [prime observables](../README.md), with the independent conservative modular replay here. This is the grouped three-plane dynamics with background 10,000, not the continuum equations. A pole means a positive denominator valuation deficit after cancellation, not real blow-up.

## Same physical seed, different primes

Set `d=(2x,-x,-x)` and `J=(0,j,-j)`, with exact initial `(x,j)=(1,0)`. Reflection preserves this form. In the current scaled state, put `b_e=10000*p^e`, `B=p^beta` for the next scale bump, and `g=B*j²/[2(b_e−x)]`. The previous-minus-next update gives

    x' = B*(x−j)/2 + g,
    j' = B*(x−j)/2 − g.

The center plane has exact zero momentum, so its flux is zero even when its density is a p-adic nonunit. The [balanced small-data positivity estimate](../../cram-fluid-loop/real-decay/README.md) prevents a real zero density on the named inputs. After a pole, `e>=1`. On this homogeneous leading chart when x is a unit, both side densities are units and the slope `z=j/x` advances by

    T(z) = (1−z+z²)/(1−z−z²).

A zero denominator signifies next x=0 mod p; the numerator cannot also vanish for odd p, so next j is a unit. At this paired pole, scaling clears the exact valuation of `b_e−x`. The linear part now vanishes mod p and g is a unit, giving `x'=g, j'=−g mod p`. Hence the pole maps back to slope −1 **regardless of deeper pole depth**. Induction gives exact return spacing whenever this reset orbit revisits infinity.

- **Prime 11:** first input pole at 5, depth 2. Reset travels `10 → 3 → infinity`, so subsequent input poles occur every 3 collisions. Depth is not constant: the independent replay sees 2 at steps 5, 38 and 71, and 1 at the other sampled return steps through 80.
- **Prime 29:** same initial physical seed, first input pole at 5, depth 1. Reset travels `28 → 3 → 2 → 11 → 10 → 13 → 19 → 17 → 5 → infinity`, yielding spacing 10. The eight replayed poles through step 80 have depth 1; constant depth is not proved.
- **Prime 13:** the same symmetric seed never needs a bump; a certified affine mod-13 period of 3 begins at step 2. This is separate from the homogeneous projective case.

These spacing theorems concern exact trajectories. They do not bound how long the current finite-capacity chart keeps every requested output digit.

## Prime-class obstruction and reachability

In the homogeneous reflection chart a unit x can reach the pole only if `z²+z−1=0 mod p`. Its discriminant is 5. For primes p>5 with 5 a non-square (equivalently p≡±2 mod 5), the whole unit-x component is pole-free. For the split primes the existence of roots is **not** enough: the reset orbit must reach one.

At p=19, roots 4 and 14 exist, but reset follows the closed orbit `18 → 3 → 8 → 0 → 1 → 18`. This has an authentic positive realization: start at `x=6, j=1`, so the side density is `9994=19·526` and the paired pole is simple. The affine scaled leading state then repeats after 90 steps without further poles. `graphs.cjs` checks all 4,266 vertices of the symmetric projective graphs at the 44 primes from 5 to 199; infinity is coded by the integer p in its output. These are the projective graphs of the reflection component, not a classification of the full four-coordinate dynamics.

## Exact unit-cycle certificates on additional p13 seeds

The replay certifies each prefix with a conservative eight-digit initial observer, then cycles on the exact reduced four-coordinate map. When a cycle has only unit densities at every input, all terms reduce without division by a nonunit. Returning to the identical leading state with the same scale tag proves by induction that no later pole or p-adic precision loss occurs in these trajectories, not just that none was seen through a finite horizon.

| Initial (d0,d1,J0,J1) | Input pole | Exact mod-13 cycle |
|---|---:|---|
| (1,−1,0,0) | 2 | steps 3 → 63 |
| (3,−2,0,0) | 7 | steps 8 → 68 |
| (1,−1,1,0) | 1 | steps 2 → 62 |
| (2,−1,0,0) | none | steps 2 → 5 |

All statements concern exact recurrence, excluding implementation step-tag exhaustion. Different positive seeds or general nonsymmetric states need their own certification. A run may enter a symmetric *leading* class without the underlying exact trajectory being symmetric. Run `node cycles.cjs` and `node graphs.cjs`. No rounding, widened referee fed back, Garner, or full exact fraction in these replays. The recurrence is classical; see [the tie lemmas](../tie-lemmas/README.md) for the distinct Lean scope.
