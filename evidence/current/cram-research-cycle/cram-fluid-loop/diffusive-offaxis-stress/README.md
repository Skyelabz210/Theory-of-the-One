# Off-axis stress pressure on a two-mode exact flow

Baseline: Theory-of-the-One 03ee445b75dbf2d5e6b460a1080f196f7cea548c, trace in diffusive-pressure-window/README.md. New trajectory: planar periodic equal-shell modes (a=(1,2), b=(2,1)), (epsilon=1/32,
u=1/48,Delta t=8/N^2). Velocity/lattice conversion (u_{lattice}=(8/N)u); equilibrium launch (J=ho u_{lattice}), (ho=1+3(8/N)^2p), no added momentum. Evaluate (N=8,16,32), every lattice time in fixed physical [1/8,1/4], plus a separate launch sample. No output interval is used by the modular transport.

The real reference independently updates the full 19-population stencil with directed 260-bit dyadic intervals and enforces positive lower endpoints on all outgoing populations. Its analytical comparison uses a Machin arctangent bound and exp Taylor enclosure; the pressure exponent is below 3 and (3^{97}2^{260}<97!), so a single terminal dyadic unit safely encloses the alternating series tail. The residue-native run uses the exact reduced nine-group stencil and reconstructs no rational fraction. Reference residue evolution uses all 19 populations and compares every cell and field at every step, as well as separate phase and stress formulas. Neither projective small-prime capacity, lane-only real certification, nor all-grid convergence is claimed.

## Reads and controls

A cosine pressure coefficient at nonzero mode (q) is (-2\,\mathrm{mean}[(q\cdot u)^2\cos(2\pi q\cdot x)]/|q|^2). The modular reference expands ((q\cdot u)^2) into signed diagonal and cross terms and independently builds the phase via (cos(alpha+eta)=cosalphacoseta-sinalphasineta). The physical pressure comparison uses the independently derived coefficients (-epsilon^2/2,-9epsilon^2/2) at (a+b=(3,3), a-b=(-1,1)), both decaying by (e^{-40pi^2
u t}). At launch the old x-only/y-only pressure modes (2,0),(0,2) are exactly zero; true off-axis pressure is nonzero. With the cross stress omitted at launch the estimates are (+2epsilon^2,-2epsilon^2), with the q+ sign wrong. The two axial checks target the previous axial read; smaller numerical values later are not used to assert an exactly zero axial numerical field. The vorticity Fourier observation at (a) is quarter-scaled as needed to produce the physical cosine coefficient, compared against (-10piepsilon e^{-20pi^2
u t}).

Per-sample error ordering: q+ full/omit-cross/density, q− full/omit-cross/density, then vorticity at a. Per-sample axial reads: (2,0),(0,2), each full/omit-cross/density. Store pressure and vorticity signed endpoints; maxima are absolute sampled errors, integrals are of squared piecewise-linear interpolations. Node prints decimals only as a convenience, and interval endpoints are integer numerators over (2^{260}). The modular vorticity reading omits the common factor (pi); no analytic amplitude enters the stress read.

## Results (display values)

| N | q+ full peak | q− full peak | q+ omit peak | q− omit peak | q+ density peak | q− density peak | vorticity peak |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | 6.379957e-5 | 2.154404e-4 | 7.258342e-4 | 1.013317e-3 | 6.305399e-4 | 2.970024e-3 | 3.538195e-2 |
| 16 | 6.250059e-6 | 3.521196e-5 | 8.529406e-4 | 8.917857e-4 | 3.117196e-4 | 2.149565e-3 | 7.613394e-3 |
| 32 | 2.084960e-6 | 6.595362e-6 | 8.708492e-4 | 8.751987e-4 | 5.454419e-5 | 1.233684e-3 | 1.791253e-3 |

Strict ordering was checked directly on integer endpoints for both full stress peaks and their integrated squares, and for both vorticity measures across successive refinements. At each mesh both pressure stress peaks are strictly below their density and omit-cross counterparts. The q+ omitted-stress bias does not decrease on refinement. On each of two independent split primes, 108,864 complete-state comparisons and 351 readout comparisons pass (both counts include the common launch sample), and total mass/momentum exactly equal ((N^2,0,0)) on every lattice step. Pressure and vorticity measures improve over the tested window, not a claim of uniform real pressure certification from the finite residues.

## Replay

```sh
node offaxis-stress.cjs 8 16 32
CRAM_SPLIT_PRIME=second CRAM_MOD_ONLY=1 node offaxis-stress.cjs 8 16 32
```

Run `node verify-window.cjs receipt.json receipt-second.json` from this directory to check strict interval orderings. The second receipt is modular only; it does not independently certify real positivity. `node launch-control.cjs` checks both signs of the second wave in the prime-11 and prime-17 cyclotomic rings on all three meshes. Negating just that wave reverses both off-axis coefficients but leaves the tested axial outputs identically zero at launch. Suppressing cross stress reverses the sign of mode (3,3) while leaving its frequency unchanged.

The separate [one-step observable lift](../offaxis-targeted-lift/README.md) resolves both physical stress-pressure coefficients at the first time just on the 8² mesh; this is not claimed for the rest of the window.
