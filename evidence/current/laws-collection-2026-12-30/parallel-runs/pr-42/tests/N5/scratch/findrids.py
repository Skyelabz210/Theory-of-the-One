import glob, json, re, sys
pats = [r"T32", r"549,120", r"67,995", r"\bT05\b", r"sheet index", r"6\(s", r"\bT04\b", r"T08c", r"hook tray", r"22-state", r"\bT25\b", r"SD-11", r"E-X4",
        r"T03d", r"T03f", r"parity", r"phase.?lock", r"inauthentic", r"PhaseLock22", r"j_\{?11"]
rx = re.compile("|".join(pats), re.I)
seen = 0
for f in sorted(glob.glob("/tmp/claude-0/s/331309591101/scratchpad/collect/*.records.jsonl")):
    for ln in open(f, encoding="utf-8"):
        if not ln.strip():
            continue
        r = json.loads(ln)
        text = (r.get("statement") or "") + " " + (r.get("label") or "") + " " + (r.get("anchor") or "")
        m = rx.findall(text)
        if m:
            seen += 1
            print(r["rid"], "|", (r.get("label") or "")[:90], "|", sorted(set(x.lower() for x in m))[:5], "|", (r.get("source") or {}).get("file", "")[-60:], (r.get("source") or {}).get("line"))
print("total matches", seen)
