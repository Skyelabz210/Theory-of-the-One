#!/usr/bin/env python3
"""Checkpoint the laws-collection work into the repository branch so that nothing is lost if the session times out.

Usage:  python3 -I ckpt.py --once            one checkpoint now (copy, commit, push)
        python3 -I ckpt.py --loop 900        a checkpoint every 900 seconds until stopped (kill by pid; pid in S/ckpt.pid)
        python3 -I ckpt.py --dry             copy rules only: print what would be copied and the sizes, change nothing
        python3 -I ckpt.py --once --with-register   also copy S/register (the consolidated register; final stages)

What it does: copies the work product from the scratch directory S into a separate git worktree of the repository
(S/ckpt_repo, on local branch ckpt-laws2 when it is created here; an older worktree may still be on ckpt-laws, and the push
sends the worktree's HEAD either way, so the files never appear in the main checkout that the workers grep), under
evidence/current/laws-collection-2026-12-30/, commits, and pushes to origin claude/quirky-meitner-u0xaus.
Never copied: the extracted text of the owner's uploads, the extracted census archive, toolchains, virtual environments, the replay clone,
binary or very large files (listed in SKIPPED_FILES.tsv). JSONL files are copied only when every line parses (a worker may be mid-write).
Exact integers only; no personal data is read or written by this script.
"""
import fcntl, filecmp, glob, hashlib, json, os, shutil, signal, subprocess, sys, time, datetime

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
CK = S + "/ckpt_repo"
# PR #34 (branch claude/quirky-meitner-u0xaus) was merged into main at 19:09:22Z, so later work goes to a new branch cut from the latest main.
# The remote branch name is read from S/work/ckpt_branch.txt (one line) so that a future switch is a configuration change.
BRANCH = next((open(q).read().strip() for q in (S + "/work/ckpt_branch.txt", S + "/ckpt_branch.txt") if os.path.exists(q)), "claude/quirky-meitner-u0xaus")
LOCAL = "ckpt-laws2"
PKGREL = "evidence/current/laws-collection-2026-12-30"
PKG = CK + "/" + PKGREL
LOG = S + "/ckpt.log"
MAXF = 8 * 1024 * 1024
BINEXT = {".bin", ".u32", ".olean", ".ilean", ".so", ".o", ".a", ".pyc", ".zip", ".gz", ".zst", ".tar", ".png", ".jpg", ".jpeg", ".pdf", ".mp4"}
SKIPDIRS = {"__pycache__", ".lake", "build", "work", "venv", "node_modules", ".git", "scratch_big"}
TRAILER = ("\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01XJQ1YjEg3JF9yqQvMhUoMv\n")
IDENT = ["-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com"]


def log(msg):
    line = "%s %s" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), msg)
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def run(args, cwd=CK, timeout=900):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def setup():
    if os.path.isdir(CK + "/.git") or os.path.exists(CK + "/.git"):
        return True
    run(["git", "fetch", "origin", BRANCH], cwd=REPO)
    run(["git", "worktree", "prune"], cwd=REPO)
    base = "origin/" + BRANCH
    if run(["git", "rev-parse", "--verify", "-q", base], cwd=REPO)[0] != 0:      # a new branch name: start from the latest main
        run(["git", "fetch", "origin", "main"], cwd=REPO)
        base = "origin/main"
    rc, out = run(["git", "worktree", "add", "-b", LOCAL, CK, base], cwd=REPO)
    if rc != 0:
        rc, out = run(["git", "worktree", "add", CK, LOCAL], cwd=REPO)
    log("worktree setup rc %d %s" % (rc, out[:200]))
    return rc == 0


def jsonl_ok(path):
    try:
        with open(path, encoding="utf-8") as f:
            for ln in f:
                if ln.strip():
                    json.loads(ln)
        return True
    except Exception:
        return False


skipped = []


def copy_file(src, dst, rel):
    try:
        sz = os.path.getsize(src)
    except OSError:
        return 0
    ext = os.path.splitext(src)[1].lower()
    if ext in BINEXT or sz > MAXF:
        skipped.append((rel, sz, "binary-or-large"))
        return 0
    if ext == ".jsonl" and not jsonl_ok(src):
        skipped.append((rel, sz, "jsonl-mid-write (kept previous copy)"))
        return 0
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getsize(dst) == sz and filecmp.cmp(src, dst, shallow=False):
        return 0
    shutil.copy2(src, dst)
    return 1


