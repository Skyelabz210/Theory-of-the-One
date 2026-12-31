#!/usr/bin/env python3
"""Three-way merge of another session's work (PR 37, branch claude/laws-collection-continue) into the scratch work area.

Why: the checkpoint copies the scratch area over the package folder.  Another session continued the collection from the
pushed package and pushed its own versions of tests, connections and tool fixes.  A plain copy would overwrite them (and
could replace a registered preregistration by a different file).  This script merges first and keeps everything that states
a result or a design: when both sides changed a file, THEIRS (the side that ran to completion and is already published)
stays at the canonical path and MINE is kept next to it under drafts_workflow_a30da171/ (or connections/drafts/).

Usage:  python3 -I reconcile_pr37.py [--apply]        (dry run unless --apply)
Exact text only; no network; reads git objects of the repository checkout, never changes it.
"""
import os, sys, subprocess, hashlib, json

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
PK = "evidence/current/laws-collection-2026-12-30"
BASE = "f144741"      # the last commit that I pushed (PR 35 head)
THEIRS = "429f71a"    # head of PR 37
DRAFTS = "drafts_workflow_a30da171"
APPLY = "--apply" in sys.argv
SPECIAL = {"REPORT.md", "STATE.json", "RESUME.md", "tests/INDEX.md", "tests/INDEX.json", "tests/PREREG_LOG.tsv"}


def git(*a, check=True):
    p = subprocess.run(["git", "-C", REPO] + list(a), capture_output=True)
    if check and p.returncode:
        raise SystemExit("git %s failed: %s" % (" ".join(a), p.stderr.decode()[:300]))
    return p.stdout, p.returncode


def blob(rev, rel):
    out, rc = git("show", "%s:%s/%s" % (rev, PK, rel), check=False)
    return out if rc == 0 else None


def local(rel):
    if rel.startswith(("tests/", "connections/", "collect/")):
        return os.path.join(S, rel)
    if rel.startswith("workbench/"):
        return os.path.join(S, "work", rel[len("workbench/"):])
    return os.path.join(S, "work", "pkg_root", rel)


def draft_path(rel):
    d, f = os.path.split(rel)
    if rel.startswith("connections/"):
        return os.path.join(S, "connections", "drafts", f.replace(".jsonl", ".workflow_a30da171.jsonl"))
    return os.path.join(S, d, DRAFTS, f)


def sha(b):
    return hashlib.sha256(b).hexdigest()[:8]


def main():
    out, _ = git("ls-tree", "-r", "--name-only", THEIRS, "--", PK)
    rels = [l[len(PK) + 1:] for l in out.decode().split("\n") if l]
    plan = []
    # tests whose result.json comes from the other session (absent or different here): the whole folder follows THEIRS, so a
    # result is never paired with an output file of a different run
    T = set()
    for rel in rels:
        if rel.startswith("tests/") and rel.endswith("/result.json"):
            loc0 = local(rel)
            if not os.path.exists(loc0) or open(loc0, "rb").read() != blob(THEIRS, rel):
                T.add(rel.split("/")[1])
    print("tests whose result comes from the other session:", sorted(T))
    for rel in rels:
        if rel in SPECIAL or not rel.startswith(("tests/", "connections/", "workbench/")):
            continue
        if rel.startswith("workbench/") and rel.endswith(("virtual.tar.zst",)):
            continue
        t = blob(THEIRS, rel)
        b = blob(BASE, rel)
        loc = local(rel)
        m = open(loc, "rb").read() if os.path.exists(loc) else None
        if m == t:
            act = "same"
        elif m is None:
            act = "copy_theirs"
        elif b is not None and m == b:
            act = "take_theirs"            # I never changed it since the push
        elif rel.startswith("tests/") and rel.split("/")[1] in T:
            act = "conflict_theirs_canonical_mine_kept"
        elif b is not None and t == b and not rel.endswith("prereg.md"):
            act = "keep_mine"              # only I changed it
        elif rel == "workbench/ckpt.py":
            act = "patch_ckpt"
        else:
            act = "conflict_theirs_canonical_mine_kept"
        plan.append((act, rel, loc, t, m))
    counts = {}
    for act, rel, loc, t, m in plan:
        counts[act] = counts.get(act, 0) + 1
    print("plan:", json.dumps(counts, sort_keys=True))
    for act, rel, loc, t, m in plan:
        if act not in ("same", "copy_theirs"):
            print("  %-36s %s  (mine %s, theirs %s)" % (act, rel, sha(m) if m is not None else "-", sha(t)))
    if not APPLY:
        print("dry run: nothing written")
        return 0
    for act, rel, loc, t, m in plan:
        if act in ("same", "keep_mine"):
            continue
        if act == "patch_ckpt":
            d, _ = git("diff", BASE, THEIRS, "--", "%s/%s" % (PK, rel))
            pp = os.path.join(S, "_ckpt.patch")
            open(pp, "wb").write(d)
            r = subprocess.run(["patch", loc, pp], capture_output=True)
            print("patch ckpt.py rc", r.returncode, r.stdout.decode().strip()[:200], r.stderr.decode().strip()[:200])
            if r.returncode:
                raise SystemExit("patch failed")
            continue
        if act == "conflict_theirs_canonical_mine_kept":
            dp = draft_path(rel)
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            open(dp, "wb").write(m)
            print("kept mine ->", os.path.relpath(dp, S))
        os.makedirs(os.path.dirname(loc), exist_ok=True)
        open(loc, "wb").write(t)
    # the append-only preregistration log: union by line, ordered by timestamp, nothing dropped
    lp = os.path.join(S, "tests", "PREREG_LOG.tsv")
    mine = open(lp, encoding="utf-8").read().splitlines()
    base = (blob(BASE, "tests/PREREG_LOG.tsv") or b"").decode().splitlines()
    theirs = blob(THEIRS, "tests/PREREG_LOG.tsv").decode().splitlines()
    seen, merged = set(), []
    for line in base + theirs + mine:
        if line and line not in seen:
            seen.add(line)
            merged.append(line)
    head = [l for l in merged if not l[:4].isdigit()]
    body = sorted([l for l in merged if l[:4].isdigit()], key=lambda l: l.split("\t")[0])
    if APPLY:
        open(lp, "w", encoding="utf-8").write("\n".join(head + body) + "\n")
    print("PREREG_LOG lines: base %d, theirs %d, mine %d -> union %d" % (len(base), len(theirs), len(mine), len(head + body)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
