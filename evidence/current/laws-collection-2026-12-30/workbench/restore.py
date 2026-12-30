#!/usr/bin/env python3
"""Rebuild the scratch layout of the laws collection from the checkpoint folder, in a fresh container.

Usage:  python3 -I restore.py --scratch DIR [--package PKGDIR]
  DIR      the new scratch directory (created if missing); every path in the restored scripts and records is rewritten to it
  PKGDIR   the checkpoint folder (default: the folder that holds this script's parent, i.e. evidence/current/laws-collection-2026-12-30)

It copies workbench/ -> DIR/work, collect/ -> DIR/collect, tests/ -> DIR/tests, connections/ -> DIR/connections, register/ -> DIR/register
(when present), unpacks workbench/virtual.tar.zst -> DIR/virtual, and rewrites the old scratch path inside text files.
It does NOT restore what was never pushed (see RESUME.md section 3): the uploaded documents, the extracted census archive, the Lean toolchain,
the Python virtual environment and the replay clone of the repository.  Exact integers only; no network access.
"""
import os, shutil, subprocess, sys

OLD = "/tmp/claude-0/s/331309591101/scratchpad"
TEXT = {".py", ".js", ".md", ".tsv", ".txt", ".json", ".jsonl", ".files", ".sh", ".sha256", ".log", ".out", ""}


def main():
    a = sys.argv[1:]
    if "--scratch" not in a:
        print(__doc__); sys.exit(2)
    new = os.path.abspath(a[a.index("--scratch") + 1])
    here = os.path.dirname(os.path.abspath(__file__))
    pkg = os.path.abspath(a[a.index("--package") + 1]) if "--package" in a else os.path.dirname(here)
    plan = [("workbench", "work"), ("collect", "collect"), ("tests", "tests"), ("connections", "connections"), ("register", "register")]
    os.makedirs(new, exist_ok=True)
    n = 0
    for src, dst in plan:
        s, d = os.path.join(pkg, src), os.path.join(new, dst)
        if not os.path.isdir(s):
            print("skip (absent):", src); continue
        for root, dirs, files in os.walk(s):
            for fn in files:
                rel = os.path.relpath(os.path.join(root, fn), s)
                t = os.path.join(d, rel)
                os.makedirs(os.path.dirname(t), exist_ok=True)
                shutil.copy2(os.path.join(root, fn), t)
                n += 1
    print("copied", n, "files into", new)
    vt = os.path.join(new, "work", "virtual.tar.zst")
    if os.path.exists(vt):
        subprocess.run("zstd -d -c %s | tar -x -C %s" % (vt, new), shell=True, check=False)
        print("unpacked virtual/ ->", os.path.join(new, "virtual"))
    if new != OLD:
        m = 0
        for sub in ("work", "collect", "tests", "connections", "register", "virtual"):
            for root, dirs, files in os.walk(os.path.join(new, sub)):
                for fn in files:
                    p = os.path.join(root, fn)
                    ext = os.path.splitext(fn)[1].lower()
                    if ext not in TEXT and not fn.endswith(".meta.txt"):
                        continue
                    try:
                        b = open(p, "rb").read()
                    except OSError:
                        continue
                    if OLD.encode() in b:
                        open(p, "wb").write(b.replace(OLD.encode(), new.encode())); m += 1
        print("rewrote the old scratch path in", m, "files")
    print("done. Next: RESUME.md section 3 (inputs that are not pushed), then section 4 (resume the stages).")


if __name__ == "__main__":
    main()
