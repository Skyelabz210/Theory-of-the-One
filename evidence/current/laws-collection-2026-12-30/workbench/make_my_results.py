#!/usr/bin/env python3
"""Write result.json for the three tests run by the coordinator itself: R27, L1, R28 (exact observed numbers copied from out.txt)."""
import hashlib, json
S = "/tmp/claude-0/s/331309591101/scratchpad"
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def write(tid, obj):
    obj["tid"] = tid
    obj["prereg_sha256"] = sha("%s/tests/%s/prereg.md" % (S, tid))
    json.dump(obj, open("%s/tests/%s/result.json" % (S, tid), "w"), indent=1, ensure_ascii=False)
    open("%s/tests/%s/result.json" % (S, tid), "a").write("\n")

write("R27", {
 "title": "Regenerate the 1.4M-term series for both register primes and replay the closure laws (n11)",
 "run_kind": "offline exact-integer batch",
 "criteria": [
  {"id": "R27.1", "claim": "Both generated files exist with size 23 * 1,400,001 * 4 bytes", "status": "PASS",
   "window": "primes 2147145001 and 2147024881, N = 1,400,000 (gen_q_series.c, gcc -O3 -march=native)",
   "observed": "size 128800092 expected 128800092 for both primes", "note": None},
  {"id": "R27.2", "claim": "sha256 of both generated files are listed in shared-series-arrays-sha256.txt", "status": "PASS",
   "window": "the two generated files",
   "observed": "2147145001: f398bb1d7341b37b9bd50c3e694c3bec4791c9964efe9bcc5de0f660546b15a5; 2147024881: a43080278cc1c9e4e0a94fc987a7189c4f1f1765f7459e9ebe3881311ba1dd75; both listed", "note": None},
  {"id": "R27.3", "claim": "Every regenerated row equals the stored array term by term", "status": "PASS",
   "window": "rows f0, f1, psi0, psi1, F0, F1, chi0, chi1, G0, G1, G2 for both primes, 1,400,001 terms each",
   "observed": "22 of 22 rows equal (11 rows x 2 primes) against data1400k/<row>.P1.u32 and .P2.u32",
   "note": "The row (q;q) has no stored array and was not compared (printed 'no stored array of that name (not compared)')."},
  {"id": "R27.4", "claim": "n11_laws_on_the_long_window.py exits 0 and its printed output equals logs/laws_long_window_log.txt line for line, except time lines", "status": "PASS",
   "window": "full 1.4M window, 67 output lines",
   "observed": "n11 rc 0 lines out 67 recorded 67 non-time line differences 0; recorded log sha256 10577a5de812bf536bcb6f1786e3064b53dffef074f96650b2ed558fcddbefc8", "note": None}],
 "connections": [],
 "dag": [{"id": "R27-D1", "claim": "The (q;q) row, which has no stored array, is also reproduced", "test": "compare the regenerated (q;q) row with a pentagonal-number-theorem expansion computed exactly",
          "inputs": "regenerated series file row 0; exact pentagonal expansion", "gate": "pass: 1,400,001 terms equal for both primes; fail: first differing index",
          "status": "PENDING", "next": "run as test R27b (new preregistration) if the owner wants the twelfth row covered"}],
 "frictions": ["The 12th row (q;q) has no stored array in data1400k, so R27.3 covers 11 of 12 rows (22 of 24 row-prime pairs); the first row is covered indirectly by the n11 replay (R27.4)."],
})

write("L1", {
 "title": "The repository's own Lean proof checker on formal/universal, Lean 4.27.0-rc1 (pinned)",
 "run_kind": "offline exact-integer batch",
 "criteria": [
  {"id": "L1.1", "claim": "check_proofs.py exits with status 0", "status": "PASS",
   "window": "formal/universal, fresh temporary build, bundled Std (no Mathlib), Lean 4.27.0-rc1 commit 2fcce7258eeb6e324366bc25f9058293b04b7547",
   "observed": "exit status 0; elapsed ms 60817", "note": None},
  {"id": "L1.2", "claim": "No printed line contains sorry, error or an axiom outside {propext, Classical.choice, Quot.sound}", "status": "PASS",
   "window": "all printed lines of the checker", "observed": "suspicious lines: 0", "note": None},
  {"id": "L1.3", "claim": "The number of modules reported equals the number of modules in the script's MODULES list (42)", "status": "PASS",
   "window": "module_theorem_counts of the receipt", "observed": "42 modules, 581 theorem declarations audited",
   "note": "UniversalKElimination is an import-only umbrella module with no declaration of its own (count 0), listed among the 42."}],
 "recorded": {"axiom_profile_of_581": "238 x [propext, Classical.choice, Quot.sound]; 201 x [propext, Quot.sound]; 72 x [propext]; 64 x none; 3 x [Quot.sound]; 2 x [propext, Classical.choice]; 1 x [Classical.choice]",
              "groups": "closure_and_starlift 52, profinite_mock_theta 207, crank_shadow 30, prior_universal_core 75, reused_observation 9, axiom_free 64",
              "receipt_sha256": {"verification.json": "86c9667da20c85028706dd003ac4f6b89bd297c7ceccc6b7e292a5871ce86d78", "verification.log": "dfe2c1f6c284b7eec5e3f62bcf9dd56d795b705a6248fca727ebfd63defb8b56"},
              "outside_l1": "formal/universal has 664 theorem+lemma declarations by mechanical extraction; 83 have no #print axioms query in the audited run (helper lemmas compiled in the same build)"},
 "connections": [],
 "dag": [
  {"id": "L1-D1", "claim": "Lean files that import Mathlib (adapters/MockThetaAnalytic, universal-cascade lean/general, parts of the research cycle) compile and stay within the three allowed axioms",
   "test": "lake build with Mathlib at the pinned revision, then #print axioms on every theorem", "inputs": "Mathlib source or a reachable cache host; the pinned toolchain",
   "gate": "pass: exit 0 and every theorem within the allowed axioms; fail: first error line verbatim", "status": "BLOCKED",
   "next": "owner allows the Mathlib cache host for this environment, or supplies an offline Mathlib mirror; sweep of the non-Mathlib files outside L1 is test L2"},
  {"id": "L1-D2", "claim": "The 83 helper lemmas of formal/universal without an axiom query are also within the allowed axioms",
   "test": "append #print axioms for every theorem and lemma of formal/universal in a scratch copy and rebuild", "inputs": "scratch copy of formal/universal; pinned toolchain",
   "gate": "pass: all 664 declarations within the allowed axioms; fail: the declaration and its axiom list", "status": "PENDING", "next": "run as test L1b with its own preregistration"}],
 "frictions": ["The audited count 581 is a subset of the 664 theorem+lemma declarations found by mechanical extraction (83 helper lemmas are not queried by check_proofs.py); L1-D2 turns this into a test."],
})

