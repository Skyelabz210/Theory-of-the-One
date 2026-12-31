"""Assemble result.json from a test's own printed lines (NODE/RESULT lines of out.txt) plus a short spec of claims, rids, edges and DAG.
Nothing numeric is typed by hand: 'observed' is the run's printed text for that node."""
import hashlib, json, re, sys


def build(tid, title, kind, spec, dag, frictions, pattern=r"^(?:NODE|RESULT) (\S+) (PASS|FAIL|BLOCKED\([^)]*\)|NOT_RUN\([^)]*\)) \| (.*)$"):
    out = open("%s/out.txt" % tid).read()
    got = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(pattern, out, re.M)}
    sha = hashlib.sha256(open("%s/prereg.md" % tid, "rb").read()).hexdigest()
    crit, conn = [], []
    for nid, s in spec.items():
        st, ob = got.get(nid, ("NOT_RUN(no line printed)", ""))
        crit.append({"id": nid, "claim": s["claim"], "rids": s["rids"], "status": st, "window": s["window"], "observed": ob, "note": s.get("note", "")})
        for rid in s["rids"]:
            conn.append({"rid": rid, "edge": s["edge"], "basis": "COMPUTED" if st == "PASS" else "STATED", "test": nid,
                         "result": ("holds in the window: " if st == "PASS" else "status %s: " % st) + ob[:300], "window": s["window"]})
    extra = sorted(set(got) - set(spec) - {tid})
    if extra:
        sys.exit("nodes printed but not in spec: %s" % extra)
    r = {"tid": tid, "title": title, "run_kind": kind, "prereg_sha256": sha, "criteria": crit, "connections": conn, "dag": dag, "frictions": frictions}
    json.dump(r, open("%s/result.json" % tid, "w"), indent=1, ensure_ascii=False)
    print(tid, "criteria", len(crit), {k: sum(c["status"].split("(")[0] == k for c in crit) for k in ("PASS", "FAIL", "BLOCKED", "NOT_RUN")})
