#!/usr/bin/env python3
"""L1c: the repository's own gate formal/universal/check_proofs.py applied to UniversalCascade.lean, original and kernel variant (see prereg.md).
Role: offline exact-integer batch (a Lean compile harness plus the repository's checker); no S6 reading and no sister is loaded. Integers only (times in ms).
`python3 -I run.py --dry` only builds the four scratch copies and checks their text; it starts no Lean process."""
import concurrent.futures, difflib, hashlib, json, os, re, shutil, subprocess, sys, time

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
UC_REL = "evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean"
LEAN = S + "/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = HERE + "/work"
RECEIPT = S + "/tests/L1/receipt/verification.json"
LIMIT_S = 1800
THM = re.compile(r"^theorem (\S+) : (.*) := by native_decide$")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True).stdout


def variants_text():
    orig = git("show", COMMIT + ":" + UC_REL).decode("utf-8")
    if orig.encode("utf-8") != open(REPO + "/" + UC_REL, "rb").read():
        sys.exit("working file differs from the blob of commit " + COMMIT)
    lines = orig.split("\n")
    v1, v2 = [], []
    n = 0
    for l in lines:
        m = THM.match(l)
        if m:
            n += 1
            v1 += [l, "#print axioms UC." + m.group(1)]
            v2 += [l.replace(":= by native_decide", ":= by decide +kernel"), "#print axioms UC." + m.group(1)]
        else:
            v1.append(l)
            v2.append(l)
    if n != 14:
        sys.exit("expected 14 theorem lines, found %d" % n)
    cheat = ["theorem cheat_native : checkProp1 30 = true := by native_decide", "#print axioms UC.cheat_native"]
    def put_before_end(ls):
        i = max(j for j, l in enumerate(ls) if l.strip() == "end UC")
        return ls[:i] + cheat + ls[i:]
    return orig, "\n".join(v1), "\n".join(v2), "\n".join(put_before_end(v2))


def build():
    orig, t1, t2, t3 = variants_text()
    tracked = git("ls-files", "formal/universal").decode().split()
    shutil.rmtree(WORK, ignore_errors=True)
    out = {}
    cp0 = open(REPO + "/formal/universal/check_proofs.py", encoding="utf-8").read()
    old = '"UniversalKElimination"]'
    assert cp0.count(old) == 1
    cp1 = cp0.replace(old, '"UniversalKElimination", "UniversalCascade"]')
    for v, uc in (("V0", None), ("V1", t1), ("V2", t2), ("V3", t3)):
        d = "%s/%s/formal/universal" % (WORK, v)
        os.makedirs(d)
        for rel in tracked:
            shutil.copy2(REPO + "/" + rel, d + "/" + os.path.basename(rel))
        if uc is not None:
            open(d + "/check_proofs.py", "w", encoding="utf-8").write(cp1)
            open(d + "/UniversalCascade.lean", "w", encoding="utf-8").write(uc)
        out[v] = d
    return orig, t1, t2, t3, cp0, cp1, out


def run_gate(v, d):
    t0 = time.monotonic_ns()
    p = subprocess.run([sys.executable, "-I", d + "/check_proofs.py", "--lean", LEAN], cwd=d, capture_output=True, text=True, errors="replace", timeout=LIMIT_S)
    ms = (time.monotonic_ns() - t0) // 10 ** 6
    last = [l for l in p.stderr.strip().splitlines() if l.strip()][-1:] or [""]
    rep = None
    if os.path.exists(d + "/verification.json"):
        rep = json.load(open(d + "/verification.json"))
    return {"v": v, "rc": p.returncode, "ms": ms, "stderr_last": last[0][:400], "stdout_head": p.stdout[:200], "report": rep}


def rows(rep):
    return {t["name"]: t["axioms"] for f in rep["files"] for t in f["theorems"]}, {f["file"]: (f["sha256"], f["theorem_count"]) for f in rep["files"]}


