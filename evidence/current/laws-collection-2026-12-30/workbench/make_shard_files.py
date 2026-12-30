#!/usr/bin/env python3
"""Write per-shard file lists, the unified shard table (work/shards_all.json) and per-shard Lean declaration subsets."""
import glob, json, os

S = "/tmp/claude-0/s/331309591101/scratchpad"
W = S + "/work"
REPO = "/home/user/Theory-of-the-One"
UP = S + "/uploads_txt/"

shards = json.load(open(W + "/shards.json"))
allsh = {}
for sid, sh in shards.items():
    files = [(S + "/" + f) if f.startswith("virtual/") else (REPO + "/" + f) for f in sh["files"]]
    allsh[sid] = {"kind": "repo", "files": files, "ranges": {}, "bytes": sh["bytes"], "weighted": sh["weighted"], "groups": sh["groups"]}

REG = UP + "76fe3f32-Working_laws_mock_theta_closure_structure_and_the_star_lattice.txt"
census = sorted(p for p in glob.glob(S + "/emission_census_zip/**/*", recursive=True) if os.path.isfile(p))
U = {
    "U01-register-I-IV": {"files": [REG], "ranges": {REG: [1, 744]}},
    "U02-register-V-VII": {"files": [REG], "ranges": {REG: [745, 1496]}},
    "U03-fifth-operator": {"files": [UP + "2b252e83-5th_operator_dec_30.txt"], "ranges": {}},
    "U04-prime-family": {"files": [UP + "e64003ed-Prime_family_forced.txt"], "ranges": {}},
    "U05-fifth2-offbyone": {"files": [UP + "d55a71ce-5th_2.txt", UP + "8471fae9-Off_by_one.txt"], "ranges": {}},
    "U06-briefing-cascade": {"files": [UP + "fcbbc6f5-Briefing_document.txt", UP + "4c4150a3-universal_cascade_corrected.txt"], "ranges": {}},
    "U07-emission-census": {"files": census, "ranges": {}},
}
for sid, d in U.items():
    d["kind"] = "upload"
    d["bytes"] = sum(os.path.getsize(f) for f in d["files"])
    allsh[sid] = d

os.makedirs(W + "/shards", exist_ok=True)
os.makedirs(W + "/lean_by_shard", exist_ok=True)
for sid, d in allsh.items():
    with open(W + "/shards/%s.files" % sid, "w") as f:
        for p in d["files"]:
            f.write(p + "\n")
json.dump(allsh, open(W + "/shards_all.json", "w"), indent=1)

# lean subsets keyed by absolute path
by = {sid: [] for sid in allsh}
for ln in open(W + "/lean_decls.jsonl", encoding="utf-8"):
    r = json.loads(ln)
    f = r["file"]
    r["file"] = (S + "/" + f) if f.startswith("virtual/") else (REPO + "/" + f)
    if r["shard"] in by:
        by[r["shard"]].append(r)
for sid, rows in by.items():
    if rows:
        with open(W + "/lean_by_shard/%s.jsonl" % sid, "w") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
print("shards:", len(allsh), "upload shards:", len(U), "lean subsets:", sum(1 for r in by.values() if r), "census files:", len(census))
