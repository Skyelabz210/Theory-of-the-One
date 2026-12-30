# From the Safe Basis to the continuum and back

**17 December 2026.** One directed schedule of sister trays over the unchanged Safe Basis primary 30,030 reads every positive modulus. Lean proves this, and an exact-integer harness replays it. Over that schedule the compatible readings are homeomorphic to the readings at all positive moduli. Its continuous circle characters are exactly the circle points of finite order. Every even order is reached. So the third-order $f$ packets converge radially to the Folsom–Ono–Rhoades boundary value at every primitive even root, and to the FKTY strange value at every rational cusp with even reduced denominator. On the way back, that boundary value is one integer polynomial evaluated at a power of the stage root, and each integer coefficient has a Safe Basis address read lane by lane. A circle reading within $1/60060$ of a six-lane phase returns the address. At exactly $1/60060$ two neighbours are equally near, so the margin is sharp.

Every coverage criterion is stated with gcd and lcm only. No primality, prime factorization, prime powers or Fermat inverses are used. The owner's 17 December statement that sisters are phase-locked to lanes 2 and 11 with composite moduli is formalized as a lock family. With lock sisters $22^{i+1}$ beside the stars, the targets 4, 242, 484 and 34 are read at stage 2.

Tags used below: **[work, date, path]** quotes the repository; **[ran, command]** is an execution in this session; **[my reading]** is an inference of this review, not the owner's rule.

## Constraints that bind this work

The owner states these rules. The dates are his.

- Safe Basis $\{2,3,5,7,11,13\}$, product 30,030, unbroken in every design. "The safe basis doesn't have a limit." (17 December 2026)
- K is derived, never carried; no epoch or rollover counter. "We never discarded anything we're not RNS nor do we carry anything it's all derived easily trivially." (17 December 2026)
- No Garner, no mixed radix, no synthetic emission into residue space; the number-line read is allowed (A2, 22 July 2026).
- Not used: prime powers, Fermat's little theorem, Garner, mixed radix, DynCRT, because "they bring primality back and break reversibility and transduction" (15 December 2026).
- Sisters: "You phase lock them to 2 and 11 with composite" moduli, for all downstream trays (17 December 2026).
- No floating point on CRAM paths (A1). The harness is integer-and-rational only. The continuum side of the chain is real analysis inside Lean proofs, not executed floating point.

## The chain

