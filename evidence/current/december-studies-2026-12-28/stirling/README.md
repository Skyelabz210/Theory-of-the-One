# Stirling S(n,k): Lean module and exact CRAM transport test

> Reading note: status words here are not verdicts. Every result stays active. Written 2026-12-13 for Acid's "Stirling as a new finite-combinatorial test case" plan.

## What was built

| Item | File | State |
|---|---|---|
| Lean 4 module (no Mathlib, Lean 4.27.0-rc1, sits beside `StarLift` and `ResidueSeries` in Theory-of-the-One `formal/universal`) | [formal/universal/Stirling.lean](../../../../formal/universal/Stirling.lean) | compiles, 0 `sorry`, axioms only `propext`, `Quot.sound`, `Classical.choice` |
| Smoke evaluations | [formal/universal/StirlingSmoke.lean](../../../../formal/universal/StirlingSmoke.lean) | output in [lean_build_output.txt](lean_build_output.txt) |
| lakefile root entry (one line) | [formal/universal/lakefile.toml](../../../../formal/universal/lakefile.toml) | already on `main` |
| Exact transport experiment | [stirling_transport.py](stirling_transport.py) | output in [stirling_transport_output.txt](stirling_transport_output.txt) |

Source pin: Theory-of-the-One @ `a22121a`. The module imports `ResidueSeries` (for `sumBelow`) and `StarLift` (for the adjacent query) and reuses them instead of new operators.

## Layer 1: classical theorems (no CRAM meaning attached)

Written with `n = r + k` so no natural subtraction appears.

- `S_eq_h`: `S(r+k, k) = h_r(1,…,k)`. Proved from the shared recurrence and matching boundaries.
- `hp_eq_h`: the coefficient of `x^r` in `∏_{j≤k}(1−jx)⁻¹`, built factor by factor as a Cauchy product with a geometric series, is the same number. This is the generating-function form.
- `sel_eq_h` with `selections_shape`, `selections_complete`, `selections_nodup`: the problem's literal sum over weakly ordered selections `i₁ ≤ ⋯ ≤ i_r` from `{1..k}` (lists listed head-largest) enumerates every such selection exactly once and sums to `h`.
- `factorial_mul_S_eq_D`: `k!·S(n,k) = Σ_{j=0}^{k} (−1)^{k−j} C(k,j) j^n` over `Int`. The proof goes through the forward-difference step `fd_succ` (Pascal) and absorption `(j+1)C(k+1,j+1) = (k+1)C(k,j)`, which give `D(n+1,k+1) = (k+1)(D(n,k+1) + D(n,k))`.
- `D_emod_fact`, `S_eq_D_ediv`: `D mod k! = 0`, so `S = D / k!` is an exact division with zero remainder. Nothing is truncated.

Boundary oracles in the experiment agree: literal set-partition count equals S(n,k) for n ≤ 10, the literal selection sum matches on 81 cases, and `k!·S = D` holds on all 1,891 grid pairs (n ≤ 60).

## Layer 2: residue transport (each tray on its own)

Trays: the six S6 lanes, a shell tray at M = 30030, and star sisters 30031 = 59·509 and 30029 (prime). No tray is a prime power. No lane value is combined with another inside any route. The big-integer oracle is only used at the check boundary.

**Route H** (h recurrence) and **route HP** (finite product) run in every tray with addition and multiplication by public constants only. Lean: `hMod_eq` / `routeH_lane`. Result: 0 mismatches against the oracle in all 9 trays × 1,891 pairs, and HP equals H everywhere.

**Route FD** (finite differences) computes D in-tray, then multiplies by the public inverse of k! (extended Euclid, computed once per tray and k). Lean: `fd_lane_unit`. Wherever k! is a unit, FD equals H: 121, 180, 295, 406, 616 and 715 pairs in lanes 2 to 13, 1,888 at 30031 and all 1,891 at 30029.

**Shell authenticity**: the shell reading at 30030 reduces to every S6 lane reading (11,346 checks, 0 disagreements). This checks by reduction only and does not fuse lanes.

## Layer 3: K-elimination tests

**Winding of S over M** (Lean `stirling_star_winding`, from `StarLift.positive_adjacent_congruence`): `K mod 30031 = (r − s₊)` and `K mod 30029 = (s₋ − r)`, correct on 1,891/1,891 pairs each, with no source window. Integer K is exact on all 452 pairs inside S < M(M+1) (`stirling_star_winding_exact`). A cross-route class with the shell from H and the 30029 sister from FD agrees on 1,891/1,891, so both representations return the same winding information there. A declared boundary readout that combines the two winding classes gives an exact integer K on 616/616 pairs inside S < M·30031·30029. That step is labelled as a boundary output, outside the path.

