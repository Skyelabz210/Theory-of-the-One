# Counting square roots of one on a squarefree tray

Let R(n) be the set of residue classes modulo n satisfying x²=1. Let ωₒ(n) count the distinct **odd** prime divisors of n. For every squarefree positive n,

    |R(n)| = 2^ωₒ(n).

This includes n=1 under the usual one-element-ring convention. The requested n>1 result follows immediately. The Lean declaration is `CRAM.SquarefreeUnity.squarefree_root_count`. Its cardinal is `Nat.card {x : ZMod n // x^2 = 1}`, so it counts distinct classes, including the identity itself.

## Proof

For an odd prime p, the equation gives (x−1)(x+1)=0 in the field ℤ/p. One factor must vanish, and the two possibilities 1 and −1 are distinct because p does not divide 2. At p=2 those two signs represent the same class, and only 1 works. At modulus 1 the only class satisfies the equation. These are the statements of `rootCount_prime`, `rootCount_two` and `rootCount_one`. The formal odd-prime proof reuses Mathlib’s count of square roots via the Legendre symbol, specialized to the value one, whose symbol is +1.

For coprime m,n, CRT is a ring isomorphism from ℤ/(mn) to ℤ/m × ℤ/n. Under it, squaring and the identity element are computed componentwise. Restricting the isomorphism and its inverse therefore gives a bijection R(mn) ≃ R(m) × R(n). Taking cardinalities proves `rootCount_mul`; the actual restricted equivalence is `rootsCRT`. In the degenerate coprime case involving modulus 0, the other modulus is 1 and the same ring isomorphism applies.

For squarefree n, the product of its distinct prime divisors equals n. Append one prime at a time. Each new prime is coprime to the previous product, so its count multiplies the previous count. Each odd prime doubles it, and the prime 2 leaves it unchanged. The empty product gives the initial count one. This proves the formula and shows why every tuple of allowed signs appears exactly once.

## Checks that distinguish the claims

* At 143=11·13, the classes 1, 12, 131 and 142 have sign pairs (+,+), (+,−), (−,+) and (−,−), in that order. They supply all four possibilities by CRT. This is `roots_143`.
* At 145=5·29 there are again four choices. But 12²=144=−1 modulo 145, whereas 144=1 modulo 143. Thus the count is the same while the class 12 changes role. This is `twelve_changes_tray`.
* At 30,030=2·3·5·7·11·13 there are five independent signs and hence 32 roots. This is `safe_basis_count`. The 2-lane remains part of the primary. Its coordinate is fixed on this particular solution set. On all primary addresses it still records parity.
* At 8, the four odd residues 1,3,5,7 square to 1, because (2k+1)²=1+4k(k+1) and k(k+1) is even. Even classes cannot qualify. The odd-prime count of 8 is zero, so extending the formula would predict one. The Lean controls `eight_not_squarefree`, `roots_eight` and `repeated_two_control` establish the hypothesis failure, the actual roots, and the false prediction. The least failure with the hypothesis removed is already 4, with roots 1 and 3. At 9 the prediction happens to agree with the two actual roots; squarefreeness is a sufficient hypothesis for the theorem.

## Earlier CRAM arithmetic

The Carapace unity-twist corollary gives one representative per combination of local signs. Its 2^k count applies as written to k distinct odd prime lanes. If k includes the 2-lane of a squarefree tray, the number is 2^(k−1). The old mod-143 examples remain exact. In the archived 576→584 example the residues modulo 143 are 4 and 12; only 12 is the mixed-sign root at the endpoint of that addition. F06 counts multipliers u with u²=1. The recorded transition is addition by 8. Likewise, the eight choices of adjacent-sister orientation for three star frames are eight routing schedules. They are unrelated to the number of square roots in any particular target ring. The sign calculation requires no winding register or change in the Safe Basis.

The historical arithmetic cross-check uses the Carapace corollary and table T14 and the published star-frame review specified below. A separately titled twilight manuscript was unavailable for direct comparison.

[Star-frame replay and sign conventions, pinned source](https://github.com/Skyelabz210/Theory-of-the-One/blob/68f4c828a06efa869966efe871127b60efc8712f/docs/WINDING_ENGINE.md#which-star-orientations-do-the-targets-require) · [Mathlib prime count](https://github.com/leanprover-community/mathlib4/blob/3bdc7047b97538f795b725dc0713c28c0f53ed10/Mathlib/NumberTheory/LegendreSymbol/Basic.lean#L194)
