# Exact precision rule at a common depth-one pressure pole

For the three-plane grouped collision, let p be an odd prime different from 3, A_i the three scaled densities, and J_i the scaled momenta. Suppose v_p(A_i)=1 on the whole admissible packet and at least one J_i is a unit, so the common scale bump is exactly one. Write a_i=A_i/p and G_i=J_i²/(2a_i). All inverses below are of units.

## What the packet actually determines

Let h≥2. If two representatives have δA=p^(h+1)α and δJ=p^hγ (componentwise), their pressures agree mod p^h. More precisely, modulo p^(h+1),

    δG_i = p^h [(J_i/a_i) γ_i − (J_i/a_i)² α_i/2].

The formula follows by multiplying the linear inverse expansion by a_i+p^hα_i: the discarded term is divisible by p^(2h). This gives both an exact h-digit algorithm (use the received A mod p^(h+1) and J mod p^h) and an extra-digit test: a linear pressure row gains a digit if and only if it annihilates the image of every admissible direction in this formula. For an output read that is a rational function with unit denominators after collision, use its first derivative on the corresponding output directions. The linear transport terms are multiplied by p at this pole, so they contribute zero to the h-th digit of the *difference*.

For the actual step 2111 input on both original nonsymmetric profiles, h=w−1, with w=6 or 144. The entire inherited uncertainty is in the density kernel mod 11 before factor removal. The induced pressure direction is (6,0,5) mod 11; the state direction is (4,0,5,1) and the outgoing velocity direction is (6,10,2). The row (1,0,−1) still sees a nonzero shear difference; the row (2,−1,−1) kills it. As the independent [whole-packet replay](../step-2113-full-width-observables/README.md) shows, d1 also retains width w at output 2112, and u2 retains that width at 2113. This replay adds a pressure observable: P=(G1−G2)−6(G0−G2). The contrast directions are (1,6), so this read also retains width w. The small profile gives 557365 modulo 11⁶. Across 127 alternatives per profile all eleven next digits occur; the first pair changes the next digit by 4.

## Same-budget adverse control

The control deliberately changes the packet geometry: add c·11^(w−1)(1,−1,0,0) to (d0,d1,J0,J1), c=0,…,10, directly at the same step-2111 input. This conserves the density sum, keeps all three depths and the scale bump unchanged, and uses the same nominal precision budget; it is **not** a member of the original packet. Now factor removal divides a density perturbation at width w−1 by 11. The first changed digit can be at exponent w−2, with pressure direction −(J_i/a_i)² δA_i/(2·11^(w−1)) mod 11. Momentum cannot cancel at this order.

Both profiles independently replay the same first changed digits for c=1: pressure contrast (5,0), outgoing fields (1,5,0,5), outgoing velocities (1,9,4), and outgoing adjacent-plane shear 8 and P digit 3, modulo 11 after dividing by 11^(w−2). All eleven values of the shear and P digits occur. The shear is therefore sharp at w−2 on this control (4 or 142 digits), versus w−1 (5 or 143) on the original packet. A depth tag alone cannot make that distinction. A separate momentum-only perturbation 32·11^(w−1) in J0 (balanced against J2) stays in the density kernel yet changes the next digits of the two contrasts and P by (2,3,2) at exponent w−1. The original full-width pressure read therefore depends on the actual correlated direction, not merely the depth tag or the density kernel.

Two specific outgoing readouts survive even the adverse control: d0′+J0′+2J1′ and d1′−2J0′−J1′. Their pressure coefficients cancel identically, so the remaining scaled transport terms are fixed modulo p^w even under a density perturbation at p^(w−1). This argument applies to every such representative on the same common-bump branch, not just the eleven checks.

Run `node replay.cjs` and compare `receipt.json`. The inherited packet and the independently evolved source are kept separate; the adverse deformation is applied only as a diagnostic. Classical local theorem and exact arithmetic replay. Neither a full-state continuation on the original profile nor a matched continuum pressure/shear result is claimed.
