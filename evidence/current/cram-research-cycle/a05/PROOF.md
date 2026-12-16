# A05 · From complete signed packets to the finite shadow polynomial

## Source normalization and public radius

Write f(x)=Σ a_d x^d for literal third-order Ramanujan f. The source prefix contains each public degree d from 0 through D and the canonical residue a_d mod 30,030. Since the Safe Basis is even, passing to parity gives precisely a_d mod 2. For a unit constant term, the formal reciprocal coefficients satisfy b₀=1 and b_d=Σ_{j=1}^d a_j b_(d−j) modulo 2. For this literal f, the pinned reciprocal-support theorem identifies b_d with the square test 24d+1=m². These inputs are degree-labeled, not aggregate degree bins.

Set K=⌊√(24D+1)⌋. For the finite coefficient at q^(m²) with 0≤m≤K, the pinned signed lift uses χ₁₂(m) followed by the first moment 4mχ₄(m). The product is 4m at m≡1 mod 6, −4m at m≡5 mod 6 and zero otherwise. The same values arise by enumerating the signed lattice v=6k+1 and weighting each q^(v²) by 4v. The ξ projection uses phase −m² mod 11. Every magnitude therefore lies in the public interval [−4K,4K], derived before reading the shadow-mode residues. The existing exact statement is ShadowReconstruction.mock_shadowMode_eq_cutoff. The local true_mode_bound uses it for all actual modes, including the zero slots.

## Complete packets and sharp period

For each m in 0,…,K, let the mode packet be the residues c_m mod A across a fixed finite set of positive reading moduli. Let L be their LCM. A pair of full signed arrays has identical packets exactly when L divides the difference at each corresponding m. Indeed equality of the readings for every modulus is equivalent to divisibility by every modulus, hence by L. This is the exact per-coordinate alias period; each coordinate can be shifted independently by L before a signed bound is enforced. With overlapping readings, the period is the LCM. The overlap example retains the six logical primary lanes and adds the same-source mod-4 and mod-121 witnesses, so it has period 660,660.

When 8K<L, recover c_m from any representative q_m agreeing with the complete mode packet by

    c_m = −4K + ((q_m+4K) mod L).

The derivation is that c_m+4K lies in [0,L) and is congruent to q_m+4K. This is the signed-window argument used by M04. At equality width, the closed-window endpoints differ by one LCM and produce identical readings. On S6 an explicit collision is −15,015 and 15,015. On the overlapping layout it is −330,330 and 330,330. These are candidate aliases, not two values of the fixed mathematical shadow. Authenticity binds the supplied values to the same source and epoch. It is distinct from the exact congruence theorem.

Lean crosswalk:

- complete_packets_alias_iff proves coordinatewise equivalence for complete packets.
- true_mode_bound and signed_modes_exact combine the public radius and complete same-source reading contract with the M04 decoder. Both packet authenticity and representative compatibility are explicit.
- equality_width_control verifies the centered S6 collision.
- decoded_sector_eq_reconstruct proves equality with the actual finite sector polynomial for each argument and phase.
- decoded_theta_eq_consumer proves equality with the actual finite weighted FKTY input at every argument and each N within the available mode count. After recovery, the term in the consumer is w(−m²)·c_m·shadowNome(u)^(m²), with the original division by 2 applied to the sum.

## Exact fixture and negative controls

The independent executable expands literal f using convolution with the coefficients (−1)^k(k+1) of (1+x^j)^−2, reduces it to the primary, inverts parity, forms signed mode residues for each complete layout and decodes them using ordinary CRT at the explicit boundary. It checks all four cutoffs D=0,1,14,15 against an independent enumeration of the signed lattice, and exercises missing and duplicate-sensitive degree or mode labels at its reference ingress. The reference mathematically emulates an authentic source and does not provide an acquisition protocol. This reuses the P02 discipline of independent exact enumeration, the M04 range contract and an M02-style finite weighted root check.

At D=15 the exact unweighted polynomial is

    4q − 20q²⁵ + 28q⁴⁹ − 44q¹²¹ + 52q¹⁶⁹ − 68q²⁸⁹ + 76q³⁶¹.

The 20-slot vector includes all 13 zero slots. Its occupied signed sectors are {0,2,6,7,8,10}. finite_fixture_modes gives the complete actual Lean vector. Removing the source degree-one observation is rejected by the executable, and stopping legitimately at D=0 misses the –20 at Fourier degree 25, which Lean checks in first_cutoff_support_control. Dropping the sign or setting that mode to zero produces distinct rational weighted values. The mode −44 at q¹²¹ is invisible to mod 2 and mod 11 but visible on the complete primary. This is the missing_signed_weight_control. With z=2 of order 11 modulo 23 and t=3, weighted phase bins recover the evaluation at tz as 2 modulo 23. Dropping the t^d factor differs. All these checks are finite and exact.

## A05 boundary and N02 consumer

The finite polynomial above can be evaluated algebraically. The infinite analytic shadow is the differential image ξ₁/₂ of the completed f and has separate convergence and normalization proofs. The replay records the actual transitive axiom statements for xiHalf_mockCompletion and mock_reconstruct_xiHalf_uniform as inherited dependencies. The finite signed reconstruction gives no radial or infinite-tail estimate by itself. The arithmetic weights in the fixture are public test values. C05 still needs the all-degree identification with the actual signed crank generating input, including its singleton convention.

For N02, n02_width_and_mode_controls checks the cutoffs used by A04's prior tolerance fixtures. D=1617 gives K=197 and radius 788. D=4267 gives K=320 and radius 1,280. Under authentic complete packets, decoded_theta_eq_consumer supplies the exact finite integrand to the existing ShadowPeriod consumer, with no change in normalization or weights. The A04 order-34 route additionally needs its source-bound phase input and its analytic enclosure hypotheses. The present replay reaches the exact finite polynomial boundary, and records those independent prerequisites without substituting a reference fixture for a live NINE65 producer.
