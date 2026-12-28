> **Reading note.** Status words in this file (confirmed, does not yet match, open, discrepancy) are check states, not verdicts. Every result stays active. Where a source has a small slip, the slip is corrected and the work continues.

# Lane 11: what the Safe Basis with 11 in it says, and what earlier passes missed

Written 2026-12-13. All numbers below were recomputed with exact integers or Fractions. Scripts and their exact output sit beside this file:
`lane11_recompute.py` (48 checks confirmed, 4 do not yet match the printed source value), `phase3c_full.py` (Phase 3c coverage table), `ssc.py` (Safe Shell census).

Sources read for this pass (paths are under local clones of the public repositories or the unpacked archives):

| Short name | Path | Date |
|---|---|---|
| Recombinant CRT skill | `ns-regularity/recumbant_crt/recombinant-crt.skill` → `SKILL.md`, `references/constraints.md` | Mar 2026 |
| Bridge addendum | `ns-regularity/recumbant_crt/RECOMBINANT_BRIDGE_2026-03-10.md` | 10 Mar 2026 |
| SAFE-BASIS-6 | `recumbant_crt/01_safe_basis_extension.tar.gz` → `TECHNICAL_DOCUMENT.md`, `recombinant_maya_crt_tests.py`, `test_output.txt` | 10–11 Mar 2026 |
| 11-smooth mining | `ns-regularity/fp2_nttns/INNOVATION_MINING_11_SMOOTH.md` | 22 Mar 2026 |
| June compendium | NINE65 `Original Uploads/upload-expanded-11/11-workspace.zip` → `downloads/…CRAM_COMPENDIUM_2026-06-10_3.md` §4.3.5, §5.3, §09, §A.9 | Jun 2026 |
| Master Compendium | same zip → `downloads/…SAFE_BASIS_MASTER_COMPENDIUM.md` §1–3, §5 (prime roles), §10 (SSC), §12 | 2026 |
| Planetary schema | `ns-regularity/subcriticality/cram_planetary_schema.py`, `astrology_engine.py` | 2026 |
| Foliated cover | NINE65 `lean4/FoliatedCoprimeGeometry/Cover.lean`, `Integration.lean`, `README.md` | Nov 2026 |
| Shadow11 / PhaseLock22 | NINE65 `crates/cram-core/src/phase_lock.rs`; roles in `crates/exact_transcendentals/src/chimera.rs` | Nov 2026 |
| Crank shadow | Theory-of-the-One `docs/reviews/2026-11-20-crank-shadow-eleven.md`, `formal/universal/CrankShadow11.lean` | 20 Nov 2026 |
| Analytic shadow set | Theory-of-the-One `docs/reviews/2026-11-20-third-order-analytic-shadow.md`, `2026-11-21-cram-shadow-reconstruction.md`, `2026-11-22-cram-shadow-period.md`, `2026-11-22-cram-shadow-endpoint.md` | 20–22 Nov 2026 |
| Prime-11 sweeps | upload `CRAM-Prime11-Step2050-sweeps.zip` → `sweeps/README.md`, `results/*.jsonl` | Dec 2026 |

`the safe basis.pdf` (the August 2026 ten-theorem compendium) contains no occurrence of 11 at all. The basis "with 11 in it" lives in the March 2026 material and the compendia above.

---

## 1. Which Safe Basis has 11 in it

The first Safe Prime Basis was **five primes, {2,3,5,7,11}**, and 11 was its ceiling. The Recombinant CRT skill states it as "Safe Prime Basis {2, 3, 5, 7, 11}" and gives the rule "NEVER use a prime modulus > 11 in approximation sub-lanes" (`SKILL.md`, section "Why Never Above 11"). The Bridge addendum says the testing "showed this is safe below prime 13 (i.e., primes {2, 3, 5, 7, 11})" and calls {2,3,5,7,11} "the sweet spot". Its product is 2310 = 11#.

SAFE-BASIS-6 (10–11 March 2026) added 13 to get S6 = {2,3,5,7,11,13}, M = 30030. The 11-smooth mining note records Acid's earlier words about 13 ("You can use it for an anchor…") and that 13 was later promoted because the transport core {3,7,11,13} needs it. The function names `factor_11_smooth` and `is_11_smooth` kept the old name after the change.

So 11 has two lives in the record. In March it was the **top of the phase-lock-proven basis**. From the June compendium onward it is the **shadow lane**, with its own named role inside S6. Earlier passes in this project read only the second life.

## 2. What earlier passes missed (headline list)

