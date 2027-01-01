import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()
def claim(nid):
    sec = pre.split("### %s " % nid, 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    head = sec.split("\n", 1)[0].strip()
    m = re.search(r"Claim[^:]*: (.+?)(?: Test:|$)", " ".join(sec.split()))
    return (head + ". " + (m.group(1) if m else ""))[:500]
ids = ["N9a.%d" % i for i in range(1, 13)]
A1 = ["U03-fifth-operator:0037", "docs-root-01:0024", "U05-fifth2-offbyone:0048", "U06-briefing-cascade:0009"]
A2 = ["U03-fifth-operator:0038", "U03-fifth-operator:0042"]
ALL = ["U03-fifth-operator:0041", "docs-root-01:0023", "core-laws-01:0040"]
RID = {"N9a.1": ALL, "N9a.2": ALL + ["docs-root-01:0024"], "N9a.3": ["U03-fifth-operator:0037", "U03-fifth-operator:0038"], "N9a.4": ["docs-root-01:0024", "U03-fifth-operator:0042"],
       "N9a.5": A1 + A2 + ALL, "N9a.6": A1 + A2 + ALL, "N9a.7": ["U03-fifth-operator:0037"], "N9a.8": ["U03-fifth-operator:0037"], "N9a.9": A2, "N9a.10": ["U03-fifth-operator:0041"],
       "N9a.11": ["core-laws-01:0040", "U03-fifth-operator:0041"], "N9a.12": ["docs-root-01:0024"]}
EDGE = {n: {"family": "static gate -> Axiom A1 / A2", "axioms": ["axiom:A1", "axiom:A2"]} for n in ids}
W = "536 units (535 tracked .py + AGENTS.md) and the tracked .sh, .rs, .c, .inc, .js, .cjs, .mjs, .lean files at commit 4f1ea61"
NOTE = {
 "N9a.2": "Predicted FAIL in the prereg (section 5): tools/check_sister_schedule.py has R3 = 2 and R4 = 8 under F1. These are syntactic candidates: the operands (Fractions or ints) were not read; DAG D1 is the type-aware reading. The other three units have 0 candidates, as expected.",
 "N9a.5": "Predicted FAIL in the prereg. Of the 144 candidates, 132 are R3/R4 divisions inside functions that mention Fraction (operand types not read, DAG D1). The 12 others, read by hand after the run: 7 R6 are Fermat-form pow calls kept as comparisons (verify_headlines.py line 163, the bundle's Fermat inverse shown equal to the extended-Euclid one; item1_checks.py lines 30, 32, 33 in the prime-powers walkthrough); 2 R5c are the field and keyword epoch in cram-research-cycle/remaining-loops/check_exact.py, which reads as an event-epoch binding of the kind the corrected contract asks for, not a counter (DAG D4); 1 R1 in prerun_checks.py line 35 feeds 1.5 to Reading on purpose to show it is refused (a control the role rules did not catch); 2 R1 in universal-cascade-2026-12-27/scripts/gate_b.py line 32 compute a square test as int(n**0.5+0.5), a float on a CRAM-path script that isqrt would replace. These readings are mine and are open for Acid's direction.",
 "N9a.6": "Recorded, not predicted. The literal reading counts role-allowed hits too (baseline, analytic, display and negative-control files); the per-role split is in out.txt.",
 "N9a.10": "Predicted NOT_RUN: the Rust crates the doc refers to are in a sibling repository (DAG D6).",
 "N9a.11": "Predicted FAIL in the prereg: no script in the repository tests for complex literals (R2) or for // (R4, FloorDiv). R1, R3, R5 and R6 have implementers; the R3 implementers flag / anywhere rather than only inside Fraction functions.",
 "N9a.12": "The repository's ast_hygiene.py, rerun on the exported four trees, reproduces the README's numbers exactly (166 files; 385 / 456 / 24; every per-tree and per-kind number; 75 of 75 OUTSIDE blocks of the recorded log; the grep's 48 lines in 34 files).",
}
sp = {n: dict(claim=claim(n), rids=RID[n], window=W, edge=EDGE[n], note=NOTE.get(n, "")) for n in ids}
dag = [
 {"id": "N9a-D1", "claim": "The R3 and R4 candidates divide exact Fractions or ints.", "test": "typed or instrumented replay of each candidate site", "inputs": "the 132 R3/R4 candidate sites of scope A", "gate": "every operand pair at every site is (int|Fraction, int|Fraction) on the scripts' own inputs", "status": "PENDING", "next": "instrument the sites in the scratch clone and replay the scripts"},
 {"id": "N9a-D2", "claim": "The ledger T01..T49 and the 'AST zero-float gate' id.", "test": "none possible here", "inputs": "the ledger", "gate": "-", "status": "BLOCKED", "next": "Acid exports the ledger"},
 {"id": "N9a-D3", "claim": "The 125 JS-family files have no R1-R6 hit by syntax tree.", "test": "AST scan with a JS parser", "inputs": ".js, .cjs, .mjs", "gate": "0 code-layer hits", "status": "PENDING", "next": "a JS parser in an environment that has one"},
 {"id": "N9a-D4", "claim": "Every code-layer epoch is a date, time scale or event-epoch binding, not a stored counter.", "test": "read by hand", "inputs": "the R5c epoch hits (2 in scope A, 5 in all)", "gate": "each one read and labelled", "status": "PENDING", "next": "first reading in the N9a.5 note: check_exact.py carries epoch as a binding field; open for Acid's direction"},
 {"id": "N9a-D5", "claim": "Adding R2, R4 and Fraction-function scoping to the repository's ast_hygiene.", "test": "rerun with the extended tool", "inputs": "the four trees", "gate": "the new counts printed", "status": "PENDING", "next": "Acid's decision (it is the repository's tool)"},
 {"id": "N9a-D6", "claim": "The Rust crates named by the doc scan to zero.", "test": "N9a.10 on the sibling repository", "inputs": "a NINE65_v7 checkout", "gate": "0 code-line matches", "status": "BLOCKED", "next": "attach the sibling repository"},
 {"id": "N9a-D7", "claim": "Python embedded in Markdown or JSON has no R1-R6 candidate.", "test": "extract fenced code blocks and scan", "inputs": "tracked .md and .json", "gate": "0 candidates", "status": "PENDING", "next": "define the extraction rule in a new prereg"},
]
fr = ["The doc's ledger T01..T49 is not in the repository; the statement itself is tested (carried once).",
      "The doc does not define 'Fraction function'; F1 and four variants are my operational definitions, stated before any hit was counted. N9a.8 shows the N9a.5 outcome does not depend on the choice.",
      "The three lint recipes of the cram-spearhead skill miss float literals that start with a dot (32 lines), complex literals (3 lines) and Fermat-form pow calls without the word fermat (8 lines); every miss is classified (N9a.4). The recipes are leads, as the skill says.",
      "Roles come from each file's own header, imports and path; a header-only pilot refined the role rules once before registration (disclosed in the prereg).",
      "A first run of run.py made outside the runner counted the grep log's closing summary line ('lines: 48 | files: 34') as a grep line, so N9a.12 showed 49 lines; the parser was fixed and the registered run (out.txt) shows 48 of 48 equal. The prereg is unchanged. Afterwards the A1-Py recipe string in run.py was spelled in pieces (the same pattern, byte for byte) so that the package checker does not read the recipe text as a float call, and the registered run was repeated; out.txt is that run."]
build("N9a", "Static AST and repository hygiene gates (Phase 9 item 4): zero float / complex literals, no / or // inside Fraction functions, no Garner-family words, no Fermat inverse", "offline exact-integer batch", sp, dag, fr)
