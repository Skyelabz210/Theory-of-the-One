# Off-axis stress pressure on a two-mode exact flow

This uses the same scheme and window as [the Taylor–Green pressure study](../diffusive-pressure-window/README.md), with a new planar periodic source. The wavevectors are a=(1,2) and b=(2,1), ε=1/32, viscosity ν=1/48, and time step Δt=8/N². Use lattice velocity (8/N)u, launch density ρ=1+3(8/N)²p, and launch momentum J=ρu_lattice. Sample every lattice time in [1/8,1/4] at N=8,16,32, plus a separate launch sample. No real enclosure feeds the modular transport.

The real reference updates the full 19-population stencil with directed 260-bit dyadic enclosures and checks positive lower endpoints for outgoing populations. It bounds π via Machin's formula and the analytic decay by an alternating exponential expansion. The pressure exponent is less than 3, and the bound 3^97·2^260 < 97! puts the final Taylor tail below a dyadic unit. The modular producer uses the exact reduced nine-group stencil. A separate 19-population lane run checks all fields and an expanded formula for the stress read. No state fractions are reconstructed.

## Reads and controls

The cosine pressure coefficient at nonzero q is −2 times the grid mean of (q·u)² cos(2πq·x), divided by |q|². The modular reference separately evaluates the diagonal and cross terms and computes the phase via the cosine angle-addition identity. The analytic coefficients at a+b=(3,3) and a−b=(−1,1) are −ε²/2 and −9ε²/2; both decay by exp(−40π²νt). The old axial pressure modes (2,0) and (0,2) miss this pressure at launch. Omitting cross stress gives +2ε² and −2ε² at launch, including the wrong sign on a+b. The axial numerical modes later are not assumed to vanish exactly. For comparison, the vorticity cosine coefficient at a is −10πε·exp(−20π²νt). Its modular counterpart omits the common π factor.

At each time the receipt lists full stress, diagonal-only stress and density pressure for each of the two modes; vorticity follows. It also records the old axial reads. Error peaks are sampled absolute maxima, and integrated squares are for piecewise-linear interpolation of signed errors. The analytic answer is used only to score each observable. Decimals are for display; directed interval endpoints are integers with common denominator 2^260.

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
