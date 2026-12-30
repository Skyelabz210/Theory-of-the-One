#!/usr/bin/env python3
"""Stage 3b input: split the consolidated register into work packets for the connect-and-test agents.
Canonical records only (exact duplicates are listed inside the canonical record's packet line as 'dups'). Packets keep source order inside a
shard; a shard with more than MAXN canonical records is split into parts of about equal size. Writes work/t2/<pid>.records.jsonl and
work/t2/packets.json. Exact integers only."""
import collections, json, os, sys

S = "/tmp/claude-0/s/331309591101/scratchpad"
MAXN = int(sys.argv[1]) if len(sys.argv) > 1 else 160
os.makedirs(S + "/work/t2", exist_ok=True)
recs = [json.loads(l) for l in open(S + "/register/records.jsonl", encoding="utf-8")]
dups = collections.defaultdict(list)
for r in recs:
    if r.get("exact_duplicate_of"):
        dups[r["exact_duplicate_of"]].append(r["rid"])
canon = [r for r in recs if not r.get("exact_duplicate_of")]
by = collections.OrderedDict()
for r in canon:
    by.setdefault(r["shard"], []).append(r)


def keyf(r):
    s = r.get("source") or {}
    return (s.get("file") or "", s.get("line") or 0, r["rid"])


packets = []
for sid, lst in by.items():
    lst.sort(key=keyf)
    parts = max(1, -(-len(lst) // MAXN))
    size = -(-len(lst) // parts)
    for i in range(parts):
        chunk = lst[i * size:(i + 1) * size]
        if not chunk:
            continue
        pid = "%s" % sid if parts == 1 else "%s-%d" % (sid, i + 1)
        path = "%s/work/t2/%s.records.jsonl" % (S, pid)
        with open(path, "w", encoding="utf-8") as f:
            for r in chunk:
                r = dict(r)
                r["dups"] = dups.get(r["rid"], [])
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        packets.append({"pid": pid, "shard": sid, "n": len(chunk), "file": path,
                        "kinds": dict(collections.Counter(x.get("kind") for x in chunk)),
                        "first": keyf(chunk[0])[0], "last": keyf(chunk[-1])[0]})
json.dump(packets, open(S + "/work/t2/packets.json", "w"), indent=1)
print("canonical records:", len(canon), "duplicates folded:", sum(len(v) for v in dups.values()), "packets:", len(packets), "max size:", max(p["n"] for p in packets))
