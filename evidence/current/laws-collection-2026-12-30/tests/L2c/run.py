#!/usr/bin/env python3
"""L2c: kernel-only re-check of the 14 native_decide theorems of UniversalCascade.lean (see prereg.md).
Role: offline exact-integer batch (a Lean compile harness); no S6 reading and no sister is loaded. Integers only (times in ms).
`python3 -I run.py --dry` only writes the generated files and checks the parse; it compiles nothing."""
import concurrent.futures, hashlib, json, os, re, signal, subprocess, sys, time

S = "/tmp/claude-0/s/331309591101/scratchpad"
REPO = "/home/user/Theory-of-the-One"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
REL = "evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean"
LEAN = S + "/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean"
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = HERE + "/work"
LIMIT_S = 900
WORKERS = 2
TWO_AXIOMS = "depends on axioms: [Lean.ofReduceBool, Lean.trustCompiler]"
NO_AXIOMS = "does not depend on any axioms"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def build():
    src = open(REPO + "/" + REL, "rb").read()
    blob = subprocess.run(["git", "-C", REPO, "show", COMMIT + ":" + REL], capture_output=True).stdout
    if blob != src:
        sys.exit("the working file differs from the blob of commit %s" % COMMIT)
    lines = src.decode("utf-8").split("\n")
    pat = re.compile(r"^theorem (\S+) : (.*) := by native_decide$")
    idx = [i for i, l in enumerate(lines) if pat.match(l)]
    if len(idx) != 14:
        sys.exit("expected 14 native_decide theorem lines, found %d" % len(idx))
    header = "\n".join(lines[:idx[0]]) + "\n"
    thms = [(pat.match(lines[i]).group(1), pat.match(lines[i]).group(2), i + 1) for i in idx]
    os.makedirs(WORK, exist_ok=True)
    files = []                                     # (kind, name, path)

    def put(kind, name, theorem_line, axname):
        p = "%s/%s_%s.lean" % (WORK, kind, name)
        open(p, "w", encoding="utf-8").write(header + theorem_line + "\n#print axioms " + axname + "\nend UC\n")
        files.append((kind, name, p))

    for name, stmt, ln in thms:
        put("C", name, "theorem %s : %s := by native_decide" % (name, stmt), name)
        put("K", name, "theorem %s : %s := by decide +kernel" % (name, stmt), name)
    put("M", "m1", "theorem m1 : uvec 10 6 17 = [1, -44, -32, -5056, -227266, -10662761] := by decide +kernel", "m1")
    put("M", "m2", "theorem m2 : checkProp1 30 = false := by decide +kernel", "m2")
    put("M", "m3", "theorem m3 : checkProp1 30 = false := by native_decide", "m3")
    return src, header, thms, files


