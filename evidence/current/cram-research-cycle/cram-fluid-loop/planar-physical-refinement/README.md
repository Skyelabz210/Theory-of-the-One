# Matched-time pressure and shear on four planar D3Q19 meshes

## Same physical input, finer samples

Use a periodic unit interval, planar symmetry, D3Q19 BGK with full relaxation, and acoustic step Δt=1/N. On the signed period x∈[−1/2,1/2], prescribe ρ=10001−4|x|, Jx=Jz=0, Jy=x(1−4x²)² and sample at N=8,16,32,64. At times 1/4 and 1/2 measure P=[ρ(0)−ρ(1/4)]/3 and S=N[uy(1/N)−uy(−1/N)]/2, with uy=Jy/ρ. Changing N changes only the grid samples of the input. This acoustic scaling at fixed relaxation changes the effective physical viscosity, so the table is not a fixed-viscosity convergence or continuum certificate.

| Time | Approximate P at 64 planes | Approximate S at 64 planes |
| --- | ---: | ---: |
| 1/4 | 0.1468929434 | 0.000096713660 |
| 1/2 | −0.04552756883 | 0.000093712441 |

All four meshes give the same pressure signs and a positive shear that decreases between the two observations. Independent full 19-population reference arithmetic encloses each reading with width less than 10⁻⁴⁷. At both times the 32→64 mesh difference is less than 0.006 for P and 0.00000628 for S. The bounds use outward integer intervals with denominator 2¹⁹², and every emitted real population is positive. These are certified differences between finite grids; the decimal table is explanatory only.

## No-rounding producer

Summing the equilibrium populations with x-speed s=±1 gives emitted mass ρ/6+sJx/2+Jx²/(2ρ) and emitted transverse momentum Jy/6+sJxJy/(2ρ); stationary mass and transverse momentum are 2ρ/3−Jx²/ρ and 2Jy/3. Terms in Jy² cancel from the mass and longitudinal momentum. Stationary x-momentum is zero and moving x-momentum equals s times the mass. Summing the three emissions proves all three balances before streaming; streaming preserves the global sums. Reflection in z keeps Jz identically zero. Full relaxation is essential to closing the update on these fields.

The producer uses a common base-11 scale tag and exact nonunit factor removal, starting with 168 digits. The modular reference separately evaluates all 19 populations, starting with 460 digits and no feedback to the producer. Matched to a common scale, there are 8,160 field comparisons, at 12 certified digits relative to the smaller scale exponent. The producer ends with 25 state digits and scale exponent 11 on the 64-plane run. The observation routine charges any density factor removal before reporting its requested eight-digit residue. Pressure residues refer to 11^e P; shear residues refer to 11^F S where F is the maximum of the two valuations of scaled density used for velocity. The real positivity and real intervals are checked separately from modular agreement. No held-out-prime fault claim is made by this replay.

## Why matching lane reads does not itself certify a real error

For any finite combined source period M coprime to the input denominators, leave the longitudinal input unchanged and rescale Jy by (2M+1)/(M+1). This factor is 1 modulo M, but differs from 1 over the reals. Longitudinal evolution does not depend on transverse momentum, and transverse evolution is linear along the same longitudinal trajectory. Thus every transverse residue agrees at the original certified widths, while the true shear rescales. The replay checks the two exact source packets against each other and proves their real shear intervals disjoint at all eight sampled mesh-times for M=11^168. This is a different admissible source, not a counterexample on the original source.

For a real interval [L,U] and a known denominator D coprime to M, D(U−L)<M allows at most one numerator of the certified residue class. With unknown denominator bounded by H and coprime to M, H²(U−L)<M rules out two distinct fractions sharing a residue: their nonzero cross-difference would be an integer multiple of M strictly smaller than M in magnitude. An actual readout must also establish existence and account for extracted prime powers. No such height bound is assumed for the late fluid data.

Run `node replay.cjs` and compare [receipt.json](receipt.json). Classical planar calculation and exact finite replays, not a new Lean or general Navier–Stokes result.
