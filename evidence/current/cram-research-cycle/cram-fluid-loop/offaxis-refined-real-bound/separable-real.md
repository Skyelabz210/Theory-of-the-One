# Independently enclosed real phase readings at the N16 fluid checkpoint

Same two planar modes a=(1,2), b=(2,1), velocity amplitude ε=1/32, unit square, ν=1/48, N=16 and Δt=8/N². The checkpoint at t=1/8 is four stream/collision updates. Inputs are generated independently from the specified source, not copied from the earlier real comparator or from a modular lane result. For clarity this is a real reference/certificate, not the residue-domain producer and not a real lift from finite residues.

## A separable independent reference

At z-invariance and full relaxation, the D3Q19 xy-projection gives the tensor weights w(eₓ)w(eᵧ) with w(0)=2/3 and w(−1)=w(1)=1/6. Define A_k^x f(x,y)=sum_e w(e) e^k f(x−e,y), where e^0=1, and A_l^y analogously. From the equilibrium polynomial write E=ρ−3(Jₓ²+Jᵧ²)/(2ρ), X=Jₓ²/ρ, Y=Jᵧ²/ρ and Z=JₓJᵧ/ρ. The streamed (`h,l`) moment is exactly

```text
A_h^x A_l^y E
 + 3 A_(h+1)^x A_l^y Jx + 3 A_h^x A_(l+1)^y Jy
 + (9/2) A_(h+2)^x A_l^y X + 9 A_(h+1)^x A_(l+1)^y Z
 + (9/2) A_h^x A_(l+2)^y Y.
```

The independent implementation applies these one-dimensional operators in succession. It never forms the outgoing 19 populations or uses the prior benchmark's grouped collision. Moment conservation is algebraic: weights sum to one, first and third moments vanish, and the second moment is 1/3; the quadratic mass and momentum changes therefore cancel. The accumulated enclosures separately contain the exact conserved totals (256,0,0) every step. Positivity is certified at every collision and in all four embeddings: density has a positive lower bound and 3|u_lattice|²<1. The equilibrium bracket is ≥1/2−(3/2)|u_lattice|² since 1+3z+(9/2)z²≥1/2; combined with positive weights this bounds every outgoing population away from zero.

All interval endpoints are dyadic integers over B=2^96; each primitive operation encloses the exact real operation with Euclidean floor/ceiling. The source cos and sin use cos(π/8)=√(2+√2)/2 and sin(π/8)=√(2−√2)/2, then exact angle addition. In embedding ζ→ζ^g, cos(θ) becomes cos(gθ), and sin(θ) becomes (−1)^((g−1)/2) sin(gθ), inherited from i=ζ⁴. All four respect the equilibrium launch and the exact launch stress amplitudes −1/2048 and −9/2048. The subsequent real pressure reading is −2 times the spatial mean of (q·u_physical)^2 cos(2πq·x) divided by |q|²; u_physical=2 u_lattice on this mesh.

## Results and phase-positive control

At t=1/8 the two physical g=1 pressure coefficients are contained in:

- q+=(3,3): [−13938201683260737016029666, −13938201683260737016029613] / 2^96 (width 53/2^96, display ≈−0.00017592483835216153).
- q−=(−1,1): [−121747973438202717874496380, −121747973438202717874496207] / 2^96 (width 173/2^96, display ≈−0.0015366754645645487).

All four conjugates of both coefficients are negative, but strictly separated. Ascending order is g=7,1,3,5 for q+ and g=1,7,5,3 for q−. The rational threshold −1/1000 separates g=1 for q− from all three other conjugates. Thus sign, physical-equilibrium positivity and the two launch pressure amplitudes do not by themselves select the physical phase embedding; the independent real phase supplies this additional information. The certificate bounds the physical scalar by a small real interval; it does not identify integers in an algebraic coefficient lift from finite residue packets. Directed intervals should never feed back into the no-rounding residue trajectory.

Run `node n16-separable-real.cjs`. The existing result was rerun in BigInt; no double precision used for any field values.


The [physical-phase cross-check](separable-cross-check.json) stores both exact intervals; after bringing them to the same dyadic scale the independent 260-bit full-population enclosure lies wholly inside each 96-bit separable enclosure.