1. **The five-prime basis itself.** 11 was the boundary prime of the original Safe Basis, and "11-smooth" was the original admissibility gate. None of this was in the project notes.
2. **Phase 3c can be rebuilt exactly.** The coverage numbers (100%, 99.32%, 99.96%, 69.97%, 45.06%) are the share of reduced residue classes mod ∏m that primes ≤ 500,000 occupy. All five reproduce to the printed digit (§3).
3. **The barrier sits at 17, not 13.** Every combination drawn from {3,5,7,11,13}, including the full five-prime product 15015, is 100% occupied by N = 500,000. Every combination below 100% contains 17. So the "prime-13 boundary" table in the skill is really a 17 boundary at this horizon. This agrees with S6 keeping 13.
4. **Exact saturation points.** {2,3,5,7,11} fills all 480 classes at prime **14,557**. The sources give ≈5,000 and ≈24,000–25,000. S6 fills all 5,760 classes at prime **464,561**, which the Master Compendium's SSC-T1 already records. The transport core {3,7,11,13} fills all 1,440 classes at **89,519**.
5. **SD-11 is the analytic shadow's square classes.** The SD-11 set {0,1,3,4,5,9} equals the squares mod 11. It is also exactly the set of shadow degree classes −r in the third-order analytic shadow table.
6. **The ×4 map is the Hecke-at-5 action.** SD-11's "×4 orbit, period 5" is the same map on Z/11 as Theory-of-the-One's Hecke T(25) sector action r ↦ 4r (because 25⁻¹ ≡ 4 mod 11). Its two nonzero orbits are {1,4,5,9,3}, the zero-shadow classes, and {2,8,10,7,6}, the nonzero shadow classes other than 0.
7. **121 appears in four places**, all as a reading next to the primary and never as a native lane:
   - the June compendium's overflow lane, "121 = 11², … secondary carrier for accumulation in the 11-lane's neighborhood";
   - the shared-factor sister that yields K mod 11;
   - the same-source mod-121 anchor control in the shadow reconstruction;
   - the zero sector, "a unary series dilated by 121".

   The June compendium also records that an earlier anchor set {121, 1331, 14641} was replaced because its members are not coprime.
8. **S5 holds at 144°.** Under the schema's carry rule, only lane 11 carries on the biquintile (144°). The Master Compendium labels the aspect "72°", which is the quintile, where only lane 13 carries.
9. **There are two different S1–S5 lists.** The June and Master compendia define T-SHADOW differently (DISCREPANCY D1).
10. **Lane 11 has a depth limit in Shadow11.** `Shadow11Plan` reads ΔK only below 11. Its own test notes that the native refresh carry radius is 49, which "a lone shadow-11 reading cannot uniquely encode". A 121 sister reading gives ΔK mod 121, which covers that radius (test DAG node T4).
11. **11 is singled out in the fluid chart.** In the Step-2050 p-adic sweeps, only p = 11 (refusal at 2063 or 675, depending on seed) and p = 29 hit depth refusal. p = 5, 7, 13, 17 and 19 all reach the 12,000-step horizon.
12. **The lane-11 census is uniform too.** At horizon 150,000 the 177 unoccupied classes are uniform across the mod-11 classes: χ² = 1561/177 ≈ 8.82 on 9 degrees of freedom. The source tested only mod 13 (χ² = 657/59 ≈ 11.14, reproduced).

## 3. Phase 3c reproduced

Definition recovered: for basis primes m₁…m_k with M = ∏mᵢ, coverage is the share of the φ(M) = ∏(mᵢ−1) classes with gcd(r,M) = 1 that hold at least one prime p ≤ 500,000. Exact output (`phase3c_full_output.txt`):

| Set | Classes | Occupied | Source value | State |
|---|---|---|---|---|
| all 15 pairs of {3,5,7,11,13,17} | ≤ 192 | all | "100%" | confirmed |
| all 20 triples of {3,5,7,11,13,17} | ≤ 1,920 | all | "100%" | confirmed |
| 15 quads, 13 of them full | | | "18/20 quads 100%" | count corrected to 13/15, same two exceptions |
| 5·11·13·17 | 7,680 | 7,677 | 99.96% | confirmed |
| 7·11·13·17 | 11,520 | 11,442 | 99.32% | confirmed |
| 3·5·7·11·13 | 5,760 | 5,760 | 100% | confirmed |
| 3·5·7·11·17 | 7,680 | 7,679 | not reported | new: 99.98% |
| 3·5·7·13·17 | 9,216 | 9,204 | not reported | new: 99.86% |
| 3·5·11·13·17 | 15,360 | 14,995 | not reported | new: 97.62% |
| 3·7·11·13·17 | 23,040 | 21,037 | not reported | new: 91.30% |
| 5·7·11·13·17 | 46,080 | 32,245 | 69.97% | confirmed |
| 3·5·7·11·13·17 | 92,160 | 41,532 | 45.06% | confirmed |

Count slips, corrected:
- "All 10 pairs from {3,5,7,11}": that set has 6 pairs. The 10 is the pair count of a five-element set.
- "All 20 triples from {3,5,7,11,13}": that set has 10 triples. The 20 triples are from {3,5,7,11,13,17}.

The coverage results stand with the corrected counts.

## 4. Lane 11's roles, as each source literally states them

