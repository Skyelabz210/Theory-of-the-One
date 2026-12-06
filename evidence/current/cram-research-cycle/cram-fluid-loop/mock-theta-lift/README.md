# Mock theta pressure lift: no rounding on the original three-plane input

Baseline: [acoustic quantum obstruction](../acoustic-quantum/README.md), revision `3a7521afa1f56175ae30de4ca72c57885e0e32aa`. Run `node replay.cjs`. This is a classical derivation and exact BigInt replay, not a new Lean build. Positive densities in the fixture clear the reciprocal precondition.

## Change the represented object, not the carry

Use the original physical pulse d=(1,−1,0), J=0. Let L denote the exact linear collision-and-streaming map whose outgoing minus deviation is (d−3J)/6, with S the cyclic shift and D=S−S⁻¹. Use authentic residues of the degree-tagged numerator U_t=(6L)^t U₀ and the public exact scale 6^t. Neither operation requires dividing by six in a residue lane. The integer invariant forbids zero for an integer-valued trajectory on the original quantum, not for this rationally tagged state.

On three planes for zero-sum d and J, S+S⁻¹=−I and D²=−3I. Directly substituting the exact group flux gives A=6L=[[3I,3D],[D,−3I]], hence A²=0 on that subspace. The physical readout (U_t,6^t) is (1/2,−1/2,0; 1/6,1/6,−1/3) at step one and exactly zero at step two. The proof does not extend A²=0 to other row sizes or to nonlinear collision.

## Use Ramanujan's unaltered series in the packet

Let F(z)=Σₖ z^(k²)/∏_{j=1}^k(1+z^j)^2, with constant coefficient 1. Encode the numerator-coordinate stream as W(z)=F(z)ΣU_t z^t. The denominator tag stays bound to its degree. Demultiplex on each lane by U_t=W_t−Σ_{j=1}^t f_j U_(t−j), requiring only modular additions and multiplications, even in lanes 2 and 3. Recursively substituting proves this is the exact inverse over every coefficient ring. For the linear subspace the packet comes directly from W_t=f_t U₀+f_(t−1) A U₀, where f_(−1)=0: the mock theta packet keeps emitting higher-degree coefficients, but they decode to zero physical state. The test explicitly rejects treating those coefficients as the state itself.

The lane coefficient generator uses formal multiplication by each reciprocal factor's exact series; no normalization or renaming of F. Independently cross-checked parity through degree 64 with the odd-product route in [ShadowParity.lean](https://github.com/Skyelabz210/Theory-of-the-One/blob/188aeb79622fe67f977327293eb6d133df54e72c/adapters/MockThetaAnalytic/ShadowParity.lean). The unaltered F is the actual packet transform, but this proof only needs its constant term to be 1 for inversion. The denominator tag, not the mock theta transform by itself, removes the integer representational restriction. No claim of a unique transform, analytic shadow/pressure identification, or empirical advantage over an identity packet.

## Nonlinear: carry the nonzero reading, not a rounded zero

At the first step J₀=0 so the full nonlinear update agrees with the above. At step two the true correction is (Δg,Dg), where gᵢ=Jᵢ²/(2ρᵢ) at step one. Its local factors are a=(60003,59997,60000); gᵢ=uᵢ²/(12aᵢ) with u=(1,1,−2). An independent normalized-rational oracle computes all six nonzero outputs; in addition, native unit-chart evolution reproduces the modular histories on 13,17,19 and refuses nonunits rather than inventing reciprocals.

A second route works even on nonunit lanes. Keep the denominator factored and compute the local numerator of gᵢ as uᵢ² times the product of the *other* two a factors, all reduced lane by lane. Stream those numerators to obtain the pressure/momentum outputs with denominator tag 12a₀a₁a₂. The degree-0,1,2 numerator packet has tags 1,6,12a₀a₁a₂ respectively; F encodes and decodes these degrees without mixing the denominator semantics. Nothing in the operator rounds or requires that the denominator be a unit. This is one local stencil's exact denominator, not a shared denominator carried through a trajectory.

The numerator has |n|≤16·60003². Read it only at the declared boundary with primary M=30030 and fixed sister (M+1)². Because M(−(M+2))≡1 mod (M+1)², the phase subtraction gives K mod (M+1)², and the certified signed window fixes the unique numerator. This branch's mod 17 is independent of the reconstruction. All six step-two rational outputs agree with the oracle, including the one small momentum component 1/7199999982. The generic unit-chart check used mod 17 as an ordinary successful lane in a separate replay, not as the reconstruction input.

## Next gate

Finite fixtures establish exact representability, not economical indefinite nonlinear evolution. Test local factoring/rebasing without scalar materialization at each step; measure denominator and packet growth independently of numerical error. Use the rounded runs only as negative controls. No all-time or continuum inference.
