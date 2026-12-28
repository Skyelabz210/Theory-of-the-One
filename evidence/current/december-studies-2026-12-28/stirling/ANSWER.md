# Answer: set partitions of {1,…,n} into k parts

**Claim.** The number of partitions of {1,…,n} into k nonempty blocks is

$$S(n,k)=\sum_{1\le i_1\le\cdots\le i_{n-k}\le k}\ \prod_{j=1}^{n-k} i_j = h_{n-k}(1,2,\dots,k).$$

## Proof (bijective)

Take a partition of {1,…,n} into k blocks. Call the smallest element of each block its **leader**. There are k leaders and n − k non-leaders.

Read 1, 2, …, n in increasing order. When a leader is read, a new block opens. When a non-leader x is read, its block has already opened, because the block's leader is smaller than x. Let i(x) be the number of blocks open at that moment. Then 1 ≤ i(x) ≤ k. List the non-leaders in increasing order as x₁ < ⋯ < x_{n−k} and set i_j = i(x_j). Blocks only open and never close, so

$$1\le i_1\le i_2\le\cdots\le i_{n-k}\le k.$$

**Every partition arises once from a choice of leaders plus a block choice.** Fix the leader set L, which must contain 1. Build the partition element by element. Each leader starts a new block. Each non-leader x_j joins one of the i_j blocks open at that moment, and the choices are free and independent. Every choice gives a partition whose leaders are exactly L, and different choices give different partitions. So L carries exactly ∏ i_j partitions.

**Leader sets match weakly increasing sequences one-to-one.** The sequence (i_j) records how many non-leaders come after the t-th leader and before the (t+1)-th leader, for each t. Those gap counts determine L, and every weakly increasing sequence in {1,…,k} arises from exactly one valid L (with 1 ∈ L).

Summing over leader sets gives

$$\#\{\text{partitions into }k\text{ blocks}\}=\sum_{L}\prod_j i_j=\sum_{1\le i_1\le\cdots\le i_{n-k}\le k}\ \prod_j i_j.\qquad\blacksquare$$

**Example.** n = 4, k = 2: the sum is 1·1 + 1·2 + 2·2 = 7, which equals S(4,2).

## Second route: the shared recurrence

Split the selections by whether the value k is used. This gives h_r(1..k) = k·h_{r−1}(1..k) + h_r(1..k−1). That is exactly the Stirling recurrence S(n,k) = k·S(n−1,k) + S(n−1,k−1) with r = n − k: element n either joins one of the k blocks or is a singleton. The boundary values agree. Equivalently,

$$\sum_{r\ge0}h_r(1,\dots,k)\,x^r=\prod_{j=1}^{k}\frac1{1-jx}.$$

## Beyond the identity: exact residue reading (Acid's CRAM architecture)

The same number has two exact algebraic forms: the selection sum above, and the finite-difference form k!·S(n,k) = Σ_j (−1)^{k−j} C(k,j) jⁿ. These are read here as residues in a six-lane basis {2, 3, 5, 7, 11, 13}. No lane is combined with another. Everything is exact integer arithmetic, and no step truncates.

1. **The selection sum needs no division.** Its recurrence uses only addition and multiplication by the constants j, so it gives S(n,k) mod m directly in any modulus m.
2. **The finite-difference form needs a reading depth given by Legendre's formula.** In lane p ≤ k the form reads 0, because p | k!. Let v = v_p(k!) = Σ ⌊k/pⁱ⌋ and k! = pᵛ·u. Read the sum modulo p^{v+1}. That reading is divisible by pᵛ, and
   $$S(n,k)\equiv\frac{D \bmod p^{v+1}}{p^{v}}\cdot u^{-1}\pmod p.$$
   The division is exact. One power less reads 0 for every n, so v_p(k!) + 1 is exactly the depth needed. Example: S(20,7) in lane 3. Here v = 2, so read at 27. The reading is 18; 18/9 = 2; u = 560 ≡ 2 (mod 3), with inverse 2; 2·2 ≡ 1 (mod 3), which matches S(20,7) = 11,143,554,045,652 ≡ 1.
3. **The quotient comes from neighbouring moduli.** Write S = r + 30030·K. Readings at 30031 and 30029 give K mod 30031 = (r − s₊) and K mod 30029 = (s₋ − r) with no size bound. The 1/k! quotient reads the same way at anchors c·k! ± 1, where the inverse of k! is the constant −(±1)·c.

## Verification

- All of the proof's counting steps (each leader set carries ∏ i_j partitions) were checked on every partition of {1,…,n} for n ≤ 10: 1,023 cases, all exact ([answer_bijection_check_output.txt](answer_bijection_check_output.txt)).
- Lean 4, with no `sorry`: S = h = product coefficient = literal selection sum, with every weakly ordered selection enumerated exactly once. Also proved: k!·S = finite-difference sum, the lane theorems and the Legendre-depth law ([formal/universal/Stirling.lean](../../../../formal/universal/Stirling.lean), [prime-power-variant/lean/StirlingPrimePower.lean](prime-power-variant/lean/StirlingPrimePower.lean)).
- Residue checks over all 1,891 pairs with n ≤ 60: both forms agree in every lane where each applies, and the Legendre law holds on 11,346/11,346 lane cases.
