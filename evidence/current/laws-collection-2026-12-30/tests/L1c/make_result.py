#!/usr/bin/env python3
"""Build result.json of test L1c from data.json and the criteria text of prereg.md (exact copies, nothing retyped by hand)."""
import hashlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(HERE + "/data.json"))
pre = open(HERE + "/prereg.md", encoding="utf-8").read()
claims = {}
for m in re.finditer(r"^- (L1c\.\d)  (.+?)(?=^- (?:L1c\.\d)|^## )", pre, re.S | re.M):
    claims[m.group(1)] = " ".join(m.group(2).split())
assert sorted(claims) == ["L1c.1", "L1c.2", "L1c.3", "L1c.4", "L1c.5"], sorted(claims)
R = d["runs"]
window = ("repository gate formal/universal/check_proofs.py of commit 4f1ea61 run in four scratch copies (V0 control, V1 native_decide original, V2 decide +kernel variant, V3 mutant) with Lean 4.27.0-rc1 "
          "(commit 2fcce7258eeb6e324366bc25f9058293b04b7547); input UniversalCascade.lean sha256 %s; 14 finite instances; the repository checkout and its MODULES list are unchanged") % d["input_sha256"][:16]
crit = [{"id": k, "claim": claims[k], "status": d["criteria"][k]["status"], "window": window, "observed": d["criteria"][k]["observed"]} for k in sorted(claims)]
result = {
    "tid": "L1c", "title": "The repository's own proof gate (check_proofs.py) on UniversalCascade.lean: native_decide original against decide +kernel variant (scratch copies)",
    "run_kind": "offline exact-integer batch",
    "prereg_sha256": hashlib.sha256(open(HERE + "/prereg.md", "rb").read()).hexdigest(),
    "criteria": crit, "connections": [],
    "recorded": {"gate_runs_ms": {v: R[v]["ms"] for v in sorted(R)}, "v2_new_rows": d["v2_new_rows"],
                 "predictions": {"P1": "held", "P2": "held (the first offending theorem named is UC.prop1_N30)", "P3": "held", "P4": "held", "P5": "held"}},
    "dag": [
        {"id": "L2c-d2", "claim": "check_proofs.py rejects the native_decide original and accepts the kernel variant when UniversalCascade is added to its module list (scratch copy)",
         "test": "test L1c (V1, V2, with V0 and V3 as controls)", "inputs": "scratch copies of formal/universal and the two variants; Lean 4.27.0-rc1",
         "gate": "pass: original rejected naming Lean.ofReduceBool or Lean.trustCompiler, kernel variant accepted; fail: the first line that disagrees",
         "status": "PASS", "next": "closed by L1c.2, L1c.3 and L1c.4; the owner decides whether the repository adopts it (node L1c-d1)"},
        {"id": "L1c-d1", "claim": "The repository adopts the kernel variant: UniversalCascade.lean gets 14 axiom queries and decide +kernel, and 'UniversalCascade' is added to MODULES in check_proofs.py",
         "test": "owner decision (no test); the scratch copy shows the gate passes with exactly these changes", "inputs": "tests/L1c/work/V2",
         "gate": "decision recorded", "status": "PENDING", "next": "owner decides; this session did not modify the repository"},
        {"id": "L1c-d2", "claim": "The gate's comment stripper is made string-literal aware (L2 control C8) so that a string containing the word admit or sorry is not read as code",
         "test": "owner decision; L2.3 shows the one false positive (QuantumRadialSmoke.lean line 76)", "inputs": "formal/universal/check_proofs.py without_comments",
         "gate": "decision recorded", "status": "PENDING", "next": "owner decides; not changed here"}],
    "frictions": [
        "Scope: finite instances only. The all-orders, all-s forms of Theorems 5 to 9 are stated in words in the file and are not tested by L1c or L2c.",
        "The gate demands one #print axioms query per theorem, so the scratch copies add 14 query lines to UniversalCascade.lean; V1 minus those lines equals the original byte for byte (L1c.5).",
        "V2 and V3 ran at the same time on 2 workers, so the milliseconds of the four gate runs (69,618; 85,697; 145,169; 140,318) include contention and are not a speed comparison.",
        "propext remains in the kernel variant's axiom list; it is inside the gate's allowed set, and its source is the open node L2c-d3."],
}
json.dump(result, open(HERE + "/result.json", "w"), indent=1, ensure_ascii=False)
open(HERE + "/result.json", "a").write("\n")
print("result.json written:", [(c["id"], c["status"]) for c in crit])
