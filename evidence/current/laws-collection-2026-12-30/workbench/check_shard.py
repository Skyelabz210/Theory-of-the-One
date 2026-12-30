#!/usr/bin/env python3
"""Validate one shard's collected output. Usage: python3 -I check_shard.py <SHARD>. Prints OK or the problems."""
import json, os, sys
sys.path.insert(0, "/tmp/claude-0/s/331309591101/scratchpad/work")
import shardlib as L

shard = sys.argv[1]
m = L.meta(shard)
if m is None:
    print("UNKNOWN SHARD", shard); sys.exit(2)
files, ranges = m["files"], m.get("ranges", {})
errs, warns = [], []


def load(kind):
    p = "%s/%s.%s.jsonl" % (L.C, shard, kind)
    if not os.path.exists(p):
        return None
    out = []
    for i, ln in enumerate(open(p, encoding="utf-8"), 1):
        if ln.strip():
            try:
                out.append(json.loads(ln))
            except Exception as ex:
                errs.append("%s line %d: invalid JSON (%s)" % (kind, i, ex))
    return out


recs, led = load("records"), load("ledger")
if recs is None:
    errs.append("missing %s.records.jsonl" % shard); recs = []
if led is None:
    errs.append("missing %s.ledger.jsonl" % shard); led = []
seen = {}
for r in led:
    for e in L.validate_ledger(r, files):
        errs.append("ledger %s: %s" % (os.path.basename(str(r.get("file"))), e))
    if r.get("file") in seen:
        errs.append("ledger: duplicate line for %s" % r.get("file"))
    seen[r.get("file")] = r
for f in files:
    if f not in seen:
        errs.append("ledger: MISSING file %s" % f)
per = {}
rids = set()
missing_inputs = set()
for k, r in enumerate(recs, 1):
    tag = "record %d (%s)" % (k, r.get("rid"))
    if not str(r.get("rid", "")).startswith(shard + ":") or r.get("rid") in rids:
        errs.append("%s: bad or duplicate rid" % tag)
    rids.add(r.get("rid"))
    for e in L.validate_record(r, shard, files, ranges):
        if e.startswith("input missing: "):
            missing_inputs.add(e[len("input missing: "):])
        else:
            errs.append("%s: %s" % (tag, e))
    f = (r.get("source") or {}).get("file")
    per[f] = per.get(f, 0) + 1
for p in sorted(missing_inputs):
    errs.append("input file missing in this container (an upload or the census archive: python3 -I work/restore_inputs.py --uploads DIR; a repository file: check out commit 4f1ea61 at that path): %s" % p)
fix_counts = "--fix-counts" in sys.argv
counts_fixed = 0
for f, r in seen.items():
    n = per.get(f, 0)
    if r.get("records") != n:
        if fix_counts:
            r["records"] = n; counts_fixed += 1
        else:
            warns.append("ledger %s declares records=%r but %d record(s) cite it (python3 -I check_shard.py %s --fix-counts, when no collector is writing)" % (os.path.basename(f), r.get("records"), n, shard))
    if r.get("yield") == "laws" and n == 0:
        errs.append("ledger: yield laws but no record cites %s" % os.path.basename(f))
    if r.get("yield") == "none" and n > 0:
        errs.append("ledger: yield none but %d records cite %s" % (n, os.path.basename(f)))
if counts_fixed:
    _p = "%s/%s.ledger.jsonl" % (L.C, shard); _t = _p + ".tmp%d" % os.getpid()
    with open(_t, "w", encoding="utf-8") as fh:
        for r in led:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(_t, _p)
    print("fixed %d ledger record counts" % counts_fixed)
lean_files = [f for f in files if f.endswith(".lean")]
if lean_files:
    notes = load("lean_notes")
    if notes is None:
        errs.append("missing %s.lean_notes.jsonl (%d .lean files in shard)" % (shard, len(lean_files))); notes = []
    known = set()
    p = L.W + "/lean_by_shard/%s.jsonl" % shard
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            d = json.loads(ln); known.add((d["file"], d["name"])); known.add((d["file"], d["qualified"]))
    fn = {}
    for n in notes:
        if n.get("type") == "file":
            fn[n.get("file")] = fn.get(n.get("file"), 0) + 1
            if n.get("file") not in lean_files: errs.append("lean_notes: file note for non-assigned file %s" % n.get("file"))
            if not str(n.get("summary") or "").strip(): errs.append("lean_notes: empty summary for %s" % n.get("file"))
        elif n.get("type") == "decl":
            if (n.get("file"), n.get("name")) not in known: warns.append("lean decl %s not in the mechanical list" % n.get("name"))
            if not str(n.get("plain") or "").strip(): errs.append("lean_notes: decl without plain: %s" % n.get("name"))
        else:
            errs.append("lean_notes: bad type %r" % n.get("type"))
    for f in lean_files:
        if fn.get(f, 0) != 1:
            errs.append("lean_notes: need exactly one file note for %s (found %d)" % (os.path.basename(f), fn.get(f, 0)))
print("shard %s: files=%d ledger=%d records=%d warnings=%d errors=%d" % (shard, len(files), len(led), len(recs), len(warns), len(errs)))
for w in warns[:8]: print("WARN", w)
for e in errs[:50]: print("ERROR", e)
if len(errs) > 50: print("... %d more errors" % (len(errs) - 50))
print("OK" if not errs else "NOT OK")
sys.exit(0 if not errs else 1)
