#!/usr/bin/env python3
"""Deterministic inventory + shard assignment for the laws collection (exact integers only).

Reads work/all_files.tsv (size<TAB>path for every tracked file at HEAD), expands archives and documents into
virtual text files (never executes anything, never unpickles), assigns every file to exactly one collection shard,
and writes work/inventory.tsv, work/shards.json, work/virtual_index.tsv, work/upload_dedupe.tsv.
"""
import collections, glob, hashlib, json, os, re, subprocess, sys, zipfile

REPO = "/home/user/Theory-of-the-One"
S = "/tmp/claude-0/s/331309591101/scratchpad"
WORK = S + "/work"
VIRT = S + "/virtual"
UPLOADS = "/root/.claude/uploads/119733fb-1791-5d26-b4b6-ce713e49e87e"

rows = []
for ln in open(WORK + "/all_files.tsv", encoding="utf-8", errors="replace"):
    sz, p = ln.rstrip("\n").split("\t", 1)
    rows.append((int(sz), p))
rows.sort(key=lambda r: r[1])

BIN_EXT = {".u32", ".png", ".pkl", ".zip", ".pdf", ".docx", ".svg"}
WPCT = {".md": 100, ".txt": 100, ".lean": 100, ".tex": 100, ".py": 70, ".c": 70, ".h": 70, ".cjs": 50, ".mjs": 50, ".js": 50,
        ".sh": 70, ".patch": 70, ".diff": 70, ".orig": 70, ".json": 30, ".jsonl": 30, ".log": 30, ".out": 30, ".csv": 10,
        ".tsv": 10, ".sha256": 10, ".toml": 50, ".yaml": 50, ".yml": 50, "": 50, ".inc": 50}
TEXT_MEMBER_EXT = {".md", ".txt", ".py", ".json", ".jsonl", ".csv", ".tsv", ".lean", ".yaml", ".yml", ".toml", ".sh", ".c", ".h",
                   ".tex", ".log", ".patch", ".diff", ".out", ".js", ".cjs", ".mjs", ".sha256", ""}


def ext(p):
    return os.path.splitext(p)[1].lower()


# ---------------------------------------------------------------- virtual files (archives and documents)
virtual = []  # (virtual_rel_path, origin_repo_path, member, size)


def safe_member(name):
    n = os.path.normpath(name)
    return not (n.startswith("/") or n.startswith("..") or "/../" in n or n == ".")