| Step | Statement | Lean | Grade |
|---|---|---|---|
| 1. Address → circle | The six lane phases with weights $(1,2,1,6,6,3)$ sum to $X/30030$ modulo 1. Each weight inverts the product of the other five lanes in its own lane, and $\tfrac12+\tfrac23+\tfrac15+\tfrac67+\tfrac6{11}+\tfrac3{13}=3+\tfrac1{30030}$. | `SafeBasisPhase.lanePhase_signed`, `lanePhase_coordinates`, `lanePhase_injective` | Lean proof; exact replay of all 30,030 addresses |
| 2. Schedule and coverage | A schedule is a monotone chain of joint periods. It *covers* $b$ when $b$ divides some stage period. At one stage, the readings determine the target residue of every signed source exactly when $b$ divides the stage period. If $b$ does not divide the stage-$n$ period, the sources 0 and that period agree at every stage through $n$ and differ modulo $b$. | `SisterSchedule.Schedule`, `Covers`, `stage_reads_iff`, `stage_collision` | Lean proof |
| 3. Coprimality criterion | Every $b>0$ splits as $g\cdot c$ with $g\mid P^b$ and $\gcd(c,P)=1$, found by stripping $\gcd(b,P)$. A schedule is cofinal exactly when it covers every $P^e$ and every $c$ coprime to $P$. | `shared_split`, `cofinal_iff_split`, `not_cofinal_iff_split` | Lean proof |
| 4. Refined stars are cofinal | Anchors $P^{i+1}$ and $(c+1)P^{i+1}+1$ for $i,c<n$. Every positive modulus divides a stage period, with the primary unchanged. 34 is first read at stage 2 through $60061=2\cdot30030+1=17\cdot3533$. | `refinedStar_cofinal`, `refinedStar_reads_thirty_four` | Lean proof; replay of stages 0–7 and targets 1–400 |
| 5. Fixed stars and the primary alone | Stars $cP+1$ at one precision read $b$ exactly when $\gcd(h_b,P)=1$, where $h_b=b/\gcd(P,b)$. Powers of the primary alone read $b$ exactly when $b\mid P^b$, and never 34. | `fixedStar_covers_iff`, `power_covers_iff`, `power_misses_thirty_four` | Lean proof; replay of 1–3,000 |
| 6. Phase lock at composite moduli | Stars plus lock sisters $L^{i+1}$. If $P\mid L$ every modulus is read. If some $k>1$ divides $P$ and $h_b$ and is coprime to $L$, then $b$ is never read. At $L=22$: 4, 242, 484 and 34 are read at stage 2; 9, 25, 49 and 169 are never read. | `lockedStar_cofinal`, `lockedStar_misses`, `safeBasis_lock_reads`, `safeBasis_lock_misses` | Lean proof; replay of 1–3,000 with certificates |
| 7. The tower | Over any schedule, the compatible readings are compact and Hausdorff, integers are dense, and each continuous discrete-valued readout uses one stage (`finite_readout` is the theorem's name). Forgetting coordinates from the tower over all positive moduli is injective exactly when the schedule is cofinal, and then it is a homeomorphism. | `ScheduleTower.restrict_injective_iff`, `fullEquiv`, `refinedStarFull` | Lean proof |
| 8. Characters | Each continuous circle character uses one stage. Characters correspond to circle points killed by some stage period. A schedule is cofinal exactly when every point of finite order is a character. A point of order 34 is a character of the refined stars and of no power of the primary. | `ScheduleCharacters.cofinal_iff_torsion`, `order_thirty_four` | Lean proof |
| 9. Stage phase | The stage reading as a circle point is the character with parameter $1/\text{period}$. Two points have the same stage phase exactly when they agree at that stage. | `stagePhase_parameter`, `stagePhase_eq_iff` | Lean proof |
| 10. Out to the continuum | A schedule is cofinal exactly when it covers every even order. At a stage covering $2k$, the $f$ packets converge radially to `boundaryValue k ζ` at each primitive $2k$-th root $\zeta$. Over the refined stars this reaches `fktyPhi x` at every rational $x$ with even denominator. | `ScheduleRadial.cofinal_iff_covers_even`, `stage_fPackets_tendsto_boundary`, `safeBasis_refinedStar_tendsto_fkty`, `safeBasis_refinedStar_order34` | Lean proof (analytic library) |
| 11. Back from the continuum | The stage phase is a power of the stage root. The limit equals the integer polynomial `boundaryPolynomial k` evaluated at a power of the stage root. Its reduction in a lane equals the lane's own boundary polynomial, and each coefficient has one Safe Basis address. | `stagePhase_root`, `stageRoot_pow_primitive`, `boundaryPolynomial_eval₂`, `boundaryPolynomial_lane`, `boundaryPolynomial_address`, `stageRoot_fPackets_tendsto_integer` | Lean proof (analytic library) |
| 12. Readback margin | A circle reading within $1/(2N)$ of two residue phases forces the residues to be equal. On the real line it rounds to the signed source, shell and winding. At exactly $1/(2N)$ two neighbours are equally near. For six lanes the margin is $1/60060$. | `phase_readback`, `round_readback`, `readback_margin_sharp`, `lanes_readback`, `stage_readback` | Lean proof; 140 exact readbacks |

Steps 1–9 and 12 are in the `PrimaryResidueTower` target and its audits. Steps 10–11 are in the analytic library, module `ScheduleRadial`.

### Exact sizes along the refined stars

The joint period counts by lcm, not by raw product **[ran, a scratch computation that imports `refined_anchors` from `tools/check_sister_schedule.py`]**:

| Stage | Anchors | Digits of lcm period | Digits of raw product |
|---|---|---|---|
| 0 | 0 | 5 | 5 |
| 1 | 2 | 9 | 14 |
| 2 | 6 | 37 | 46 |
| 3 | 12 | 92 | 115 |
| 4 | 20 | 196 | 234 |
| 5 | 30 | 356 | 418 |
| 6 | 42 | 584 | 680 |
| 7 | 56 | 897 | 1,034 |

The star coefficient is read by inspection, $c=-P^{-1}\bmod h_b$, with the inverse from extended Euclid. Examples: 34 needs $h=17$, $c=2$, anchor 60,061. 19 needs $c=17$, anchor 510,511. 23 needs $c=3$, anchor 90,091. 289 needs $c=189$, anchor 5,675,671. Each anchor is divisible by its $h_b$.

## What changed in this pass

**Coprimality over primality.** The first version of `SisterSchedule.lean` stated cofinality through prime-power covers, using Mathlib's factorization. That ran against the owner's 15 December rule. The prime-form statements `covers_iff_prime_powers`, `cofinal_iff` and `not_cofinal_iff` were removed. `shared_split`, `cofinal_iff_split` and `not_cofinal_iff_split` replace them. `power_covers_iff` now reads `b ∣ M ^ b`. `power_misses_thirty_four` uses only $\gcd(17,30030)=1$. `refinedStar_cofinal` was re-proved through the split. The module no longer imports `Mathlib.Data.Nat.Factorization`. The harness was rewritten in the same way: gcd-stripping in place of factorization, and extended Euclid in place of `pow(x, -1, m)`.

**The lock family.** The owner's 17 December statement is formalized as `lockedStar P L`: the primary, the stars and the lock sisters $L^{i+1}$. With $L=22$ the readings are:

```
Stars with sisters locked at 22 (lanes 2 and 11): 4, 242, 484 and 34 first read at stage 2; 9, 25, 49 and 169 read at no stage through 39; 2491 of 1..3000 are read, each verdict with an exact certificate; for 1..400 the verdicts match stages 0..39 directly (87 read targets need a star beyond stage 39).
Lock at 2 alone reads 4 and misses 242; lock at 11 alone reads 242 and misses 4; 484 needs both. Locked to every lane, all of 1..3000 are read.
```

These are the targets that the canon's coupled-anchor examples need: 242 needs a mod-121 sister, and 484 needs mod-4 and mod-121. A lock at 22 supplies both from one composite family. The fixed stars alone read neither, because every star is coprime to the primary.

**Wording.** Docstrings now say "one stage" or "some stage" where they said "finite stage". `finite_readout` keeps its name.

## Dated record of this obligation

- **[work, 2026-11-20, `docs/reviews/2026-11-20-profinite-mock-theta-formalization.md:241`]** The `PeriodFamily` type "does not add a topology, compactness, a topological universal property, or a directedness/cofinality theorem for an arbitrary `PeriodFamily`."
- **[work, 2026-11-24, `docs/reviews/2026-11-24-cram-research-handoff.md:138`]** "Remaining: declare a directed sister-tray schedule, prove its exact finite-stage coverage and cofinality or characterize its obstruction. An infinite transform remains a distinct analytic obligation."
- **[work, 2026-11-29, `5e3f334`, `docs/WINDING_ENGINE.md:60`]** The selected primary-power tower "misses 17 at every stage."
- **[work, 2026-11-30, `evidence/STATUS.md:23`]** "directed cofinality for explicitly supplied sisters" is listed as open, separately from producer binding.
- **This pass.** The directed schedule is declared. Its coverage is exact at every stage (`stage_reads_iff`), cofinality is proved for refined stars and for locks with $P\mid L$, and the obstruction is characterized for fixed stars, the primary alone and locks coprime to a shared lane. **[my reading]** The 24 November item is answered for these families. Producer binding and the infinite transform are still open. For arbitrary moduli the primary-power tower is superseded; within its own scope it stays valid.

## Frictions, each as a test node

Each friction is named once here and turned into a test.

| Node | Claim | Test | Gate | Status | Next |
|---|---|---|---|---|---|
| F1 | The lock family $22^{i+1}$ matches the owner's intended composite moduli. | Ask which composite moduli he locks. Instantiate `lockedStar P L` with that $L$ and run `lockedStar_cofinal` or `lockedStar_misses`. | Pass: his $L$ gives the reads he expects. Fail: some target he expects is missed. The theorem then names the lane that is missing. | PENDING (owner's choice) | Run the harness with his $L$ in `locked_verdict`. |
| F2 | Real analysis in steps 10–12 does not put floating point on a CRAM path. | A1 lint on the harness and the five modules. | Pass: no float literals or float calls. | PASS (no hits) | None. |
| F3 | The 29 November winding receipt still describes the current tree. | `sha256sum -c evidence/current/winding-engine/SHA256SUMS` | Pass: all OK. | FAIL: 7 of 20 changed. Each traces to a later commit, listed in that README. | The current run is the new [sister-schedule receipt](../../evidence/current/sister-schedule/README.md). The 29 November record keeps its date and scope. |
| F4 | A star or lock reading belongs to the same source, operation, phase and epoch as the primary. | Producer-side binding test (NINE65). | Pass: a misbound reading is rejected. | OPEN | Extend the order-34 producer receipt to star and lock anchors. |
| F5 | Radial convergence has a usable rate. | Prove an explicit error bound in $r$ for one even order, starting with 34. | Pass: a bound in Lean that the order-34 tail receipt can use. | PASS 28 Dec, scoped: `watsonPhi_radial_rate` and `radialF_add_radialB_rate_order34` give $K_\zeta(1-t)$ and $2K_\zeta(1-t)$ at all 16 primitive 34th roots, with $K_\zeta=1{,}572{,}318.7$ at the principal root. The bound is stated for the receipt's own objects, but the constant is 229 to 700 times the limiting slope $|\Phi'(\zeta)|$, which no constant can undercut, so it is below 1 only for $1-t<3.2\times10^{-7}$ and the receipts sit at 0.8 and 0.981. PASS 29 Dec (F5b-1): `watsonPhi_radial_rate_exact` and `radialF_add_radialB_rate_order34_exact` keep the norm of each endpoint factor and give the constant 445,639.08 at the principal root, 3.53 to 3.84 times smaller at all 16 roots and never larger (`phiRateConstantExact_le`), still 59.7 to 198.3 times the slope | F5b-2: constant C of the [28 December note](2026-12-28-radial-rate-order34.md). F5c: add the truncation part. |

