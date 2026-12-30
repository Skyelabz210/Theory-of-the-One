# Builds S/tests/L2/result.json and S/connections/L2.jsonl from the registered run's own outputs (work/data.json, out.txt).
# Offline helper (not the registered run): integers only, no floats, no random module.
import hashlib, json, re
from collections import Counter

S = "/tmp/claude-0/s/331309591101/scratchpad"
T = S + "/tests/L2"
d = json.load(open(T + "/work/data.json"))
out = open(T + "/out.txt", encoding="utf-8").read()
sha = hashlib.sha256(open(T + "/prereg.md", "rb").read()).hexdigest()
meta = json.load(open(T + "/run_meta.json"))
assert meta["prereg_sha256"] == sha and meta["rc"] in (0, 1)


def line(prefix):
    m = [l for l in out.split("\n") if l.startswith(prefix)]
    assert m, prefix
    return m[0]


def num(pattern):
    m = re.search(pattern, out)
    assert m, pattern
    return m.group(1)


V = {k: v for k, v in d["verdicts"].items()}
rows = {r["file"]: r for r in d["rows"]}
ec, ew = d["edge_classes"], d["edge_where"]
tA, tC = d["scan_totals_A"], d["scan_totals_C"]
o5, o6 = d["o5"], d["o6"]
hist = d["axset_hist"]
at = d["audit_totals"]
tm = d["timing_ms"]
sa, sb = d["static_A"], d["static_B"]
cn = d["totals_A"]
FL = d["flag_rows"]
nflag = len(FL)

n_rows = len(d["rows"])
n_axrows = int(num(r"lean_axioms\.tsv \((\d+) declaration rows\)"))
n_print = o6["total"]
n_miss = o6["missing"]
ctl = d["controls"]
inst = d["instrument"]
assert V["L2.1"][0] == "PASS" and V["L2.2"][0] == "PASS" and V["L2.5"][0] == "PASS" and V["L2.6"][0] == "PASS"
assert V["L2.3"][0] == "FAIL" and V["L2.4"][0] == "FAIL" and V["L2.7"][0] == "FAIL" and V["L2.8"][0] == "FAIL" and V["L2.9"][0] == "FAIL"

criteria = []


def crit(i, claim, status, window, observed, note=None):
    criteria.append({"id": "L2.%d" % i, "claim": claim, "rids": [], "status": status, "window": window, "observed": observed, "note": note})


WIN = "251 tracked .lean files of /home/user/Theory-of-the-One @ 4f1ea6198712233ea602472cf4925887bbb9adc7; scope A = 92 files (251 - 42 L1 modules - 117 adapters/**); Lean 4.27.0-rc1 (commit 2fcce7258eeb6e324366bc25f9058293b04b7547), -j1, 300 s limit, at most 2 processes, no Mathlib"

crit(1, "Every import edge of the 92 scope-A files falls in exactly one class (core / project with where-kind / external / unresolved); the parsed import lists equal Lean's own (`lean --deps`) for all 251 tracked files; MockCompletion, ShadowConvergence, FOREvenRoot and Order34Source are tracked files of adapters/MockThetaAnalytic (none unresolved).",
     "PASS", WIN,
     "parse-vs-lean-deps mismatches 0 of 251 files; scope-A import edges 231 = core %d + external %d + project %d + unresolved %d; project edges by where-kind %s; unresolved import edges over all 251 files 0; MockCompletion, ShadowConvergence, FOREvenRoot, Order34Source each resolve to adapters/MockThetaAnalytic (imported by 4, 1, 3, 2 scope-A files), so they are project edges into Mathlib-dependent files, not unresolved"
     % (ec.get("core", 0), ec.get("external", 0), ec.get("project", 0), ec.get("unresolved", 0), json.dumps(ew, sort_keys=True)),
     "6 project edges have a non-identical same-named alternative (c05-literal-crank vs n02-live-crank/prerequisites vs formal/universal CrankParity*); resolution used the registered nearest-first order; no closure conflict arose (O7).")

