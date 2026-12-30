#!/usr/bin/env python3
"""Append validated lines to a shard's output. Usage: python3 -I add.py <SHARD> <records|ledger|lean_notes>  (JSON on stdin).
stdin may hold one JSON object per line, several pretty-printed objects, or a JSON array. rid is assigned by this tool for records.
Rejected lines are reported with reasons and are NOT written; fix them and send them again."""
import json, os, sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/work")
import shardlib as L

shard, kind = sys.argv[1], sys.argv[2]
m = L.meta(shard)
if m is None or kind not in ("records", "ledger", "lean_notes"):
    print("usage: add.py <SHARD> <records|ledger|lean_notes>"); sys.exit(2)
files, ranges = m["files"], m.get("ranges", {})
data = sys.stdin.read()
objs, dec, i = [], json.JSONDecoder(), 0
try:
    while i < len(data):
        while i < len(data) and data[i] in " \r\n\t,":
            i += 1
        if i >= len(data):
            break
        o, j = dec.raw_decode(data, i)
        objs.extend(o if isinstance(o, list) else [o])
        i = j
except Exception as ex:
    print("JSON parse error near char %d: %s" % (i, ex)); sys.exit(1)
os.makedirs(L.C, exist_ok=True)
path = "%s/%s.%s.jsonl" % (L.C, shard, kind)
existing = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()] if os.path.exists(path) else []
acc = rej = 0
if kind == "records":
    n = len(existing)
    for o in objs:
        errs = L.validate_record(o, shard, files, ranges)
        if errs:
            rej += 1; print("REJECTED (%s): %s" % ((o.get("label") or o.get("name") or "?")[:50], "; ".join(errs)))
            continue
        n += 1
        o["rid"] = "%s:%04d" % (shard, n)
        for k in ("name", "aliases", "label", "window", "evidence", "date_in_source", "refs", "lanes_stated", "lane_quote", "family_stated", "note", "test_hint", "status_as_stated"):
            o.setdefault(k, [] if k in ("aliases", "evidence", "refs", "lanes_stated") else None)
        existing.append(o); acc += 1
elif kind == "ledger":
    by = {r["file"]: r for r in existing}
    for o in objs:
        errs = L.validate_ledger(o, files)
        if errs:
            rej += 1; print("REJECTED (%s): %s" % (os.path.basename(str(o.get("file"))), "; ".join(errs))); continue
        by[o["file"]] = o; acc += 1
    existing = list(by.values())
else:
    keys = {(r.get("type"), r.get("file"), r.get("name")): k for k, r in enumerate(existing)}
    for o in objs:
        t, f = o.get("type"), o.get("file")
        errs = []
        if t not in ("file", "decl"): errs.append("type must be file or decl")
        if f not in files or not f.endswith(".lean"): errs.append("file is not a .lean file of the shard: %r" % f)
        if t == "file" and not str(o.get("summary") or "").strip(): errs.append("summary required")
        if t == "decl" and (not str(o.get("name") or "").strip() or not str(o.get("plain") or "").strip()): errs.append("name and plain required")
        if errs:
            rej += 1; print("REJECTED (%s): %s" % (str(o.get("name") or f)[-60:], "; ".join(errs))); continue
        key = (t, f, o.get("name"))
        if key in keys: existing[keys[key]] = o
        else: keys[key] = len(existing); existing.append(o)
        acc += 1
with open(path, "w", encoding="utf-8") as fh:
    for r in existing:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("%s: accepted %d, rejected %d, file now has %d lines" % (kind, acc, rej, len(existing)))