os.makedirs(VIRT, exist_ok=True)
for sz, p in rows:
    e = ext(p)
    src = os.path.join(REPO, p)
    base = "virtual/" + p.replace("/", "__")
    if e == ".zip":
        try:
            zf = zipfile.ZipFile(src)
        except Exception as ex:
            print("zip error", p, ex)
            continue
        for info in zf.infolist():
            if info.is_dir() or not safe_member(info.filename):
                continue
            if ext(info.filename) not in TEXT_MEMBER_EXT or info.file_size > 5_000_000:
                continue
            out = os.path.join(VIRT, p.replace("/", "__"), info.filename)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with zf.open(info) as fi, open(out, "wb") as fo:
                fo.write(fi.read())
            virtual.append((os.path.relpath(out, S), p, info.filename, info.file_size))
    elif e == ".pdf":
        out = os.path.join(VIRT, p.replace("/", "__") + ".txt")
        r = subprocess.run(["pdftotext", "-layout", src, out], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(out):
            virtual.append((os.path.relpath(out, S), p, "(pdftotext)", os.path.getsize(out)))
    elif e == ".docx":
        out = os.path.join(VIRT, p.replace("/", "__") + ".txt")
        r = subprocess.run(["pandoc", "-t", "plain", "--wrap=none", "-o", out, src], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(out):
            virtual.append((os.path.relpath(out, S), p, "(pandoc)", os.path.getsize(out)))

with open(WORK + "/virtual_index.tsv", "w") as f:
    for v in virtual:
        f.write("\t".join(map(str, v)) + "\n")

# ---------------------------------------------------------------- upload dedupe against tracked files
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


repo_hash = collections.defaultdict(list)
for sz, p in rows:
    if sz < 60_000_000:
        repo_hash[sha(os.path.join(REPO, p))].append(p)
with open(WORK + "/upload_dedupe.tsv", "w") as f:
    for up in sorted(glob.glob(UPLOADS + "/*")):
        h = sha(up)
        f.write("\t".join([os.path.basename(up), str(os.path.getsize(up)), h, ";".join(repo_hash.get(h, [])) or "-"]) + "\n")

# ---------------------------------------------------------------- grouping
def group(p):
    parts = p.split("/")
    top = parts[0]
    if len(parts) == 1:
        return "root"
    if top == "docs":
        return "docs-reviews" if parts[1] == "reviews" else "docs-misc"
    if top == ".agents":
        return "skills"
    if top == "tools":
        return "tools"
    if top == "formal":
        if len(parts) > 2 and parts[1] == "universal":
            return "lean-universal"
        return "formal-misc"
    if top == "adapters":
        return "lean-adapters-" + parts[1]
    if top == "foundations":
        return "foundations"
    if top == "evidence":
        if len(parts) == 2:
            return "ev-top"
        if parts[1] == "historical":
            return "ev-historical"
        if parts[1] == "current":
            if len(parts) == 3:
                return "ev-cur-top"
            d = parts[2]
            sub = parts[3] if len(parts) > 4 else "(files)"
            if d == "ramanujan-collected-papers-2026-12-26":
                return "rcp-source-raw" if parts[3] == "source" else "rcp-" + (parts[3] if len(parts) > 4 else "root")
            if d == "open-nodes-2026-12-26":
                return "on-" + sub
            if d == "cram-research-cycle":
                return "crc-" + sub
            if d == "remainder-study-2026-12-23":
                return "rs-" + sub
            return "ev-" + d
        return "ev-other"
    return "other"


GROUP_OF = {}
FILES_OF = collections.defaultdict(list)  # group -> [(path, bytes, kind)]
for sz, p in rows:
    g = group(p)
    kind = "binary" if ext(p) in BIN_EXT else "text"
    GROUP_OF[p] = g
    FILES_OF[g].append((p, sz, kind))
virtual_dup = []
seen_virtual = {}
for vp, origin, member, size in virtual:
    g = GROUP_OF[origin]
    vh = sha(os.path.join(S, vp))
    if vh in repo_hash:
        virtual_dup.append((vp, size, "dup-of-tracked-file: " + repo_hash[vh][0]))
        continue
    if vh in seen_virtual:
        virtual_dup.append((vp, size, "dup-of-virtual-file: " + seen_virtual[vh]))
        continue
    seen_virtual[vh] = vp
    FILES_OF[g].append((vp, size, "virtual"))

# ---------------------------------------------------------------- shard plan
# (prefix, ordered group list or group-prefix match, weighted cap in bytes)
def match(prefix_list):
    out = []
    for pfx in prefix_list:
        if pfx.endswith("*"):
            out += sorted(g for g in FILES_OF if g.startswith(pfx[:-1]) and g not in out)
        elif pfx in FILES_OF and pfx not in out:
            out.append(pfx)
    return out


PLAN = [
    ("docs-root", ["root", "docs-misc", "ev-top", "ev-cur-top", "ev-historical"], 450_000),
    ("docs-reviews", ["docs-reviews"], 520_000),
    ("skills", ["skills"], 450_000),
    ("tools", ["tools", "formal-misc"], 450_000),
    ("lean-universal", ["lean-universal"], 250_000),
    ("lean-adapters", ["lean-adapters-*"], 450_000),
    ("foundations", ["foundations"], 450_000),
    ("engines", ["ev-lean", "ev-winding-engine", "ev-sister-schedule", "ev-audit", "ev-analytic-shadow", "ev-order34",
                 "ev-continuum-squarelift-observability-2026-12-27", "ev-zeta-partial-sums-2026-12-13"], 450_000),
    ("core-laws", ["ev-working-laws-2026-12-22", "ev-one-series-for-the-seventeen-2026-12-26"], 450_000),
    ("remainder", ["rs-*"], 450_000),
    ("rmt", ["ev-ramanujan-mock-theta-2026-12-13", "ev-profinite-mock-theta"], 450_000),
    ("on", ["on-d8-star-lattice", "on-ramanujan-d1-d4-d9-d10", "on-dresden-venus-table", "on-dresden-white-and-front",
            "ev-dresden-first-pass-2026-12-26", "on-register-d3-d4-d5", "on-t3-apart-rules", "on-d9-codex-numbers",
            "on-ramanujan-cram-runs-d6-d7-d8-d14", "on-lean-d5-d16-squares-step", "on-square-law-files", "on-t5-companion-sums",
            "on-natal-engine-nodes", "on-natal-instant-and-ledgers", "on-d6-d7-shadows", "on-casebook-open-nodes",
            "on-coordinator-independent-checks", "on-edits_at_assembly", "on-(files)"], 450_000),
    ("rcp", ["rcp-root", "rcp-scripts", "rcp-catalog", "rcp-algorithms", "rcp-outputs"], 450_000),
    ("rsc", ["ev-ramanujan-solo-checkoff-2026-12-26"], 450_000),
    ("crc", ["crc-*"], 450_000),
    ("evmisc", ["ev-compendium-audit", "ev-quantum-radial", "ev-universal-cascade-2026-12-27",
                "ev-cram-architecture-walkthrough-2026-12-15", "ev-merge-crank-parity-stirling-2026-12-16"], 450_000),
]

assigned = set()
shards = collections.OrderedDict()
for prefix, glist, cap in PLAN:
    groups = match(glist)
    cur, curw, k = [], 0, 0

    def flush():
        global cur, curw, k
        if cur:
            k += 1
            shards["%s-%02d" % (prefix, k)] = {"files": cur, "weighted": curw, "groups": sorted({GROUP_OF.get(f[0]) or "virtual" for f in cur})}
        cur, curw = [], 0

    for g in groups:
        items = []
        for p, sz, kind in sorted(FILES_OF[g]):
            if kind == "binary":
                continue
            w = sz * WPCT.get(ext(p), 50) // 100
            items.append((p, sz, kind, w))
        gw = sum(i[3] for i in items)
        if cur and curw + gw > cap and gw <= cap:
            flush()
        if gw > cap:
            flush()
        for it in items:
            if cur and curw + it[3] > cap and curw > 0:
                flush()
            cur.append(it)
            curw += it[3]
        if gw > cap:
            flush()
    flush()
    assigned |= set(g for g in groups)

# binaries and raw-literature
excluded = []
for vp, size, why in virtual_dup:
    excluded.append((vp, size, ".virtual", why))
for g, items in FILES_OF.items():
    for p, sz, kind in items:
        if kind == "binary":
            excluded.append((p, sz, ext(p), "binary-or-figure"))
        elif g == "rcp-source-raw":
            excluded.append((p, sz, ext(p), "raw literature text (Ramanujan Collected Papers 1927 OCR and its per-paper split); claims are collected from the repo catalog instead"))

# every text group must be planned or excluded
unplanned = [g for g in FILES_OF if g not in assigned and g != "rcp-source-raw" and any(i[2] != "binary" for i in FILES_OF[g])]
if unplanned:
    print("UNPLANNED GROUPS:", unplanned)
    sys.exit(1)

with open(WORK + "/inventory.tsv", "w") as f:
    f.write("shard\tpath\tbytes\tkind\tweighted\n")
    for sid, sh in shards.items():
        for p, sz, kind, w in sh["files"]:
            f.write("%s\t%s\t%d\t%s\t%d\n" % (sid, p, sz, kind, w))
    for p, sz, e, why in excluded:
        f.write("EXCLUDED\t%s\t%d\t%s\t0\n" % (p, sz, why))
with open(WORK + "/shards.json", "w") as f:
    json.dump({sid: {"n_files": len(sh["files"]), "bytes": sum(i[1] for i in sh["files"]), "weighted": sh["weighted"],
                     "groups": sh["groups"], "files": [i[0] for i in sh["files"]]} for sid, sh in shards.items()}, f, indent=1)
with open(WORK + "/excluded.tsv", "w") as f:
    for p, sz, e, why in excluded:
        f.write("%s\t%d\t%s\t%s\n" % (p, sz, e, why))

tot_files = sum(len(sh["files"]) for sh in shards.values())
print("shards:", len(shards), " files in shards:", tot_files, " excluded:", len(excluded), " virtual:", len(virtual))
for sid, sh in shards.items():
    print("%-18s files=%4d bytes=%9d weighted=%8d  %s" % (sid, len(sh["files"]), sum(i[1] for i in sh["files"]), sh["weighted"], ",".join(sh["groups"])[:90]))
