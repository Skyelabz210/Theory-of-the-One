import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()
def claim(nid):
    m = re.search(r"^### %s \(([^)]*)\): (.+)$" % re.escape(nid), pre, re.M)
    return ("%s [%s]" % (m.group(2).strip(), m.group(1))) if m else nid
ids = ["N8.1a", "N8.1b", "N8.1c", "N8.1d", "N8.2a", "N8.2b", "N8.2c", "N8.2d", "N8.3a", "N8.3b",
       "N8.4a", "N8.4b", "N8.4c", "N8.4d", "N8.4e", "N8.4f", "N8.4g", "N8.4h", "N8.4i", "N8.5a", "N8.5b", "N8.5c"]
RID = {"1": ["U05-fifth2-offbyone:0178", "U05-fifth2-offbyone:0179"],
       "2": ["U05-fifth2-offbyone:0183", "U05-fifth2-offbyone:0037", "docs-root-01:0359", "docs-root-01:0358", "docs-root-01:0175"],
       "3": ["U05-fifth2-offbyone:0103", "U05-fifth2-offbyone:0107", "U05-fifth2-offbyone:0108"],
       "4": ["U05-fifth2-offbyone:0029", "U06-briefing-cascade:0066", "U06-briefing-cascade:0020", "U04-prime-family:0043", "U04-prime-family:0044"],
       "5": ["U05-fifth2-offbyone:0029", "U06-briefing-cascade:0020"]}
EDGE = {"1": {"family": "signed boundary read of the star pair"}, "2": {"family": "order-34 boundary triple (q17, phase34, phase10)"},
        "3": {"family": "rung tower A_t = P_t + 1"}, "4": {"lanes": ["17", "19"], "family": "B8 extension-lane fault code"},
        "5": {"lanes": ["17", "19", "23"], "family": "B8 extension-lane fault code"}}
WIN = {"1": "signed windows [-2MA, 2MA) for M in {6, 36, 210}; |X| <= 10^12 through the contract at M = 30,030",
       "2": "one full signed period of 510,510 per configuration; far sources up to rung 5", "3": "rungs t = 0..4, both formulations on their own windows",
       "4": "every single-fault word of B8 over [0, 30,030) (2,072,070 words) and the double-fault classes", "5": "the 16-bit domain [0, 65,536)"}
NOTE = {"N8.1b": "The literal whole-window reading is DAG node N8.D1 (recorded: exact on 90,864 of 363,456, by pigeonhole).",
        "N8.5b": "Gate b5 records that the worst-case 7-lane product is 510,510 for B8 and for B8 u {23}; the literal word 'raise' is DAG node N8.D3."}
sp = {n: dict(claim=claim(n), rids=RID[n[3]], window=WIN[n[3]], edge=EDGE[n[3]], note=NOTE.get(n, "")) for n in ids}
dag = [
 {"id": "N8.D1", "claim": "The boundary read recovers X exactly on the whole window [-2MA, 2MA).", "test": "N8.1b", "inputs": "M in {6, 36, 210}", "gate": "pass: recovered = 4MA; fail: fewer, count printed",
  "status": "FAIL", "next": "observed exact on 90,864 of 363,456 (one quarter, as a two-reading pair must give); the lift (N8.1d, N8.3) is the reading that covers the window and passes"},
 {"id": "N8.D2", "claim": "The ledger counts T01 400,052 and T03b 24,048.", "test": "none possible here", "inputs": "the ledger CRAM_Developer_Architect_Guide_v9_1.md", "gate": "-",
  "status": "BLOCKED", "next": "Acid supplies the ledger or defines the samples"},
 {"id": "N8.D3", "claim": "Lane 23 raises the worst-case 7-lane product to 510,510.", "test": "N8.5b b5", "inputs": "B8, B8 u {23}", "gate": "pass: before < 510,510 = after",
  "status": "FAIL", "next": "observed before = after = 510,510 (predicted in the prereg); the n-2 subset reading (6-lane min 30,030 <= 65,535 for B8, 7-lane min 510,510 > 65,535 for B8 u {23}) holds in N8.5b b4; open for Acid's direction on which reading was meant"},
 {"id": "N8.D4", "claim": "A contract-native 4-block healer (blocks as sisters 38, 51, 65, 77 with transduction).", "test": "to be written", "inputs": "C_blocks (preflight passes in N8.4c c6)", "gate": "same counts as H2",
  "status": "PENDING", "next": "build the healer on the contract configuration C_blocks"},
 {"id": "N8.D5", "claim": "Replay of tools/verify_order34_native.sh and check_order34_native.py.", "test": "replay", "inputs": "Lean + Mathlib + Arb", "gate": "scripts exit 0",
  "status": "BLOCKED", "next": "run where Lean, Mathlib and an Arb replay are available"},
]
F = re.search(r"## 3\. Frictions declared in advance[^\n]*\n\n(.+?)\n\n## 4", pre, re.S).group(1)
fr = [x.strip() for x in re.split(r"(?=\bF[0-9] )", F) if x.strip()]
build("N8", "Phase 8: signed boundary reads, the order-34 boundary triple, rung-wrap edges, and the B8 single- and double-fault counts", "CRAM run", sp, dag, fr)
