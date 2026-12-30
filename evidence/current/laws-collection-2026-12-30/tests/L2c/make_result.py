#!/usr/bin/env python3
"""Build result.json of test L2c from data.json and the criteria text of prereg.md (exact copies, nothing retyped by hand).
Registered statuses are the ones run.py computed against the registered criteria; corrections of my own preregistration errors go into `frictions` and `note`."""
import hashlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(HERE + "/data.json"))
pre = open(HERE + "/prereg.md", encoding="utf-8").read()
claims = {}
for m in re.finditer(r"^- (L2c\.\d)  (.+?)(?=^\- (?:L2c\.\d|\*\*)|^## )", pre, re.S | re.M):
    claims[m.group(1)] = " ".join(m.group(2).split())
assert sorted(claims) == ["L2c.1", "L2c.2", "L2c.3", "L2c.4", "L2c.5"], sorted(claims)
R = d["runs"]
names = [k[2:] for k in R if k.startswith("K_")]
window = ("Lean 4.27.0-rc1 commit 2fcce7258eeb6e324366bc25f9058293b04b7547; input UniversalCascade.lean sha256 %s (the blob of commit 4f1ea61); "
          "14 control + 14 kernel + 3 mutant files, 900 s limit, 2 workers; finite instances only (series truncated at N = 10..30)") % d["input_sha256"][:16]
notes = {
    "L2c.1": "My preregistered expected list omitted propext. All 14 control files print the same set: [propext, Lean.ofReduceBool, Lean.trustCompiler] (L2's report of the flagged sets lists propext too). "
             "The registered status stays FAIL; the corrected expectation is tested prospectively in L1c.",
    "L2c.4": "My preregistered expectation ('does not depend on any axioms') was too strong. All 14 kernel files print [propext] only. propext is one of the three axioms the repository's own gate "
             "(check_proofs.py) allows. Registered status stays FAIL; the prospective gate test is L1c.",
    "L2c.2": "For M1 and M2 Lean's error message hit its pretty-printer recursion limit ('Error pretty printing: maximum recursion depth'); the rejection is attributable to the false statement because "
             "the unmutated twins K_u17_values and K_prop1_N30 compile with the same evaluation. M3 (native_decide) prints the normal 'evaluated that the proposition ... is false' message.",
}
crit = []
for k in ("L2c.1", "L2c.2", "L2c.3", "L2c.4", "L2c.5"):
    c = {"id": k, "claim": claims[k], "status": d["criteria"][k]["status"], "window": window, "observed": d["criteria"][k]["observed"]}
    if k in notes:
        c["note"] = notes[k]
    crit.append(c)
per = [{"theorem": n, "control_ms": R["C_" + n]["ms"], "kernel_ms": R["K_" + n]["ms"],
        "control_axioms": R["C_" + n]["axiom_lines"][0].split("axioms: ")[-1], "kernel_axioms": R["K_" + n]["axiom_lines"][0].split("axioms: ")[-1]} for n in names]
result = {
    "tid": "L2c", "title": "Kernel-only re-check of the 14 native_decide theorems of UniversalCascade.lean (decide +kernel)",
    "run_kind": "offline exact-integer batch",
    "prereg_sha256": hashlib.sha256(open(HERE + "/prereg.md", "rb").read()).hexdigest(),
    "criteria": crit, "connections": [],
    "recorded": {"per_theorem": per, "kernel_total_ms": sum(r["kernel_ms"] for r in per), "control_total_ms": sum(r["control_ms"] for r in per),
                 "predictions": {"P1": "failed (my expected axiom list was wrong; compile part held)", "P2": "held", "P3": "held (14 of 14, slowest 26,298 ms)",
                                 "P4": "failed (propext remains; expectation was no axioms)", "P5": "held",
                                 "P6": "failed (slowest kernel file is prop1_N30 with N = 30, not a thm9 file)"}},
    "dag": [
        {"id": "L2c-d1", "claim": "The 14 finite instances of UniversalCascade.lean are checked by Lean's kernel alone, with axioms only inside the repository gate's allowed set {propext, Classical.choice, Quot.sound}",
         "test": "decide +kernel in place of native_decide, #print axioms per theorem", "inputs": "the 14 kernel files under tests/L2c/work",
         "gate": "pass: 14 of 14 compile within 900 s and every printed axiom is in the allowed set; fail: the theorem and the axiom outside",
         "status": "PASS", "next": "L1c runs the repository's own check_proofs.py gate on the original and on the kernel variant in a scratch copy"},
        {"id": "L2c-d2", "claim": "check_proofs.py rejects the native_decide original and accepts the kernel variant when UniversalCascade is added to its module list (scratch copy)",
         "test": "test L1c", "inputs": "scratch copy of formal/universal plus the two variants; Lean 4.27.0-rc1",
         "gate": "pass: original rejected naming Lean.ofReduceBool or Lean.trustCompiler, kernel variant accepted; fail: the first line that disagrees",
         "status": "PENDING", "next": "run L1c with its own preregistration"},
        {"id": "L2c-d3", "claim": "The source of propext in the kernel variants is identified (which definition or instance introduces it)",
         "test": "bisect: print axioms of the Bool, List Int and Int-division instances used by one statement", "inputs": "one kernel file, reduced step by step",
         "gate": "pass: a minimal statement that prints [propext] and one that prints no axioms; fail: no such pair", "status": "PENDING",
         "next": "low priority: propext is inside the allowed set; run only if the owner wants the kernel variant to be axiom-free"},
        {"id": "L2c-d4", "claim": "The repository file is changed from native_decide to decide +kernel",
         "test": "owner decision (no test)", "inputs": "L2c result", "gate": "decision recorded", "status": "PENDING",
         "next": "owner decides; this session did not modify the file"}],
    "frictions": [
        "My preregistered axiom expectations for L2c.1 and L2c.4 were wrong (two errors of mine, described in the notes of those criteria). The registered FAIL statuses are kept; the corrected expectations are tested in L1c before any claim rests on them.",
        "The universal (all orders, all s) forms of Theorems 5 to 9 are stated in words in the file; L2c adds a kernel check of 14 finite instances only (series truncated at N = 10 to 30).",
        "UniversalCascade.lean is not in check_proofs.py's MODULES list, so L1's receipt of 581 does not cover it; L2 flagged its 14 theorems (L2.7).",
        "Kernel compile is slower than the compiled check (63,516 ms against 17,154 ms in total) but within 26.3 s per theorem."],
}
json.dump(result, open(HERE + "/result.json", "w"), indent=1, ensure_ascii=False)
open(HERE + "/result.json", "a").write("\n")
print("result.json written:", [(c["id"], c["status"]) for c in crit])