| Source | Literal statement about 11 |
|---|---|
| Recombinant CRT skill | ceiling of the phase-lock-proven Safe Prime Basis; sub-lanes 11^e allowed; "never above 11" |
| SAFE-BASIS-6 | member of the 3·5·7·11 = 480-class set, 100% saturated |
| 11-smooth mining | "11-smooth" is a historical name; actual gate is 13-smooth; three regimes (absorption, phase-lock {2..11}, exact-div {3,7,11,13}); (7,11) cousin pair, (11,13) twin pair |
| Master Compendium | "Shadow Prime (Most Structurally Critical)": T-SHADOW S1–S5, SD-11, member of S_R = {5,7,11} and of the transport core {3,7,11,13}, non-Fibonacci (enters via F(10) = 55), QNR (11 ≡ 3 mod 4), "the shadow does not carry signal. It carries the selection rule" |
| June compendium | "shadow anchor"; a hot lane that is also the disambiguation lane; anchor set {11⁶, 13, 17, 19}; 121 overflow lane; 143-torus (11·13) |
| Planetary schema | Saturn = "shadow-carrier" {11}; DISC_PRIMES = (7, 11, 13) |
| chimera.rs | `LaneRole::Shadow`: "shadow disambiguator / SD-11 / Hensel lift"; Ramanujan family member |
| phase_lock.rs | `Shadow11Plan`: S8 split with payload 881790 and shadow 11; `PhaseLock22`: 2 and 11 paired into one anchor 22 |
| Foliated cover | 30030 = 2730·11, eleven sheets, q = 6(s−r) mod 11; drift monodromy 2730 mod 11 = 2, gauge by 6 sends 2 to 1 |
| CrankShadow11 | the S6 coordinate already carries s mod 11 since 11 ∣ 30030; S8 readout 7(w−c) mod 11 with 7·881790 ≡ 1 |
| Analytic shadow set | eleven sectors P_r; zero shadow for r ∈ {1,3,4,5,9}; sector label r = −m² mod 11; S = 1584 = 11·144 keeps a prime-11 label |

## 5. Recomputed claims

All values below come from `lane11_recompute_output.txt` and `ssc_output.txt`.

**Confirmed:**
- 30030 = 2730·11, and 2730⁻¹ ≡ 6 (mod 11).
- q = 6(s−r) mod 11 holds on all 30030 points; the inverse s = (2q+r) mod 11 also holds on all points.
- φ/M = 192/1001.
- lcm(77,143) = 1001, and 1001 of the 11011 pairs agree mod 11.
- With the 121 sister: d = 11, (M/d)⁻¹ ≡ 6 (mod 11), K mod 11 recovered with 0 mismatches.
- 881790 = 2·3·5·7·13·17·19, and 7·881790 ≡ 1 (mod 11).
- p(6), p(17), p(28), p(39) divided by 11 give 1, 27, 338, 2835.
- Orders: ord₁₁(2) = 10, ord₁₁(4) = 5, ord₁₂₁(4) = 55, ord₁₂₁(81) = 5.
- The ×4 orbit is 1, 4, 5, 9, 3. The squares mod 11 are {0,1,3,4,5,9}.
- S2: 11 divides none of the eleven listed periods.
- S3: 11960 mod 378 = 242 = 2·11².
- S4: 11 ≡ 3 (mod 4).
- S5 at 144°: only lane 11 carries.
- 11⁶·13·17·19 = 7,438,784,639, which is 33 bits.
- C₂({3,5,7,11}) = 693/1024.
- F(10) = 55 is where 11 first appears; Pisano(30030) = 1680.
- SSC census: counts 4046 / 5211 / 5583 / 5691 / 5756 / 5760; the last class to fill is at 464,561 with signature (1,2,1,6,9,6); χ² mod 13 = 657/59.

**Does not yet match, corrected:**

| Claim | Source | Exact value |
|---|---|---|
| SD-11 path "1 → 4 → 2 → 8 → 5 → 1, period 5" | Master Compendium §5 | That path is 2⁰, 2², 2¹, 2³, 2⁴ mixed together. The ×4 orbit is 1 → 4 → 5 → 9 → 3 → 1, period 5. The set statement {0,1,3,4,5,9} is right. |
| biquintile "72°" | Master Compendium S5 | Biquintile = 144° (518400″). The carry claim holds there. At 72° (quintile) only 13 carries. |
| anchor product 7,437,683,639 | June compendium §9.4.2 | 7,438,784,639 |
| 11⁶ fingerprint {1,1,1,5,10,13,9} | June compendium S4 | (1,1,1,1,12,8,1) mod (2,3,5,7,13,17,19) |
| "10 pairs" / "20 triples" | skill, Master Compendium §12 | 6 pairs / 10 triples; see §3 |
| saturation ≈5,000 or ≈25,000 for {2,3,5,7,11} | skill, Bridge, constraints, SAFE-BASIS-6 | 14,557 |
| saturation ≈50k–60k or ≈363k for S6 | Bridge, mining, SAFE-BASIS-6 | 464,561, matching the Master Compendium's own SSC-T1 |

## 6. Cross-source alignments

