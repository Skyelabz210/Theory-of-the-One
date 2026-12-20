# The mixed pressure term never lowers the sharp local width

This refines [the existing three-candidate independent-fiber theorem](../PROOFS.md#2-sharp-full-collision-read-including-cancellations-at-2-and-3). For \(q=(\rho-b)/6-J/2+J^2/(2\rho)\), take \(r=v_p(\rho)<a\), where \(a\) is the density width, and let \(w\) be the momentum width. The fixed background is \(b\). The sharp oscillation over independent density and momentum perturbations equals the minimum of the two axis candidates. Mixed increments can tie, but a minimum always has a one-coordinate witness.

## Classical proof

Put \(t=v_p(2J)\), \(e=v_p(2J-\rho)\), \(C=\rho^2-3J^2\), and \(\mu(s,b)=\min(s,b)+[p=2,\ s=b<\infty]\). Use \(+\infty\) for the valuation of zero. Denote the density, momentum and mixed candidates by \(A,B,M\) in the order of the existing theorem. Then
\[
M-B=a-r+\mu(t,w)-\mu(e,w).
\]
If \(e\le t\), monotonicity of minimum and the single dyadic bonus give \(\mu(t,w)\ge\mu(e,w)-1\), hence \(M\ge B\). Otherwise \(t<e\) gives \(t=r\) because \(2J-\rho\) has higher valuation than \(2J\). For \(w\le r\), \(\mu(r,w)\ge\mu(e,w)\), again giving \(M\ge B\).

For \(w>r\) in that latter case, \(M=a+w-r-v_p(2)\ge a\). At odd \(p\), \(2J/\rho\equiv1\pmod p\), hence \(4C/\rho^2\equiv1\pmod p\). Thus \(v_p(C)=2r<r+a\) and \(A=a-v_p(6)\le a\). At \(p=2\), \(v_2(J)=r-1\), giving \(v_2(C)=2r-2\) and \(A=a-3\le a\). Consequently \(M\ge\min(A,B)\) in all cases. The exact split from the previous theorem then proves the lower bound, and an axis attaining that minimum proves sharpness. Multiplying the output by \(p^\beta\) shifts both candidates by \(\beta\).

## Pinned Lean and exact replay

`PrimeObservablePressure.lean` contains six named Lean declarations, including the cleared numerator identity, a divisibility-and-attainment recombination theorem, the normalized unequal-axis witness, and `pressure_mixed_redundant`. The latter proves the candidate inequality with abstract finite integer valuations and explicit hypotheses \(t<e\Rightarrow t=r\) and \(t<e\Rightarrow A\le a\). Their derivation from \(\rho,J\), infinity case handling, and the fully instantiated \(p\)-adic sharp-width statement are the classical proof, not new Lean declarations.

Use Lean 4.27.0-rc1 (Std only). Run `lean -DwarningAsError=true PrimeObservablePressure.lean` and compare `lean-axioms.txt`. The six reports use only standard Lean axioms. Run `python3 -IB replay.py` and compare `replay.txt`. The direct cross-multiplied outgoing-pressure formula gives the same bound using the two axes and using the full perturbation grid in 50,400 fibers over seven primes. The mixed candidate ties in 412, and never lowers the minimum. No full-fluid chart or arbitrary correlated-fiber claim is made.