def sync_tree(src, dst, skipdirs=SKIPDIRS, skipfile=None, only=None):
    n = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in skipdirs)
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, src)
            if skipfile and skipfile(rel):
                continue
            if only and not only(rel):
                continue
            n += copy_file(p, os.path.join(dst, rel), os.path.relpath(p, S))
    return n


def collect_progress():
    st = {"shards": {}}
    try:
        sh = json.load(open(S + "/work/shards_all.json"))
    except Exception:
        return st
    tot_r = tot_l = tot_f = done = 0
    for sid, d in sh.items():
        def n(kind):
            p = "%s/collect/%s.%s.jsonl" % (S, sid, kind)
            return sum(1 for x in open(p, encoding="utf-8") if x.strip()) if os.path.exists(p) else 0
        r, l, f = n("records"), n("ledger"), len(d["files"])
        st["shards"][sid] = {"files": f, "ledger_lines": l, "records": r}
        tot_r += r; tot_l += l; tot_f += f; done += (l >= f)
    st.update({"shards_total": len(sh), "shards_ledger_complete": done, "records": tot_r, "ledger_lines": tot_l, "files": tot_f})
    return st


def tests_state():
    out = {}
    for d in sorted(glob.glob(S + "/tests/*/")):
        tid = os.path.basename(d.rstrip("/"))
        if tid.startswith("__") or tid == "replay":
            continue
        out[tid] = {"prereg": os.path.exists(d + "prereg.md"), "out": os.path.exists(d + "out.txt"), "result": os.path.exists(d + "result.json")}
    return out


def checkpoint(with_register=False, dry=False, note=""):
    if dry:
        return _checkpoint(with_register, dry, note)
    with open(S + "/ckpt.lock", "w") as lk:          # one checkpoint at a time (loop and manual runs serialize)
        fcntl.flock(lk, fcntl.LOCK_EX)
        return _checkpoint(with_register, dry, note)