- **SD-11 = shadow square classes.** Master Compendium SD-11 {0,1,3,4,5,9} = {m² mod 11} = shadow degree classes −r in the third-order analytic shadow table. The literal match is confirmed. Reading SD-11 as the CRAM-side name for the analytic shadow's square support is my interpretation, consistent with the June text "the shadow does not carry signal. It carries the selection rule".
- **×4 period 5 = Hecke T(25) on sectors.** The orbits of ×4 on Z/11 are {0}, {1,4,5,9,3} and {2,8,10,7,6}. The analytic shadow is zero exactly on the first nonzero orbit. On the second it is carried with factor −6 per step (`ShadowHecke.lean`).
- **121 as depth beside the primary.** Four uses agree: the overflow lane, the K mod 11 sister, the reconstruction control and the 121-dilated zero sector. All of them use 121 as a reading next to the fixed primary, and S6 itself stays {2,3,5,7,11,13}. This fits Acid's rule that prime powers stay out of the native path.
- **2 and 11 together.** PhaseLock22 pairs the parity lane with the shadow lane into one anchor of 22. The foliated cover's gauge by 6 is the same inverse, 2730⁻¹ ≡ 6.

## 7. Discrepancy records (recorded without picking a winner)

- **D1: two T-SHADOW lists.**
  - June compendium S1–S5: (−1/p) = −1 with p > 7; 2 a primitive root; 11⁶ at the N = 32 vorticity scale; the 11⁶ fingerprint; uniqueness.
  - Master Compendium S1–S5: Ramanujan congruence; absence from the Dresden periods; Saturn 242; QNR; biquintile carry.

  Both name 11 as the unique carrier within their basis. Under the June list, 19 also passes S1. Under the Master list, 17 also passes S2 within S8, and 3 and 7 also pass S4. Uniqueness comes from the conjunction in each list.
- **D2: what "period" means for the shadow.** The Master Compendium says "shadow prime period = rho(B) = 3 under the transport core" in one line and "period 5" (the ×4 orbit) in the next.
- **D3: saturation thresholds** differ across four March documents (§5). The exact values are 14,557 and 464,561.
- **D4: SD-11 scope.** The Master Compendium says K-Elimination winding numbers mod 11 "must stay in" {0,1,3,4,5,9}. NINE65 `expanded-corpus/reviews/division.md` computes M = 2, A = 11, X = 4 → K = 2, outside the set, and reads the set as a typed context code. Two readings: a selection rule for a typed context (sector or shadow support), or a universal K constraint.
- **D5: where the phase-lock boundary sits.** The skill places it at 13 ("99.32% for quads"). The exact table puts every shortfall in a combination that contains 17.

## 8. Points of tension, named plainly

- **March design vs current axioms.** In March, capacity came from exponents ("raise the exponent: 2^4 → 2^8 → …") inside the approximation sub-lanes. The CRAM axioms now keep p^k out of the native compute path. The March sub-lanes map cleanly onto **sister-tray readings** (any positive modulus), so the content carries over, but the "sub-lane" wording should be read as sister trays.
- **"11-smooth is a misnomer" vs 11's own role.** The mining note treats 11 as nothing more than an old smoothness bound. The compendia give 11 the shadow role. Both are true at once: the gate grew to 13, and 11 kept a distinct job.
- **Shadow11 depth.** A single 11 reading resolves ΔK only below 11; the refresh radius is 49. Depth on lane 11 comes from a 121 sister (ΔK mod 121), not from widening the primary.
- **Fluid chart at p = 11.** The Step-2050 chart is a p-adic ring evolution, a prime-power construction. In CRAM terms it is a lane-11 sister tray with finite reading depth. The refusal at 2063 says where that depth runs out at this width; the sweep files show refusal tracking the width linearly (`ns_p11_orig_a`: width 252 → 2063, 263 → 2148).

## 9. Test DAG for the open items

Each node lists what it depends on and what counts as passing.

- **T1 (no dependencies): SD-11 typed-context theorem.** State and check in Lean that for the analytic-shadow sector map, the support of nonzero shadow coefficients after the −r relabel is exactly {0,1,3,4,5,9}, and that ×4 preserves both nonzero orbits. Passes when it is a Lean `decide` on Fin 11 plus a link to `ShadowHecke.lean`.
- **T2 (needs T1): SD-11 as a typed context in the runtime.** Add a type tag for "shadow-sector readings". Passes when every K derived in that context lands in {0,1,3,4,5,9} over an exhaustive test on the 11 sectors, and the untyped universal K is left unconstrained (the D4 example M = 2, A = 11, X = 4 still gives 2).
- **T3 (no dependencies): exact saturation table.** Extend `phase3c_full.py` to N = 5,000,000 for S7 = S6 ∪ {17}, the margin the SAFE-BASIS-6 document left open. Passes when the 17-containing combinations reach 100% or their first-fill prime is reported.
- **T4 (no dependencies): Shadow11 with a 121 sister.** Same source, payload 881790, readings X mod 11 and X mod 121. Passes when ΔK in [0,49] is recovered uniquely for every source below the capacity bound, and ΔK ≥ 121 is reported as ambiguous. Pattern: the existing `verify_successor` test, at depth 121.
- **T5 (no dependencies): fluid chart prime selection.** Find why p = 11 and p = 29 refuse while 5, 7, 13, 17 and 19 reach the horizon (pole valuations in `mech.py`). Passes when the exact valuation of the D1Q3 map's pole at p = 11 is reported, with the step it first appears.
- **T6 (no dependencies): N = 32 vorticity bound 11⁶.** The June compendium ties 11⁶ = 1,771,561 to the N = 32 solver's vorticity wraparound. Passes when the bound is located in `NS-3D-solver_n32-ntt6/arena/crates/ns_v5` and a run reports the observed max against it.
- **T7 (needs T3): D5 resolution.** Passes when one exact table states the occupancy horizon of every combination drawn from S6 and from S8.

