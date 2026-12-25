# Sister-tray schedules: local verification

Local replay on 17 December 2026. Base `0abf900ec0e591a2bfbcb2d33d2b2f9059a9ecf8` merged with main `31e5fe0` plus the changes in this directory's commit. Lean `4.27.0-rc1` (compiler `2fcce7258eeb6e324366bc25f9058293b04b7547`), Mathlib `3bdc7047b97538f795b725dc0713c28c0f53ed10`. No hosted job was used. [Review and dependency graph](../../../docs/reviews/2026-12-17-safe-basis-to-continuum.md) · [Architecture guide §6](../../../docs/WINDING_ENGINE.md#6-infinitely-many-possible-sisters)

## Command and outcome

`sh tools/verify_winding_engine.sh` from the repository root exited 0 in 5 min 54 s wall time (merged tree). The universal core compiled in a fresh temporary directory. Lake reused cached builds of unchanged Mathlib modules. The [verbatim output](audit.txt) omits only the shell's `time` lines and the exit line.

| Check | Observed result |
|---|---|
| Universal core | 457 theorem declarations, unchanged by this work. `check_proofs.py` counts lines that begin with `theorem`. The 76 `private theorem` helpers in the four crank-parity modules compile in the same run, and their axioms reach the audit through the public theorems that use them. |
| `lake --wfail build PrimaryResidueTower` | `Build completed successfully (1821 jobs).` |
| Per-module audits (theorems, kernel declarations) | WindingEngine 14, 15 · SafeBasisCRT 10, 12 · ResidueTopology 21, 28 · ResidueCharacters 45, 59 · ResidueParameters 21, 26 · ResidueReadout 7, 9 · **SisterSchedule 86, 111** · **ScheduleTower 24, 32** · **ScheduleCharacters 64, 81** · **SafeBasisPhase 34, 35**. All PASS. |
| Axioms in the transcript | 229 reports list only `propext`, `Classical.choice` and `Quot.sound`; 29 declarations depend on no axioms. No `sorryAx`. |
| Existing integer controls | 30,030 primary tuples; 140 signed source/target cases; 60 star cases; 512 on-demand reads across 256 updates; 1,001 compatible 77/143 pairs; 1,080 star-frame queries; 18 N=32 transitions. Unchanged. |
| New sister-schedule controls (`tools/check_sister_schedule.py`) | `PASS sister-schedule controls`. The exact lines are in the transcript; the main ones follow. |

The new harness uses Python integers and `fractions.Fraction` only. It has no prime factorization, no `pow(x, -1, m)` and no floating point. Inverses come from extended Euclid; the star coefficient is read by inspection as `-P⁻¹ mod h`. Its output, verbatim:

```
Refined stars over 30030: stages 0..7 rebuilt, chain holds, 34 first read at stage 2 through 60061 = 17*3533.
Targets 1..400: each is read at some stage (latest 43, at b = 353); 300 are read by stage 7; every first stage is within the Lean split bound; 3200 joint-period readings agree with the local gcd/lcm reading.
Stars at one precision: 1853 of 1..3000 are read, 1147 are not; the criterion gcd(h_b, P) = 1 decides each one.
34 is read at stage 2. 4 and 242 are read at no stage through 39: every star is coprime to the primary.
Powers of the primary alone: 421 of 1..3000 are read (exactly those dividing a power of the primary).
For n = 1..8 the sources 0 and 30030^n agree at every stage through n and differ modulo 34.
Stars with sisters locked at 22 (lanes 2 and 11): 4, 242, 484 and 34 first read at stage 2; 9, 25, 49 and 169 read at no stage through 39; 2491 of 1..3000 are read, each verdict with an exact certificate; for 1..400 the verdicts match stages 0..39 directly (87 read targets need a star beyond stage 39).
Lock at 2 alone reads 4 and misses 242; lock at 11 alone reads 242 and misses 4; 484 needs both. Locked to every lane, all of 1..3000 are read.
Lane phases with weights (1, 2, 1, 6, 6, 3): 30030 addresses, each sum equals x/30030 modulo 1, all distinct, spacing exactly 1/30030.
Nine signed sources: winding is the integer part, shell the fractional part; the phase keeps the shell.
Readback: 140 readings inside half a grid step return the signed source. At the midpoint two sources are equally near.
Stage roots: 17 covered even orders have an exact primitive root among the powers of the stage root.
Order 34 is among them at refined stage 2 and at no power of the primary.
PASS sister-schedule controls
```

The fifth module, `ScheduleRadial`, needs the analytic library. `python3 verify_analytic.py` in `adapters/MockThetaAnalytic` exited 0 in 17 min 33 s. It rebuilt the local modules (`Build completed successfully (3225 jobs)`) and printed `MODULE ScheduleRadial 31 33` and `PASS analytic audit: 2251 declarations in 72 modules`. The receipt replaces the earlier 69-module one: 2,139 declarations became 2,251 and 1,846 theorem entries became 1,947. Main's lakefile already listed ShadowDirichlet and ShadowMellin, but `AnalyticAudit.lean` did not, so `verify_analytic.py` failed its module-set check on main; both modules are now audited (31 / 35 and 39 / 44), with 12 required names. No existing module's count and no core source digest changed. [Analytic receipt](../../../adapters/MockThetaAnalytic/verification.json)

The order control in `formal/controls/OrderTest.lean` was replayed on the same tree with the command from the research handoff. Its output matched `evidence/current/profinite-mock-theta/order-test.log` byte for byte.

`python3 tools/verify_profinite_mock_theta.py --lean lean` was replayed in a separate worktree at `0abf900`, so the committed 7 December receipts are unchanged. It exited 0 in 1 min 22 s: check_proofs, crank parity, `lake build` and all eight smoke programs passed. It reported 457 theorem declarations and 44,196 mock theta and crank assertions, the recorded total. `StirlingSmoke.lean`, which no script runs, printed agreeing columns on every row, but it has no assertion that could fail.

## Scope

- Each Lean statement holds under its stated hypotheses. Building it does not bind a reading to its source, operation, phase or epoch. That binding is the producer's job and is still open for star and lock readings.
- The harness checks bounded ranges: targets 1 to 400 against stages 0 to 39, and verdicts for 1 to 3,000 by certificate. The Lean theorems cover every target.
- The lock family `22^(i+1)` is one formalization of the owner's 2026-12-17 statement that sisters are phase-locked to lanes 2 and 11 with composite moduli. Other composite lock families satisfy the same theorems (`lockedStar_cofinal`, `lockedStar_misses`) with their own `L`.
- Radial limits are proved as limits. No rate or uniformity in the cusp is proved here.

## Reproduce

```sh
sha256sum -c evidence/current/sister-schedule/SHA256SUMS
sh tools/verify_winding_engine.sh
python3 -I tools/check_sister_schedule.py
```

## Later change on main

This record keeps its 17 December date and counts. On 25 December, `sha256sum -c` reported 17 of 18 files OK. The one change is `adapters/MockThetaAnalytic/lakefile.toml`, where main added the `CrankComposition` library for the crank-to-shadow proof. The lists of schedule modules in it are the same. Main's core check now passes 498 theorems in 39 files.