def _checkpoint(with_register=False, dry=False, note=""):
    skipped.clear()
    if not dry and not setup():
        log("worktree not available; nothing done")
        return False
    changed = 0
    if not dry:
        os.makedirs(PKG, exist_ok=True)
    tgt = PKG if not dry else S + "/_ckpt_dry"
    # raw collection: per-shard outputs only (not the collectors' helper scripts)
    changed += sync_tree(S + "/collect", tgt + "/collect", only=lambda r: "/" not in r and r.endswith(".jsonl"))
    # tooling and specs (the workbench); the plugin-skill copies in refs/ are not pushed
    changed += sync_tree(S + "/work", tgt + "/workbench", skipfile=lambda r: r.startswith("refs/SKILL_") or r.startswith("pkg_root/") or r == "virtual.tar.zst")
    # REPORT.md is regenerated from the files of the run before the root documents are copied; a failure only logs
    # and the previous REPORT.md stays (so the pushed package is always a coherent snapshot)
    try:
        rc_i, out_i = run([sys.executable, "-I", S + "/work/index_tests.py"], cwd=S, timeout=300)   # tests/INDEX.md and INDEX.json first
        log("test index rc %d: %s" % (rc_i, out_i.strip().splitlines()[-1][:200] if out_i.strip() else ""))
        rc_r, out_r = run([sys.executable, "-I", S + "/work/make_report.py"], cwd=S, timeout=300)
        log("report generator rc %d: %s" % (rc_r, out_r.strip().splitlines()[-1][:200] if out_r.strip() else ""))
    except Exception as e:
        log("report generator failed (%r); previous REPORT.md kept" % (e,))
    # root documents of the package (README, RESUME) and the one archive allowed through the binary filter
    changed += sync_tree(S + "/work/pkg_root", tgt, skipdirs=SKIPDIRS)
    vt = S + "/work/virtual.tar.zst"
    if os.path.exists(vt) and os.path.getsize(vt) < 40 * 1024 * 1024:
        dst = tgt + "/workbench/virtual.tar.zst"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not (os.path.exists(dst) and filecmp.cmp(vt, dst, shallow=False)):
            shutil.copy2(vt, dst); changed += 1
    # tests: preregistrations, scripts, outputs, results, replay receipts (not scratch binaries / Lean builds)
    changed += sync_tree(S + "/tests", tgt + "/tests")
    changed += sync_tree(S + "/connections", tgt + "/connections")
    if with_register:
        changed += sync_tree(S + "/register", tgt + "/register")
    # manifests of inputs that are not pushed (names, sizes, sha256 of the extracted text)
    man = []
    for p in sorted(glob.glob(S + "/uploads_txt/*.txt")):
        b = open(p, "rb").read()
        man.append("%s\t%d\t%s" % (os.path.basename(p), len(b), hashlib.sha256(b).hexdigest()))
    if man and not dry:
        with open(PKG + "/workbench/inputs_manifest.tsv", "w") as f:
            f.write("extracted_text_file\tbytes\tsha256\n" + "\n".join(man) + "\n")
    if dry:
        tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(tgt) for f in fs)
        log("dry run: %d files would change, %d bytes under %s, %d skipped" % (changed, tot, tgt, len(skipped)))
        for rel, sz, why in sorted(skipped, key=lambda x: -x[1])[:25]:
            log("  skipped %s (%d bytes, %s)" % (rel, sz, why))
        return True
    st = collect_progress()
    st["tests"] = tests_state()
    st["time_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    st["skipped_files"] = len(skipped)
    st["note"] = note
    with open(PKG + "/STATE.json", "w") as f:
        json.dump(st, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(PKG + "/SKIPPED_FILES.tsv", "w") as f:
        f.write("path_under_scratch\tbytes\treason\n" + "".join("%s\t%d\t%s\n" % x for x in sorted(skipped)))
    run(["git", "add", "-A", PKGREL])
    rc, out = run(["git", "status", "--porcelain", PKGREL])
    if not out.strip():
        log("checkpoint: nothing changed")
        return True
    nt = sum(1 for v in st["tests"].values() if v["result"])
    msg = ("Checkpoint: laws collection work in progress (%s)\n\n"
           "shards ledger-complete %d of %d, records %d, ledger lines %d of %d files; tests with result.json %d of %d dirs.\n%s"
           % (st["time_utc"], st.get("shards_ledger_complete", 0), st.get("shards_total", 0), st.get("records", 0),
              st.get("ledger_lines", 0), st.get("files", 0), nt, len(st["tests"]), (note + "\n") if note else ""))
    rc, out = run(["git"] + IDENT + ["commit", "-q", "-m", msg + TRAILER])
    log("commit rc %d %s" % (rc, out[:160]))
    if rc != 0:
        return False
    return push()


def push():
    delay = 4
    for attempt in range(1, 6):
        rc, out = run(["git", "push", "-u", "origin", "HEAD:%s" % BRANCH])   # HEAD, not LOCAL: a worktree made by an older version sits on ckpt-laws
        if rc == 0:
            rc2, head = run(["git", "rev-parse", "--short", "HEAD"])
            log("pushed %s (attempt %d)" % (head, attempt))
            return True
        log("push attempt %d failed: %s" % (attempt, out[-300:].replace("\n", " | ")))
        if "rejected" in out or "non-fast-forward" in out or "fetch first" in out:
            rcf, o = run(["git", "fetch", "origin", BRANCH])
            rcm, o2 = run(["git"] + IDENT + ["merge", "--no-edit", "FETCH_HEAD"])
            log("fetch rc %d, merge rc %d %s" % (rcf, rcm, o2[-160:].replace("\n", " | ")))
            if rcm != 0:
                run(["git", "merge", "--abort"])
                return False
        time.sleep(delay)
        delay *= 2
    return False


def main():
    a = sys.argv[1:]
    wr = "--with-register" in a
    note = ""
    if "--note" in a:
        note = a[a.index("--note") + 1]
    if "--dry" in a:
        checkpoint(wr, dry=True)
    elif "--loop" in a:
        every = int(a[a.index("--loop") + 1])
        with open(S + "/ckpt.pid", "w") as f:
            f.write(str(os.getpid()))
        stop = []
        signal.signal(signal.SIGTERM, lambda *x: stop.append(1))
        log("checkpoint loop started, every %d s, pid %d" % (every, os.getpid()))
        while not stop:
            try:
                checkpoint(wr)
            except Exception as ex:
                log("checkpoint error: %r" % (ex,))
            for _ in range(every):
                if stop:
                    break
                time.sleep(1)
        log("checkpoint loop stopped")
    else:
        ok = checkpoint(wr, note=note)
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
