#!/usr/bin/env python3
"""Mechanical, deterministic extraction of Lean declarations (no interpretation).

For every .lean file listed in work/inventory.tsv (tracked files and extracted archive members) write one JSON line per
theorem/lemma/axiom/def/structure/inductive/instance/abbrev declaration with its fully qualified name, line number and
the signature text up to the first top-level ':=' (or 'where' / 'by' end), plus per-file counts, including a 'sorry'
count outside comments.  Exact integers only.
"""
import json, os, re, collections

REPO = "/home/user/Theory-of-the-One"
S = "/tmp/claude-0/s/331309591101/scratchpad"
WORK = S + "/work"

files = []
for ln in open(WORK + "/inventory.tsv", encoding="utf-8"):
    c = ln.rstrip("\n").split("\t")
    if c[0] in ("shard", "EXCLUDED"):
        continue
    if c[1].endswith(".lean"):
        files.append((c[0], c[1]))

DECL = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable|unsafe|partial|nonrec)\s+)*"
                  r"(theorem|lemma|axiom|def|structure|inductive|class|instance|abbrev|opaque)\b\s*([^\s:({\[]*)")
NS_OPEN = re.compile(r"^\s*namespace\s+([\w.]+)")
NS_END = re.compile(r"^\s*end\s+([\w.]+)")
SEC_OPEN = re.compile(r"^\s*section\b\s*([\w.]*)")
SEC_END = re.compile(r"^\s*end\s*$")


def strip_comments(text):
    out, i, n, depth = [], 0, len(text), 0
    while i < n:
        if text.startswith("/-", i):
            depth += 1
            i += 2
            continue
        if depth and text.startswith("-/", i):
            depth -= 1
            i += 2
            continue
        if depth:
            out.append("\n" if text[i] == "\n" else " ")
            i += 1
            continue
        if text.startswith("--", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


decl_out = open(WORK + "/lean_decls.jsonl", "w")
file_out = open(WORK + "/lean_files.tsv", "w")
file_out.write("shard\tfile\tlines\ttheorems\tlemmas\taxioms\tdefs\tother_decls\tsorry\timports\n")
tot = collections.Counter()
for shard, rel in files:
    path = os.path.join(S, rel) if rel.startswith("virtual/") else os.path.join(REPO, rel)
    try:
        raw = open(path, encoding="utf-8", errors="replace").read()
    except Exception as ex:
        print("skip", rel, ex)
        continue
    code = strip_comments(raw)
    raw_lines = raw.split("\n")
    lines = code.split("\n")
    ns, sections = [], []
    counts = collections.Counter()
    imports = [l.split(None, 1)[1].strip() for l in lines if l.startswith("import ")]
    sorry = len(re.findall(r"\bsorry\b", code))
    i = 0
    while i < len(lines):
        ln = lines[i]
        m = NS_OPEN.match(ln)
        if m:
            ns.append(m.group(1))
            sections.append(("ns", m.group(1)))
            i += 1
            continue
        m = SEC_OPEN.match(ln)
        if m and not NS_OPEN.match(ln):
            sections.append(("sec", m.group(1)))
            i += 1
            continue
        m = NS_END.match(ln)
        if m and sections:
            kind, nm = sections.pop()
            if kind == "ns":
                ns.pop()
            i += 1
            continue
        if SEC_END.match(ln) and sections:
            kind, nm = sections.pop()
            if kind == "ns":
                ns.pop()
            i += 1
            continue
        m = DECL.match(ln)
        if m:
            kind, name = m.group(1), m.group(2)
            # signature: accumulate until ':=' / 'where' / ' by' at end, max 12 lines
            sig, j = [], i
            while j < len(lines) and j < i + 12:
                seg = lines[j]
                sig.append(seg.strip())
                if ":=" in seg or re.search(r"\bwhere\s*$", seg) or re.search(r"\bby\s*$", seg) or re.match(r"^\s*\|", lines[j + 1] if j + 1 < len(lines) else ""):
                    break
                j += 1
            text = " ".join(sig)
            cut = text.find(":=")
            sigtxt = text[:cut].strip() if cut >= 0 else text.strip()
            qual = ".".join(ns + [name]) if name else None
            counts[kind] += 1
            decl_out.write(json.dumps({"shard": shard, "file": rel, "line": i + 1, "kind": kind, "name": name, "qualified": qual,
                                       "sig": sigtxt[:700], "sig_truncated": len(sigtxt) > 700}, ensure_ascii=False) + "\n")
            i += 1
            continue
        i += 1
    other = sum(v for k, v in counts.items() if k not in ("theorem", "lemma", "axiom", "def"))
    file_out.write("\t".join(map(str, [shard, rel, len(raw_lines), counts["theorem"], counts["lemma"], counts["axiom"], counts["def"], other, sorry, ";".join(imports)])) + "\n")
    for k, v in counts.items():
        tot[k] += v
    tot["sorry"] += sorry
    tot["files"] += 1
decl_out.close()
file_out.close()
print("lean files:", tot["files"], dict(tot))
