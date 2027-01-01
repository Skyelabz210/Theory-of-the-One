"""N7 result.json from out.txt: statuses from the NODE lines, observed text = the node's own first printed lines (verbatim)."""
import hashlib, json, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = open(D + "/out.txt").read()
pre = open(D + "/prereg.md").read()
st = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(r"^NODE (N7\.\S+) (PASS|FAIL) contributions=\d+ failing=(\[.*\])$", out, re.M)}
heads = {m.group(1): m.group(2).strip() for m in re.finditer(r"^### (N7\.\S+)\s+(.+)$", pre, re.M)}
def obs(nid, k=2):
    ls = [l for l in out.splitlines() if l.startswith(nid + " ") and "recorded" not in l]
    return " || ".join(x[:300] for x in ls[:k])
def rids(nid):
    sec = pre.split("### " + nid, 1)[1].split("\n### ", 1)[0] if ("### " + nid) in pre else ""
    r = re.findall(r"rid ([A-Za-z0-9-]+:\d{4})", sec)
    return sorted(set(r)) or ["U03-fifth-operator:0033"]
ids = ["N7.0", "N7.1.1", "N7.1.2", "N7.1.3", "N7.1.4", "N7.1.5", "N7.1.6", "N7.2.1", "N7.2.2", "N7.2.3", "N7.2.4", "N7.2.5", "N7.2.6", "N7.2.7", "N7.3.1", "N7.3.2", "N7.3.3", "N7.3.3m", "N7.3.4"]
note = {"N7.2.3": "Predicted FAIL in the prereg: the epoch formula as printed (V1, Euclidean outer class) does not hold on negative K_0; V2 (signed outer class, N7.2.4) holds.",
        "N7.3.3m": "The +1 mutants at hops 1, 50, 99 are refused by admit() on 600 of 600 states (T05), as registered; the second half of the gate (wrong downstream values) is not observed: K_overlap floor-divides (s - g) by d > 1, so a +1 shift stays inside the lock slack and does not change K. The recorded +d mutants propagate on 600 of 600. Next: N7b registers the +d mutant.",
        "N7.3.1": "The search task stopped: it also counts names in the upload texts, which are not in this environment (FileNotFoundError on uploads_txt/2b252e83-5th_operator_dec_30.txt). Next: restore the uploads and run N7_ONLY=greps."}
crit, conn = [], []
for n in ids:
    if n == "N7.3.1":
        s, o = "NOT_RUN(upload texts not present in this environment)", "task greps stopped at the first upload file; no counts printed"
    elif n == "N7.3.3m":
        s, o = st[n][0], obs("N7.3.3", 9).split(" || ")[4] + " || " + obs("N7.3.3", 9).split(" || ")[5]
    else:
        s, o = st[n][0], obs(n)
    c = heads.get(n, heads.get("N7.3.3", n) + " (mutant part)") if n != "N7.3.3m" else heads["N7.3.3"] + " (mutant part)"
    crit.append({"id": n, "claim": c, "rids": rids(n if n != "N7.3.3m" else "N7.3.3"), "status": s, "window": "as registered for " + n, "observed": o, "note": note.get(n, "")})
    for r in crit[-1]["rids"]:
        conn.append({"rid": r, "edge": {"family": "fifth operator (transduction)"}, "basis": "COMPUTED" if s == "PASS" else "STATED", "test": n, "result": s + ": " + o[:250], "window": crit[-1]["window"]})
dag = [{"id": i, "claim": c, "test": t, "inputs": "-", "gate": g, "status": stt, "next": nx} for i, c, t, g, stt, nx in [
 ("D-LEDGER", "The T-ids and their counts (T06, T06i, T07s, T03a-e, T29, T-X-*, T-ODC, T31) reproduce.", "all", "pass: ledger counts equal recomputed", "BLOCKED", "ledger CRAM_Developer_Architect_Guide_v9_1.md is not in the repository; statements tested instead"),
 ("D-JOINT", "The source's joint-reading rule vs the contract's single-reading rule.", "N7.1.4", "joint-only targets repaired by sister_for", "PASS", "8 joint-only targets refused and repaired by their sister_for sister"),
 ("D-EPOCH", "Convention of the printed epoch formula.", "N7.2.2 to N7.2.4", "V2 holds on signed K_0", "PASS", "V1 as printed holds for K_0 >= 0 only (N7.2.3 FAIL as predicted); Acid to say which convention was meant"),
 ("D-HOT", "The hot-lift code (not in the repository) matches its definition.", "N7.2.5", "definition tested", "PASS", "obtain the code and replay it"),
 ("D-NAMES", "RETAIN_K, invert_transduction, E-X1..E-X6, exact_divide_state, E-DIV-1..5, T-ODC, T-X-* run where present.", "N7.3.1", "file counts printed", "BLOCKED", "restore the uploads and run the search task"),
 ("D-REGISTER", "Phase 5 to 9 source text has register records.", "-", "-", "PENDING", "the U03 shard stops at source line 385; a delta collection shard is next"),
 ("D-FIRSTLIFT", "The brief's first lift at M(M+1) vs the contract's 15,015*M.", "N7.2.1", "contract binds at 15,015*M", "PASS", "the brief's wording differs from the contract; both recorded"),
 ("D-N7.3.3m", "A derived-view mutant propagates wrong downstream values.", "N7.3.3", "pass: +d mutant propagates on a counted set", "FAIL", "N7b registers the +d mutant (recorded extras show 600 of 600)")]]
fr = ["The test ids T01..T49 belong to a ledger not in the repository; each statement is tested instead.",
      "N7.2.4 prereg sentence reads 'below the second lift' while V2's window is smaller; the extra part was recorded, not gated.",
      "N7.3.3: +1 on a derived view with d > 1 stays inside the lock slack (floor division by d), so the registered propagation half of the mutant gate is not observed; recorded +d mutants propagate.",
      "Run completed by a later session after PR 35 stopped; run.py was changed before this run only to stop with 'N7 INCOMPLETE' on a missing worker result (PR 35 review comment)."]
r = {"tid": "N7", "title": "Phase 7, fifth operator (transduction) across lanes, rungs and trays", "run_kind": "CRAM run", "prereg_sha256": hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest(), "criteria": crit, "connections": conn, "dag": dag, "frictions": fr}
json.dump(r, open(D + "/result.json", "w"), indent=1, ensure_ascii=False)
print({k: sum(c["status"].split("(")[0] == k for c in crit) for k in ("PASS", "FAIL", "NOT_RUN")})
