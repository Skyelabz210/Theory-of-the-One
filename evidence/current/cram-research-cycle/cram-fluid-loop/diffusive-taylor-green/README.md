# Pressure-bearing diffusive Taylor–Green control

## Reproduce

Run `node split-and-real.cjs`, `node split-and-real.cjs second`, `node prime11.cjs`, `node prime17.cjs`, and `node moment-and-fault-control.cjs`. Exact interval endpoints in the JSON receipt have denominator `2^260`. Decimal columns are display-only. The prime-11 and prime-17 replays use bounded integer-valued JavaScript arithmetic (intermediates below 2^53, including inputs to modular reduction); this is not a claim of an integer-only production backend. No rounded real quantity is supplied to a residue update.

## Benchmark and what is being read

On the unit periodic square let X=2πx, Y=2πy, A=1/8 and ν=1/48. Use
`u=A (sin X cos Y, -cos X sin Y) exp(-π²t/6)` and
`p=(A²/4)(cos 2X+cos 2Y) exp(-π²t/3)`.
The field is divergence-free. The advective acceleration is minus the pressure gradient and each velocity component has Laplacian eigenvalue -8π². This verifies the exact incompressible planar solution directly. In the discrete comparison use periodic z-invariant D3Q19, relaxation 1, Δt=8/N², λ=8/N, lattice density 1+3λ²p(0) and lattice momentum ρλu(0) at equilibrium. Its nominal viscosity under that scaling is 1/48.

At t=1/8 and 1/4 measure pressure contrast p(0,0)-p(1/4,1/4) and centered discrete vorticity at (1/4,1/4). Compare to `exp(-π²t/3)/64` and `(π/2) exp(-π²t/6)`. The second pressure read is the discrete inner product with cos(2X)+cos(2Y), rescaled to the identical continuum contrast. Directed dyadic intervals enclose each real update and the analytic reference. The π bound comes from the alternating Machin series; for both queried times the exponential argument lies between 0 and 1, so the alternating remainder after degree 96 is bounded by 1/97!, below a 260-bit dyadic unit. The arctangent tails are also below one such unit.

| N | Pressure signed error t=1/8 | Pressure signed error t=1/4 | Vorticity absolute error t=1/8 | Vorticity absolute error t=1/4 |
|---:|---:|---:|---:|---:|
| 8 | 0.00528859 | 0.00686915 | 0.12736104 | 0.11882153 |
| 16 | 0.00358654 | 0.00066960 | 0.03207985 | 0.02752144 |
| 32 | -0.00004226 | 0.00070493 | 0.00772338 | 0.00689781 |
| 64 | 0.00051158 | 0.00041705 | 0.00195301 | 0.00171493 |

The coarsest through 32² grids have independent nine-group vs 19-population modular comparisons at every site/update, 104,832 comparisons per completed branch. Both split-prime evaluations use primitive roots and prime cubes. The real comparator uses all 19 weights through 32² and their exact nine-group sum on 64². 64² is real-only; no small-prime result there. The D3Q19 weight moments through degree three show equilibrium preserves mass and all three momentum components, and periodic streaming preserves their global sums. Real replay checks positivity of outgoing population lower bounds. Mod-17 detects an injected +11³ error in a density word at the positive pressure probe: p11 cannot see it, and the same pressure multiplier N²/192 is a unit mod 17. This control concerns that probe and an available independent channel, not correction or detection for every fault.

## Why the first pole is avoidable

Initialize from separately specified exact density and exact lattice velocity v, so J=ρv is an equality before reduction. Instead of trying to invert ρ to compute the first equilibrium, use
`w_e ρ [1 + 3 e·v + (9(e·v)^2 − 3 v·v)/2]`.
No inverse of ρ is needed, even at ρ=0 in the residue lane. This is cancellation of an authenticated factor, not modular inversion of a nonunit or recovery of hidden digits from a lone J reading. It crosses all 16 initial p11 nonunits on 8² and 48 initial p17 nonunits on 32² without widening. The remaining p11 steps are unit-admissible through both times at 8², 16², 32². The p17 unit-only branch completes 8², refuses 12 input densities at step 2 on 16², and 16 at input step 1 on 32² (input step 0 is initialization). These are local chart refusals, not proof that no alternative readout is possible.

The p11 phase ring uses `z^(N/4)+a z^(N/8)−1` with `a²=−2` and `a≡3 (mod 11)`. Multiplying by the companion with the opposite sign of a gives `z^(N/2)+1`. The factor is irreducible mod 11 on these meshes: primitive N-th roots have degree ord_N(11)=N/4 for N=8,16,32. The p17 chart is scalar up to N=16 and quadratic at N=32. Coefficient width is three prime digits; chart dimension increases with N.

## Baseline consequence

A residue-exact trajectory and convergence of one physical observable do not establish convergence of another. Pressure rebound appears in both the point contrast and the selected pressure mode. The next test separates start-up phase from pressure error within a fixed time window. At relaxation 1, changing nonequilibrium populations without changing density or momentum cannot change the first post-collision state; that is a negative control, not a candidate repair. This does not establish an asymptotic pressure rate or a Navier–Stokes regularity result.
