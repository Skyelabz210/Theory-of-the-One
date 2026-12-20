# One residue digit predicts deep pressure poles

This is the exact reflection-symmetric three-plane trajectory, not a claim about the general fluid. It refines the [prime-dependent return clocks](../prime-orbits/README.md) on the same physical seed `d=(2,−1,−1), J=0` and background 10,000. Here “deep” means side-density valuation at least two, with side momentum a unit. Every result is on the evolving exact trajectory under the positivity bound in the return-clock proof.

- At **prime 11**, true poles occur at inputs 5, 8, 11, … . The deep poles are **exactly the inputs 5+33k**, for k≥0. The depths are not always two: the exact finite replay already sees depth three at 104 and 467.
- At **prime 29** on the same seed, poles occur at 5, 15, 25, … and **every pole is simple**. The first two are settled by the exact prefix; from 25 onward the return law proves this without a horizon.
- The next-depth read is one base-p digit. At 11 it carries forward; at 29 the return map erases it. This is a verified *observable*, not a replacement for the full state or a claim that a fixed-memory fluid solver never refuses.

## The read and how it updates

In the symmetric chart write `d=(2x,−x,−x), J=(0,j,−j)`. At a paired pole put `R=b_e−x`, `b_e=10000*p^e`, `r=v_p(R)>=1`, and `u=R/p^r`. Here j is a unit, and the exact pole update is

    x_plus = p^r*(x−j)/2 + j²/(2u)
    j_plus = p^r*(x−j)/2 − j²/(2u).

Read the **normalized depth digit** `H=(R/p)*j^(-1) mod p`. An authentic R modulo p² and j modulo p suffice. H=0 iff the paired pole is deep; this does not distinguish depths 2 and 3. From `z_plus=j_plus/x_plus`, the sum identity above and `x_plus = j²/(2u) mod p` give

    (z_plus+1)/p = −2H mod p.

The condition that the **post-pole** scale exponent is at least two matters: when it holds, the public background vanishes modulo p², and between poles the scaled reflection map is, for current x a unit,

    F(x,j)=((x−j−j²/x)/2, (x−j+j²/x)/2).

Reduce this map modulo p² for the L unit updates before the next pole (L=2 at 11, L=9 at 29). The intermediate x values used as divisors are units by the first-digit return-clock proof. Let `X(z), J(z)` be the final coordinates after those updates from (1,z). Define

    C = X(−1)/p mod p,
    D = X'(−1) mod p,
    J = J(−1) mod p.

The first digit vanishes in X and J is a unit. The derivative may be read using a square-zero variable or the exact identity `(a+p*b)^(-1)=a^(-1)−p*b*a^(-2) mod p²`. Scaling out x_plus, the next normalized digit is

    H_next = (−C+2D*H)/J mod p.

| Prime | L | C | D | J | Exact return |
|---|---:|---:|---:|---:|---|
| 11 | 2 | 8 | 5 | 10 | H → H+8 mod 11 |
| 29 | 9 | 7 | 0 | 5 | H → 16 mod 29 |

At 11 the first paired pole has depth two, so H=0 and the post-pole scale exponent is two. Addition of 8 runs through all eleven digits; H=0 recurs every eleven poles. The projective return period is three, so the depth threshold recurs every 33 collisions. At 29 the first pole raises the scale exponent only to one; the first return is therefore *not* governed by the displayed homogeneous digit law. The replay reads H=21 and 17 at inputs 5 and 15. The second bump raises the scale exponent to two, and the constant-map law applies forever thereafter. This early nonhomogeneous return is a control, not an exception hidden by changing the indexing.

## Separating controls, replay and scope

At 11, the exact small balanced local inputs with e=2, j=1, x=−33 versus x=−11 agree modulo 11 in all four field coordinates, have the same exact initial simple-pole tag, and give H=3 versus 1. The next poles have depths two versus one. Thus current pole timing and depth tags alone do not replace the lost digit. The mirrored p29 control starts with distinct H=1 and 2; both return to H=16. These are local inputs, not alternative continuations of the same exact seed.

`node replay.cjs` checks the derivative calculation, all 480 local input controls across three scale exponents and four unit momenta, and 256 qualifying return comparisons against the exact modular four-coordinate update through input 600. The original sample uses a conservative 260-digit independent reference that never supplies digits to the one-digit recurrence. No rounding, full fraction, or Garner reconstruction is used. The one-digit recurrence gives a perpetual threshold read *once its entry and symmetry are established*, not indefinite capacity for the physical fields. A second-lift question remains: does a separate digit predict depth ≥3, and can it be carried without widening?
