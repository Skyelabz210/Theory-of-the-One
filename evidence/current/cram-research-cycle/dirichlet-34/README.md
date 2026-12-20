# Order-34 readout: quadratic Dirichlet coefficient fixture

Reuse the signed-source reader in Theory of the One at commit
`188aeb79622fe67f977327293eb6d133df54e72c`. The source is an integer n;
the actual observations are r = n mod 30030 and s = n mod 17. Compute
k = 15(s − r) mod 17 on demand and R = (r + 8k) mod 34. The existing
`source_readout_agrees_with_anchor` proves that this agrees with the
parity-plus-17 readout, and `source_readout` proves R = n mod 34.
No scalar winding is stored or reconstructed.

Let χ be the quadratic character modulo 17 and let ψ be the character
it induces modulo 34. In concrete terms, ψ(n) is χ(n) at odd n and zero
at even n. The added Lean theorem `route` shows the unchanged readout
supplies both coefficients on all signed inputs. The standalone replay
checks the quadratic-residue table against actual squares, multiplicativity
of both characters over their residue classes, and routing and weights
over one full combined period of 510,510 signed inputs.

Two controls separate the observations. Sources 1 and 30,031 share a
primary reading and both character weights, but route to different
order-34 classes (1 and 9). Sources 1 and 18 have the same mod-17 reading
and primitive weight, but the induced weights are 1 and 0 respectively.

## Analytic interpretation (classical)

For weights w modulo q, regroup the absolutely convergent series at
Re(s)>1 as q^(-s) sum from a=1 through q of w(a) times Hurwitz ζ(s,a/q),
then continue meromorphically. Write S_j = sum a^j w(a). The
[Hurwitz special-value formula](https://dlmf.nist.gov/25.11.E14) gives
L(0) = S_0/2 − S_1/q and L(−1) = −S_2/(2q) + S_1/2 − q S_0/12.
The moment triples for χ and ψ are (0,0,136) and (0,0,−272).
Consequently both L(0) values are zero, while L(−1,χ)=−4 and L(−1,ψ)=+4.
Independently, χ(2)=1, so deleting even terms multiplies L(s,χ) by
1−2^(−s), giving factor −1 at s=−1.

Lean verifies the routing, controls, integer moments, and cleared
Bernoulli numerators. The interpretation as analytic L-values is
classical, not proved by the new Lean file. This is a fixture, not a
claim about zeros, a mock-theta shadow, or source authentication.

## Replay

Run `python3 -I replay.py`. For Lean, use the pinned adapter checkout
with Lean 4.27.0-rc1 and Mathlib commit `3bdc7047b97538f795b725dc0713c28c0f53ed10`. Build `Order34Source`
in `adapters/MockThetaAnalytic` and run
`lake env lean -DwarningAsError=true /path/to/DirichletReadout34.lean`
from that directory. Compare the attached axiom and replay logs.
