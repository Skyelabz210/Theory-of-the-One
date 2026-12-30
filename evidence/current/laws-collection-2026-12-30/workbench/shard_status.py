#!/usr/bin/env python3
"""Per-file status of one shard: ledger line present, records already written for the file, the line range those records cite.
Usage: python3 -I shard_status.py <SHARD>.  Used by a resuming collector to see what an interrupted earlier collector left."""
import json, os, sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/work")
import shardlib as L
shard = sys.argv[1]
m = L.meta(shard)
if m is None:
    print("UNKNOWN SHARD", shard); sys.exit(2)
def load(kind):
    p = "%s/%s.%s.jsonl" % (L.C, shard, kind)
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()] if os.path.exists(p) else []
recs, led = load("records"), load("ledger")
byf, lines, lab = {}, {}, {}
for r in recs:
    f = (r.get("source") or {}).get("file"); byf[f] = byf.get(f, 0) + 1
    ln = (r.get("source") or {}).get("end_line") or (r.get("source") or {}).get("line") or 0
    lines.setdefault(f, []).append((r.get("source") or {}).get("line") or 0)
    lab[f] = (r.get("rid"), r.get("label"))
lf = {r.get("file"): r for r in led}
print("shard %s: %d files, %d records, %d ledger lines" % (shard, len(m["files"]), len(recs), len(led)))
print("status  records  cited-lines   bytes  file   (last record label)")
todo = part = done = 0
for f in m["files"]:
    n = byf.get(f, 0)
    try: nb = os.path.getsize(f)
    except Exception: nb = -1
    if f in lf: st = "DONE   "; done += 1
    elif n: st = "PARTIAL"; part += 1
    else: st = "TODO   "; todo += 1
    rng = "%d-%d" % (min(lines[f]), max(lines[f])) if n else "-"
    print("%s %7d  %-12s %8d  %s   %s" % (st, n, rng, nb, f, ("(" + str(lab[f][1])[:50] + ")") if n else ""))
print("TOTAL: done %d, partial (records but no ledger line: re-read and finish) %d, todo %d" % (done, part, todo))
