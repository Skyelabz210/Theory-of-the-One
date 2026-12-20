# Matched classical proofs and evidence

## P02 · An exact coefficient in every lane

Let B(j,n) be the number of partitions of n with all parts at most j, including the empty partition for n = 0. For j = 0, B(0,n) is one if n = 0 and zero otherwise. For j > 0 split by whether a part j occurs. If n ≥ j, the absent class contributes B(j−1,n). Removing a single part j from the present class is a bijection with partitions counted by B(j,n−j). For n < j only the absent class contributes. Thus B(n,n) is the literal partition count. These are also the coefficients after the first j geometric factors of the partition generating product, since there is one choice of multiplicity for each j and removing one such factor degree gives this recurrence.

Replacing each addition by addition followed by reduction modulo m gives B(j,n) modulo m by induction on j+n. This holds for every positive m, including m = 1 and even and composite m. The computation uses no inverse. One can tabulate the preceding j row and build the current row in increasing n. The entry at n−j is already in the current row. The runtime product loop implements this tabulation in place, lane by lane. The proof in Lean applies directly to the recursive coefficient function and establishes equality to the pinned list length. The in-place Python loop has the preceding-row/current-row invariant just described and is independently tested. In Lean, ordered_packet_exact proves the reductions agree for a list in its given order.

For the signed Euler stencil let g₋(k) and g₊(k) start at zero for k = 0. The first differences for k → k+1 are 3k+1 and 3k+2, respectively. Induction gives 2g₋(k)+k = 3k² and 2g₊(k) = 3k²+k. Both offsets are at least k, also by induction. The terms for k ≥ 1 therefore use strictly smaller indices if present, and k > n contributes zero to degree n. The alternating signed row adds both contributions for odd k and subtracts them for even k. A negative shifted index contributes zero. These offsets are computed as ordinary indices by addition. The numeric lane uses only additions, subtractions and reductions. For any signed input values, reduction commutes with each signed addition, and hence with the whole fold by induction on the offset list. This proves the modular row, conditional on an exact sequence obeying the specified integer recurrence. In this checkpoint the literal partition-count identification for the signed recurrence remains P01 work. The collected finite controls independently compare the signed Euler implementation with the verified product rule.

Lean crosswalk

- lane_coefficient_exact and ordered_packet_exact prove the literal partition count of the product coefficient in every lane.
- offsets_exact and offsets_dominate prove the additive index construction.
- euler_row_reduction and euler_row_of_recurrence prove the reduction law and its conditional use.
- partition_packet_ten kernel-checks n = 10 at the six primary lanes and at five even or composite moduli.

## P03 · The unique bounded representative

Let the moduli be positive and let a packet consist of the actual residue readings of the same nonnegative count x at those moduli. Put L = lcm of the moduli, with L = 1 for an empty layout. Identical packets for x and y mean that each lane modulus divides x−y. Equivalently, L divides x−y. Thus equality of packets is exactly equality modulo L. The value x mod L belongs to [0,L) and produces the packet. If another value y in that interval produces it, then y and x mod L are congruent modulo L. Their absolute difference is smaller than L, so it is zero. In particular a packet recovers the count itself once an independent bound 0 ≤ x < L is established. The first positive alias of zero is L. Every other positive alias of zero is a multiple of L. Pairwise coprime moduli have L equal to their product by induction. Overlapping lanes use their LCM even when all readings are authentic.

Lean crosswalk

- readings_iff_period gives the collision equivalence for all natural values and all listed layouts.
- unique_bounded_recovery gives the unique canonical witness for an authentic packet with positive moduli.
- computed_partition_packet_recovers specializes this conclusion to the actual product coefficient packet, with an explicit partition-count upper bound.
- first_alias and pairwise_period establish the sharp period and the coprime case.
- named_periods and true_period_alias_controls establish the exact periods and numeric collision fixtures. The partition counts for the larger n fixtures are independently enumerated in Python, rather than formalized as large Lean numeral equalities.

### Exact bounds and tested fixtures

The logical primary is (2,3,5,7,11,13). Its period and that of the independent composite packing (6,35,143) are both 30,030. Appending the authentic same-count mod-4 and mod-121 sisters preserves the logical primary and gives L = 660,660. Multiplying all displayed moduli would give 14,534,520 and would overstate the recoverable window.

| Layout | n | Independently counted p(n) | Boundary representative |
|---|---:|---:|---:|
| Six primary lanes or composite packing | 38 | 26,015 | 26,015 |
| Six primary lanes or composite packing | 39 | 31,185 | 1,155 |
| Primary and overlapping sisters | 39 | 31,185 | 31,185 |
| Primary and overlapping sisters | 57 | 614,154 | 614,154 |
| Primary and overlapping sisters | 58 | 715,220 | 54,560 |

Appending one part of size 1 embeds partitions of n into partitions of n+1. Consequently 39 and 58 are the first indices at which the respective uniform count windows cease to apply. The test obtains every boundary input packet from lane-wise product coefficients, with no scalar passed into the decoder. It uses the exact integer count only as an independent oracle and for the scope of the stated bound. The class (1 mod 4, 0 mod 6) is rejected by a separate overlap negative control, since the two parities disagree. This checks simultaneous congruence. Source or epoch binding remains external to the mathematical packet and is assumed for cross-source use.

The compiled audit uses only propext, Classical.choice and Quot.sound and lists the dependencies of each named theorem separately. The table of larger counts and the stencil-vs-product sweep are finite executable controls. None upgrades the conditional Euler theorem to a Lean identity for all literal partition counts.
