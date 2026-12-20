# Option 2: six-tensor D3Q19 collision and signed parking

Run node replay.cjs for the two scalar controls, or node replay.cjs --lane-only without either one. The code uses a deterministic integer-sampled Taylor–Green velocity field (8-point sine table with 707/1000 at diagonal phases) and a 1% density perturbation. It is an 8³, 32-step replay, not a continuum or turbulence result.

## Six reciprocal reads, not nineteen

Let \(b=10000,\ d=\rho-b,\ P_2=b^2-bd+d^2,\ D=b^3\). For each of the six signed entries \(U_{\alpha\beta}=j_\alpha j_\beta\), compute its compensated rounded tensor reading
\[
T_{\alpha\beta}=\left\lfloor (U_{\alpha\beta}P_2+D/2)/D\right\rfloor .
\]
Read the canonical remainder in the fixed \(D\)-parking view and send only that remainder to each transport lane. Subtract before applying the precomputed \(D^{-1}\bmod p\). This works for negative off-diagonals, not just positive squares. The source bounds in the replay use the wider combined period \(>2\) times total nonnegative mass, so the signed moment views have a certified interpretation. Each of the six tensors and the relevant small readouts also checks against the narrower 19,019-frame where its range permits. The wide frame uses additional authentic sisters and never consumes mod 17. It provides a source/range check and endpoint certificate; no claim is made that the four small primes alone certify every original state.

For the nine unoriented velocity pairs \(c,-c\), write \(a_c=36w_c\), so \(a_c=2\) for axes and \(1\) for diagonals. Their continuous equilibrium pair sum at the supplied tensor is \(S_c^*=a_c(2\rho+9c^TTc-3\operatorname{tr}T)/36\). The six diagonal differences \(B_c=f_c-f_{-c}\) are rounded from \(c\cdot j/6\) (D3Q19 diagonal weights). Set the three axial differences to the respective components of \(j-\sum_{\rm diagonals} B_c c\). This ensures \(\sum_c B_c c=j\) even if some components of \(j\) are odd. Choose the pair sum nearest to \(S_c^*\) in the parity class of \(B_c\), then emit \((S_c+B_c)/2,(S_c-B_c)/2\). Use the rest channel for \(\rho-\sum_c S_c\). This gives exact mass and three-component momentum. The positivity guard requires \(S_c\ge |B_c|\) and a nonnegative rest population; arbitrary inputs need not pass. The six nonlinear reads are distinct from the extra fixed-divisor rounding for pair parity, including a remainder modulo 72. The 40-bit parking figure applies to the reciprocal, not to the entire machine state.

Writing \(E\) for the tensor error against \(jj^T/\rho\), a component bound \(|E_{\alpha\beta}|\le\epsilon\) yields \(|c^TEc|\le4\epsilon\) and \(|\operatorname{tr}E|\le3\epsilon\), because the stencil has at most two nonzero coordinate components per direction. Thus the pair-sum target moves by at most \(45a_c\epsilon/36\) before parity rounding; the nearest point in a fixed parity class adds at most 1. This is a local error certificate. It is not an accumulated error or convergence claim.

## Exact comparisons and a checker boundary

The lane replay executes 16,384 collisions and 98,304 tensor reads, including 7,512 negative tensor inputs. Total mass stays 5,120,000 and each momentum component stays zero. The 9,728 final populations all agree with exact scalar density division **when the scalar control rounds each of the six tensor components first** and then uses the same conservative pair quantizer. All 2,801,664 population-lane comparisons match. A stronger control uses exact rational tensor components and rounds only at pair projection. It separates at step 2, cell 1, direction slot 7 (277 versus 278), and differs by up to 4 population units at the endpoint. This isolates intermediate quantization rather than a failed CRT transport.

Mod 17 is a held-out checker, but its single-lane guarantee depends on the source window. On the four-lane frame \(M=19019\), the sharp common window width is \(\min_p17(M/p)=17017\), by the [F05 criterion](../f05/README.md). Within the full signed range, \(-9000\) and \(8017\) collide on mod 17 and on all active lanes except 19. The exact test injects all 46 possible one-lane replacements of a narrow-window source; all are rejected by the window or held-out check. This is not protection from coherent faults in a source or rounding remainder.

## Lean proof core

[CRAMFluidReciprocal.lean](CRAMFluidReciprocal.lean) imports Std only. Run `lean --stdin < CRAMFluidReciprocal.lean` with the sibling `lean-toolchain` pin. The [build receipt](lean-check.txt) records the checked all-degree identity, signed remainder elimination including authentic lane input, the cleared reciprocal error, the half-up rounding bound, and their combined integer certificate. The population-pair construction and F05 specialization above are classical proof and replay, not part of this standalone Lean check.

## Weak-signal acceptance controls

See [pressure and shear thresholds and a precision control](weak-controls.md). Scalar agreement at the same precision is not enough to show the weak fluid response survives.
