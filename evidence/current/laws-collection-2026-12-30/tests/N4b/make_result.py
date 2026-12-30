# Formatting helper (offline exact-integer, not a test): builds result.json for N4b from the NODE lines of out.txt (observed copied verbatim)
# plus the claims, windows, notes, connections, DAG nodes and frictions written by me after reading out.txt in full.
import hashlib
import json
import re

D = "/tmp/claude-0/s/331309591101/scratchpad/tests/N4b"
S = "/tmp/claude-0/s/331309591101/scratchpad"
out = open(D + "/out.txt", encoding="utf-8").read()
nodes = {}
for line in out.splitlines():
    m = re.match(r"^NODE (\S+) (PASS|FAIL) \| (.*)$", line)
    if m:
        nodes[m.group(1)] = (m.group(2), m.group(3))

WIN = ("fresh windows: XA 1500 (integer LCG seed 424242, x in [-900000000, 900000000]), XB 124 deep (+-10^n and +-(10^n + r_n), n = 9..2280, rungs 1-8), "
       "XC 90 lift edges of rungs 3, 4, 5: 1714 distinct states, 719 unlifted and 995 lifted (rung 1: 793, 2: 16, 3: 28, 4: 46, 5: 46, 6: 34, 7: 16, 8: 16); MAIN configuration")
L = []


def crit(cid, claim, rids, window, note):
    st, obs = nodes[cid]
    L.append({"id": cid, "claim": claim, "rids": rids, "status": st, "window": window, "observed": obs, "note": note})


crit("N4b.0a", "Preflight on MAIN prints the setup and passes the four controls T05, T08b, O8, T03f before any data (fail-closed)", ["docs-root-01:0042"],
     "MAIN: sisters (260, 365, 584, 819, 242, 1332, 23, 37), extension (17, 19)", "Holds: the four controls passed (T03f 12678/12678) before any data. Next: none.")
crit("N4b.0b", "Every authentic state of XA, XB, XC is admitted by State.ingest and boundary_X() reads it back", [], WIN,
     "Holds: 1714 admitted, 0 refused, 0 readback mismatches, up to rung 8 (|x| near 10^2280). Not observed: rungs above 8. Next: none.")
crit("N4b.0c", "Fidelity: my gate-switch replica with every gate on equals State.admit (verdict and text) on every single-tray mutant; oracle finds no false admit or false reject", [], WIN,
     "Holds: 0 disagreements on 47106 mutants, 0 false admits, 0 false rejects.")
crit("N4b.0d", "Each of the rungs 1..8 holds at least 4 states of XB (predicted 12, 16, 16, 16, 16, 16, 16, 16 from integer arithmetic)", [], "XB, 124 states",
     "Holds: counts equal the prediction exactly; the lift-law check (contract star[0].mod equals P_t) holds at all 995 lifted states (printed).")
crit("N4b.1", "Corrected V1: with the T05 gates A (view locks), B (pairwise locks), C (lifted lock) off and T03f on, every single-tray +-1 mutant is refused by T03f except 30031 at lifted states, which is admitted; admitted = 2 n_lifted",
     ["U03-fifth-operator:0116", "U03-fifth-operator:0117", "docs-root-01:0067"], WIN,
     "Holds: 1990 = 2 x 995 admitted of 47106, the admitted set is exactly adj:30031 at lifted states (1990/1990), 0 admitted at unlifted states, 45116 refusals all T03f. This replaces the registered V1 of N4.1g (N4 out.txt: 468 admitted of 137052). "
     "Not observed: rungs above 8, shifts other than +-1. Next: none.")
crit("N4b.2", "Single-gate map: for each gate G among A, B, C, F (defect), the mutants refused by G alone equal the model computed from the moduli (vis_A, vis_B, vis_C, vis_F), and the mutants admitted when only G is off (sole guards) equal the predicted class lists",
     ["U03-fifth-operator:0116", "U03-fifth-operator:0117", "docs-root-01:0067", "core-laws-01:0065"], WIN,
     "Holds: 0 disagreements for all four gates over 47106 mutants each. Sole guards: T03f alone guards 23, 17, 30029 (all states), 30031 (unlifted), 19 and star2 (all lifted states except rungs 4 and 8, where the pairwise lock also refuses), star1 (lifted); "
     "the T05 lifted-shell lock alone guards 30031 at lifted states; gates A and B alone guard nothing; none of the six overlapping sisters is sole-guarded. "
     "Recorded: T03f is a single guard for several readings; no change to the basis is implied. Next: none.")
crit("N4b.3", "First refusing gate and its exact text are predicted from the moduli and the shift alone for every single-tray mutant; the only (rung, view) coincidences for rungs 1..8 are (4, 19) and (8, 19) (19 divides P_4 - 1 and P_8 - 1)",
     ["U03-fifth-operator:0116", "U03-fifth-operator:0117", "docs-root-01:0067"], WIN,
     "Holds: 47106/47106 texts equal. ext:19 and star[2] labels are T05 (pairwise lock) at the 46 rung-4 and 16 rung-8 states (92 + 32 mutants each) and T03f at every other rung. For adj, star[0] and star[1] at the T03f branch only the prefix is predicted (the view named depends on kappa wraps): recorded, not predicted. Next: none.")
crit("N4b.4", "Sole guards beyond value shifts: tag-only mutants (authentic value, foreign tag) are refused by O8 and admitted when only O8 is off; an S6 lane shifted by +-1 is refused by the lanes-vs-shell gate and admitted when only that gate is off",
     ["docs-root-01:0061", "docs-root-01:0083", "docs-root-01:0082"], "XA, 1500 states", "Holds: 20343/20343 and 18000/18000. So O8 is the only guard of provenance and the lanes-vs-shell gate the only guard of an S6 lane reading.")
