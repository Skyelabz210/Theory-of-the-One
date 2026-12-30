#!/usr/bin/env python3
"""Stage 2: consolidate the collectors' output into one register (mechanical part). Exact integers; no floats in any result.

Reads collect/*.records.jsonl, *.ledger.jsonl, *.lean_notes.jsonl and work/lean_decls.jsonl; writes register/*.
Mechanical enrichment only: mentions (lanes, moduli, primes, keywords) are computed from the quoted statement text and are labelled
basis=MENTIONED. Connection, family and test results are produced by later stages and never written here.
"""
import collections, csv, glob, json, os, re, sys, unicodedata

S = "/tmp/claude-0/s/331309591101/scratchpad"
W, C, R = S + "/work", S + "/collect", S + "/register"
os.makedirs(R, exist_ok=True)
shards = json.load(open(W + "/shards_all.json"))
S6 = (2, 3, 5, 7, 11, 13)
SPECIAL = {30030: "M", 30031: "M+1", 30029: "M-1", 2730: "2730", 3003: "3003", 210: "210", 143: "143", 840: "840", 24: "24", 120: "120",
           168: "168", 11960: "11960", 6: "6", 35: "35", 30: "30", 2310: "2310", 1001: "1001", 385: "385", 105: "105", 1440: "1440", 5760: "5760"}
KEYWORDS = ["twin", "cousin", "sexy", "sophie germain", "ramanujan", "mock theta", "crank", "partition", "star lattice", "star number",
            "k-elimination", "winding", "sister", "star lift", "starlift", "transduction", "fifth operator", "safe basis", "lane", "foliation",
            "sheet", "shadow", "parking", "boundary", "transport", "bright", "dark", "dirichlet", "legendre", "kronecker", "character",
            "conductor", "quadratic", "inert", "ramif", "von staudt", "bernoulli", "cusp", "weight", "dedekind", "eta", "theta"]
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?![\w.]*\d)")


def nrm(t):
    t = unicodedata.normalize("NFKC", t).lower()
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


def mentions(text):
    nums = set()
    for m in NUM.finditer(text):
        s = m.group(1).replace(",", "")
        if len(s) <= 9:
            nums.add(int(s))
    lanes = sorted(p for p in S6 if p in nums)
    special = sorted(SPECIAL[n] for n in nums if n in SPECIAL)
    primes = sorted(n for n in nums if n <= 100000 and is_prime(n))
    low = text.lower()
    kws = sorted(k for k in KEYWORDS if k in low)
    return lanes, special, primes, kws


def load(path):
    out = []
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            if ln.strip():
                out.append(json.loads(ln))
    return out


recs, ledger, lnotes = [], [], []
for sid in shards:
    for r in load("%s/%s.records.jsonl" % (C, sid)):
        r["shard"] = sid
        recs.append(r)
    for r in load("%s/%s.ledger.jsonl" % (C, sid)):
        r["shard"] = sid
        ledger.append(r)
    for r in load("%s/%s.lean_notes.jsonl" % (C, sid)):
        r["shard"] = sid
        lnotes.append(r)

# ---- records enrichment and exact duplicate clusters
by_norm = collections.defaultdict(list)
for r in recs:
    text = (r.get("statement") or "") + " " + (r.get("anchor") or "") + " " + (r.get("label") or "")
    lanes, special, primes, kws = mentions(text)
    r["mentions"] = {"lanes": lanes, "moduli": special, "primes": primes, "keywords": kws, "basis": "MENTIONED"}
    r["norm_key"] = nrm(r.get("statement") or "")[:600]
    by_norm[r["norm_key"]].append(r["rid"])
dups = {k: v for k, v in by_norm.items() if len(v) > 1 and k}
canon = {}
for k, v in dups.items():
    for rid in v:
        canon[rid] = v[0]
for r in recs:
    r["exact_duplicate_of"] = canon.get(r["rid"]) if canon.get(r["rid"]) != r["rid"] else None

# ---- named-ID index (namespaces must be resolved by the adjudication stage; this only groups candidates)
names = collections.defaultdict(list)
for r in recs:
    if r.get("name"):
        names[str(r["name"]).strip()].append(r["rid"])
with open(R + "/name_index.json", "w") as f:
    json.dump({k: v for k, v in sorted(names.items())}, f, indent=0)

