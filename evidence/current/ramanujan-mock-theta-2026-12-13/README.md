# Ramanujan's mock theta functions, checked exactly

Integers only (no floating point anywhere). Run any script with python3 from this folder.

| Script | What it does | Output |
| --- | --- | --- |
| qseries.py | exact q-series toolkit (int coefficients, O(N) division by (1±q^k)-type factors) | library |
| mock.py | every function from the 12 Jan 1920 letter in his Eulerian form, plus Watson's omega, nu, rho and the lost-notebook M(r, q^10) | library |
| check_identities.py [N] | every identity he stated + the recovered group-2 relations, coefficient by coefficient | results_identities_N2000.txt |
| discover_relations.py [N] | exact rational linear algebra: recovers the 5th-order relations, tests 7th-order independence | results_relations_N400.txt |
| check_asymptotics.py [N] | q = -e^{-t} limit (-> 4) and the coefficient formula with its error term, integer fixed point | results_asymptotics.txt |
| check_roots_of_unity.py | radial limits at even-order roots of unity vs exact values in Z[x]/Phi_m(x) | results_roots_of_unity.txt |
| residue_scan.py [N] | congruences forced by his identities; scan over Safe Basis primes | results_residues_N2000.txt |
| parity_shapes.py [N] | parity of coefficients decided by prime factorization of 24n-1, 60n-1, 120n-1, ... | results_parity_shapes.txt |
| check_against_letter_text.py | Each series compared term for term with the letter's written terms (typed IMSc copy) | results_against_letter_text.txt |
| check_letter_examples.py | The letter's opening claims about (A), (B), (C), integer fixed point | results_letter_examples.txt |

Write-up: Claude Doc "Ramanujan's mock theta functions, as he wrote them".

## Folders

| Folder | What it holds | Start with |
| --- | --- | --- |
| novelty_check/ | where the parity laws stand in the literature, and the first form of the mod 4 law, 16 Dec 2026 | REPORT.md |
| mod4_proof/ | the proof of the mod 4 law for psi0, psi1, F0 and F1, 16 to 24 Dec 2026, with the check on every m to 10,000,000 | REPORT.md |
| cram_skill_v2/ | all 19 functions read through the v3.2 kernel, 25 Dec 2026 | REPORT.md |

The mod 4 law that novelty_check/REPORT.md states with its data is the law proved in mod4_proof/REPORT.md.

The order 5 and 7 run through CRAM is on branch `claude/focused-maxwell-me2fw6`, in
`evidence/current/remainder-study-2026-12-23/cram-order57/`. The signed kernel in
`cram_skill_v2/kernel/` is the version merged there on 26 Dec 2026
(`evidence/current/working-laws-2026-12-22/cram_harness/v3_1/cram_contract_v3_2_signed.py`) with the two fixes of 27 Dec 2026 below.

## Running the scripts

- Run each script from its own folder. `cram_skill_v2/prerun_checks.py` takes the kernel folder: `python3 prerun_checks.py kernel`.
- `mod4_proof/` uses numpy. `three_steps.py`, `split_check.py`, `step2/hurwitz_relation.py`, `step2/stageB2.py`,
  `step2/stageB3.py`, `step2/stageC.py` and most of `scratch/` also use cypari2; `step2/piece1_flint*.py` use python-flint.
- `SHA256SUMS` lists every file: `sha256sum -c SHA256SUMS`.

## Changes made on the way into the repo, 27 Dec 2026

- `mod4_proof/scratch/*.py` and `mod4_proof/step2/partner_vs_sigma.py`: import paths now follow the file's own place.
- `mod4_proof/law_check_big.py` and `mod4_proof/scratch/explore3.py`, `explore4.py`, `explore6.py`, `explore7.py`: a loop bound
  took a square root with `** 0.5`; it now uses `math.isqrt`.
- `cram_skill_v2/mock_run_N200.txt`: written again by the current `mock_run.py`. Only the layout of Part 3b moved.
- `cram_skill_v2/kernel/cram_contract_v3_2_signed.py`: the version merged on 26 Dec 2026 takes the place of the first copy, with
  two fixes, both off by one. `step_add` refused a step past the top rung; the tower now lifts itself before the step. Moduli
  handed over as generators were read once by the check and stored empty; they are now stored first. The kernel run and the
  pre-run checks give the same output, and `check_step_lift.py` checks both fixes (`check_step_lift_out.txt`).
- This README: two table rows put back in the table, and the sections from Folders on added.
