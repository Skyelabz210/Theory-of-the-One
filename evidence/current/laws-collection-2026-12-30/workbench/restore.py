#!/usr/bin/env python3
"""Rebuild the scratch layout of the laws collection from the checkpoint folder, in a fresh container.

Usage:  python3 -I restore.py --scratch DIR [--package PKGDIR] [--repo REPO_CHECKOUT_PATH]
  DIR      the new scratch directory (created if missing); every path in the restored scripts and records is rewritten to it
  REPO_CHECKOUT_PATH  where the repository is checked out in the new container, if not /home/user/Theory-of-the-One (paths in records are rewritten to it)
  PKGDIR   the checkpoint folder (default: the folder that holds this script's parent, i.e. evidence/current/laws-collection-2026-12-30)

It copies the root documents (README.md, REPORT.md, RESUME.md, STATE.json, SKIPPED_FILES.tsv) -> DIR/work/pkg_root, workbench/ -> DIR/work, collect/ -> DIR/collect, tests/ -> DIR/tests, connections/ -> DIR/connections, register/ -> DIR/register
(when present), unpacks workbench/virtual.tar.zst -> DIR/virtual, and rewrites the old scratch path inside text files
(except prereg.md: those are hash-bound by tests/PREREG_LOG.tsv).
It does NOT restore what was never pushed (see RESUME.md section 3): the uploaded documents, the extracted census archive, the Lean toolchain,
the Python virtual environment and the replay clone of the repository.  Exact integers only; no network access.
"""
import os, shutil, subprocess, sys

OLD = "/tmp/claude-0/s/331309591101/scratchpad"
OLD_REPO = "/home/user/Theory-of-the-One"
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
    pr = os.path.join(new, "work", "pkg_root")            # the root documents: ckpt.py and make_report.py read and write them here
    os.makedirs(pr, exist_ok=True)
    for fn in ("README.md", "REPORT.md", "RESUME.md", "STATE.json", "SKIPPED_FILES.tsv"):
        if os.path.exists(os.path.join(pkg, fn)):
            shutil.copy2(os.path.join(pkg, fn), os.path.join(pr, fn))
            n += 1
    print("copied", n, "files into", new)
    vt = os.path.join(new, "work", "virtual.tar.zst")
    if os.path.exists(vt):
        r = subprocess.run(["bash", "-c", 'set -o pipefail; zstd -d -c "$0" | tar -x -C "$1"', vt, new], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.isdir(os.path.join(new, "virtual")):
            print("ERROR: could not unpack work/virtual.tar.zst (is zstd installed? apt-get install zstd): " + (r.stderr or "")[-300:])
            sys.exit(1)
        print("unpacked virtual/ ->", os.path.join(new, "virtual"))
    repo_new = os.path.abspath(a[a.index("--repo") + 1]) if "--repo" in a else OLD_REPO
    if new != OLD or repo_new != OLD_REPO:
        m = 0
        for sub in ("work", "collect", "tests", "connections", "register", "virtual"):
            for root, dirs, files in os.walk(os.path.join(new, sub)):
                for fn in files:
                    p = os.path.join(root, fn)
                    ext = os.path.splitext(fn)[1].lower()
                    if ext not in TEXT and not fn.endswith(".meta.txt"):
                        continue
                    if fn == "prereg.md":          # a registered preregistration is bound by its sha256: never rewrite it
                        continue
                    try:
                        b = open(p, "rb").read()
                    except OSError:
                        continue
                    b2 = b.replace(OLD.encode(), new.encode()).replace(OLD_REPO.encode(), repo_new.encode())
                    if b2 != b:
                        open(p, "wb").write(b2); m += 1
        print("rewrote the old scratch path / repository path in", m, "files")
    ri = os.path.join(new, "work", "restore_inputs.py")
    if os.path.exists(ri):
        print("-- inputs that are not pushed (the owner's uploads and the census archive):")
        sys.stdout.flush()
        subprocess.run([sys.executable, "-I", ri, "--check", "--scratch", new])
    mr = os.path.join(new, "work", "make_refs.py")
    if os.path.exists(mr):
        print("-- reference copies of the two plugin skills (work/refs/SKILL_*.md):")
        sys.stdout.flush()
        subprocess.run([sys.executable, "-I", mr, "--scratch", new])
    print("done. Next: RESUME.md section 2 step 3 (inputs that are not pushed), then section 3 (resume the stages).")


if __name__ == "__main__":
    main()