crit("N4b.5", "Power of the comparison: three deliberately wrong versions of my model (no lifted lock; 30031 seen by T03f at lifted states, the N4.1g assumption; view list without star[2]) disagree with the contract", [], WIN,
     "Holds: W1 3980 (adj and star0 at lifted states), W2 1990 = 2 n_lifted (this is the N4.1g error, reproduced), W3 248 of 248. The equalities in N4b.2 and N4b.3 can fail.")

conn = []


def cn(rid, lanes, basis, test, result, window):
    conn.append({"tid": "N4b", "rid": rid, "edge": {"lanes": lanes}, "basis": basis, "test": test, "result": result, "window": window})


cn("U03-fifth-operator:0117", ["M"], "COMPUTED", "N4b.2",
   "holds: T03f is the only guard of 23, 17, 30029 (1438/1438 unlifted, 1866/1866 + 124/124 lifted), 30031 (1438/1438 unlifted), star1 and star2 (lifted) and 19 (all but rungs 4 and 8): admitted when only T03f is off", "XA, XB, XC (1714 states)")
cn("U03-fifth-operator:0116", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4b.2",
   "holds: none of the six overlapping sisters (260, 365, 584, 819, 242, 1332) is sole-guarded by one gate; gates A and B alone guard nothing (0 admitted when either is off)", "XA, XB, XC (1714 states)")
cn("docs-root-01:0067", ["M"], "COMPUTED", "N4b.1",
   "holds: at lifted states the defect check's views exclude 30031; with the T05 gates off 1990 = 2 n_lifted of 47106 mutants are admitted, all 30031 at lifted states (guarded only by the T05 lifted-shell lock)", "XA, XB, XC (1714 states, 995 lifted)")
cn("docs-root-01:0061", ["1"], "MENTIONED", "N4b.4",
   "holds for the module's tag gate: tag-only mutants refused 20343/20343 with exactly the O8 text and admitted 20343/20343 when only that gate is off; the identification of Lane 1 with the tag is the module's reading, untested here", "XA, 1500 states")
cn("docs-root-01:0083", ["M"], "COMPUTED", "N4b.4", "holds: provenance is guarded by the binding gate alone (20343/20343 admitted with it off)", "XA, 1500 states")
cn("docs-root-01:0082", ["2", "3", "5", "7", "11", "13"], "COMPUTED", "N4b.4", "holds: an S6 lane read alone is guarded only by the lanes-vs-shell gate (18000/18000 admitted with it off)", "XA, 1500 states")

DAG = [
    {"id": "N4b.D1", "claim": "Corrected V1: with the T05 gates off T03f refuses every single-tray +-1 mutant except 30031 at lifted states", "test": "N4b.1", "inputs": "fresh windows XA, XB, XC; replica with gates A, B, C off",
     "gate": "pass: admitted = 2 n_lifted and the admitted set = adj:30031 lifted; fail: any other admitted class", "status": "PASS", "next": "closes N4.D1a of N4"},
    {"id": "N4b.D2", "claim": "Sole-guard table of the corrected contract (which gate alone refuses which reading)", "test": "N4b.2", "inputs": "alone_G and without_G replicas for G in A, B, C, F against the gcd model",
     "gate": "pass: 0 disagreements and the predicted class lists; fail: any cell differs", "status": "PASS", "next": "hand the table to the owner; T03f is a single guard for several readings"},
    {"id": "N4b.D3", "claim": "The pairwise lock refuses ext:19 and star[2] exactly at the rungs where 19 divides P_t - 1 (t = 4, 8)", "test": "N4b.3", "inputs": "P_t mod 19 = 10, 15, 12, 4, 1, 2, 6, 4, 1; XB rungs 1-8",
     "gate": "pass: T05 labels exactly at rungs 4 and 8; fail: any other label", "status": "PASS", "next": "closes N4.D8 of N4"},
    {"id": "N4b.D4", "claim": "The 100% catch holds beyond the windows (all 901830930 first-rung states, all rungs)", "test": "N4b.1, N4b.3", "inputs": "1714 fresh states, rungs 0-8",
     "gate": "pass: algebraic argument or exhaustive sharded run with no admitted mutant; fail: any admitted mutant", "status": "PENDING", "next": "same as N4.D3: algebraic proof for the anchor shifts, then a sharded exhaustive run under a new id"},
]
FR = [
    "N4b was written after reading N4's out.txt: its predictions are not blind with respect to N4's windows (stated in its prereg); what is blind is the fresh windows, the per-gate replicas and the exact cell-by-cell model comparison.",
    "The registered N4.1g failure came from my prediction (V1: all refusals by T03f), not from a contract defect: the full contract refuses the same 468 mutants through the T05 lifted-shell lock.",
    "For adj, star[0] and star[1] at the T03f branch the view named in the message depends on kappa wraps and is not predicted from the moduli: only the label is.",
]
R = {"tid": "N4b", "title": "Corrected V1 and the single-gate guard map (follow-up of N4.1g)", "run_kind": "CRAM run",
     "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": L, "connections": conn, "dag": DAG, "frictions": FR}
json.dump(R, open(D + "/result.json", "w"), indent=1)
with open(S + "/connections/N4b.jsonl", "w") as f:
    for c in conn:
        f.write(json.dumps(c) + "\n")
print("criteria", len(L), "pass", sum(1 for c in L if c["status"] == "PASS"), "fail", sum(1 for c in L if c["status"] == "FAIL"), "connections", len(conn), "dag", len(DAG))
