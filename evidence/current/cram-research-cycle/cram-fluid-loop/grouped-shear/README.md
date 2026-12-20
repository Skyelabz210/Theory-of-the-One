# Grouped shear with a transported rounding error

This is a separate shear-only collision in D3Q19 channels, not the full nonlinear Option 2 update. Apply it to a finite periodic x-row, repeated in y and z. Take a constant background of \(P\) times the movement populations \(3328,556,278\) (rest, each axis, each diagonal). The plane's scalar transverse momentum is \(J_i\). Keep an exact remainder \(r_i\in[0,5]\), initially zero, and use
\[
q_i=\big\lfloor (J_i+r_i)/6\big\rfloor,\qquad r_i'=J_i+r_i-6q_i .
\]
At each x sign \(\sigma\), transfer \(q_i\) from \((\sigma,0,0)\) to \((\sigma,1,0)\). Transfer the remaining \(J_i-2q_i\) from rest to \((0,1,0)\). Transfers may be signed. The x-moving groups keep the same two masses \(1668P\), so no longitudinal pressure is generated from the shear. Each has transverse momentum \(q_i\); the x-stationary group has \(J_i-2q_i\). Therefore stream-and-collide preserves density pointwise, keeps \(J_x=J_z=0\), and gives \(J'=J+\Delta q\), for \(\Delta f_i=f_{i-1}-2f_i+f_{i+1}\).

## All-time error against exact discrete heat

Let \(H=I+\Delta/6\). Writing \(q=(J+r-r')/6\) and expanding the recurrence gives
\[
J^n-H^nJ^0=\frac{\Delta}{6}
\left[-r^n+\sum_{k=1}^{n-1}(H^{n-k}-H^{n-1-k})r^k\right].
\]
Constants are killed by \(\Delta\), so center each remainder at \(5/2\). For a normalized Fourier mode, \(H\) has \(\lambda=1-(1-\cos\theta)/3\in[1/3,1]\). Taking absolute values and summing the geometric series gives the time-uniform bound \(5(1-\lambda)\) for that mode, including zero at the constant mode.

For a pointwise bound, use the convolution kernel \(K_s\) of \(H^s\) on the integer line. This kernel is symmetric and decreasing away from zero: the starting kernel has this property, and convolution preserves it by expressing decreasing symmetric kernels as positive combinations of interval indicators. Thus the first-difference norm in \(\ell^1\) is \(2K_s(0)\). The Fourier integral and \(\sin(|\theta|/2)\ge|\theta|/\pi\) give \(K_s(0)\le\sqrt{3\pi/(8s)}\) for \(s>0\). Together with direct \(s=0,1\), this yields first-difference norm at most \(3/\sqrt{s+1}\). Split \(H^j\) into four factors of exponents differing by at most one and put one difference on each: \(\|\Delta^2H^j\|_1\le 81/(\lfloor j/4\rfloor+1)^2\). Periodization does not increase that norm. Since \(H-I=\Delta/6\), the displayed error identity gives a pointwise bound at most \((5/12)(4+9\pi^2)<40\) population counts at every time, on every periodic row. This is an error against exact discrete heat. It is not a continuum theorem. In original momentum units divide the bound by \(P\).

If the initial profile obeys \(|J_i^0|\le2P\) with integer \(P\ge1\), heat is a max-norm contraction, so \(|J_i^n|<2P+40\). Since \(|r-r'|\le5\), transfer magnitudes are bounded by \((2P+45)/6\) and \((4P+85)/3\), respectively. Both fit within the relevant baseline populations even at \(P=1\), proving strict positivity in this domain.

## Independent replay and parking

Run node replay.cjs. It evolves only population lanes and the small remainder, derives the signed low momentum in its certified window from the four authentic transport lanes, checks it against held-out 17, and projects this read to mod 6. It then uses remainder subtraction and precomputed division by 6 separately in each lane. It does not acquire the parking remainder from the reference evolution. It **does** use a bounded signed moment read before projecting to mod 6, not a raw mod-6 lane and not a claim that the full moment can be reconstructed outside the window. The path uses no scalar population trajectory; the independent exact heat and per-step scalar collision serve as test oracles only.

Matched physical time \(t=1/2\), at \(P=144\) on 8/16/32 planes: 1,775,360 modular population comparisons and less than three population counts of maximum error across each trajectory. All 46 single-lane replacements of the negative test reading were rejected within the declared check window. On the original eight-plane profile, momentum first reaches zero at steps 36 (P=1), 71 (P=36), and 84 (P=144). The three-plane initial state \((1,0,-1)\) with zero remainders instead enters an exact period-three joint state. The uniform error bound is not a universal extinction claim. Nonlinear pressure response remains separate.
