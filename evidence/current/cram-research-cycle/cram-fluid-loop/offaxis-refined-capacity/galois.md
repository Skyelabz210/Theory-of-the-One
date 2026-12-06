# Stress-field degree at N=16

At N=16, the exact physical velocity, pressure and streamed arithmetic state lie in the real cyclotomic field K=Q(z+z⁻¹), with z a primitive sixteenth root. Indeed cos(z^s) is real cyclotomic, and the sine lives there since i=z^4 and sin(-s) produces the corresponding sign change when conjugating i. The real subfield has degree four. Its four embeddings are represented by z→z^k for k=1,3,5,7; z→z^{-k} yields the same real embedding. Every lattice constant and update operation has rational coefficients, so changing k in the initial root and its derived phases transports the same formula by the associated automorphism.

Both 998244353 and 2013265921 split the full cyclotomic extension (1 mod 16); the pinned code Hensel-lifts a primitive root in each prime-cube ring. All streamed density inverses and readout density inverses in the four embeddings are successfully computed in each independent ring. Thus all operands are defined by rational-field arithmetic in the displayed local rings. If two conjugates of the exact physical pressure scalar were equal in K, their values at the same base embedding into a prime-cube residue would agree. Pairwise-distinct residues prove pairwise-distinct conjugates. Both off-axis reads are rational at launch; at each actual update 1,2,3,4 both modes have four distinct conjugates in both rings. Therefore each scalar generates K at the measured four-step target; a quadratic N=8 phase representation cannot encode it exactly without new algebraic coordinates. No algebraic height, exact physical value, or impediment to projecting one approximate real embedding follows from this limitation.

Replay: node galois-degree.cjs ../diffusive-offaxis-stress/offaxis-stress.cjs (input pinned at bbb8a4c181499f18431af61fd82b6dc81fff9267). The patched replay extracts the two full-stress reads in each root embedding, retains every k=0..4 sample, and otherwise uses the independent grouped/full19 paths with exact conservation.



## Constructive quartic coefficient acquisition

At each split prime cube, the four root readouts are enough to acquire the coefficient vector of the exact pressure scalar modulo that cube. Use alpha=z+z⁻¹. Its minimal polynomial is alpha⁴−4alpha²+2, whose discriminant is 2048. Hence the Vandermonde determinant formed on the four root values has unit square 2048 at either odd prime. Solving the resulting matrix in the residue ring gives the unique power-basis coefficient residues. Formally this recovers good reductions of the exact pressure's coefficients in the local ring: all four pressure embeddings are integral locally because their input field updates used only local unit inverses, and the matrix inverse is also integral locally. Root-input provenance is supplied by the common pinned source and specified automorphism powers. This is not CRT reconstruction of unbounded integer heights. The reproduced odd coordinates are nonzero at each evolved time, consistent with the exclusion of Q(√2)=span(1,alpha²).

Run node acquire-quartic.cjs ../diffusive-offaxis-stress/offaxis-stress.cjs.


Reproduce the direct coefficient acquisition with `node galois-interpolate.cjs ../diffusive-offaxis-stress/offaxis-stress.cjs`.