crit(2, "Every compile-eligible scope-A file compiles (exit 0, zero error lines, <= 300 s) under Lean 4.27.0-rc1 -j1.",
     "PASS", WIN,
     "eligible %d: COMPILED_PASS %d, COMPILED_FAIL 0, NOT_ATTEMPTED 0 (scope A); the 3 compile-eligible adapters files (extension) also COMPILED_PASS; all 65 units exit 0 with 0 error lines, 0 warnings and 0 `declaration uses sorry`; slowest UniversalCascade.lean 15476 ms; compile phase wall ms %d; whole run ms %d"
     % (sa["eligible"], cn["compiled pass"], tm["compile_wall"], meta["ms"]),
     "62 of 92 scope-A files are compile-eligible; the other 30 are BLOCKED(external import Mathlib...) and are counted in L2.5, not here.")

gate_line = "formal/universal/QuantumRadialSmoke.lean:76"
crit(3, "After comment stripping, the 92 scope-A files contain zero sorry, admit, unsafe and zero axiom/constant/opaque declarations (the six tokens check_proofs.py rejects), under both the repo's stripper (A) and a string-literal-aware stripper (C).",
     "FAIL", "92 scope-A files; comment-stripped text; word-boundary counts plus the repo's line-start declaration regex; strippers A (the repo's own without_comments, exec'd from its source) and C (string-aware)",
     "stripper A: 1 hit, %s `expect s!\"overlapping anchors admit order {L}\"` (the English word admit inside a string literal); stripper C: 0 hits; sorry 0, unsafe 0, axiom 0, constant 0, opaque 0, axiom/constant/opaque declarations 0 under A and C; recorded: native_decide %d (all in universal-cascade-2026-12-27/lean/UniversalCascade.lean, lines 142-153 and 156-157), decide %d, partial %d, implemented_by %d, ofReduceBool %d"
     % (gate_line, tA["native_decide"], tA["decide"], tA["partial"], tA["implemented_by"], tA["ofReduceBool"]),
     "Gate failed as registered (A counts 1). The hit is a false positive of a word-level rule on a string literal: the file COMPILED_PASS with 0 warnings, string-aware C counts 0, and the line contains no tactic or declaration. Not a sorry/admit use. Prediction P3 part (a) did not hold. See DAG L2-d7.")

crit(4, "Every one of the 92 scope-A files has exactly one valid status; both TSV tables are written; every theorem name printed by a file's own `#print axioms` appears in that file's audit with the same axiom set.",
     "FAIL", "92 scope-A rows; S/tests/L2/lean_sweep_table.tsv (%d rows incl. adapters) and lean_axioms.tsv (%d declaration rows); %d `#print axioms` outputs in the 65 compile logs" % (n_rows, n_axrows, n_print),
     "92 valid status rows (invalid 0), both tables written; `#print axioms` outputs %d: found in the same file's audit with equal axiom set %d, differing axiom set 0, not in that file's own audit %d -> registered gate (0 missing) FAILS; compiled scope-A totals: extracted declarations 1030, #print axioms outputs 501, olean user-level theorems 779; files where extracted theorem names and olean theorem names differ 15 (olean-only generated constants such as sizeOf_spec, inj, injEq, congr_simp, ctorIdx; none extracted-only)"
     % (n_print, n_print - n_miss, n_miss),
     "The %d names are declared in imported modules and printed by audit-style files (p04-rank-specializations/Audit.lean 18, c05-literal-crank/Audit.lean 15, remaining-loops/LoopAudit.lean 10, a05/OriginalCoefficientAudit 6, c01-c02-p01/CrankRankAudit 6, m01-m03/OriginalCoefficientAudit 6, m02-m04/OriginalCoefficientAudit 6, a03-f01/FiberAudit 4, m01-m03/SquaredFactorAudit 2); my audit walks only the unit's own module, and the registered gate said 'that file'. This is a flaw in the registered gate, not in the data; the corrected claim (printed name vs the audit of its owning module) is tested in L2b with its own preregistration. Outcome of L2b.1 (S/tests/L2b, PASS): 504 printed = 431 own + 73 cross-module (1 owner 32, 2 owners 26, 3 owners 15), 0 differing axiom sets, 0 not found anywhere; 4 of 4 mutants caught. The registered status of L2.4 stays FAIL."
     % n_miss)

