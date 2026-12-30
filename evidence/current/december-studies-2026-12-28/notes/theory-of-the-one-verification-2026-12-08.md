# Theory-of-the-One: verification run, 2026-12-08

Repo: https://github.com/Skyelabz210/Theory-of-the-One. Run by Claude in a cloud Linux workspace (2 cores).
Lean 4.27.0-rc1; binary sha256 8fadc3ed...2766c, identical to the repo's recorded compiler hash.

## Executed, all passed
| Where | Command / gate | Result |
|---|---|---|
| main fde3387 | tools/run_reference_checks.py | 821881 / 821881 assertions, 0 failed |
| main fde3387 | tools/verify_profinite_mock_theta.py | 10/10 commands PASS; 382 core theorem declarations; 44,196 mock theta + crank assertions; closure smoke 1809 pairs |
| main fde3387 | verify_analytic.py | 2074 declarations in 67 modules; 1783 theorems; counts and axiom lists identical to stored receipt |
| main a22121a | tools/verify_order34_native.sh | exit 0; 10 named declarations checked; cutoffs 4267, 1617, 145 match the independent replay |
| main a22121a | tools/verify_winding_engine.sh | exit 0 |
| claude/zealous-cannon e9a3e9b | verify_analytic.py | 2139 declarations in 69 modules; receipt identical incl. source hashes |
| claude/zealous-cannon e9a3e9b | check_watson_exceptional_characteristics.py | exit 0 |
| cram-research-cycle 507b032 | formal/universal/check_proofs.py | PASS, 375 declarations |
| c05-crank-shadow-package de2f89a | formal/universal/check_proofs.py | PASS, 406 declarations |
| cram-research-cycle | p04-rank-specializations/verify.py | 18 named axiom reports; 313,065 literal partitions, degrees 0..42 |
| cram-research-cycle be4c9b7 | remaining-loops check_exact.py + build.py | 26 modules, 234 named axiom reports; p(512)=4453575699570940947378 |
| cram-research-cycle 507b032 | prime-observables bundle verify.py, SHA256SUMS, sweep gate, replay.cjs | passed; 431 poles; first refusal 2063 |

Axioms seen: propext, Classical.choice, Quot.sound only.

## Friction found
1. main is behind the research: cram-research-cycle +89, fluid-prime-power +50 (47 shared, 3 not in research-cycle), claude/zealous-cannon +4, c05 +2.
2. On cram-research-cycle, check_proofs.py omits PrimeObservableCenter, PrimeObservableTie, PrimeObservableInvisibility, HM02Coefficients (33 theorems). They are in lakefile.toml; lake build succeeds and #print axioms shows only the three standard axioms. Fix: add the four to the checker's module list.
3. Stored adapters/MockThetaAnalytic/verification.json on main has an older lakefile.toml hash and no hashes for SafeBasisCRT and the four Residue* files. Theorem content matches.
4. Textual merge into main: research-cycle and fluid conflict in formal/universal/lakefile.toml; claude and c05 are clean. research-cycle + claude conflict in evidence/STATUS.md; c05 + research-cycle conflict in lakefile.toml.

## Not run
Rust NINE65 producer (and cmp against producer-to-consumer*.json); fluid branch's 3 extra commits; analytic layer on c05; smoke suites on unmerged branches; most evidence/ checkpoint replays on cram-research-cycle.

## Consolidation DAG
- N0 branch `integrate` from main a22121a.
- N1 merge claude/zealous-cannon. Gate: verify_analytic.py = 2139 declarations / 69 modules (re-measure, main has moved).
- N2 (after N1) merge c05. Gate: check_proofs.py = 406; analytic build; all smoke suites.
- N3 (after N2) merge cram-research-cycle; take the union of lakefile roots; union STATUS.md. Gate: lake build.
- N4 (after N3) add the four modules to check_proofs.py. Gate: declaration count = previous + 33.
- N5 (after N3) bring over 1a205ed, 62101ce, 7e4e271. Gate: their sweep and skill scripts.
- N6 (after N4, N5) regenerate receipts. Gate: all of the "Executed" table.
- N7 (independent) build pinned NINE65 order34_phase; run check_order34_nine65.py at 145, 1617, 4267; cmp receipts.

## Open mathematics recorded by the repo
Watson root at -1, characteristic 2, even k: multiplicity 2^(v2(k)+1) is executed through k=600, not proved.
- W1 write the mod-2 cleared numerator for even k, including the boundary term. Gate: equals direct division for k<=256.
- W2 prove (X^k+1)^2 divides it. Gate: Lean.
- W3 prove cofactor at X=1 is 1 mod 2. Gate: Lean.
- W4 conclude multiplicity 2*2^(v2(k)). Gate: add to verify_analytic.py audit.
(The repo reports for k<=256 that (X^k+1)^2 divides the difference with cofactor 1 at X=1; W2 and W3 are that observation made general.)