## Open items as a dependency graph

| Node | Claim | Depends on | Status |
|---|---|---|---|
| D1 | Directed schedule, exact coverage, cofinality or obstruction. | — | PASS (this pass) |
| D2 | Tower and characters over a cofinal schedule. | D1 | PASS |
| D3 | Radial limit at every even order, and its integer return. | D1, D2 | PASS |
| D4 | Lock moduli chosen by the owner. | D1 | DECIDED 2026-12-21: keep $22^{i+1}$ as the formal family; theorems still take any $L$ (F1 answered) |
| D5 | Producer binding of star and lock readings. | D4 | OPEN (F4) |
| D6 | Rate and uniformity of the radial limits. | D3 | RATE PASS 28 Dec at order 34 (F5), and the series statement is general in the order. Uniformity fails as one constant: the measured limiting slope grows from 2.0 at order 2 to 4,862.8 at order 46, so each order has its own explicit constant. The sharp constant is open: F5b-1 (exact factor norms) is proved and gives 3.53 to 3.84 times a smaller constant at order 34, F5b-2 and F5c are open. See the [28 December note](2026-12-28-radial-rate-order34.md) |
| D7 | Infinite transform with summability or measure hypotheses. | D2, D6 | OPEN. The order-34 rate and `summable_pow_mul_norm_watsonTerm` can be cited as hypotheses |
| D8 | Watson root over $\mathbb F_2$, even $k$: multiplicity $2^{v_2(k)+1}$. | — | PASS 27 Dec (Lean, `watson_rootMultiplicity_char_two`, every $k>0$). D8a, divisibility and the lower bound, from the sign-free identity $E_k=0$ and the symmetry lemma; D8b, exactness, from the exact cofactor $C(1)=1$ in $\Delta_k=(X^{2k}+1)C$. Executed from the definition for $k\le200$ (the earlier scan reached $k\le256$). Scope: the polynomial over $\mathbb F_2$, no statement about the continuum; see the 2026-12-05 note |