crit(5, "The six totals (files in scope, compiled pass, compiled fail, blocked by external import, blocked by unresolved module, not attempted) add up and equal the sweep-table row counts.",
     "PASS", "92 scope-A files",
     "files in scope 92; compiled pass %d; compiled fail %d; blocked by external import %d; blocked by unresolved module %d; not attempted %d; %d + %d + %d + %d + %d = 92; table rows PASS 62, EXT 30"
     % (cn["compiled pass"], cn["compiled fail"], cn["blocked by external import"], cn["blocked by unresolved module"], cn["not attempted"],
        cn["compiled pass"], cn["compiled fail"], cn["blocked by external import"], cn["blocked by unresolved module"], cn["not attempted"]),
     "All 30 blocked files have root Mathlib (7 with a direct Mathlib import line, 23 through a chain of project imports).")

arch = d["archive"]
crit(6, "The 10 axiom and 14 sorry found earlier are only in archive members of CRAM-Fluid-Complete.zip; no tracked file has one.",
     "PASS", "251 tracked files and 105 archive members S/virtual/**/*.lean (text only), strippers A and C",
     "tracked files: sorry 0 (A) 0 (C), axiom/constant/opaque declarations 0 (A) 0 (C); archive rescan: axiom declarations %d, sorry %d in 9 members, all in CRAM-Fluid-Complete.zip, per-file counts equal to S/work/lean_files.tsv (Axioms 6, BiotSavart 3, BiotSavartBound 1; Compactness 4, DKAM 2, Lemmas 3, Stretching 1, HSquared 2, ThreeStream 2)"
     % (arch["axioms"], arch["sorry"]),
     "Archive members are not compiled (most need Mathlib; DAG L2-d5).")

crit(7, "Every audited declaration of every COMPILED_PASS unit, and every `#print axioms` result, depends only on {propext, Classical.choice, Quot.sound}.",
     "FAIL", "65 COMPILED_PASS units (62 scope A + 3 adapters extension); meta-level walk of each olean's own constants (public and private), auxiliary names skipped",
     "audited declarations %d (theorems %d) in %d units; flagged %d in 1 unit (universal-cascade-2026-12-27/lean/UniversalCascade.lean): all %d have axiom set [Lean.ofReduceBool, Lean.trustCompiler, propext]; sorryAx 0; other offending axiom names 0; `#print axioms` outputs outside the three 0; axiom-set histogram %s"
     % (at["decls"], at["theorems"], at["units"], nflag, nflag, json.dumps(hist, sort_keys=True)),
     "Policy observation about one file (14 theorems closed by native_decide, flagged by name: thm8_17_0, thm5_s17, thm5_s11, u17_values, cor71_s17, thm6_cases, thm9_s15, thm9_s11, prop1_N30, thm8_9_11, thm7_s15, u11_values, thm7_s13, thm7_s17), not a statement about the mathematics. Under 4.27.0-rc1 native_decide also brings Lean.trustCompiler. Prediction P6 held. DAG L2-d3.")

