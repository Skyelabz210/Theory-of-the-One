# Classical arguments matching the checks

## P01 · The recurrence for literal partitions

Write p(n) for the number of ordinary partitions of n. Count the empty partition once and assign zero to negative indices. Write p_b(n) for the count with all parts at most b. Removing one part of size b gives a bijection between partitions that contain b and partitions of n−b with the same part bound. Therefore p_b(n)−p_b(n−b)=p_{b−1}(n). This identity holds for all signed n and b≥1.

Let T_j shift the argument down by j. Applying the commuting differences 1−T_j for j=1,…,b to p_b gives the delta function at zero. Expanding those differences gives a sum over subsets S of {1,…,b}. Each term has sign (−1)^|S| and shift equal to the sum of its elements. This is the statement of `finite_product_cancels`.

Take b=n. At every nonnegative argument reached in this sum the part bound n already admits every ordinary partition. Regard a subset as a partition with distinct parts. Franklin’s involution preserves its size and reverses the sign on each two-element orbit. Both members multiply the same shifted coefficient, so they cancel over the integers. Sizes above n contribute zero. The fixed diagrams are the empty diagram and the two staircases for each k≥1. One has parts k,…,2k−1 and size uₖ=k(3k−1)/2. The other has parts k+1,…,2k and size vₖ=k(3k+1)/2. They both have sign (−1)^k. The Lean proof shows the staircase tags are distinct and exhaust the fixed points. The empty diagram appears exactly once.

Consequently, for every n≥0,

    p(n) + ∑_{k=1}^n (−1)^k [p(n−uₖ) + p(n−vₖ)] = [n=0].

At n=0 this gives p(0)=1. For n>0, moving the sum to the right gives Euler’s signed recurrence. The offsets use integer indices. Reducing the resulting recurrence in an even or composite lane uses only additions and subtractions of coefficients. The intermediate transform takes the proved Franklin sign-change lemma as input. The final `KElimination.PartitionEuler.literal_pentagonal_recurrence` has no coefficient-identity premise. An independent multiplicity dynamic program verified every coefficient through p(512)=4453575699570940947378.

## F02, F03 and R02 · Winding and transduction

Let M and A be positive and write X=r+MK, where r is the Euclidean remainder for signed X. Let s=X mod A be an authentic sister. Set d=gcd(M,A) and a=A/d. The congruence s−r≡MK mod A implies d divides s−r. Cancelling d gives

    K ≡ ((s−r)/d) · (M/d)⁻¹  (mod a).

The reduced factor M/d is a unit modulo a. For a=1 the class is trivial. For A=cM+ε, where ε is +1 or −1, an inverse representative is −εc. The two adjacent cases therefore have opposite subtraction orders. The winding class can be queried from the readings when needed.

Two sources give the same list of residues precisely when every modulus divides their difference. Equivalently their difference is divisible by the joint LCM P. For one sister, P=Ma. For several sisters, P=M·lcmᵢ(Aᵢ/gcd(M,Aᵢ)). Two sources in the half-open window [L,L+P) with equal readings must coincide because their absolute difference is less than P. At L+P the readings of L recur. With positive moduli P is the first positive repeated-address displacement. For coprime M,A the source window [0,MA) is a complete set of representatives. A quotient window [H,H+a) selects H+((K mod a−H) mod a). On the primary with sisters 4 and 121, P=660660 and the quotient period is 22. Repeating the mod-4 sister adds no precision.

For a rational phase exp(2πicX/b), b>0, put B=b/gcd(|c|,b). Two phases agree precisely when B divides the difference of the sources. Hence all signed sources can be projected exactly from the readings if and only if B divides P. For failure use 0 and P. For success the fifth operator uses the requisite quotient class to project r+MK modulo B. The replay uses exact fractions modulo one. Lean checks the LCM and integer-target theorems. The circle interpretation uses the elementary kernel of the exponential.

## F04 · Compatibility and issuance

For moduli 77 and 143 a pair is compatible exactly when it agrees modulo 11. Each of the 11 shared residues permits seven values on the first lane and thirteen on the second, giving 1,001 compatible pairs. Every representative repeats after 1,001. Thus 0 and 1,001 have identical readings. An operation shifting by 1,001 preserves that pair as well. A change to source, operation, phase or epoch cannot in general be recognized from those values.

A trusted in-process issuer can attach its event object and check identity before consuming a reading. Four controls change the context while retaining the same numeric pair. The reference guard refuses all four. It assumes trusted issuance: an actor able to reuse the expected object could bypass it. The earlier overlap replay includes forged metadata with an actual readout change. [Pinned overlap package](https://github.com/Skyelabz210/Theory-of-the-One/tree/507b0328421f44f58ec750edf098cefe1dd5f6df/evidence/current/cram-research-cycle/prime-observables/overlap-operator)

## C03 and C04 · Seventh-order weighted crank characters

The eleven ordinary partitions at size six occupy the eleven crank classes once each. Their character sum is 1+z+⋯+z¹⁰. It vanishes at every nontrivial eleventh root in a field supporting those roots. The Lean theorem assumes this sum vanishes in the coefficient ring. Multiplication by a seventh-order coefficient therefore erases its value. At degree six the literal coefficients of F₀, F₁ and F₂ are 0, 2 and 3. In the field of 23 elements, 2 has order 11. All ten nontrivial evaluations vanish for each coefficient. The trivial character multiplies the coefficient by 11 and can retain it if 11 is invertible. In characteristic 11 this multiplier is zero.

For an ordinary partition of signed crank c, the paired S8 theorem takes the before reading on one lane and the after reading on the other, both mod 11, with after=before+881790c. Since 7·881790≡1 mod 11, multiplying their difference by 7 gives c mod 11. The recovered exponent agrees term by term with the direct finite weighted sum. In the F₂ (third seventh-order series) fixture with degrees 0,…,7, t=3 and z=2 over the field of 23 elements, both paths return 15. Reversing the singleton orientation gives 8. At size seven the partitions (7) and (3,1,1,1,1) have cranks 7 and −4. They agree mod 11 and have opposite parity. Preserving crank parity requires further information. The paired theorem assumes authentic updates.

## R01 · The sharp sampling threshold

Let S be a set of distinct points of a field K and let the coefficients be arbitrary elements of that same field. If two polynomials of degree at most D agree on S, their difference vanishes on S. A nonzero polynomial of degree at most D has at most D roots, so |S|>D suffices. When |S|≤D, the monic polynomial obtained by multiplying (X−s) over all s in S has degree |S| and agrees with zero on the whole sample. For the empty set its value as a polynomial is 1. This proves the converse as well. Restrictions on the coefficients can change the information in a sample.

At roots with xᴸ=1 the polynomials p and p+(Xᴸ−1)h give the same evaluations. Over the field of 17 elements, the three eighth roots 1, 2 and 4 distinguish all 17³ polynomials of degree at most two. Removing 4 aliases zero with (X−1)(X−2). Finite-root sampling of this kind does not supply an analytic tail estimate.
