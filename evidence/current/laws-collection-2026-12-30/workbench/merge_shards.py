#!/usr/bin/env python3
"""Merge UNSTARTED repo shards (no records, no ledger lines) into fewer, larger shards (owner request 2026-12-31: fewer agents).
Usage: python3 -I merge_shards.py --plan | --apply.   Exact integers only. Started shards are never touched; every old shard's definition is kept in
shard_merges.json and its meta/file list moves to shards/_merged_away/."""
import collections, json, os, re, shutil, sys

S = "/tmp/claude-0/s/331309591101/scratchpad"
W = S + "/work"
CAP = 640000                                   # weighted bytes per merged shard (the original shards were cut at about 450,000)
sh = json.load(open(W + "/shards_all.json"))


def nlines(p):
    try:
        return sum(1 for l in open(p) if l.strip())
    except FileNotFoundError:
        return 0


def unstarted(sid, d):
    return d["kind"] == "repo" and nlines("%s/collect/%s.ledger.jsonl" % (S, sid)) == 0 and nlines("%s/collect/%s.records.jsonl" % (S, sid)) == 0


un = {sid: d for sid, d in sh.items() if unstarted(sid, d) and not sid.startswith("m-")}
fam = lambda sid: "lean" if sid.startswith("lean-") else re.match(r"[a-z]+", sid).group(0)
# best-fit decreasing; a shard heavier than the cap stays alone; families first (a bin keeps one family while it can), leftovers pooled
bins = []
order = sorted(un, key=lambda i: -un[i]["weighted"])
def place(i, same_family):
    w = un[i]["weighted"]
    best = None
    for b in bins:
        if b["w"] + w <= CAP and (not same_family or b["fam"] == fam(i)) and (best is None or b["w"] > best["w"]):
            best = b
    return best
for i in order:
    w = un[i]["weighted"]
    if w >= CAP:
        bins.append({"ids": [i], "w": w, "fam": fam(i)}); continue
    b = place(i, True)
    if b is None:
        bins.append({"ids": [i], "w": w, "fam": fam(i)}); continue
    b["ids"].append(i); b["w"] += w
# second pass: merge small leftover bins across families (never lean with non-lean, never a bin already near the cap)
changed = True
while changed:
    changed = False
    small = sorted([b for b in bins if b["w"] < CAP * 0.62], key=lambda b: b["w"])
    for a in small:
        for c in sorted(bins, key=lambda b: -b["w"]):
            if c is a or (a["fam"] == "lean") != (c["fam"] == "lean"):
                continue
            if a["w"] + c["w"] <= CAP:
                c["ids"] += a["ids"]; c["w"] += a["w"]; bins.remove(a); changed = True; break
        if changed:
            break
bins.sort(key=lambda b: -b["w"])
names = {}
for k, b in enumerate(bins, 1):
    b["name"] = "m-%02d" % k if len(b["ids"]) > 1 else b["ids"][0]            # a shard that stays alone keeps its own id
plan = [{"name": b["name"], "from": sorted(b["ids"]), "weighted": b["w"], "files": sum(len(un[i]["files"]) for i in b["ids"])} for b in bins]
if "--plan" in sys.argv or "--apply" not in sys.argv:
    for p in plan:
        print("%-6s w=%8d files=%4d from %s" % (p["name"], p["weighted"], p["files"], p["from"]))
    print("unstarted shards %d -> %d; started shards untouched: %d" % (len(un), len(plan), len(sh) - len(un)))
    sys.exit(0)

# ---- apply ----
if os.path.exists(W + "/shard_merges.json"):
    sys.exit("shard_merges.json exists: already applied")
shutil.copy(W + "/shards_all.json", W + "/shards_all.before_merge.json")
os.makedirs(W + "/shards/_merged_away", exist_ok=True)
merges = []
for p in plan:
    ids = p["from"]
    if len(ids) == 1:
        continue
    files, groups, byts, wt = [], [], 0, 0
    for i in ids:
        files += un[i]["files"]; groups += un[i]["groups"]; byts += un[i]["bytes"]; wt += un[i]["weighted"]
    sh[p["name"]] = {"kind": "repo", "files": files, "ranges": {}, "bytes": byts, "weighted": wt, "groups": groups, "merged_from": ids}
    types = collections.Counter(os.path.splitext(f)[1] or "(none)" for f in files)
    with open("%s/shards/%s.files" % (W, p["name"]), "w") as f:
        f.write("\n".join(files) + "\n")
    lean = []
    for i in ids:
        lp = "%s/lean_by_shard/%s.jsonl" % (W, i)
        if os.path.exists(lp):
            lean += [l for l in open(lp, encoding="utf-8") if l.strip()]
    lines = ["shard: %s" % p["name"], "kind: repo", "files: %d   bytes: %d" % (len(files), byts), "groups: %s" % ", ".join(groups),
             "file types: %s" % ", ".join("%s=%d" % kv for kv in types.most_common()),
             "merged on 2026-12-31 (owner request: fewer agents) from the unstarted shards: %s; the file list is the concatenation, in that order" % ", ".join(ids)]
    if any(f.startswith(S + "/virtual/") for f in files):
        lines.append("note: some files are under S/virtual/ (extracts of archives, pdf, docx of the repo); origin map: %s/virtual_index.tsv" % W)
    if lean:
        with open("%s/lean_by_shard/%s.jsonl" % (W, p["name"]), "w", encoding="utf-8") as f:
            f.writelines(lean)
        nf = len({json.loads(l)["file"] for l in lean})
        lines.append("lean declarations (mechanical, do not retype): %s/lean_by_shard/%s.jsonl  (%d declarations in %d .lean files)" % (W, p["name"], len(lean), nf))
    open("%s/shards/%s.meta.txt" % (W, p["name"]), "w").write("\n".join(lines) + "\n")
    for i in ids:
        for ext in (".files", ".meta.txt"):
            src = "%s/shards/%s%s" % (W, i, ext)
            if os.path.exists(src):
                shutil.move(src, "%s/shards/_merged_away/%s%s" % (W, i, ext))
        del sh[i]
    merges.append({"new": p["name"], "from": ids, "files": len(files), "weighted": wt, "lean_decls": len(lean)})
json.dump(sh, open(W + "/shards_all.json", "w"), indent=1)
json.dump({"date": "2026-12-31", "reason": "owner request: reduce agents by 30%", "cap_weighted": CAP, "merges": merges,
           "backup": "shards_all.before_merge.json (kept in the workbench)"}, open(W + "/shard_merges.json", "w"), indent=1)
print("applied:", len(merges), "merged shards;", "total shards now", len(sh))