bad_inst = [k for k, v in inst.items() if not v]
crit(8, "Instrument validation: O1..O8 and controls C1..C8 behave as registered.",
     "FAIL", "O1-O8 on the repo, the L1 build/receipt and the compile logs; C1-C8 on mutants under S/tests/L2/work/mutants/",
     "O1 PASS (HEAD equals the commit; 251 files; 0 blob mismatches); O2 PASS (52 formal/universal files equal the L1 build copy; 42 sha prefixes equal modules.txt; 43 oleans exist); O3 PASS (stripper A equals B on 251 + 105 texts, 0 differences; C differs from A on 1 file); O4 PASS (0 of 251 import lists differ from lean --deps); O5 PASS (audit tool reproduces %d of %d L1 receipt rows, missing 0, differing 0); O6 FAIL (%d printed names compared, differing axiom set 0, %d not in the same file's audit: gate flaw, see L2.4); O7 PASS (closure conflicts 0); O8 PASS (18 byte-identical files compile with 0 warnings and reproduce the L1 receipt axiom sets); controls C1-C8 all behave as stated (C1 rc=1 errors=1; C2 sorry warning 1, static 1, audit [sorryAx]; C3 native_decide 1, audit has Lean.ofReduceBool; C4 comments-only sorry: 0, 0; C5 unresolved + unknown module prefix; C6 real copy rc=0, with false theorem rc=1; C7 axiom decl 1, audit flags l2_bad; C8 Lean warns 1, repo stripper A counts 0, string-aware C counts 1)"
     % (o5["equal"], o5["total"], n_print, n_miss),
     "Failing item: %s only, for the registered-gate reason given in L2.4 (every compared name had an equal axiom set). Prediction P8 part 1 (581 rows) held; part 2 held for the 431 comparable names and, for the other 73, holds against the owning module's audit (L2b.1 PASS: 73 of 73 equal). Registered status stays FAIL." % ",".join(bad_inst))

nB_m = sb["roots"].get("Mathlib", 0)
crit(9, "All 117 files of adapters/** are BLOCKED(external import Mathlib...) (the brief's assumption).",
     "FAIL", "117 tracked files under adapters/** (113 MockThetaAnalytic, 4 CRAMMockThetaBridge)",
     "adapters 117: BLOCKED by Mathlib %d (55 with a direct Mathlib import line, 56 through a chain); compile-eligible 3 (BridgeArithmetic, checks/Order34Readout, checks/Order34Query), all 3 COMPILED_PASS with 0 errors, 0 warnings, axioms within the three; BLOCKED by external package KElimination 3 (MockThetaAdapter at line 2, BridgeAudit and BridgeSmoke through it); 6 of 117 are not Mathlib-blocked"
     % nB_m,
     "Predicted FAIL (P2). The three KElimination files need the git package NINE65_v7 @ 64c1c89b191093dc12cf81b87da5fb1a02c46dc1 (subDir lean4/CRAMUniversal), not Mathlib (DAG L2-d2).")

# ---------------------------------------------------------------- connections
conns = []
for f, mm in sorted(d["mentions"].items()):
    lanes = sorted({k for k in mm["lanes"]} | {str(p) for p in mm["guarded_by_moduli"]}, key=int)
    if not lanes:
        continue
    r = rows[f]
    st = r["status"]
    nums = ", ".join("%s x%d" % (k, v) for k, v in sorted(mm["lanes"].items(), key=lambda kv: int(kv[0])))
    mods = ", ".join("%s x%d" % (k, v) for k, v in sorted(mm["moduli"].items(), key=lambda kv: int(kv[0])))
    win = "sig fields of %d extracted declarations in S/work/lean_decls.jsonl; numerals %s; moduli %s" % (mm["n_decls"], nums or "none", mods or "none")
    conns.append({"rid": "lean:" + f, "edge": {"lanes": lanes}, "basis": "MENTIONED", "test": "L2.4", "result": "untested", "window": win + "; file status " + st,
                  "note": "numeral occurrence in a signature only; its role as a lane is not interpreted"})
    if st == "COMPILED_PASS":
        extra = ""
        if any(x[0] == f for x in FL):
            extra = "; 14 theorems of this file depend on Lean.ofReduceBool (L2.7 FAIL)"
        conns.append({"rid": "lean:" + f, "edge": {"lanes": lanes}, "basis": "COMPUTED", "test": "L2.2", "result": "holds",
                      "window": "Lean 4.27.0-rc1 -j1: COMPILED_PASS, 0 errors, 0 warnings; declarations naming these lanes are accepted by the kernel" + extra,
                      "note": "computed fact is the compile result of the file's own statements; the lane role of the numerals is not computed"})