def lean_run(path):
    t0 = time.monotonic_ns()
    p = subprocess.Popen([LEAN, path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
                         start_new_session=True, cwd=WORK)
    try:
        out, _ = p.communicate(timeout=LIMIT_S)
        rc, to = p.returncode, False
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        rc, to = None, True
    ms = (time.monotonic_ns() - t0) // 10 ** 6
    errs = [l for l in out.splitlines() if re.search(r":\s*error\b|^error\b", l)]
    warns = [l for l in out.splitlines() if re.search(r":\s*warning\b", l)]
    ax = [l for l in out.splitlines() if "axioms" in l and ("depend" in l)]
    return {"rc": rc, "timeout": to, "ms": ms, "n_error_lines": len(errs), "n_warning_lines": len(warns),
            "first_error": (errs[0] if errs else "")[:300], "first_message": out.strip().splitlines()[0][:300] if out.strip() else "",
            "axiom_lines": [a.strip() for a in ax], "out_tail": out[-600:]}


def main():
    src, header, thms, files = build()
    print("input sha256 %s, %d bytes; header %d lines; theorem lines at %s" % (sha(src), len(src), header.count("\n"), [t[2] for t in thms]))
    ver = subprocess.run([LEAN, "--version"], capture_output=True, text=True).stdout.strip()
    print("lean:", ver)
    print("generated %d files in %s (14 control, 14 kernel, 3 mutant)" % (len(files), WORK))
    # L2c.5 statement identity, from the generated text itself
    same = 0
    kp = re.compile(r"^theorem (\S+) : (.*) := by decide \+kernel$")
    for name, stmt, ln in thms:
        t = open("%s/K_%s.lean" % (WORK, name), encoding="utf-8").read().split("\n")
        m = [kp.match(l) for l in t if kp.match(l)]
        if len(m) == 1 and m[0].group(1) == name and m[0].group(2) == stmt:
            same += 1
    print("statement identity: %d of 14 kernel files carry the original name and statement text" % same)
    if "--dry" in sys.argv:
        return 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        res = list(ex.map(lambda f: lean_run(f[2]), files))
    data = {"lean": ver, "input_sha256": sha(src), "statement_identity": same, "runs": {}}
    for (kind, name, p), r in zip(files, res):
        data["runs"]["%s_%s" % (kind, name)] = r
        print("%s_%s rc=%s timeout=%s ms=%d errors=%d warnings=%d axioms=%s" % (kind, name, r["rc"], r["timeout"], r["ms"], r["n_error_lines"],
                                                                            r["n_warning_lines"], "; ".join(r["axiom_lines"])[:160] or "none printed"))
    R = data["runs"]
    names = [t[0] for t in thms]
    # L2c.1
    c_ok = [n for n in names if R["C_" + n]["rc"] == 0 and R["C_" + n]["n_error_lines"] == 0
            and any(TWO_AXIOMS in a for a in R["C_" + n]["axiom_lines"]) and len(R["C_" + n]["axiom_lines"]) == 1]
    # L2c.2
    m_ok = [m for m in ("m1", "m2", "m3") if R["M_" + m]["rc"] not in (0, None) and R["M_" + m]["n_error_lines"] >= 1 and not R["M_" + m]["timeout"]]
    # L2c.3 / L2c.4
    k_ok = [n for n in names if R["K_" + n]["rc"] == 0 and R["K_" + n]["n_error_lines"] == 0 and not R["K_" + n]["timeout"]]
    k_bad = [n for n in names if n not in k_ok]
    ax_ok = [n for n in k_ok if len(R["K_" + n]["axiom_lines"]) == 1 and NO_AXIOMS in R["K_" + n]["axiom_lines"][0]]
    slow = sorted(((R["K_" + n]["ms"], n) for n in names), reverse=True)[:3]
    crit = {
        "L2c.1": ("PASS" if len(c_ok) == 14 else "FAIL",
                  "control files OK %d of 14 (exit 0, no error line, one axiom line equal to [Lean.ofReduceBool, Lean.trustCompiler]); not OK: %s"
                  % (len(c_ok), ", ".join(n for n in names if n not in c_ok) or "none")),
        "L2c.2": ("PASS" if len(m_ok) == 3 else "FAIL", "mutants rejected %d of 3 (%s)" % (len(m_ok), ", ".join(m_ok) or "none")),
        "L2c.3": ("PASS" if len(k_ok) == 14 else "FAIL",
                  "kernel files compiled %d of 14 within %d s; slowest %s; not compiled: %s"
                  % (len(k_ok), LIMIT_S, ", ".join("%s %d ms" % (n, ms) for ms, n in slow),
                     "; ".join("%s (%s)" % (n, "timeout" if R["K_" + n]["timeout"] else (R["K_" + n]["first_error"] or "rc %s" % R["K_" + n]["rc"])) for n in k_bad) or "none")),
        "L2c.4": ("PASS" if len(k_ok) > 0 and len(ax_ok) == len(k_ok) else ("FAIL" if k_ok else "BLOCKED(no kernel file compiled)"),
                  "kernel files with the report 'does not depend on any axioms': %d of %d that compiled; others: %s"
                  % (len(ax_ok), len(k_ok), "; ".join("%s: %s" % (n, "; ".join(R["K_" + n]["axiom_lines"])[:140]) for n in k_ok if n not in ax_ok) or "none")),
        "L2c.5": ("PASS" if same == 14 else "FAIL", "statement text identical in %d of 14 theorem pairs" % same),
    }
    data["criteria"] = {k: {"status": v[0], "observed": v[1]} for k, v in crit.items()}
    for k, v in crit.items():
        print("OBSERVED %s %s: %s" % (k, v[0], v[1]))
    json.dump(data, open(HERE + "/data.json", "w"), indent=1)
    return 0 if all(v[0] == "PASS" for v in crit.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