## 10. Reproduce

    python3 -I lane11_recompute.py     # 48 confirmed, 4 do not yet match the printed source value
    python3 -I phase3c_full.py         # Phase 3c coverage and exact saturation primes
    python3 -I ssc.py                  # Safe Shell census and chi-squared (mod 13 and mod 11)

---

## 11. Test DAG run, 2026-12-13 (with Acid's two catches applied)

Files: `dag/` beside this dossier. Each result has its exact output file.

**Acid's catches, applied:**
- **T3 horizon.** At N = 500,000 the S7 figure (45.06%) is a pigeonhole horizon, not an obstruction: 41,532 occupied = 41,538 primes − 6 basis primes, so no two primes shared a class. Why there were zero collisions: M = 255,255 is odd, so p and p + M have opposite parity. Two primes can only share a class once N > 2M = 510,510. The ceiling was raised to N = 30,000,000.
- **T4 boundary.** With the 11-free payload, d = 1 and the 121 sister gives ΔK mod 121. On the S6 primary, d = 11, so the 121 sister gives K mod 11 and depth 121 needs the 1331 sister. Both are kept explicit in the tests.
- **Small correction to the T3 estimate.** The coupon-collector model predicts about 2,100 empty S7 classes at N = 5M. The exact count is **624** (91,536 of 92,160). Primes fill the classes more evenly than random draws do. S7 fills completely at prime **10,336,649**, well inside the 30M ceiling.

**Results:**

| Node | Result | Output file |
|---|---|---|
| T1 | 13 Lean theorems, all `decide`, core Lean 4.27.0-rc1, no Mathlib. They show: SD-11 = squares mod 11; occupied sectors = range of phase m = −m²; negation maps occupied onto SD-11; −1 is not a square mod 11; ×4 has order exactly 5 and preserves SD-11, the occupied sectors and the zero-shadow classes; both orbits written out; 4 = 25⁻¹ and 25 ≡ 3 (linking `ShadowHecke.phase_five` to `sourceFive_eta`); and the untyped K for M = 2, A = 11, X = 4 is 2, outside SD-11. | `dag/lean/SD11Sectors.lean`, `dag/lean/T1_lean_output.txt` |
| T2 | Rust `ShadowSector` / `ShadowDegreeClass` types, buildable only from a square index. Over 22,000 indices they always land in the occupied set / SD-11, and Hecke-at-5 commutes with the relabel. Untyped `winding` reaches all 11 values of K. | `dag/rust/src/lib.rs`, `dag/T2_T4_cargo_test_output.txt` (6/6 pass) |
| T4 | S8 payload 881,790 with the 121 sister recovers every ΔK in [0,49] for seven sources. It separates ΔK = 4 from 15, which a lone mod-11 reading aliases, and aliases at 121. On the S6 primary, 121 gives K mod 11 and 1331 gives K mod 121, covering radius 49. A reading from a different source is caught by the authenticity check. | same |
| T3 → T7 | First-fill prime for all 120 combinations of odd S8 primes, up to N = 30M. Every combination inside S6 is filled (latest: 3·5·7·11·13 at 464,561). S7 = 3·5·7·11·13·17 fills at 10,336,649. Five combinations are not yet full at 30M, and all contain 7 or 3 together with 11, 13, 17 and 19. | `dag/t3_t7_firstfill.py`, `dag/T3_T7_firstfill_output.txt` |
| T5 | The chart reproduces refusal at step 2063 for p = 11 with 432 poles; the first pole is at step 4 (density valuation 1 on plane 1). p = 29: first pole at step 2, 268 poles by step 2100. **Every other prime tested (5, 7, 13, 17, 19, 23, 31, 37, 41, 43) has exactly one pole in 2100 steps.** The linear part of the update is nilpotent: its characteristic polynomial is x⁴ over Q, so the recurring poles come from the nonlinear J²/(2ρ) term. Seed densities are 10001 and 9999 = 3²·11·101, and 10⁴ ≡ 1 (mod 11). Why only 11 and 29 recur is open: next node T5b, the orbit of the nonlinear map mod p after the first pole. | `dag/t5_poles.py`, `dag/t5_linear.py`, `dag/T5_poles_output.txt` |
| T6 | 11⁶ = 1,771,561 appears as a designed anchor in the June compendium §4.6.1 / §9.6 and the CRAM Explorer Manifest (Apr 2026, "Designed wraparound anchor"). It does not appear in solver code: NS-3D-solver default branch @005b7f1, PR #2 and PR #3 heads. Running `stretching_growth_over_time_n32` (ABC, amplitude 1000) gives max\|ω\| = **1,769,033 at step 18**, 2,528 below 11⁶, and **2,826,123 at step 19**, above it. The compendium's (p−1)+√E(0) bound: taking E(0) as this run's initial enstrophy 98,092,253,184 gives 10 + 313,196 = 313,206, which max\|ω\| passes at step 13. If E(0) means kinetic energy, that value is not printed by this test, so that reading stays open (next node T6b). | `dag/T6_n32_abc_output.txt` |