# ---------------------------------------------------------------- dag
nblk_A, nblk_B = sa["blocked_external"], nB_m
dag = [
    {"id": "L2-d1", "claim": "The %d scope-A files and %d adapters files that depend on Mathlib compile and stay within the three allowed axioms." % (nblk_A, nblk_B),
     "test": "Build Mathlib at rev 3bdc7047b97538f795b725dc0713c28c0f53ed10 (adapters/MockThetaAnalytic/lakefile.toml), then compile each file in topological order with lean -o and run the same meta-level axiom audit (S/tests/L2/run.py staging and audit code).",
     "inputs": "Mathlib source or a reachable cache host (none available here); the pinned toolchain; the 141 files named in S/tests/L2/lean_sweep_table.tsv with BLOCKED(external import Mathlib...)",
     "gate": "pass: exit 0 and every audited declaration within {propext, Classical.choice, Quot.sound}; fail: first error line verbatim with a likely cause",
     "status": "BLOCKED", "next": "owner allows the Mathlib cache host for this environment or supplies an offline Mathlib mirror; then run as test L2c reusing run.py"},
    {"id": "L2-d2", "claim": "The 3 CRAMMockThetaBridge files MockThetaAdapter, BridgeAudit, BridgeSmoke compile against package KElimination (NINE65_v7 @ 64c1c89b191093dc12cf81b87da5fb1a02c46dc1, subDir lean4/CRAMUniversal).",
     "test": "Fetch the package, compile with the L2 staging code, audit axioms.", "inputs": "the git package (outside the repo; no network here); adapters/CRAMMockThetaBridge/lakefile.toml and lake-manifest.json",
     "gate": "pass: exit 0 and axioms within the three; fail: first error line", "status": "BLOCKED", "next": "owner supplies the package source or allows the host; then rerun"},
    {"id": "L2-d3", "claim": "UniversalCascade.lean closes 14 theorems with native_decide, so they depend on Lean.ofReduceBool and Lean.trustCompiler (axiom set [Lean.ofReduceBool, Lean.trustCompiler, propext]), outside the repo's allowed set.",
     "test": "Either declare the trust (extend ALLOWED_AXIOMS with both names for this file) or re-prove the 14 statements with kernel-only tactics (decide with maxRecDepth, rfl, or structured proofs) and rerun L2.7.",
     "inputs": "evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean lines 142-153 and 156-157; the 14 flagged names in lean_axioms.tsv",
     "gate": "pass: every audited declaration of the file within the three allowed axioms (or an explicit owner declaration of the trust); fail: the declaration and its axioms",
     "status": "PENDING", "next": "owner decision: declare trust in native_decide for this file, or request a kernel-only re-proof; then rerun L2.7"},
    {"id": "L2-d4", "claim": "The five same-named variants of L1 modules (c05-literal-crank CrankParityProduct, CrankParitySectors, CrankParitySummation; n02-live-crank/prerequisites/CrankParityProduct; open-nodes SquaresStep) compile.",
     "test": "L2.2 rows for the five files; on failure diff against the L1 file and find the first changed declaration", "inputs": "lean_sweep_table.tsv rows with l1_same_name = DIFFERENT",
     "gate": "pass: all five COMPILED_PASS; fail: first error and the diff", "status": "PASS",
     "next": "none for compilation (5 of 5 COMPILED_PASS, 0 warnings); what changed relative to the L1 file is a diff task not run here"},
    {"id": "L2-d5", "claim": "The 105 archive Lean members (9 with the 10 axioms and 14 sorry) are not compiled; they are only scanned as text.",
     "test": "Compile the members that do not need Mathlib after extracting them to scratch; the 9 flagged members are Lean files of CRAM-Fluid-Complete.zip",
     "inputs": "S/virtual/**/*.lean; Mathlib for most", "gate": "pass: compile exit 0 and the sorry/axiom set equals the static rescan; fail: first error",
     "status": "BLOCKED", "next": "blocked on Mathlib (L2-d1); the static counts stand meanwhile"},
    {"id": "L2-d6", "claim": "check_proofs.py queries axioms only for lines starting with `theorem`; the audit here finds %d further user-level theorem constants in the 42 L1 modules that the 581-row receipt does not list (%d private, 40 auto-generated sizeOf_spec/inj/injEq, 24 structure-field projections or other generated constants)." % (o5["extra_thm"], o5["extra_priv"]),
     "test": "L2b.2: read their axiom sets from the L1 audit logs (S/tests/L2/work/logs/l1_*.audit.log)", "inputs": "the L1 audit logs of this run",
     "gate": "pass: all %d within the three allowed axioms; fail: the declaration and its axioms" % o5["extra_thm"], "status": "PASS",
     "next": "measured (L2b.2 PASS): all 152 within the three allowed axioms (55 with an empty set, 48 [Classical.choice, Quot.sound, propext], 35 [Quot.sound, propext], 14 [propext]); owner decides whether to extend the check_proofs.py gate to private theorems (L2b-d1)"},
    {"id": "L2-d7", "claim": "QuantumRadialSmoke.lean line 76 contains the word admit inside an English string literal, which the repo's word rule (string-unaware) would count if this file were in check_proofs.py MODULES.",
     "test": "Rerun L2.3 after rephrasing the string (admits does not match the word rule) or after making the gate string-aware",
     "inputs": "formal/universal/QuantumRadialSmoke.lean:76; strippers A and C in S/tests/L2/run.py",
     "gate": "pass: 0 gate tokens under A and under C; fail: any admit/sorry/unsafe outside a string or comment", "status": "PENDING",
     "next": "owner chooses: reword the message string, or extend check_proofs.py without_comments to skip string literals (its control C8 shows the limit)"},
    {"id": "L2-d8", "claim": "The %d printed `#print axioms` names not found in their own file's audit are declarations of imported modules and agree with the audit of their owning module." % n_miss,
     "test": "L2b: match every printed name against the audits of all 65 units and all 42 L1 modules; mutants must be caught", "inputs": "S/tests/L2/work/logs/*.compile.log and *.audit.log",
     "gate": "pass: all %d found in an owner audit with identical axiom sets; fail: the name and the sets" % n_miss, "status": "PASS",
     "next": "closed by L2b.1 (PASS): 73 of 73 found, 0 differing; if the gate is reused, compare printed names with the owning module's audit, not the printing file's"},
]

