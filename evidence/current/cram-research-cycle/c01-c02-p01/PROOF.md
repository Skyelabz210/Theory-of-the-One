# Classical proof and Lean crosswalk

## C01 and C02 · Partition statistics at size six

Represent a partition by a decreasing list of positive parts. The rank is largest part minus length. If there are no ones, the ordinary crank is the largest part. Otherwise it is the number of parts strictly exceeding the count of ones, minus that count. These are the definitions used in the pinned PartitionCrank11 module and in Andrews and Garvan's original paper. [Andrews–Garvan, Dyson's crank of a partition, §§2–3](https://doi.org/10.1090/S0273-0979-1988-15637-6)

Classify by largest part. After removing that part, list the partitions of the remaining size whose parts are at most the removed part. For largest parts 6 through 1 this yields 1, 1, 2, 3, 3 and 1 rows, respectively. Each tail determines its row uniquely. Substituting the definitions gives the whole table.

| Partition | Rank | Crank | Rank modulo 11 | Crank modulo 11 |
|---|---:|---:|---:|---:|
| 6 | 5 | 6 | 5 | 6 |
| 5,1 | 3 | 0 | 3 | 0 |
| 4,2 | 2 | 4 | 2 | 4 |
| 4,1,1 | 1 | −1 | 1 | 10 |
| 3,3 | 1 | 3 | 1 | 3 |
| 3,2,1 | 0 | 1 | 0 | 1 |
| 3,1,1,1 | −1 | −3 | 10 | 8 |
| 2,2,2 | −1 | 2 | 10 | 2 |
| 2,2,1,1 | −2 | −2 | 9 | 9 |
| 2,1,1,1,1 | −3 | −4 | 8 | 7 |
| 1,1,1,1,1,1 | −5 | −6 | 6 | 5 |

The last column contains all eleven classes once. Reading the row at any desired crank class gives the unique inverse there. The rank bins in residue order have counts (1,2,1,1,0,1,1,0,1,1,2), so exactly 4 and 7 are missing. Conjugation explains why the bins are symmetric under sign, and does not imply flatness. At size five, the cranks of 5; 4,1; 3,2; 3,1,1; 2,2,1; 2,1,1,1; and 1,1,1,1,1 are respectively 5, 0, 3, −1, 1, −3 and −5. Thus bin 5 has one and bin 2 has zero. The ordinary size-one partition (1) has rank 0 and crank −1, hence crank class 10. In the Euler crank product its degree-one coefficient is w + w⁻¹ − 1 because only the part-size-one factor can contribute that degree. Subtracting the ordinary character w⁻¹ leaves w − 1. At w = −1 the two coefficients are −3 and −1.

Lean's pinned mem_partitions and partitions_nodup justify the canonical enumeration. The new exact_crank_fiber checks both inverse laws and quantifies uniqueness over every listed partition and every Fin 11 class. The new rank_six_holes quantifies the exact missing classes. The two nonflat and singleton controls are separate theorems. The crank product's degree-one calculation is the existing QuantumRadial.crankEuler_degree_one and difference theorem, also audited.

## P01 · Signed Euler pentagonal recurrence

For an integer k, set g(k) = k(3k − 1)/2. One of k and 3k − 1 is even, so division by 2 is exact in the integers. Also 2g(−k) = k(3k + 1). For k ≥ 1 subtract 2k from the two integer numerators to obtain 3k(k − 1) and k(3k − 1), both nonnegative. Thus both offsets are at least k. The first three pairs are (1,2), (5,7) and (12,15). Arithmetic in a residue lane can reduce these already-defined indices. It need not invert 2 in that lane. Lean checks twice_g, twice_g_negative, index_bounds and first_offsets.

The signed Franklin weight is (−1) to the number of rows. Every moving diagram loses a row or gains one. Both change this sign, which is the statement flip_negates_sign. The existing involution preserves size. Pairing each moved diagram with its partner leaves only the fixed diagrams. Classically the two nonempty fixed staircases of length k have rows descending from 2k − 1 to k or from 2k to k + 1. Their sizes are g(k) and g(−k) and their signs are both (−1)^k. The empty diagram contributes 1. This gives the signed Euler product identity by expanding ∏(1 − qʲ) into subsets of distinct parts. In any fixed degree only finitely many factors contribute. The pinned ShadowPentagonal theorem is the mod-two version of that coefficient expansion. The local sign lemma is checked over the integers. This packet does not mechanize the complete signed product expansion. [NIST DLMF §§27.14.4–6](https://dlmf.nist.gov/27.14.E6)

Separately, classically, choosing the multiplicity of each positive part in the product ∏(1 + qʲ + q²ʲ + …) counts partitions with that degree. Multiplying by ∏(1 − qʲ) gives 1 coefficientwise. Consequently, extending p by zero at negative indices, for all nonnegative n,

    p(n) + Σ_{k=1}^n (−1)^k [p(n − g(k)) + p(n − g(−k))] = [n = 0].

All k > n make both shifted indices negative. At n = 0 the sum is empty, so p(0) = 1. For n > 0 move the sum to the right to get the usual (−1)^(k+1) sign. Each nonzero contribution uses a strictly smaller index. Strong induction thus proves uniqueness among all sequences with the given initial value and recurrence. Lean checks pair_eq_zero_of_lt, recurrence_of_coefficient_identity and recurrence_unique for arbitrary integer-valued sequences.

For the unconditional recurrence at the literal Lean function p(n) = (PartitionCrank11.partitions n).length, two coefficient identifications remain. First, identify the integer coefficient of the finite Euler product with the Franklin sum supported on g(k) and g(−k) with weights (−1)^k. Second, identify the reciprocal coefficient with the count of the literal positive, decreasing partition lists. The existing generic finite-product reciprocal law in FifthOrderSeries.mulProduct_reciprocalProduct supplies inversion once the count is identified. The independent Python check expands the signed product and computes ordinary partition counts by coin change through degree 120, then checks both the recurrence and coefficient convolution. Those checks are finite controls. C05's all-degree crank identity remains independent.
