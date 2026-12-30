import json, re, sys
pats = sys.argv[1:]
rx = re.compile("|".join(pats), re.I)
n = 0
for ln in open("/tmp/claude-0/s/331309591101/scratchpad/register/records.jsonl", encoding="utf-8"):
    if not ln.strip():
        continue
    r = json.loads(ln)
    text = " ".join(str(r.get(k) or "") for k in ("statement", "label", "anchor", "name", "note", "lane_quote", "test_hint"))
    m = rx.findall(text)
    if m:
        n += 1
        src = r.get("source") or {}
        print(r["rid"], "|", (r.get("kind") or ""), "|", (r.get("label") or "")[:100].replace("\n", " "), "|", sorted(set(x.lower() for x in m))[:4], "|", (src.get("file") or "")[-60:], src.get("line"))
print("matches", n)