frictions = [
    "The brief says evidence/current/cram-research-cycle holds 63 files; git ls-files finds 73 (scope A = 92 is consistent with 73: 73 + 10 Smoke + OrderTest + 4 open-nodes + 4 universal-cascade).",
    "The brief's assumption that every adapters/** file needs Mathlib is false for 6 of 117: BridgeArithmetic, checks/Order34Readout and checks/Order34Query compile with the bundled toolchain (COMPILED_PASS); MockThetaAdapter, BridgeAudit and BridgeSmoke need the git package KElimination, not Mathlib.",
    "The brief's examples of unresolved imports (MockCompletion, ShadowConvergence, FOREvenRoot, Order34Source) are tracked files of adapters/MockThetaAnalytic; they are project imports into Mathlib-dependent files, so the importing files are BLOCKED(external import Mathlib), not BLOCKED(unresolved module). Unresolved import edges over all 251 files: 0.",
    "check_proofs.py without_comments is not string-literal aware: after a \"--\" inside a string it drops the rest of the line, so a sorry placed after it would pass the static gate (Lean would still warn). Control C8 shows A counts 0 and a string-aware stripper counts 1. No tracked file triggers it.",
    "The word rule on comment-stripped text gives one false positive in scope A: formal/universal/QuantumRadialSmoke.lean:76, the English word admit inside the string \"overlapping anchors admit order {L}\" (string-aware count 0; file compiles with 0 warnings). That Smoke file is not in check_proofs.py MODULES, so the repo gate never sees it.",
    "My registered gate for L2.4/O6 compared printed `#print axioms` names with the audit of the same file; 73 of 504 names belong to imported modules (audit-style files such as c05-literal-crank/Audit.lean and p04-rank-specializations/Audit.lean print theorems of other modules). Correct comparison is against the owning module; done in L2b. Registered statuses (L2.4, L2.8 FAIL) are left as registered.",
    "Under Lean 4.27.0-rc1 native_decide leaves two axioms, Lean.ofReduceBool and Lean.trustCompiler; any allow-list that rejects native_decide must name both. UniversalCascade.lean (not in check_proofs.py MODULES; its header says closed by native_decide) has 14 such theorems.",
    "Same module name, different bytes: c05-literal-crank/{CrankParityProduct, CrankParitySectors, CrankParitySummation}, n02-live-crank/prerequisites/CrankParityProduct and open-nodes SquaresStep differ from the formal/universal L1 modules of the same name; 6 import edges have a non-identical alternative. Resolution follows the registered nearest-first order; no stage ever held two non-identical providers (closure conflicts 0).",
    "check_proofs.py audits only lines starting with theorem: the audit finds %d further user-level theorem constants in the 42 L1 modules (%d private theorem constants; the rest auto-generated sizeOf_spec/inj/injEq or structure-field projections). The 581 rows are all reproduced exactly (581 of 581)." % (o5["extra_thm"], o5["extra_priv"]),
    "No Lean declaration has a record id in S/register/records.jsonl (no record has a .lean source); connections use the pseudo rid lean:<repo-relative file> (S/connections/L2.jsonl).",
    "S/work/lean_decls.jsonl holds 4,326 declarations in 302 files, 3,790 in 221 tracked files; for the 65 compiled units the extraction and the olean agree on every extracted theorem name (0 extracted-only); the olean has extra generated theorem constants in 15 files (sizeOf_spec, inj, injEq, congr_simp, ctorIdx, projections).",
]

