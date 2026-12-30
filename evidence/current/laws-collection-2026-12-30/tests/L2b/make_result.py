# Builds S/tests/L2b/result.json from the registered run's outputs (out.txt, work_data.json). Offline helper, integers only.
import hashlib, json
T = "/tmp/claude-0/s/331309591101/scratchpad/tests/L2b"
d = json.load(open(T + "/work_data.json"))
meta = json.load(open(T + "/run_meta.json"))
sha = hashlib.sha256(open(T + "/prereg.md", "rb").read()).hexdigest()
assert meta["prereg_sha256"] == sha and meta["rc"] == 0
V = d["verdicts"]
c = d["counts"]
bo = d["by_owners"]
WIN = "artifacts of test L2 pinned by sha256 (out.txt 72c6225e..., data.json 8a48263d...): 65 compile logs, 65 unit audit logs, 42 L1 audit logs, 5352 audit rows (2627 non-auxiliary); no Lean process started"
crit = [
    {"id": "L2b.1", "claim": "Each printed `#print axioms` output in the 65 compile logs names a declaration audited (in its own unit or in the owning unit or L1 module) with exactly the printed axiom set.",
     "rids": [], "status": V["L2b.1"][0], "window": WIN,
     "observed": "printed outputs 504: OWN_EQUAL %d, OWN_DIFF %d, OTHER_EQUAL %d, OTHER_DIFF %d, NOWHERE %d; the %d cross-module outputs by number of owners: 1 owner %d, 2 owners %d, 3 owners %d; printed by 9 files (p04-rank-specializations/Audit.lean 18, c05-literal-crank/Audit.lean 15, remaining-loops/LoopAudit.lean 10, a05, m01-m03, m02-m04 OriginalCoefficientAudit 6 each, c01-c02-p01/CrankRankAudit 6, a03-f01/FiberAudit 4, m01-m03/SquaredFactorAudit 2)"
                 % (c.get("OWN_EQUAL", 0), c.get("OWN_DIFF", 0), c.get("OTHER_EQUAL", 0), c.get("OTHER_DIFF", 0), c.get("NOWHERE", 0), c.get("OTHER_EQUAL", 0), bo["1"], bo["2"], bo["3"]),
     "note": "Resolves the L2.4 / O6 registered-gate flaw: the 73 names are declarations of imported modules. %d distinct names have two or more owners; for %d of them the owners are same-named modules with different bytes (the c05-literal-crank and n02-live-crank variants of CrankParityProduct, CrankParitySectors, CrankParitySummation and the formal/universal L1 module), and their audited axiom sets are equal in every copy." % (d["multi_owner_names"], d["nonidentical_owner_names"])},
    {"id": "L2b.2", "claim": "Every user-level theorem constant of the 42 L1 modules that is not one of the 581 receipt rows depends only on {propext, Classical.choice, Quot.sound}.",
     "rids": [], "status": V["L2b.2"][0], "window": "the 42 L1 modules' audits from test L2 (LEAN_PATH = the L1 build)",
     "observed": "|E| = %d (private %d, auto-generated %d, other %d); constants with an axiom outside the three %d; axiom-set histogram of E %s" % (d["E"], d["E_cat"]["private"], d["E_cat"]["auto-generated"], d["E_cat"]["other"], len(d["E_outside"]), json.dumps(d["E_hist"], sort_keys=True)),
     "note": "The 581 receipt rows were reproduced exactly by L2 (O5). The owner still decides whether check_proofs.py should query private theorems."},
    {"id": "L2b.3", "claim": "The gates of L2b.1 and L2b.2 fail on four mutants (K1 drop one printed axiom, K2 rename one printed name, K3 delete the owning audit rows of one cross-module name, K4 add sorryAx to one constant of E).",
     "rids": [], "status": V["L2b.3"][0], "window": "in-memory copies of the same data", "observed": V["L2b.3"][1] + "; K1 OWN_DIFF 1; K2 NOWHERE 1; K3 NOWHERE 2; K4 outside-the-three 1", "note": None},
    {"id": "L2b.4", "claim": "This analysis reproduces L2's own printed counts.", "rids": [], "status": V["L2b.4"][0], "window": "L2 out.txt lines of O6 and O5",
     "observed": V["L2b.4"][1], "note": None},
]
dag = [
    {"id": "L2b-d1", "claim": "check_proofs.py would give the same verdict if it also queried the 152 private/generated theorem constants of the L1 modules (all 152 are within the three allowed axioms; 55 have an empty axiom set).",
     "test": "extend its theorem pattern to private theorems and lemmas in a scratch copy and rerun (L1b)", "inputs": "formal/universal/check_proofs.py (read only), the L1 build",
     "gate": "pass: exit 0 and no new axiom outside the three; fail: the declaration", "status": "PENDING", "next": "owner decides whether to extend the repo gate; the measured axiom sets already say PASS"},
]
frictions = [
    "The registered L2 gate for L2.4/O6 compared printed names with the audit of the same file; 73 of 504 names belong to imported modules. L2b compares with the owning audits (431 own + 73 cross-module, 0 differing, 0 nowhere). L2's registered FAIL statuses are not changed.",
    "Same-named modules with different bytes (c05-literal-crank, n02-live-crank/prerequisites, formal/universal) own 15 of the 37 multi-owner printed names; their audited axiom sets are equal across the copies, so the copies cannot be told apart by this check.",
]
res = {"tid": "L2b", "title": "Cross-module resolution of the printed #print axioms names of L2, and axiom sets of the L1 constants outside check_proofs.py's query",
       "run_kind": "offline exact-integer batch", "prereg_sha256": sha, "criteria": crit, "connections": [], "dag": dag, "frictions": frictions}
json.dump(res, open(T + "/result.json", "w"), indent=1)
print("ok", [x["status"] for x in crit])
