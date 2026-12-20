# P04 · The two rank specializations

Let λ run over weakly decreasing lists of positive integers of sum n, including the empty list at n=0. Its Dyson rank is the largest part minus the number of parts, with largest part zero for the empty list. Write R(z;q) for the formal generating series that gives λ the weight z raised to this signed rank. The two integer units z=1 and z=−1 are their own inverses, so the power for a negative rank equals the power for its absolute value.

**Result.** In integer formal power series,

    R(1;q)  = P(q) = ∏_{j≥1} (1−qʲ)⁻¹,
    R(−1;q) = f(q) = Σ_{d≥0} q^(d²) ∏_{1≤j≤d} (1+qʲ)⁻².

The constant term of each is one. The Lean statements express equality as equality of the complete functions ℕ → ℤ. The right side of the second equality is precisely the repository's existing `KElimination.MockTheta.mockCoeff`. The classical two-variable generating function and its rank convention appear in [Bringmann and Ono, *Dyson’s ranks and Maass forms*](https://annals.math.princeton.edu/2010/171-1/p08/). Their analytic results are unnecessary for this proof.

## Count at +1

At z=1 each partition contributes 1. To identify this count with the Euler product, first restrict the largest part to b. At b=0 only the empty partition occurs. For b>0, partitions of n either omit b, or have at least one copy of b. In the second case removing one copy gives exactly the partitions of n−b with largest part at most b. Therefore the bounded counting series C_b satisfies (1−qᵇ)C_b=C_{b−1}. Its constant-coefficient recurrence has a unique integer solution, giving the product through b. At degree n every factor with index greater than n acts as the identity. This proves the infinite product coefficient by coefficient and explains why the finite cutoff b=n suffices. Reducing the resulting count modulo m recovers the existing partition lane.

## The reversible hook decomposition

The following construction reindexes the *actual* partition list used to compute rank. For an inner partition μ let h be its largest part and ℓ its length, taking both to be zero when μ is empty. For each pair (x,y) of nonnegative integers wrap μ with a new first row of length h+1+x. Beneath it place each old row increased by one box, followed by y rows of length one. This gives a positive decreasing partition. The rank increases by x−y since the new length is 1+ℓ+y.

To invert, remove the first row, retain the number y of terminal one-rows and shorten each remaining row by one. These shortened rows form μ. If the removed row had length a, the new x is a−1−h, which is nonnegative by row ordering. The inverse even works when all rows below the first have length one. Each peel decreases the number of rows and therefore terminates. Reading the pairs from outermost to innermost gives a unique finite list. Its length d is the number of diagonal boxes, since each peel removes the first row and column. The empty partition gives the empty list.

For pairs (x₁,y₁),…,(x_d,y_d) in that order, let uᵢ=xᵢ+yᵢ. Then

    rank = Σᵢ (xᵢ−yᵢ),         area = d² + Σᵢ i uᵢ.

For the area calculation, the largest row plus the length of a wrapped partition equals the old such sum plus 2+x+y. The inner partition thus has perimeter statistic 2(d−1)+Σ_{i≥2} uᵢ. Wrapping adds that statistic plus 1+x₁+y₁ to the inner area. This changes (d−1)² to d² and increases the depth of every inner pair by one. Induction proves the displayed formula. In Lean, `rows_injective` and `rows_surjective` give uniqueness and existence, and `rows_area` and `rows_rank` give the two formulas.

## Signed evaluation at −1

The sign of a hook code is the product of the signs contributed by all its multiplicities xᵢ and yᵢ. Subtraction and addition have the same parity. At a fixed depth j each multiplicity t contributes (−1)ᵗq^(jt), so its generating series is 1/(1+qʲ). In the mechanized proof `coins_series` establishes the exact recurrence by partitioning multiplicities into zero and positive. Lowering a positive multiplicity by one lowers degree by j and reverses the sign. There are two freely chosen multiplicities at each depth, which supplies two identical denominator factors. Thus depth d contributes the coefficient of q^(d²)∏(1+qʲ)⁻². Both the zero denominator length and the shift at d=0 are included.

For each degree n only depths with d²≤n can occur. The proof enumerates all legal codes at these depths without repetitions. Their images form a permutation of the literal partition list by the inverse construction and the area formula (`partitions_perm_hooks`). Weighted summation is invariant under this permutation; summing the depth contributions gives the formal `mockCoeff n` for every n. Equality here concerns ordinary f, before substitution, multiplication by a q-prefactor, or addition of any nonholomorphic term.

## Controls and information content

The empty partition has rank 0 and contributes +1. At n=1 the singleton has rank 0 and ordinary crank −1, giving opposite signs. At n=2 both ranks are odd, giving f₂=−2 and P₂=2. At n=4 the depth-two partition [2,2] adds +1; dropping that slice changes −3 to −4. At n=8 the partitions [8] and [2,2,1,1,1,1] have ranks 7 and −4. Both lie in rank bin 7 modulo 11 and have opposite signs. Thus a reader given only this bin cannot recover a partition's sign even with the degree supplied. An authentic parity observation suffices for the sign. The coefficient proof uses the full literal enumeration; it needs no independently tracked winding.
