#!/usr/bin/env python3
"""Index every finished test: tests/<TID>/result.json (criteria, connections, dag, frictions) plus the replay results R01..R27 and L1.
Writes tests/INDEX.json and tests/INDEX.md (criterion id, status, claim, window). Exact integers only."""
import glob, json, os

S = "/tmp/claude-0/s/331309591101/scratchpad"
T = S + "/tests"
idx = {"tests": {}, "replay": [], "totals": {}}
tot = {"PASS": 0, "FAIL": 0, "BLOCKED": 0, "NOT_RUN": 0}
lines = ["# Test index (generated)", "", "| criterion | status | claim | window |", "|---|---|---|---|"]
for f in sorted(glob.glob(T + "/*/result.json")):
    tid = f.split("/")[-2]
    try:
        r = json.load(open(f))
    except Exception as e:
        idx["tests"][tid] = {"error": str(e)}
        continue
    idx["tests"][tid] = {"title": r.get("title"), "run_kind": r.get("run_kind"), "prereg_sha256": r.get("prereg_sha256"),
                         "criteria": r.get("criteria", []), "connections": len(r.get("connections", []) or []),
                         "dag": len(r.get("dag", []) or []), "frictions": r.get("frictions", [])}
    for c in r.get("criteria", []):
        st = str(c.get("status"))
        key = "PASS" if st == "PASS" else "FAIL" if st == "FAIL" else "BLOCKED" if st.startswith("BLOCKED") else "NOT_RUN" if st.startswith("NOT_RUN") else "FAIL"
        tot[key] += 1
        lines.append("| %s | %s | %s | %s |" % (c.get("id"), st[:60], str(c.get("claim"))[:160].replace("|", "/"), str(c.get("window"))[:80].replace("|", "/")))
rp = T + "/replay/results.jsonl"
if os.path.exists(rp):
    for l in open(rp):
        if l.strip():
            idx["replay"].append(json.loads(l))
idx["totals"] = tot
json.dump(idx, open(T + "/INDEX.json", "w"), indent=1)
open(T + "/INDEX.md", "w").write("\n".join(lines) + "\n")
print("tests indexed:", len(idx["tests"]), "criteria totals:", tot, "replay rows:", len(idx["replay"]))