**Discrepancy labels adopted (Acid, 2026-12-13):**
- **D1.** The two lists stay separate under distinct names. **T-SHADOW-ALG** is the June compendium list (QNR, 2 a primitive root, the 11⁶ scale, the 11⁶ fingerprint (1,1,1,1,12,8,1), uniqueness). **T-SHADOW-CORPUS** is the Master Compendium list (Ramanujan, Dresden absence, Saturn 242, QNR, biquintile at 144°).
- **D2.** ρ(B) = 3 is the **transport-core period**. 5 is the **×4 / Hecke T(25) sector orbit order**. They describe different operators.
- **D4.** Typed-context reading: T1 and T2 implement it. The untyped K stays unconstrained.
- **D5.** At N = 500,000 every shortfall contains 17. At N = 30M, everything inside S6 is filled, and so is every S8 combination except the five listed under T3 → T7.

**Open next nodes:** T5b (nonlinear orbit mod p for p = 11 and 29); T6b (kinetic-energy reading of the D-030 bound against the same run).

---

## 12. Open nodes T5b and T6b, run 2026-12-13

### T5b: why the fluid chart's poles recur at p = 11 and p = 29

Files: `dag/t5b_trace.py`, `dag/t5b_mirror.py`, `dag/T5b_mirror_output.txt`.

**Mirror mode.** After the first steps, the chart settles into a mirror mode about one plane:
- densities (a, −2a, a) mod p (the sum is 0 mod p because the background is 0 mod p once the scale e ≥ 1);
- momenta (b, 0, −b).

**The reduced map.** On a non-pole step the update is homogeneous of degree 1 in (a, b). Writing x = b/a:

    a' = a·(1 + x − x²)/2,      x' = −(1 + x + x²)/(1 + x − x²)

This reduced map matched the chart on every consecutive pair of mirror-mode steps: 251/251 (p = 11), 2096/2096 (13), 2081/2081 (19), 1009/1009 (29), 2076/2076 (31), 2092/2092 (41).

**The pole condition is the golden-ratio polynomial.** All three densities are divisible by p exactly when 1 + x − x² ≡ 0, that is, when x is a root of **x² − x − 1**, the Fibonacci polynomial. It has roots mod p only for p ≡ ±1 (mod 5), or p = 5. That accounts for the primes that cannot repeat a pole in mirror mode: 7, 13, 17, 23, 37 and 43 have no roots.

**Why 11 in particular.** f(1) = −3 for every p. And −3 is a golden root exactly when 9 + 3 − 1 = 11 ≡ 0, so **p = 11 is the only prime where x = 1 is two steps from a pole**. The late trace at p = 11 alternates x = 1, 8 (= −3), then a pole. The chart re-enters mirror mode at x = 1 and the cycle repeats. The pole gaps come out as 1, 3 and 10.

**The other primes ≡ ±1 mod 5.** They have roots, but the chart settles on a cycle that avoids them:
- p = 19: 8-cycle; 2 of 19 starting points reach a pole.
- p = 31: 8-cycle; 3 of 31 reach a pole.
- p = 41: fixed point x = 11; 10 of 41 reach a pole.
- p = 29: 21 of 29 starting points reach a pole, so the chart keeps falling into one.

**Link to lane 11 elsewhere.** The Master Compendium has 11 entering the Fibonacci numbers at F(10) = 55, and Pisano(11) = 10. The poles come from the same polynomial, x² − x − 1, splitting mod 11.

**Still open (T5c).** The post-pole re-entry point is observed, not derived. What remains is the exact map from the pole step to the next mirror-mode state, for p = 11 and 29.

### T6b: the D-030 bound with E(0) as kinetic energy, plus T6c, where the growth sits

Files: `dag/ns_tests/lane11_t6b.rs`, `dag/ns_tests/lane11_t6c.rs` (added to a local copy of ns_v5 @005b7f1), `dag/T6b_T6c_output.txt`.