**The 1/k! quotient** (Lean `fd_star_anchor`): at star anchors A = c·k! + ε, the public inverse of k! is −εc, so `S mod A = (D mod A)·(−εc)` with no runtime inversion. Correct on 594/594 (k = 2..12, n ≤ 60), and S is recovered exactly on all 39 cases inside S < A. Anchors that are prime powers were skipped: 4!+1 = 25, 5!+1 = 121, 7!+1 = 5041 (the Brocard pairs). The rule held without loss, because the c = 1, ε = −1 neighbour (23, 119, 5039) was available each time.

So the quotient is derived from adjacent-modulus evidence in both readings: the M-winding and the k!-quotient. Neither is supplied from outside.

## Points of tension (stated plainly, all open)

1. **The two representations have different lane footprints.** In lane p with p ≤ k, k! ≡ 0, and the FD reading is 0 for every n (`fd_lane_shared`; experiment: D ≡ 0 on every shared pair in lanes 2 to 13). The witness in lane 2 with k = 2 is D ≡ 0 while S ≡ 1 for n = 2..7. Route H carries S into all six lanes for every k. For k ≥ 13, FD carries nothing into any S6 lane. The two oracles meet on the star sisters and in lanes p > k.
2. **Recovering S mod p from D in a shared lane** would go through `floor_drop_dispatch` / Theorem 8, which needs a sister reading divisible by p^{v_p(k!)+1}, a prime power. Your 2026-12-13 rule keeps prime powers out, so I did not take that route. I used route H in those lanes and the coprime star anchors for the FD oracle. This is my decision under the rule, recorded here so you can change it.
3. **The shell tray at 30030** is produced by running route H at modulus 30030 as a sister reading of the same source. It is not reconstructed from the lanes. I read this as consistent with "sister trays can use any positive modulus" plus reduction checks. If you treat a 30030 tray as a repack that needs its own declaration, that declaration belongs in the configuration.
4. **Combinatorial meaning vs CRAM meaning.** Nothing here labels the product, its factors or the selected indices as lanes or a hidden carry. The only CRAM statements are about readings of the integer S(n,k) (and D) in declared trays. Whether the factor `(1 − jx)⁻¹` for j = a lane prime has a role is a separate open question. It is not derived here.
5. **Count vs recurrence.** In Lean, S is defined by the counting recurrence. The set-partition bijection is checked numerically (n ≤ 10), not proved in Lean.

## Test DAG toward the goal

```
T1 ✓ Lean: S = h = hp = sel (literal selections, exact enumeration)
T2 ✓ Lean: k!·S = D, exact division
T3 ✓ Lean: in-tray route H for every modulus; FD with public inverse; FD collapse in shared lanes
T4 ✓ Exec: 9 trays × 1,891 pairs, H = HP = oracle; FD = H on every unit pair
T5 ✓ Lean+Exec: StarLift winding classes at 30031 / 30029, exact inside window
T6 ✓ Lean+Exec: k!-quotient through star anchors c·k!±1 (prime-power anchors skipped)
T7 ○ Lean: set partitions of Fin n ↔ restricted growth strings, so the count itself is proved (closes the gap in tension 5)
T8 ○ Lean: lift T5 to WindingEngine.transduction_signature_iff for a target b not dividing M (e.g. b = 17·… with a 17 sister), Stirling source
T9 ○ Exec: route H inside the NINE65 Rust transduction provider (project_with_lift), same grid, same outputs
T10 ○ Partition bridge (research): same transport for p(n) (Euler pentagonal recurrence, ring ops only) and the existing CrankCharacter11 packets; compare lane footprints
T11 ○ Analytic bridge (research, later): only after T10, test against MockThetaShadow / differential-shadow identities
```

T7 to T9 are the direct next steps. T10 and T11 are the partition and mock-theta openings, recorded but not built. They are left as you asked.

## Replay

```sh
# Lean (Theory-of-the-One/formal/universal, Lean 4.27.0-rc1, no Mathlib)
# run in formal/universal
lake build Stirling && lake env lean StirlingSmoke.lean
# Experiment (exact integers only, < 1 s)
python3 -I stirling_transport.py
```
