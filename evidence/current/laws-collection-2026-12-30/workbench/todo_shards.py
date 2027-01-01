#!/usr/bin/env python3
"""Print the shards that still need collecting (ledger lines < files), largest remaining weight first, as a JSON list."""
import json
S = "/tmp/claude-0/s/331309591101/scratchpad"
sh = json.load(open(S + "/work/shards_all.json"))
def n(p):
    try:
        return sum(1 for l in open(p) if l.strip())
    except FileNotFoundError:
        return 0
rows = []
for sid, d in sh.items():
    nf = len(d["files"]); led = n("%s/collect/%s.ledger.jsonl" % (S, sid))
    if led < nf:
        rows.append((sid, d.get("weighted", d["bytes"]) * (nf - led) // max(nf, 1), nf - led))
rows.sort(key=lambda r: -r[1])
print(json.dumps([r[0] for r in rows]))
import sys
print("todo shards %d, files left %d, remaining weight %d" % (len(rows), sum(r[2] for r in rows), sum(r[1] for r in rows)), file=sys.stderr)
