import json, sys
want = set(sys.argv[1:])
for ln in open("/tmp/claude-0/s/331309591101/scratchpad/register/records.jsonl", encoding="utf-8"):
    if not ln.strip():
        continue
    r = json.loads(ln)
    if r["rid"] in want:
        src = r.get("source") or {}
        print("=====", r["rid"], "| kind", r.get("kind"), "| status_norm", r.get("status_norm"), "| lanes_stated", r.get("lanes_stated"), "| family", r.get("family_stated"))
        print("label:", r.get("label"))
        print("statement:", r.get("statement"))
        print("window:", r.get("window"), "| evidence:", r.get("evidence"), "| test_hint:", r.get("test_hint"))
        print("source:", (src.get("file") or "")[-70:], src.get("line"), "| note:", r.get("note"))