write("R28", {
 "title": "Replay of the 28 Dec 2026 emission-census package against the repository's AGENTS.md",
 "run_kind": "offline exact-integer batch",
 "criteria": [
  {"id": "R28.1", "claim": "check_mandatory_controls.py on HEAD AGENTS.md prints the recorded RED result (line 1 FAIL, line 2 PASS with controls_passed absent)", "status": "PASS",
   "window": "AGENTS.md sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea (commit 4f1ea61)",
   "observed": "1 FAIL: real data entered a fresh configuration with every gate disabled; no control ran / 2 PASS ... controls_passed=attribute absent; equals recorded RED after normalizing times", "note": None},
  {"id": "R28.2", "claim": "mandatory_controls.patch applies cleanly to HEAD AGENTS.md and the patched copy prints the recorded GREEN result", "status": "PASS",
   "window": "patch made from main 67f008f; applied to 4f1ea61; patched sha256 c64a94c6e6308048cf54e1d405c65678c2b0ea34016914398aaaffe1f90e253b",
   "observed": "patch --dry-run rc 0; 1 PASS: refused before any data: control T05 failed: mismatched sister admitted; 2 PASS ... controls_passed=True; HEAD output differs from GREEN output (mutant check)", "note": "The repository file was not changed; the patch was applied to a copy."},
  {"id": "R28.3", "claim": "tools/check_instance_contract.py prints the same PASS lines on HEAD and on the patched copy", "status": "PASS",
   "window": "6 configurations, 2062 off-by-one cases on sister 23, 361709 signed sources",
   "observed": "HEAD and patched trees both rc 0 with PASS 1, 2, 3, 3b, 4, 5 lines equal after normalization (PASS 1 all four controls run on 6 of 6 configurations)", "note": None},
  {"id": "R28.4", "claim": "compendium_checks.py output equals compendium_checks_output.txt byte for byte", "status": "PASS",
   "window": "13 lines", "observed": "13 lines, byte for byte equal", "note": None},
  {"id": "R28.5", "claim": "ieee754_baseline.py (BASELINE ONLY) output equals ieee754_output.txt", "status": "BLOCKED(the script imports a2_arrow_suite from NINE65_v7/scripts, a repository outside this session's scope)",
   "window": "not run past its import", "observed": "ModuleNotFoundError: No module named 'a2_arrow_suite' (line 21 of ieee754_baseline.py); 5 lines out against 29 recorded",
   "note": "My preregistration predicted this script was self-contained. That prediction was wrong; it is recorded as such and is not a failure of the package."},
  {"id": "R28.6", "claim": "census.py needs NINE65_SCRIPTS (the NINE65_v7 repository) and is BLOCKED without it", "status": "BLOCKED(NINE65_v7 scripts not available)",
   "window": "not run past its import", "observed": "ModuleNotFoundError: No module named 'a2_arrow_suite' (line 18 of census.py); prediction held", "note": None}],
 "connections": [],
 "dag": [
  {"id": "R28-D1", "claim": "Applying mandatory_controls.patch to the repository's AGENTS.md is safe for every checker that loads it", "test": "apply the patch in a scratch clone and run every replay script that loads AGENTS.md (R01 to R26 subset)",
   "inputs": "scratch clone at 4f1ea61, the patch", "gate": "pass: every replay row unchanged; fail: the first row that changes", "status": "PENDING",
   "next": "R28.3 covers tools/check_instance_contract.py only; run the other loaders as test R28b if the owner wants the patch applied"},
  {"id": "R28-D2", "claim": "census.py and ieee754_baseline.py reproduce their recorded outputs", "test": "run with NINE65_SCRIPTS pointing at a checkout of NINE65_v7/scripts",
   "inputs": "NINE65_v7 scripts (outside this session's GitHub scope)", "gate": "pass: output equals the recorded file; fail: first differing line", "status": "BLOCKED",
   "next": "the owner adds NINE65_v7 to the session or supplies scripts/a2_arrow_suite.py"}],
 "frictions": ["AGENTS.md at the base commit lacks the 28 Dec patch (no cfg.controls_passed; the first ingest does not run the four controls), which the package's own checker reports as the recorded RED result.",
                "The patch header names main 67f008f; it still applies cleanly to 4f1ea61."],
})
print("written")