recorded = {
    "toolchain": "Lean (version 4.27.0-rc1, x86_64-unknown-linux-gnu, commit 2fcce7258eeb6e324366bc25f9058293b04b7547, Release)",
    "scope": {"tracked": 251, "L1 modules": 42, "scope A": 92, "scope B adapters": 117, "archive members scanned": 105},
    "static_A": sa, "static_B": sb, "edge_classes": ec, "edge_where": ew,
    "totals_A": cn, "scan_totals_A": tA, "scan_totals_C": tC,
    "audit": {"declarations": at["decls"], "theorems": at["theorems"], "units": at["units"], "histogram": hist, "flagged": nflag},
    "o5": {k: v for k, v in o5.items() if k != "extra_by_module"}, "o6": o6,
    "timing_ms": tm, "run_ms": meta["ms"],
    "predictions": d["predictions"],
    "identical_to_L1": len(d["ident18"]), "variants_of_L1": len(d["variants5"]),
    "follow_up": {"L2b": "S/tests/L2b/result.json: L2b.1 PASS (504 = 431 own + 73 cross-module, 0 differing, 0 nowhere), L2b.2 PASS (152 of 152 within the three), L2b.3 PASS (4 of 4 mutants), L2b.4 PASS"},
    "artifacts": {"table": "S/tests/L2/lean_sweep_table.tsv", "axioms": "S/tests/L2/lean_axioms.tsv", "data": "S/tests/L2/work/data.json", "logs": "S/tests/L2/work/logs/"},
}

res = {"tid": "L2", "title": "Lean sweep of every tracked .lean file outside the L1 modules (Lean 4.27.0-rc1, no Mathlib): imports, compile, axiom audit, static policy scan",
       "run_kind": "offline exact-integer batch", "prereg_sha256": sha, "criteria": criteria, "recorded": recorded, "connections": conns, "dag": dag, "frictions": frictions}
json.dump(res, open(T + "/result.json", "w"), indent=1)
with open(S + "/connections/L2.jsonl", "w") as fh:
    for c in conns:
        fh.write(json.dumps(c) + "\n")
print("criteria", len(criteria), "connections", len(conns), "dag", len(dag), "frictions", len(frictions))
