# PREREG R28: replay of the 28 Dec emission-census package against the repo's AGENTS.md (written before the run)

Date (UTC): 2026-12-30. Data: the uploaded archive emission-census-2026-12-28.zip, extracted unchanged (MANIFEST.sha256 verified OK on all 19 files before this
test) into S/emission_census_zip; HEAD AGENTS.md of commit 4f1ea6198712233ea602472cf4925887bbb9adc7. All scripts are run with python3 -I from copies under
S/tests/R28/work/. Kind: offline exact-integer batch for the contract-gap checks (AGENTS.md is loaded as the module under test and the four controls it
contains are exercised by the checker itself); ieee754_baseline.py is a BASELINE-ONLY module whose floats are by design (owner's request in its header);
no float of it enters any CRAM path here.

Predictions (pass/fail nodes):
- R28.1  `check_mandatory_controls.py` on HEAD AGENTS.md prints the recorded RED result (checks/mandatory_controls_red.txt): line 1 FAIL (no control ran when every gate
         is switched off) and line 2 PASS with controls_passed absent. Compared line by line after replacing the 'took N ms' numbers by N.
- R28.2  `patches/mandatory_controls.patch` applies cleanly (patch -p1 --dry-run exit 0) to a copy of HEAD AGENTS.md (it was made from main 67f008f; HEAD is later: this
         tests whether the patch still applies) and the patched copy prints the recorded GREEN result (checks/mandatory_controls_green.txt), same normalization.
- R28.3  tools/check_instance_contract.py (the repo's R01 checker) run on a minimal tree holding the PATCHED AGENTS.md prints the same PASS lines as on HEAD (compare the
         two outputs line by line after normalizing times): the patch does not break the other contract checks. (Recorded, not a claim about the patch's desirability:
         applying it to the repository is the owner's decision.)
- R28.4  compendium/compendium_checks.py output equals compendium/compendium_checks_output.txt byte for byte.
- R28.5  float-baseline/ieee754_baseline.py (BASELINE ONLY) output equals ieee754_output.txt (recorded as measured baseline; its status is replay-identical or the first difference).
- R28.6  census/census.py needs NINE65_SCRIPTS (the NINE65_v7 repository, not in this repository and not in the allowed GitHub scope): predicted BLOCKED(NINE65_v7/scripts/a2_arrow_suite.py absent); recorded with the exact error.
Mutant controls: R28.1 with the patched module and State.admit sabotaged must be refused by a control (that IS the checker's point 1; a checker that prints PASS on HEAD would be a mutant of itself: assert the HEAD output differs from the GREEN output).
Failures are reported per node with the first differing line and are not read as refutations of any law.