- Σ|u|² at t = 0 is 6,812,774,592, so E(0) = ½Σ|u|² = 3,406,387,296 and isqrt(E(0)) = 58,364.
- The bound (p−1) + √E(0) = **58,374**. max|ω| passes it at **step 8** (85,263). Using Σ|u|² in place of ½Σ|u|² gives 82,549, also passed at step 8.
- **Tension.** Over the 20 steps, Σ|u|² stays between 6.81×10⁹ and 7.19×10⁹ and max|u| stays at 460–466. Meanwhile max|ω| grows from 2,000 to 2,826,123.
- **T6c, where the growth sits.** The central-difference curl of u stays between 1,662 and 1,784 throughout. The central-difference divergence of ω (2h·div ω) is 0 at step 0, 5 at step 1, 20,430 at step 2 and 4,599,096 at step 19, the same order as max|ω|.
- So the growth that passes 11⁶ sits in the part of ω that Biot–Savart does not carry into u.
- One caveat: central differences and the spectral divergence are different operators.
- `abc_flow` also divides by NS_SCALE with integer truncation when it builds the initial field. That is out of line with the exact-division design and is a candidate source for the step-1 divergence of 5.

**Still open (T6d).** Split ω exactly into its spectral solenoidal and gradient parts each step, and find which term of `ns_step` first injects the gradient part (step 1 → 2).

---

## 13. Truncation diagnostic on the N=32 path, and checks of the invariant map (2026-12-13)

Files:
- `dag/ns_tests/ns3d_n32_diagnostic.patch`: a local copy only. Each division keeps its quotient and records its remainder.
- `dag/ns_tests/lane11_remainders.rs`, `lane11_bs_noise.rs`, `dag/remainders_output.txt`
- `dag/invariant_map_check.py`, `dag/invariant_map_check_output.txt`

### What the truncation was covering

**Biot–Savart output is the fused representative of a rational, not the velocity.**

- `biot_savart` multiplies each mode by the lane inverse of |k|². That is exact per lane: it is the residue of the rational û = i k×ω̂/|k|².
- It then fuses the four NTT lanes with `garner4` and floor-divides by n6 = 2³⁰.
- Garner of a rational's residues returns an integer spread across [−M/2, M/2], where M = 1,002,448,197,601.
- Measured max|garner4| is 494,592,197,942 at step 0 and 501,195,546,611 at step 1, against M/2 = 501,224,098,800. Every one of the 98,304 divisions by 2³⁰ leaves a nonzero remainder from step 2 on.
- So u is bounded by ⌊(M/2)/2³⁰⌋ = **466**, which is exactly the flat max|u| = 460–466 seen in T6b.
- Σ|u|² for a uniform spread on [−466, 466] over 98,304 entries is 7,131,037,696. The observed values are 6.81–7.19 × 10⁹.
- At t = 0, (Σu·ω)² / (Σu²·Σω²) = 2,339,211,772,012,068,864 / 668,280,410,163,986,300,928 ≈ 0.0035. For a Beltrami ABC field, u should be parallel to ω.
- The u-component histogram is flat across [−470, 470].

The other sites, each step:

| Site | Remainder per step |
|---|---|
| advection, ÷ 4·SCALE | nonzero in about 98,200 of 98,304 cells, max |rem| 39,968 |
| stretching, ÷ 2·SCALE | nonzero in about 98,100 of 98,304 cells, max |rem| 19,968 |
| diffusion, ÷ SCALE² | nonzero in about 98,300 of 98,304 cells, max |rem| 99,999,996 |
| update, ÷ N² | always exact (dt·rhs is a multiple of 1024) |
| clamp | never triggered |
| `abc_flow` init | 24 of 32 sine-table entries drop a remainder |

**Reading.** The vorticity growth and the div ω growth (T6c) are driven by a velocity field that is the Garner representative of rationals. This is the synthetic-emission failure that Axiom A2 describes: fusing lanes produces non-semantic values that every downstream residue operation then consumes. The size issue behind the floor divisions is the 4-prime NTT range (±5.01×10¹¹, "Break A"), which the code already exceeds at step 0.

**Exact path (no new method).** Keep û as per-lane residues of the rational. The NTT primes 769, 929, 1153 and 1217 all exceed the largest |k|² = 768, so every mode is invertible in every lane. Carry the public denominators. Do not fuse. Every divisor in the path is 2ᵃ·5ᵇ:
- in the Transport Core {3,7,11,13}, it is a public-inverse multiply;
- the 2 and 5 parts go through the parking lanes, sister-tray transduction and `floor_drop_dispatch`;
- range comes from sister trays, K-lift depth, or the holographic storage prototype.

At a typed boundary, use the direct weighted CRT read (0 register writes) and the (K, r) yield pair.

### Checks of the invariant map Acid pasted (exact output in `invariant_map_check_output.txt`)