with open(R + "/records.jsonl", "w") as f:
    for r in recs:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(R + "/exact_duplicates.json", "w") as f:
    json.dump(list(dups.values()), f)

# ---- coverage: every assigned file has exactly one ledger line
led_by = collections.defaultdict(list)
for r in ledger:
    led_by[(r["shard"], r["file"])].append(r)
missing, multi = [], []
for sid, d in shards.items():
    for fpath in d["files"]:
        n = len(led_by.get((sid, fpath), []))
        if n == 0:
            missing.append((sid, fpath))
        elif n > 1:
            multi.append((sid, fpath))
mode = collections.Counter(r["mode"] for r in ledger)
yld = collections.Counter(r["yield"] for r in ledger)
per_shard = {}
for sid, d in shards.items():
    rs = [r for r in recs if r["shard"] == sid]
    ls = [r for r in ledger if r["shard"] == sid]
    per_shard[sid] = {"files": len(d["files"]), "ledger": len(ls), "records": len(rs),
                      "yield_none": sum(1 for r in ls if r["yield"] == "none"), "bytes": d.get("bytes", 0)}
cov = {"assigned_files": sum(len(d["files"]) for d in shards.values()), "ledger_lines": len(ledger), "missing": missing, "multiple": multi,
       "mode": dict(mode), "yield": dict(yld), "records": len(recs), "per_shard": per_shard}
json.dump(cov, open(R + "/coverage.json", "w"), indent=1)

# ---- Lean register: mechanical declarations joined with collector notes
fnotes = {(n["shard"], n["file"]): n for n in lnotes if n.get("type") == "file"}
dnotes = {(n["file"], n["name"]): n for n in lnotes if n.get("type") == "decl"}
# machine-check status from the fresh build of formal/universal (check_proofs.py receipt, test L1)
rcpt_path = S + "/tests/L1/receipt/verification.json"
l1_axioms, l1_modules = {}, set()
if os.path.exists(rcpt_path):
    _v = json.load(open(rcpt_path))
    for _f in _v["files"]:
        l1_modules.add("formal/universal/" + _f["file"])
        for _t in _f["theorems"]:
            l1_axioms[_t["name"]] = _t["axioms"]


def l1_status(d):
    fl = d["file"]
    if fl in l1_modules:
        if d["qualified"] in l1_axioms:
            ax = l1_axioms[d["qualified"]]
            return "L1:AUDITED axioms=" + (",".join(ax) if ax else "none")
        return "L1:COMPILED (in a module built by check_proofs.py; no axiom query on this declaration)"
    if fl.startswith("formal/universal/"):
        return "NOT_IN_L1_MODULES (file not listed in check_proofs.py MODULES)"
    if "MockThetaAnalytic" in fl or "adapters/" in fl:
        return "BLOCKED(Mathlib dependency; not built here)"
    if fl.startswith("virtual/"):
        return "ARCHIVE_MEMBER(not built here; counted for axiom/sorry statements only)"
    return "NOT_BUILT_HERE"


nl = 0
with open(R + "/lean_register.jsonl", "w") as f:
    for ln in open(W + "/lean_decls.jsonl", encoding="utf-8"):
        d = json.loads(ln)
        path = (S + "/" + d["file"]) if d["file"].startswith("virtual/") else ("/home/user/Theory-of-the-One/" + d["file"])
        note = dnotes.get((path, d["qualified"])) or dnotes.get((path, d["name"]))
        fn = fnotes.get((d["shard"], path))
        lanes, special, primes, kws = mentions(d["sig"])
        d.update({"l1": l1_status(d), "abs_file": path, "plain": note.get("plain") if note else None, "headline": bool(note and note.get("headline")),
                  "file_summary": fn.get("summary") if fn else None, "mentions": {"lanes": lanes, "moduli": special, "primes": primes, "keywords": kws, "basis": "MENTIONED"}})
        f.write(json.dumps(d, ensure_ascii=False) + "\n")
        nl += 1
print("records:", len(recs), "exact-duplicate groups:", len(dups), "named ids:", len(names), "lean declarations:", nl)
print("ledger lines:", len(ledger), "of", cov["assigned_files"], "assigned files; missing:", len(missing), "multiple:", len(multi))
print("mode:", dict(mode), "yield:", dict(yld))
