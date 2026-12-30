import glob, json, re
pats = [r"67,995", r"26,461,631", r"549,120", r"952,380", r"26,040", r"24,000", r"3,576", r"7,438,784,639", r"1,771,561", r"SHADOW_ANCHOR", r"Phase 5", r"Sister-Tray Phase", r"2 and 11 relation", r"PhaseLock", r"b_2 ?= ?S", r"b_\{?2\}? ?= ?S", r"22-state", r"hook", r"9,636", r"289,369,080", r"mod 9", r"1,501,500", r"1\.50M", r"26\.46"]
rx = re.compile("|".join(pats), re.I)
for f in sorted(glob.glob("/tmp/claude-0/s/331309591101/scratchpad/collect/*.records.jsonl")):
    for ln in open(f, encoding="utf-8"):
        if not ln.strip(): continue
        r = json.loads(ln)
        text = (r.get("statement") or "") + " " + (r.get("label") or "") + " " + (r.get("anchor") or "")
        m = rx.findall(text)
        if m:
            print(r["rid"], "|", (r.get("label") or "")[:100], "|", sorted(set(x.lower() for x in m))[:4], "|", (r.get("source") or {}).get("file", "")[-50:], (r.get("source") or {}).get("line"))