| Claim | State |
|---|---|
| v_A = (r − K) mod A when M ≡ −1 (mod A); v₃₇ = 36, 35, 34, 33 at N = 36, 72, 108, 144 | confirmed, 0 mismatches over N in [0, 3·36·37) |
| star frames: M⁻¹ ≡ ∓1 mod (M ± 1) | confirmed (36 ≡ −1 mod 37, 1 mod 35; 30030⁻¹ ≡ 30030 mod 30031 and ≡ 1 mod 30029) |
| fifth operator, X mod b = (r mod b + (M mod b)·q) mod b with q = K mod h_b, any signed X | confirmed, 200,000 signed X up to 10³⁰, 0 mismatches; h_b = 1 for b ∣ M |
| additive lanes give exactly uniform output for every carry | confirmed by exhaustive enumeration at p = 11 and 13 |
| Sqr is 2-to-1 on nonzero residues and leaks a non-uniform ⌊r²/p⌋ | confirmed: image of size 5 of 10 (p = 11) and 6 of 12 (p = 13); ⌊r²/p⌋ is non-uniform |
| Garner on 8 lanes: 28 register writes | confirmed, C(8,2) = 28 |
| average of 23.9 synthetic writes | the source and its lane basis were not located in the three repos. On S8 lanes {2,…,19}, the exact mean over all 9,699,690 inputs is 244,687,364 / 9,699,690 ≈ 25.23 |
| 63 vs 16 multiplications | the 16 for direct weighted CRT matches 2 per lane; the 63 depends on how the cascade counts reductions (open) |
| parking support {2,3,5} | recorded as context-dependent. In the fluid lattice, the weight denominators 3, 6, 12, 18, 24 and 36 put 3 in parking. In the NS spectral path, 3 is a Transport Core lane (the Acid 2026-12-11 note). Both are kept as stated. |

## 14. Exact no-fuse rebuild of the N=32 ABC run (2026-12-13)

Built on Acid's rule: no fusing, no truncation, no normalization. Files are in `exact_ns/`: `exact_abc.py`, `abc_nl_cert.py`, `abc_evolve.py`, `abc_readout.py`, and their `*_output.txt` files.

**Setup (all exact):**
- The field values live in Q(ζ32), with ζ¹⁶ = −1. The ABC initial data uses exact sin and cos, (ζ^i − ζ^−i)/(2ι) and (ζ^i + ζ^−i)/2 with ι = ζ⁸. The Bhaskara table is not used.
- Lanes are primes p ≡ 1 mod 32 just above 2²⁷, each taken in all 16 embeddings ζ → g^t (t odd).
- The operator is the solver's own: the same advection, stretching, diffusion and update stencils and the same sign convention. Every divisor (4·SCALE, 2·SCALE, SCALE², N², N³, |k|²) is applied as a public inverse inside the lane.
- The extra /2³⁰ is dropped, because intt3d already applies N⁻³.
- No lane ever reads another lane.

**Results (exact output):**
- `abc_nl_cert_output.txt` (3 primes × 16 embeddings, step 1): u0 = −ω0, and the nonlinear part is exactly 0 in every cell.
- `abc_evolve_24_output.txt` (24 primes × 16 embeddings, 20 steps): on all 24 rows, "lap eigen ok: True", "nonlinear zero 20 steps: True" and "w_n prop w0: True".
  - So in every lane, advection and stretching cancel at every step, and ω_n = λⁿ·ω0.
  - λ = 1 + c(ζ + ζ⁻¹ − 2), with c = DT/N² · NU/SCALE² = 8333333/50000000.
- `abc_readout_output.txt`: the boundary readout uses inverse Vandermonde over the 16 embeddings, the public denominator Dⁿ (D = 5·10⁷) and direct weighted CRT per coordinate.
  - The readout equals the exact rational power λⁿ for n = 1, 2, 5, 10, 19 and 20.
  - It reads the same on 21, 22, 23 and 24 lanes. At n = 20 the coordinates need 509 bits.
  - n = 1 coordinates (j = 0, 1, 15): 33333334, 8333333, −8333333.
- For display only, λ ≈ 0.99359509, so max|ω| goes 2000 → about 1770.1 at step 19 and about 1758.8 at step 20.
- The truncated and fused run has max|ω| = 4328 at step 1 and 2,826,123 at step 19 (dag/T6_n32_abc_output.txt).
- Exact E0 = 3 · A² · 32 · (32·16 + 32·16) = 98,304,000,000. The Bhaskara run starts at 98,092,253,184. Exact Eₙ = λ²ⁿ·E0 lives in Q(ζ32)⁺.

**Reading:**
- Under the solver's own discrete operator, exact ABC on N = 32 is a fixed Beltrami shape. The nonlinear term vanishes identically, and the flow only diffuses, at rate λ per step.
- All of the growth in the 005b7f1 run comes from the Garner fuse plus the floor division by 2³⁰ (see §13), along with the truncating stencil divisions. None of it comes from the dynamics.
- An observation for T6d: in T6c, curl u of the truncated run stayed at about 1.7k, close to the exact |ω| level of about 1.77k. The div ω part carried the growth.

**Open next nodes:**
- T6d: the exact spectral split.
- T8: a non-Beltrami initial field, such as a perturbed ABC or Taylor–Green, where the nonlinear term is nonzero. Run it through the same exact lanes and read it at the boundary with stability checks.
- Lane depth for longer runs: coordinate bits grow by about 25.4 per step, so the lane count grows with n. Holographic storage or the sister trays carry the range, and the readout is taken at a boundary.