def main():
    orig, t1, t2, t3, cp0, cp1, dirs = build()
    # L1c.5 text identities
    v1_minus = "\n".join(l for l in t1.split("\n") if not l.startswith("#print axioms UC."))
    id_a = (v1_minus == orig)
    d12 = [(a, b) for a, b in zip(t1.split("\n"), t2.split("\n")) if a != b]
    id_b = len(t1.split("\n")) == len(t2.split("\n")) and len(d12) == 14 and all(a.replace("native_decide", "decide +kernel") == b for a, b in d12)
    dd = list(difflib.unified_diff(cp0.splitlines(), cp1.splitlines(), lineterm="", n=0))
    id_c = len([l for l in dd if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]) == 2
    print("input UniversalCascade.lean sha256 %s; V1 minus queries equals the original: %s; V1 vs V2 differing lines: %d (tactic only: %s); check_proofs.py changed lines: %d" %
          (sha(orig.encode())[:16], id_a, len(d12), id_b, len([l for l in dd if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))])))
    print("diff of check_proofs.py (V0 -> V1..V3):")
    for l in dd:
        print("  " + l[:240])
    ident = id_a and id_b and id_c
    if "--dry" in sys.argv:
        print("identity checks:", ident)
        return 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        res = list(ex.map(lambda kv: run_gate(*kv), sorted(dirs.items())))
    R = {r["v"]: r for r in res}
    for v in sorted(R):
        r = R[v]
        print("%s rc=%s ms=%d stderr_last=%s" % (v, r["rc"], r["ms"], r["stderr_last"][:200] or "(empty)"))
    rc = json.load(open(RECEIPT))
    rc_rows, rc_files = rows(rc)
    crit = {}
    # L1c.1
    r0 = R["V0"]
    if r0["rc"] == 0 and r0["report"]:
        r0_rows, r0_files = rows(r0["report"])
        eq = (r0["report"]["theorem_declarations"] == 581 and r0_rows == rc_rows and r0_files == rc_files and len(r0_files) == 42)
        crit["L1c.1"] = ("PASS" if eq else "FAIL", "V0 exit %s; declarations %s; files %d; rows equal to the L1 receipt: %s; file sha256 and counts equal: %s" %
                         (r0["rc"], r0["report"]["theorem_declarations"], len(r0_files), r0_rows == rc_rows, r0_files == rc_files))
    else:
        crit["L1c.1"] = ("FAIL", "V0 exit %s; last stderr line: %s" % (r0["rc"], r0["stderr_last"]))
    # L1c.2
    r1 = R["V1"]
    ok1 = r1["rc"] == 1 and r1["stderr_last"].startswith("RuntimeError: Unexpected axioms in UC.") and "Lean.ofReduceBool" in r1["stderr_last"] and "Lean.trustCompiler" in r1["stderr_last"]
    crit["L1c.2"] = ("PASS" if ok1 else "FAIL", "V1 exit %s; last stderr line: %s" % (r1["rc"], r1["stderr_last"]))
    # L1c.3
    r2 = R["V2"]
    if r2["rc"] == 0 and r2["report"]:
        r2_rows, r2_files = rows(r2["report"])
        new = {k: v for k, v in r2_rows.items() if k.startswith("UC.")}
        old_equal = {k: v for k, v in r2_rows.items() if not k.startswith("UC.")} == rc_rows
        ok2 = r2["report"]["status"] == "PASS" and r2["report"]["theorem_declarations"] == 595 and len(new) == 14 and old_equal and all(v == ["propext"] for v in new.values())
        crit["L1c.3"] = ("PASS" if ok2 else "FAIL", "V2 exit %s; status %s; declarations %s; new UC rows %d with axiom list [propext] in %d; the 581 original rows equal the receipt: %s" %
                         (r2["rc"], r2["report"]["status"], r2["report"]["theorem_declarations"], len(new), sum(1 for v in new.values() if v == ["propext"]), old_equal))
    else:
        crit["L1c.3"] = ("FAIL", "V2 exit %s; last stderr line: %s" % (r2["rc"], r2["stderr_last"]))
    # L1c.4
    r3 = R["V3"]
    ok3 = r3["rc"] == 1 and r3["stderr_last"].startswith("RuntimeError: Unexpected axioms in UC.cheat_native") and "Lean.ofReduceBool" in r3["stderr_last"]
    crit["L1c.4"] = ("PASS" if ok3 else "FAIL", "V3 exit %s; last stderr line: %s" % (r3["rc"], r3["stderr_last"]))
    crit["L1c.5"] = ("PASS" if ident else "FAIL", "V1 minus its 14 query lines equals the original: %s; V1 and V2 differ on %d lines, each only by the tactic text: %s; check_proofs.py differs by the one MODULES entry: %s" %
                     (id_a, len(d12), id_b, id_c))
    for k in sorted(crit):
        print("OBSERVED %s %s: %s" % (k, crit[k][0], crit[k][1]))
    json.dump({"runs": {v: {k: x for k, x in R[v].items() if k != "report"} for v in R}, "criteria": {k: {"status": a, "observed": b} for k, (a, b) in crit.items()},
               "input_sha256": sha(orig.encode()), "lean": subprocess.run([LEAN, "--version"], capture_output=True, text=True).stdout.strip(),
               "v2_new_rows": ({k: v for k, v in rows(r2["report"])[0].items() if k.startswith("UC.")} if r2["report"] else {})}, open(HERE + "/data.json", "w"), indent=1)
    return 0 if all(v[0] == "PASS" for v in crit.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
