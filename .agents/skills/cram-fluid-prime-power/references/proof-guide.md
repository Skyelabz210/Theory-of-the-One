# Deriving a local source certificate

For the balanced periodic three-plane D1Q3 fixture, write \(b=10{,}000\), \(\rho_i=b+d_i\) and \(g_i=J_i^2/(2\rho_i)\). For a different recurrence, derive its physical equation, homogeneous map, coordinate order and scale rule before reusing a certificate. Use the companion white paper for the full proofs on this fixture.

1. **Parameterize the source.** The executable ball is \(d=(1,-1,0)+p^k(u,v,-u-v)\), \(J=0\), with \(u,v\in\mathbb Z_p\). Choose an ordered target \(p^{a+\beta}(g_l-g_r)\bmod p^m\). Here \(a\) clears the physical denominator and \(\beta=\max(0,\max_i(r_i-2s_i))\), where \(r_i,s_i\) are orders of scaled density and momentum. Record the exact time convention.
2. **Propagate the reference and two source directions.** Write the state change as \(A_tu+B_tv+E_t\). Bound every entry of \(E_t\) below in valuation by \(e_t\). Initialize the columns with \(p^k(1,0,-1)\), \(p^k(0,1,-1)\) in density, zero in momentum. Bound the initial zero error at the setup width.
3. **Prove the valuations survive.** If \(x,y\) are perturbations in scaled density and momentum, bound their orders by \(X,Y\) from the two columns and \(e_t\). Require \(X>r\), matching pressure-bump upper and lower bounds, a common state to positive precision, and a unit in any reference with positive \(a\). A zero residue supplies a lower valuation bound. Scale cancellation during streaming is checked again at the next state.
4. **Bound the error.** For \(g(\rho,j)=j^2/(2\rho)\), the exact remainder after its linear differential is \((y-jx/\rho)^2/[2(\rho+x)]\). For primes at least 5 use the bound

   \[
   \min\{e_t+\beta+\min(s-r,2s-2r),\ \beta+2\min(Y,s-r+X)-r\}.
   \]

   After streaming, take the minimum of all three pressure bounds and \(e_t+\beta\). For the last contrast check only its two pressure bounds. The numerical evaluation reduces width by \(2\max r_i\) per step, which covers the squared derivative denominators.
5. **Derive the exact information count.** Once both final errors have order at least \(m\), write the output as \(c+L_0u+L_1v\bmod p^m\). Let \(h=\min(m,v_p(L_0),v_p(L_1))\). Dividing both slopes by \(p^h\) produces the weights of one exported class modulo \(p^{m-h}\). When \(h<m\), at least one weight is a unit, so all \(p^{m-h}\) classes occur. When \(h=m\), the target is constant. Find a rational witness that varies a unit direction.
6. **Test the first failed premise.** If the density guard fails, a source ball can contain different pole itineraries. A setup-width refusal can change on widening. A true nonzero second finite difference modulo the requested power rules out a single affine decoder on the declared ball. Preserve the first refusal step, alternative precision and exact witness.

For strict full-state budgets the shared formula is \(1+\max_t(S_t+\max_{i:z_i(t)\ne0} v_p(z_i(t)))\), including the common denominator. A claim for every time requires closed transitions valid for every lift and a nonvanishing argument. For a reported next jump, scan the entire preceding interval and replay the endpoint at both widths.
