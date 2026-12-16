# Prime-power observables: how much source does a target actually need?

**Scope.** Classical proofs and exact executable checks. Prime 11 is the discovery fixture; the statements below specify which parts generalize. No Lean-build claim for these new proofs. No prime-discovery, globally fixed-memory fluid, continuum regularity, or acceleration claim.

## The discovered distinction

On the verified three-plane pulse, the pressure into step 2050 needs the unit of plane 2 density, after removing one factor of 11. The width-one current packet does not see that unit. Yet the original 320-digit source determines 73 exact digits through this horizon. [Derivation, two local aliases, and independent widened referee](../cram-fluid-loop/step-2050/README.md). The question for the machine is not whether the digit exists, but which source-bound coordinate can carry it to the consumer without materializing a fraction or widening the runtime representation.

## 1. A sharp observability theorem for a unit monomial

In the p-adic valuation, write source atoms x_i=p^r_i u_i with certified unit u_i. Combine exponents for repeated bindings to the *same* atom. Consider a fixed known constant c≠0 and F=c∏x_i^e_i, with signed integer exponents. Include any declared scale in c. Put ν=v_p(c)+Σe_i r_i. The output has valuation ν. If ν≥K, it is zero mod p^K. If ν<0, it is not an unscaled integral residue; supply an exact scaling tag or refuse. Otherwise set T=K−ν. An authentic reading of u_i mod p^w_i, w_i≥1, determines F mod p^K on the independent unit fibers if and only if every nonzero exponent meets

    w_i + v_p(e_i) + dyadic_bonus_i >= T,

where dyadic_bonus_i is 1 exactly if p=2, w_i=1, and e_i is even, and is 0 otherwise. A raw integer lane holding x_i needs r_i+w_i digits when r_i≥0. The inequality is a capacity statement for these independent fibers, not a minimality assertion on a smaller correlated state domain.

**Proof.** For one variable replace u by u(1+z), v_p(z)≥w. For a positive exponent coprime to p, the first binomial term has strictly smallest valuation v_p(z). For odd p, raising 1+z to p raises that valuation by exactly one: the linear term has valuation v_p(z)+1; all higher terms are larger. Repeat for the p-power part of the exponent. At p=2, squaring replaces z by z(2+z); for v_2(z)≥2 this raises its valuation by exactly one, and for v_2(z)=1 it raises it by at least two, sharply when z=2. Iterating the remaining squarings proves the formula. Negative exponents preserve the difference valuation since inversion divides the difference by a unit. Telescoping one replacement at a time proves sufficiency; varying a single unit with all others fixed attains the exponent and proves necessity. This also gives exact omission controls.

**Nonfluid replay.** Take p=5, F=X^5/Y with valuations (1,4), and output mod 125. Raw widths (2,6) suffice: (X,Y)=(5,625) and (30,625) both give 5. Lowering the Y width to 5 aliases (5,625) and (5,3750), but outputs 5 and 105; lowering the X width to 1 aliases X=5 and X=10 and outputs 5 and 35. The exponent 5 supplies a genuine precision bonus; no new prime was discovered. An overlapping sister contributes precision only up to the p-valuation of the joint LCM, and an unrelated coprime residue does not supply the missed digit in an unrestricted source fiber. A zero lane at width W certifies at least W factors, not the exact valuation beyond it.

## 2. Sharp full-collision read, including cancellations at 2 and 3

Fix the grouped scalar outgoing pressure q=(ρ−b)/6−J/2+J²/(2ρ). Let a,bJ be certified source widths for ρ,J with a>r=v_p(ρ); ρ≠0, and the background b is fixed. Let C=ρ²−3J², E=2J−ρ, and set μ(c,d)=min(c,d)+[p=2 and c=d<∞]. The exact oscillation exponent of q over independent increments u∈p^a Z_p, v∈p^bJ Z_p is

    min(
      a  + μ(v_p(C), r+a)  − v_p(6) − 2r,
      bJ + μ(v_p(E), bJ)  − v_p(2) − r,
      a+bJ + μ(v_p(2J), bJ) − v_p(2) − 2r
    ).

An output scale p^β adds β. This is the strongest uniform lower bound on differences from the center of the specified fiber. It yields an integral read if the scaled center is integral and the scaled oscillation exponent meets the requested output width.

**Proof.** Subtract the center and split into density-only, momentum-only, and mixed parts. The three exact terms are

    u(C+ρu) / [6ρ(ρ+u)],
    v(E+v) / (2ρ),
    −uv(2J+v) / [2ρ(ρ+u)].

Use v_p(ρ+u)=r. For a variable x in p^w Z_p, the minimum of v_p(x(A+Ux)) is w+μ(v_p(A),v_p(U)+w). If the leading terms differ in valuation, choose x=p^w. At an odd tie choose between x=p^w and 2p^w: at most one of their leading units cancels. In the dyadic tie, odd leading terms always cancel, and x=2^(w+1) attains the one-bit gain. This proves the three minimum bounds independently. If an axis attains the overall minimum, the other increment can be set to zero. If only the mixed term attains it, choose its minimizing increments; the two higher-valuation terms cannot cancel its leading digit. This proves sharpness.

At p=3, account for the nonunit 6 before streaming or justify an exact cancellation in the requested target. At p=2 the tie bonus is real: for ρ=J=1 and density width one, u=2 cancels while u=4 gives a difference 4/15. At p=11, ρ=1, J=2 and density width one, C=−11 makes the density-only read agree through two digits, not one. None of the independent-fiber bounds alone identifies the constrained, balanced row's best joint target.

## 3. Machine interface and tests

For every query declare: source identity and phase, observed prime and exact raw width, evidence for valuations or lower bounds, factor cancellation and signed exponents, requested scale and target width, and whether the source directions are independent. Return an authenticated residue, a zero certificate, or the named unavailable digit. A residue/tag factor observation does not establish primality, source provenance, an online producer, or absence of new primes. An alias control must match all admitted readings, not just one prime.

Run `node replay.cjs`. The replay checks 161,280 signed exponent perturbations, sharpness on 8,400 exponent fibers, 2,551,878 full-collision perturbations, and a minimizing witness on each of 6,102 full-collision fibers. It uses exact integers. The dated research queue lists the mechanization, multi-prime, and machine-transfer obligations separately.
