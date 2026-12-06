# Stability on fixed periodic rows, and an exact eight-plane source benchmark

Pinned antecedents: [three-plane real certificate](../real-decay/README.md) and [source-derived limb recurrence](../limb-source/README.md), revision `cd99e8b16acc8d514fe6ae645aab900ee9980eb1`. Run `node replay.cjs`. The classical Fourier/energy argument below is exact; finite-field checks exercise its algebra but are not by themselves a real stability proof. This is not a Lean build.

## Exact linear operator and the contracting subspace

In the grouped pressure model use populations (rest,plus,minus) with weights (2/3,1/6,1/6) and weighted squared norm Σf_i²/w_i. Dividing population coordinates by √w_i makes the space Euclidean. The density and momentum projection has orthonormal rows e=(√(2/3),1/√6,1/√6) and m=(0,1/√2,−1/√2); their coordinates are d and √3J. The complementary vector is k=(1,−1,−1)/√3. Linear equilibrium is the isometric inclusion of (d,√3J), and streaming is diagonal and unitary on a Fourier mode with multipliers (1,exp(−iθ),exp(iθ)). Thus, with c=cos θ and s=sin θ, the retained matrix and the lost row are

    A = [[(2+c)/3, −i s/√3], [−i s/√3, c]]
    B = [√2(1−c)/3, i√(2/3)s].

Orthogonal projection gives I−A*A=B*B. A second application gives I−(A²)*A²=[B;BA]*[B;BA]. The determinant of the 2×2 stacked matrix is −4i s(1−c)/(3√3). Its squared Frobenius norm is at most 2||B||²=8(1−c)(2+c)/9 because A is a contraction. The least eigenvalue of the positive Gram matrix is at least determinant magnitude squared divided by its trace. Therefore the squared gap at nonneutral θ is at least

    γ(θ) = 2s²(1−c)/(3(2+c)).

At θ=0, mass and momentum are fixed; exclude those mean modes. At even-row θ=π, A=diag(1/3,−1): include its density coordinate with squared two-step gap 80/81, and exclude only its alternating momentum. On the resulting subspace choose γ_N as the minimum of these positive bounds for N≥3. One elementary bound is γ_N≥64/(9N⁴), using |sin θ|≥2/N away from 0 and π and 1−cos θ≥8/N². For eight planes the minimum exceeds 1/32: the smallest candidate is at |θ|=π/4, and the inequality there reduces to √2/2<26/35. This radius is grid dependent, not uniform under refinement.

## Nonlinear contract, with the true alternating orbit retained

Write R²=Σ(d²+3J²). The correction g_i=J_i²/[2(b+d_i)] contributes (−2g,g,g) before streaming, with weighted norm 3√2||g||₂. Streaming is an isometry and projection contracts, so ||N(x)||≤R²/(b−R) in the admitted ball; use ||J²||₂≤||J||₂²≤R²/3. Use ||L||≤1 and ||L²||≤sqrt(1−γ_N)≤1−γ_N/2 on the contracting subspace. If R≤b γ_N/40, the first step has norm at most 2R and the nonlinear error over two steps is at most R²/(b−R)+4R²/(b−2R)≤10R²/b. Therefore ||T²x||≤(1−γ_N/4)R. Mean and alternating invariants are exact; the even-time ball is invariant.

For an even row y_t=(0,a(−1)^(i+t)) is an exact period-two orbit. Its nonlinear flux is constant and disappears from the streamed moments. Take a from the initial alternating momentum, write x=y+u and R=||u||. The same projection bound applied to the difference gives ||N(y+u)−N(y)||≤4(|a|+R)R/b for |a|,R≤b/4. Indeed the difference of g expands into (2y_J u_J+u_J²)/[2(b+d)] − y_J² d/[2b(b+d)]; under the projection bound the coefficient of |a|R/b is at most 4√(2/3)+√2/2<4, and that of R²/b at most 2√2/3. If |a|+R≤bγ_N/80 initially, R'≤2R and the two nonlinear errors are bounded by 20(|a|+R)R/b, so again R''≤(1−γ_N/4)R. The rest of the state decays toward the orbit, not to zero when a≠0.

All admitted even and odd steps have density and each grouped population positive. Indeed the bounds ensure ||d||∞<b/4 and ||J||∞<b/4: ρ≥3b/4, the moving groups ρ/6±J/2+J²/(2ρ) are strictly positive, and the stationary group 2ρ/3−J²/ρ is positive. The proof is for the grouped law, not the general 19-channel solver on nonuniform transverse data.

## Independent eight-plane source checks

At b=10,000 use d=(0,1/2,1,1/2,0,−1/2,−1,−1/2), with (a) J=0, (b) J_i=(−1)^i. The perturbation R=√3 qualifies in both certified balls (for the second, 1+√3<b/2560). From the exact initial pair, a small-limb prime-11 producer ran 64 steps for each profile. An independent wide modular evaluator agreed at full retained precision on 1,040 density and momentum coordinates per run; a separately reduced rational oracle checks the initial two steps. The zero alternating sum and the sign-flipping nonzero alternating sum were verified at every step in the respective charts, with the current exact scale tag accounted for. The cold run used 20 initial live digits and the warm run 22; each retained five at the end. These are bounded run profiles and verification budgets, not minimal widths.

There is no scalar rational reconstruction inside the producer, no rounding, and no damping of the exact alternating mode. The physical bound holds independently for all time on its stated fixed-row domain, but the finite residue replay does not imply a fixed-memory source for all time. No global Navier–Stokes or continuum assertion.
