"""Builds tests/N9a/result.json from out.txt of the registered N9a run (SUMMARY lines quoted exactly)."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read()
summ = dict(re.findall(r"^NODE (N9a\.\d+) (.+)$", out, re.M))
R_A1 = ["U03-fifth-operator:0037", "docs-root-01:0023", "docs-root-01:0024", "U05-fifth2-offbyone:0048", "U06-briefing-cascade:0009"]
R_A2 = ["U03-fifth-operator:0038", "U03-fifth-operator:0042"]
R_ALL = R_A1 + R_A2 + ["U03-fifth-operator:0041", "core-laws-01:0040"]
C = [
 ("N9a.1", "The scan covers every tracked Python module plus AGENTS.md; all parse and tokenize; every unit has exactly one stated role; the annex lists every hit.", R_ALL, "all 535 tracked .py files + AGENTS.md at 4f1ea61"),
 ("N9a.2", "AGENTS.md, tools/check_instance_contract.py, tools/check_winding_engine.py and tools/check_sister_schedule.py have zero R1-R6 candidate hits (words in text and controls excepted).", R_ALL, "the four units at 4f1ea61"),
 ("N9a.3", "The scanner flags the 8 bad snippets and none of the 8 clean ones; 33 extended bad and 14 extended clean variants as expected; 8 scanner-mutants detected; 8 planted-in-AGENTS.md as expected.", R_ALL, "snippet tables of prereg section 4"),
 ("N9a.4", "The three lint recipes of the cram-spearhead skill (and two labelled extensions) agree between grep and an independent re-implementation, and every difference from the AST scan has a named reason.", R_ALL, "exported tree work/src (all tracked .py, .sh, .rs, .js, .cjs, .mjs, .c, .inc, .lean files and AGENTS.md)"),
 ("N9a.5", "Zero R1, R2, R3, R4, R5c and R6 candidate hits in CRAM runtime / harness files (scope A = KERNEL + CRAM_PATH roles).", R_ALL, "scope A units at 4f1ea61"),
 ("N9a.6", "Literal reading: zero R1-R6 code hits across all 536 units with no role excusal.", R_ALL, "all 536 units"),
 ("N9a.7", "The AST scanner agrees with its own token oracle on every unit, and with the repository's ast_hygiene.scan on float literals, true division and Name-restricted words.", R_ALL, "all 536 units and the 63 snippets"),
 ("N9a.8", "The N9a.5 outcome does not depend on the definition of 'Fraction function' (five definitions; inclusion narrow <= F1 <= S3' <= S5 and F1 <= S4 hit by hit).", R_A1, "every division hit of all units"),
 ("N9a.9", "Tracked shell scripts have no R5 word and no Fermat pattern on a code line, and the Python they embed has no R1-R6 candidate; shell controls S1-S8 behave as stated.", R_A2, "15 tracked .sh files and their heredoc Python bodies"),
 ("N9a.10", "Rust sources ('all source modules' includes the Rust crates) scan to zero.", R_ALL, "tracked .rs files at 4f1ea61"),
 ("N9a.11", "Each of the six rules R1-R6 has at least one implementing static gate script in the repository.", R_ALL, "all 536 units, by syntax tree"),
 ("N9a.12", "The open-nodes-2026-12-26 README lint numbers reproduce: ast_hygiene over the four trees gives 166 files, 385 / 456 / 24 and the stated per-tree and per-kind counts; every OUTSIDE block of the recorded log; the forbidden-word grep gives 48 lines in 34 files.", R_ALL, "the four trees under evidence/current at 4f1ea61, exported byte-exact"),
]
crit = []
for cid, claim, rids, win in C:
    st, obs = summ[cid].split(" | ", 1)
    note = None
    if cid == "N9a.2":
        note = "Predicted FAIL in the prereg. All 10 are in tools/check_sister_schedule.py (R3 2, R4 8, functions check_phase and check_roots); AGENTS.md, check_instance_contract.py and check_winding_engine.py have 0. Syntactic candidates: operand types not read (DAG D1)."
    if cid == "N9a.5":
        note = "Predicted FAIL in the prereg (as a consequence of N9a.2). 144 syntactic candidates in 29 scope-A units; 132 of them are R3/R4 divisions inside functions that also mention Fraction (operand types not read), R1 3 (gate_b.py 2, prerun_checks.py 1), R5c 2 (cram-research-cycle/remaining-loops/check_exact.py), R6 7 (cram-architecture-walkthrough 01_prime_powers/item1_checks.py 6; ramanujan-solo-checkoff verify_headlines.py 1, the bundle's Fermat call kept beside its replacement as the repository README states). The full file list is in out.txt under N9a.5."
    if cid == "N9a.11":
        note = "Predicted FAIL in the prereg: no repository gate tests complex literals (R2) or ast.FloorDiv (R4); R1 has 6 implementers, R3 14, R5 1, R6 10."
    if cid == "N9a.6":
        note = "Literal reading recorded: most code hits are in role-allowed files (baseline, analytic, display, negative-control) or outside CRAM paths; per-role counts are in out.txt."
    crit.append({"id": cid, "claim": claim, "rids": rids, "status": st.strip(), "window": win, "observed": obs.strip(), "note": note})
conn = []
for cid, fam, res in (("N9a.5", "axiom:A1", "fails at scope A: R1 3, R3 34, R4 98 syntactic candidates (operand types not read)"),
                      ("N9a.5", "axiom:A2", "fails at scope A: R5c 2, R6 7 syntactic candidates"),
                      ("N9a.3", "axiom:A1", "holds"), ("N9a.3", "axiom:A2", "holds"),
                      ("N9a.11", "axiom:A1", "fails at R2 and R4: no implementer"), ("N9a.11", "axiom:A2", "holds (R5 1 implementer, R6 10)")):
    for r in (R_A1 if fam == "axiom:A1" else R_A2):
        conn.append({"rid": r, "edge": {"family": fam}, "basis": "COMPUTED", "test": cid, "result": res, "window": "4f1ea61"})
dag = [
 {"id": "N9a-D1", "claim": "The R3 and R4 candidates divide exact Fractions or integers (not floats).", "test": "typed or instrumented replay of each candidate site", "inputs": "work/hits_all.tsv, the scratch clone", "gate": "pass: every operand at every candidate site is int or Fraction at run time; fail: a float operand (print the site)", "status": "PENDING", "next": "instrumented replay in S/replay/repo of the 29 scope-A files"},
 {"id": "N9a-D2", "claim": "The ledger T01..T49 and the 'AST zero-float gate' id map onto this test.", "test": "N9a (all)", "inputs": "CRAM_Developer_Architect_Guide_v9_1.md", "gate": "pass: the ledger's gate counts equal those printed here; fail: otherwise", "status": "BLOCKED", "next": "owner exports the ledger"},
 {"id": "N9a-D3", "claim": "JS-family files (125) obey A1/A2 by syntax tree, not only by regex.", "test": "AST scan with a JS parser", "inputs": "the 3 .js, 120 .cjs, 2 .mjs files", "gate": "pass: 0 float/Math hits on CRAM paths; fail: any", "status": "PENDING", "next": "a JS parser is not in this environment"},
 {"id": "N9a-D4", "claim": "Every code-layer 'epoch' hit names a date or time-scale argument, not a stored counter.", "test": "read each R5c hit by hand", "inputs": "work/hits_all.tsv rows with rule R5c", "gate": "pass: no stored counter; fail: a stored epoch or rollover counter", "status": "PENDING", "next": "read the 5 R5c code hits (2 in scope A)"},
 {"id": "N9a-D5", "claim": "Adding R2 and R4 (and Fraction-function scoping) to the repository's ast_hygiene closes the gate gap of N9a.11.", "test": "patched ast_hygiene in a scratch copy, rerun", "inputs": "ast_hygiene.py at 4f1ea61", "gate": "pass: the patched tool reports the same R2/R4 counts as this scanner; fail: otherwise", "status": "PENDING", "next": "the owner's decision"},
 {"id": "N9a-D6", "claim": "The Rust crates the doc names scan to zero.", "test": "N9a.10 on the sibling repository", "inputs": "NINE65_v7 checkout", "gate": "pass: 0 code-line matches; fail: any", "status": "BLOCKED", "next": "a checkout of the sibling repository"},
 {"id": "N9a-D7", "claim": "Python embedded in Markdown or JSON obeys the rules.", "test": "extract fenced Python from .md/.json and scan", "inputs": "tracked .md and .json files", "gate": "pass: 0 candidates on CRAM paths; fail: any", "status": "PENDING", "next": "write the extractor"},
]
fr = [
 "The ledger T01..T49 (and the 'AST zero-float gate' id) cited by the doc is not in the repository; the statement itself was tested.",
 "run.py was completed by a later session after the original session stopped mid-file (it ended inside node_8; node_4, node_7, node_9 to node_12, the annex and main were added from the registered prereg; nothing above node_8 was changed; the file as left is kept in _pilot/run_py_as_left_by_first_session.py). A first runner call on the incomplete file wrote an empty out.txt (rc 0, 71 ms); this run replaced it.",
 "One development run of the completed file found the shell control S3 marked WRONG because the code compared the count of W matches (epoch=$((epoch+1)) has 2) where the prereg states only 'flagged'; the comparison was changed to flagged / not flagged before the registered run.",
 "The source document 5th_operator_dec_30 is not in this container; its Phase 9 item 4 statement is taken from the registered prereg's quotation.",
 "The open-nodes README's lint numbers reproduce exactly at 4f1ea61 (N9a.12), so the repository's own gate and this scan agree where they overlap (N9a.7); the gap is that the repository's gate flags '/' anywhere and has no R2 or R4 rule.",
]
r = {"tid": "N9a", "title": "Phase 9.4: static AST and repository hygiene gates", "run_kind": "offline exact-integer batch",
     "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
with open(os.path.join(os.path.dirname(os.path.dirname(D)), "connections", "N9a.jsonl"), "w") as f:
    for c in conn:
        f.write(json.dumps(dict(c, tid="N9a")) + "\n")
print(len(crit), "criteria", len(conn), "connections")