## Replay

From the repository root, with Lean `4.27.0-rc1` and Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`:

```sh
sh tools/verify_winding_engine.sh
python3 -I tools/check_sister_schedule.py
cd adapters/MockThetaAnalytic && python3 verify_analytic.py
```

Results on 17 December 2026: the winding gate exited 0 in 5 min 54 s on the tree merged with main, with 457 core theorem declarations, `Build completed successfully (1821 jobs)` and ten module audits. The new modules gave SisterSchedule 86 theorems / 111 kernel declarations, ScheduleTower 24 / 32, ScheduleCharacters 64 / 81 and SafeBasisPhase 34 / 35. The harness ended `PASS sister-schedule controls`. The analytic gate exited 0 in 17 min 33 s after a clean rebuild of the local modules (`Build completed successfully (3225 jobs)`). It printed `MODULE ScheduleRadial 31 33` and `PASS analytic audit: 2251 declarations in 72 modules (the two extra modules, ShadowDirichlet 31 / 35 and ShadowMellin 39 / 44, came from main and were missing from the audit list; they are added here)`. The previous receipt had 69 modules, 2,139 declarations and 1,846 theorem entries; the new one has 1,877 theorem entries. No existing module's count and no core source digest changed. Every reported axiom list is drawn from `propext`, `Classical.choice` and `Quot.sound`.

The [local receipt](../../evidence/current/sister-schedule/README.md) gives the counts, the verbatim transcript and the source digests.
