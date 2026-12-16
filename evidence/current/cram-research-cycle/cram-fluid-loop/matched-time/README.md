# Matched-time and nonzero fixed-point controls

Independent coordinator replayed both harnesses on the unchanged pinned D3Q19 source, with the same stated precision and pair-window variations. From this directory run:

- `node fixed-point.cjs ../../cram-fluid-d3q19/replay.cjs`
- `node refine.cjs ../../cram-fluid-d3q19/replay.cjs`

At 36× resolution the original exact first-step shear response is followed by a nonzero full-population fixed point at step 32, confirmed at step 33. The exact linear heat stencil decays below 1/8,000 scaled counts by step 128 on the same initial profile. Exact fixed-point and heat receipts are provided. This pins the limitation to this quantized fluid model; it does not rule out other precisions or quantizers.

On matched-time 8, 16, and 32-plane tests, raising precision in proportion to grid resolution squared did not give a uniform monotone improvement against the exact discrete heat stencil in the tested time window. The 8-plane 36× run first develops unintended x momentum at step 3, before the rounded nonlinear tensor is active. Under unrounded D3Q19 pure transverse planar flow with constant density and Jx=0, the two x-moving mass groups both equal rho/6. Controlling those groups is now a direct test for the next repair, not an inferred success.

This is a numerical control of the declared discrete operators, not continuum convergence or global regularity. Preserve pressure, shear, spurious modes, positivity, mass, all momentum, and exact source-window checks as separate acceptance gates.
