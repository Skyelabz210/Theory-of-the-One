# Finite root packets and signed coefficient recovery

## M02 · Weight before grouping

For any of the pinned 17 series let a(d) be its actual coefficient in the chosen commutative ring. For a coefficient cutoff N and positive period P define

    W_P(r) = Σ_{0≤d<N, d≡r (mod P)} a(d)t^d.

The phase z^r is applied after forming this weighted packet. If z^P=1 and d=qP+r with 0≤r<P, then z^d=z^r. Every degree appears once in the unique residue bin. Hence

    Σ_{r<P} W_P(r)z^r = Σ_{d<N} a(d)(tz)^d.

For b dividing P, reduction of a P-residue modulo b agrees with reducing its original degree modulo b. Summing all P-buckets whose indices reduce to r therefore yields W_b(r). When z^b=1 the two pairings equal the same polynomial evaluation. This allows a root-facing computation at period b after transport and avoids requiring a dense allocation of P bins.

At fixed primary shell r₀, a source has the form r₀+Mk. For a same-source sister reading modulo A, two windings k,k′ have equal readings exactly when A divides M(k−k′). Dividing by gcd(M,A) gives the stated reduced winding modulus. Jointly the smallest such period is H=lcm of these reduced values, equivalently H=lcm(Aᵢ)/gcd(M,lcm(Aᵢ)). The exact source period at fixed r₀ is P=MH=lcm(M,A₁,…,Aₛ). The target class modulo b is constant on all signed winding fibers exactly when b divides P. Sufficiency follows by divisibility. Necessity follows by comparing k=0 and k=H, which gives the invisible source shift P. Repeated shared observations contribute only their LCM. Signed representative choice and parameter t do not alter this divisibility criterion.

Lean's named_packet_is_weighted and named_polynomial_coefficients identify the actual named entry points. named_coupled_root dispatches to all seven source declarations covering the 4+10+3 original series. It takes the same-source fiber-constancy hypothesis for an authenticated target and exact algebraic root data z^b=1. query_iff_period gives the equivalent period criterion. named_packet_refinement gives the pushforward and root_via_refined_packets proves equality of the two root-facing sums. exact_period_controls and missed_phase_alias are executable Lean facts on the named coupled layouts.

| Root order | Primary and sister moduli | Effective period | Exact root instance |
|---:|---|---:|---|
| 4 | 6 and (4,4) | 12 | 10 mod 101 |
| 34 | 30,030 and (60,061) | 1,803,631,830 | 3 mod 103 |
| 68 | 30,030 and (60,061,4,121,60,061) | 39,679,900,260 | 2 mod 137 |

For N=42 and t=2 the test reads the actual Lean named P-buckets. At the two large periods it reads every index 0–41 and an additional outside-prefix index P−1. The remaining bins are structurally zero because no d<N has one of those residues. The independent oracle verifies nonzero and zero buckets, the pushforward, and direct polynomial evaluation in each listed ring. The smaller periods are read exhaustively. Neither bare primary 30,030 for order 34 nor the one-star period 1,803,631,830 for order 68 is adequate. Both happen to pass the 42-coefficient prefix because all present degrees are below the period. The independent monomial q^P at the first wrapped degree compares z^P with 1 and defeats each inadequate period. A small inadequate fold reproduces an actual coefficient-polynomial mismatch for 17, 17 and 16 of the series at orders 4, 34 and 68 respectively. One order-68 short-fold equality is an actual accidental cancellation. These controls avoid assuming that every bad target phase causes a particular polynomial to differ. Lean separately checks a small actual third-order ψ failure: dropping t^d gives 0, and folding at period one gives 6, versus 2 for the correct weighted order-two pairing.

## M04 · Independently bounded signed coefficients

Suppose the signed coefficient a lies in a certified closed interval [l,u]. Let q be an integer carrying the authenticated class modulo L, the LCM of the positive reading moduli. By the signed source-reading criterion, both q and a reduce to the same class modulo L exactly when they agree at all observed lanes. If u−l<L, then a−l is in [0,L). The remainder (q−l) mod L is therefore a−l, giving the exact decoder l+((q−l) mod L). Any other number in the same closed interval with the same readings must equal a. Conversely if u−l≥L, both l and l+L are in the closed interval and all their readings coincide. They differ because L>0. This proves the precise closed-window threshold. A half-open width-L window also works, with its upper endpoint excluded.

Lean's decode_bound and signed_unique prove the exact decoder and uniqueness. alias_at_width and closed_window_sharp give the converse. actual_coefficient_unique connects the theorem to the pinned formal coefficients. small_prefix_certificate checks all 153 coefficients at degrees 0–8 against [−64,64] using their directly computed exact integer definitions. This certificate is logically independent of the residue observations. certified_prefix_recovery composes the certificate with the signed lane contract. For example the actual f coefficient at degree 2 is −2. Its residue class modulo 30,030 also contains 30,028, but the certified signed interval selects −2. At equality width, the two closed intervals [−15,015,15,015] and [−330,330,330,330] have endpoint collisions for their respective periods 30,030 and 660,660.

The larger finite bound experiment derives a nonnegative coefficient majorant before it reads any residues. For each simple denominator factor, replace its reciprocal coefficients by their absolute values. A binomial reciprocal contributes ones on its stride. The square contributes k+1 at the kth multiple. For the trinomial use (1+x)/(1+x³), whose absolute coefficients are one at exponents 0 or 1 modulo 3 and zero in the third class. Polynomial factors use absolute coefficients directly. By the triangle inequality on each convolution and on the finite sum over summands, the resulting coefficient B(d) bounds |a(d)|. This proof only uses factors whose leading degrees can reach d.

The runtime accepts a bound only if 2B(d)<L. It combines authenticated residues at the explicit decoding boundary using public CRT idempotents. For the overlapping layout, (4,3,5,7,121,13) is a coprime refinement of the retained evidence. The decoder checks its candidate against every original reading, including the mod-2 and mod-11 overlaps. It performs no Garner step, and it stores no independent winding. The recovery dataset is a reference source, with authentic lanes emulated by exact reductions. Neither coherence nor a certified range authenticates a producer. The resulting counts are 708/714 for L=30,030 and 714/714 for L=660,660. These are finite integer bounds. No claim about infinite analytic tails follows from the residue windows or the root-packet equalities.
