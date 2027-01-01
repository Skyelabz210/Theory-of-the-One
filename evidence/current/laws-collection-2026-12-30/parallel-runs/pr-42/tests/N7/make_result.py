"""Builds tests/N7/result.json from out.txt of the registered N7 run (2026-12-30T20:31:05Z, rc 1 because N7.2.3 and N7.3.3m are FAIL).
Claims are the prereg's node titles; observed text is quoted from out.txt lines that start with the node id."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt", encoding="utf-8").read().splitlines()
pre = open(D + "/prereg.md", encoding="utf-8").read()
titles = dict(re.findall(r"^### (N7\.[0-9.]+)\s+(.+)$", pre, re.M))
verd = dict(re.findall(r"^NODE (N7\.\S+) (PASS|FAIL) ", "\n".join(out), re.M))
RID = {"N7.0": [], "N7.1.1": ["U03-fifth-operator:0033"], "N7.1.2": ["U03-fifth-operator:0033"], "N7.1.3": ["U03-fifth-operator:0033"],
       "N7.1.4": ["U03-fifth-operator:0033"], "N7.1.5": ["U03-fifth-operator:0033"], "N7.1.6": ["U03-fifth-operator:0033"],
       "N7.2.1": [], "N7.2.2": [], "N7.2.3": [], "N7.2.4": [], "N7.2.5": ["U05-fifth2-offbyone:0110"], "N7.2.6": ["docs-root-01:0366"],
       "N7.2.7": [], "N7.3.1": ["U05-fifth2-offbyone:0085"], "N7.3.2": [], "N7.3.3": [], "N7.3.3m": [], "N7.3.4": ["U05-fifth2-offbyone:0085"]}
def lines_for(n, k=3):
    pat = re.compile(r"^" + re.escape(n) + r"(\s|\(|:)")
    ls = [l for l in out if pat.match(l)]
    return " | ".join(x[:600] for x in ls[:k]) if ls else None
crit = []
for n in sorted(verd, key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"[.]|(?<=\d)(?=m)", s[1:])]):
    base = n[:-1] if n.endswith("m") else n
    obs = lines_for(n) or (lines_for(base, 6) if n.endswith("m") else None) or ("NODE %s %s" % (n, verd[n]))
    if n == "N7.3.3m":
        obs = [l for l in out if l.startswith("N7.3.3 mutants as preregistered")][0] + " | " + [l for l in out if l.startswith("N7.3.3 extras")][0] + " | " + [l for l in out if l.startswith("N7.3.3 reading")][0]
    claim = titles.get(n) or ("Mutants of %s (must be refused and must propagate wrong downstream values)" % base)
    note = None
    if n == "N7.2.3":
        note = "Preregistered as predicted to FAIL: the printed epoch derivation V1 does not hold on negative K_0 (0 integral quotients of 200,001). The signed outer class V2 (N7.2.4) is the form that holds."
    if n == "N7.3.3m":
        note = ("The contract refuses every +1-corrupted derived view at T05 (600 of 600 at hops 1, 50, 99), but the preregistered second half of the mutant gate "
                "(wrong values propagate downstream) is 0 of 600: with d = gcd(M, b) > 1 a +1 shift stays inside the lock slack of the floor division by d, so the K read "
                "from the view is unchanged. A lock-preserving +d shift and +1 at the coprime view 73 do propagate (600 of 600) and are refused. Off by one in the mutant "
                "design, not in the law: the fault is caught at the lock before it can travel.")
    crit.append({"id": n, "claim": claim, "rids": RID.get(n, []), "status": verd[n], "window": "as printed in out.txt for this node (prereg windows run in full; no early stop)",
                 "observed": obs, "note": note})
conn = []
for c in crit:
    if c["status"] == "PASS" and c["rids"]:
        for r in c["rids"]:
            conn.append({"rid": r, "edge": {"lanes": ["2", "3", "5", "7", "11", "13"]}, "basis": "COMPUTED", "test": c["id"], "result": "holds", "window": c["window"]})
dag = [
 {"id": "N7-D1", "claim": "A +1 fault in a derived sister view with d > 1 never propagates downstream because the lock refuses it first; the mutant that must propagate is +d (lock-preserving) or +1 on a coprime view.",
  "test": "N7.3.3m (recorded extras)", "inputs": "the 100-hop chain of N7.3.3, 600 lift-window states", "gate": "pass: +d and coprime +1 propagate on a counted set and are refused by admit; +1 with d > 1 refused at T05 and propagates on 0; fail: otherwise",
  "status": "PASS", "next": "register N7b with the +d and coprime mutants as the gated mutants, keeping +1 with d > 1 as a recorded lock check"},
 {"id": "N7-D2", "claim": "The two upload texts (5th_operator_dec_30, 5th_2) contain the names of N7.3.1 the stated number of times.",
  "test": "N7.3.1", "inputs": "uploads_txt/2b252e83-5th_operator_dec_30.txt, uploads_txt/d55a71ce-5th_2.txt (missing in this container)",
  "gate": "pass: occurrence counts printed from the texts; fail: a file is unreadable", "status": "PASS", "next": "done in the second registered run (both PDFs re-attached, sha256 b92eb28c... and 64faced7... equal to the original uploads): 16 of the 18 names occur only in the two texts (RETAIN_K 4, T-X- 15, nnp_arrow_scale 4, E-X1..E-X7 2 to 5 each); project_with_lift and check_continuum_lift_fpd are in the repository"},
 {"id": "N7-D3", "claim": "The ledger ids T01..T49 (T06, T06i, T07s, T03a-e, T29, T-X-*, T-ODC, T31) map onto the statements tested here.", "test": "N7 (all)",
  "inputs": "CRAM_Developer_Architect_Guide_v9_1.md", "gate": "pass: each ledger row's count equals the count printed here; fail: a count differs", "status": "BLOCKED", "next": "obtain the ledger"},
]
fr = [
 "The ledger ids T01..T49 belong to a notebook ledger that is not in the repository; each statement was tested instead (prereg).",
 "The two upload texts 5th_operator_dec_30 and 5th_2 were missing in the first run of this session (20:31 UTC; its out.txt, run_meta.json and result.json are kept in _first_run_inputs_missing/). run.py was patched after registration (prereg unchanged) so that t_greps reports a missing file instead of raising FileNotFoundError. The owner re-attached both PDFs; their sha256 equal the recorded originals and the extracted texts equal the manifest; this second registered run reads them. Every line of out.txt other than the 18 name-count lines and the timings is identical between the two runs.",
 "N7.3.3m: the preregistered +1 mutant at a derived view with d > 1 is refused at T05 every time but cannot propagate, so the gate's propagation half reads 0 of 600; the +d and coprime +1 variants propagate 600 of 600 (DAG N7-D1).",
 "Rerun by a later session: the earlier session's run (19:08 to about 19:38 UTC) stopped at its usage limit before out.txt was written; its progress log is kept as _progress_prev_session.txt. Second run of this session: 356,932 ms, 2 processes.",
]
r = {"tid": "N7", "title": "Phase 7: fifth operator (transduction) across lanes, rungs and trays", "run_kind": "CRAM run",
     "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1)
print(len(crit), {s: sum(1 for c in crit if c["status"] == s) for s in ("PASS", "FAIL")})
