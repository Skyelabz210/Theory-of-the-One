import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
res = dict(re.findall(r"^RESULT (N5b\.\d) (PASS|FAIL) \|", out, re.M))
obs = dict(re.findall(r"^RESULT (N5b\.\d) (?:PASS|FAIL) \| (.+)$", out, re.M))
R1 = ["U03-fifth-operator:0082", "U05-fifth2-offbyone:0053", "docs-root-01:0035", "docs-root-01:0342", "docs-root-01:0344"]
R5 = ["U05-fifth2-offbyone:0060", "U05-fifth2-offbyone:0061"]
C = [("N5b.1", "T05 rebuild: on the 14 stated pairs every X of each lcm passes the lock and K mod a is read exactly; 26,461,631 checks (stated).", R1, "all X in [0, lcm(M, A)) for each of the 14 pairs (26,461,631)", "Pair list from an earlier record of the owner's v9 battery (not in the repository)."),
     ("N5b.2", "T05 rebuild: 67,995 inauthentic grid pairs (stated), all refused; the lock admits exactly the realised pairs.", R1, "grid r step M//97, s step A//89 on the 14 pairs; realisation control on the 10 pairs with lcm <= 2,000,000", None),
     ("N5b.3", "T32 rebuild (fault rule inferred): 1,501,500 single-lane faults over ten sisters, 549,120 locked caught and 952,380 unlocked missed (stated), 0 locked missed.", R1, "4,290 start values (stride 7, and [0, 4290) as control) x 35 faults x 10 sisters", "The sister list and fault rule are inferred; the stated totals are reproduced, which supports the reading but does not identify the original script."),
     ("N5b.4", "E-X4 rebuild from the written spec: every replay x + j*M(M+1) is refused through the SD-11 check, no authentic state is refused.", R5, "M = 36: all 1,332 x; M = 30,030: 20,000 LCG x (seed 20261230); 10 replay offsets each", "A fresh build from the specification; it says nothing about the original nnp_arrow_scale.py or its stated 16/16."),
     ("N5b.5", "The SD-11 limit: the four readings repeat after Sigma/gcd(M(M+1), Sigma) periods, and the next tower rung reading catches what SD-11 cannot.", R5, "same states as N5b.4, at j = per", None)]
crit = [{"id": i, "claim": c, "rids": r, "status": res[i], "window": w, "observed": obs[i], "note": n} for i, c, r, w, n in C]
conn = [{"rid": r, "edge": {"lanes": ["11", "13"]}, "basis": "COMPUTED", "test": "N5b.4", "result": "holds", "window": C[3][3]} for r in R5]
conn += [{"rid": r, "edge": {"lanes": ["2", "3", "5", "7", "11", "13"]}, "basis": "COMPUTED", "test": "N5b.3", "result": "holds", "window": C[2][3]} for r in R1]
dag = [{"id": "N5b-D1", "claim": "The original T32 script uses the same fault rule and sister list.", "test": "N5b.3", "inputs": "the original T32 script (not located)", "gate": "pass: same universe and counts; fail: a different universe", "status": "BLOCKED", "next": "look further in the owner's v9 battery record for the T32 script"},
       {"id": "N5b-D2", "claim": "nnp_arrow_scale.py (original) refuses the 16/16 replays it states.", "test": "N5b.4", "inputs": "nnp_arrow_scale.py", "gate": "pass: 16 of 16 refused by the original; fail: otherwise", "status": "BLOCKED", "next": "obtain the file"},
       {"id": "N5b-D3", "claim": "Binding the next tower rung (mod M(M+1)+1) into the E-X4 check closes the SD-11 repeat at 52,019,473 periods for 30,030/30,031.", "test": "N5b.5", "inputs": "this rebuild", "gate": "pass: next rung refuses all replays at j = per and none authentic", "status": "PASS", "next": "carry the rung reading into the contract-level replay check (a CRAM run through cram_preflight)"}]
fr = ["Both computations were run once before this prereg existed (by another session of this project, about 20:50 UTC); the prereg was written after and fixes the gates to those counts, with new mutants and controls added (disclosed in prereg.md).",
      "N5 itself is unchanged: N5.1c and N5.5b stay BLOCKED there; N5b records the rebuilds under a new id.",
      "The T05 lock check on the grid is a restatement of the lock predicate; the realisation control (lock-admitted = realised by an integer) on 10 pairs is what makes N5b.2 able to fail."]
r = {"tid": "N5b", "title": "Rebuilds of the two BLOCKED N5 items: T05 / T32 counts and the E-X4 replay check", "run_kind": "offline exact-integer batch",
     "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1); print("ok")
