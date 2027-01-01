#!/usr/bin/env python3
"""Checker for a test directory S/tests/<TID>/: prints OK or NOT OK with reasons. Exact integers only.
Usage: python3 -I check_result.py <TID> [<TID> ...]"""
import ast, hashlib, json, os, re, sys

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = S + "/tests"
STATUS = re.compile(r"^(PASS|FAIL|BLOCKED\(.+\)|NOT_RUN\(.+\))$", re.S)
BASIS = {"STATED", "COMPUTED", "MENTIONED", "HYPOTHESIS"}
DAGST = {"PENDING", "PASS", "FAIL", "BLOCKED"}
FLOAT = re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check(tid):
    d = "%s/%s" % (T, tid)
    errs = []
    for f in ("prereg.md", "run.py", "out.txt", "run_meta.json", "result.json"):
        if not os.path.exists("%s/%s" % (d, f)):
            errs.append("missing file " + f)
    if errs:
        return errs
    rows = [l.rstrip("\n").split("\t") for l in open(T + "/PREREG_LOG.tsv")]
    mine = [r for r in rows if r[1] == tid]
    if not mine:
        errs.append("prereg not registered in PREREG_LOG.tsv")
    elif mine[-1][2] != sha(d + "/prereg.md"):
        errs.append("prereg.md changed after registration")
    meta = json.load(open(d + "/run_meta.json"))
    if mine and meta.get("prereg_sha256") != mine[-1][2]:
        errs.append("run_meta prereg hash differs from the registered hash")
    if meta.get("rc") not in (0, 1):
        errs.append("run exit status %r (expected 0, or 1 when the test reports FAIL nodes)" % meta.get("rc"))
    try:
        r = json.load(open(d + "/result.json"))
    except Exception as e:
        return errs + ["result.json does not parse: %s" % e]
    if r.get("tid") != tid:
        errs.append("result.json tid mismatch")
    if r.get("run_kind") not in ("CRAM run", "offline exact-integer batch"):
        errs.append("run_kind must be 'CRAM run' or 'offline exact-integer batch'")
    if r.get("prereg_sha256") != sha(d + "/prereg.md"):
        errs.append("result.json prereg_sha256 does not equal the sha256 of prereg.md")
    crit = r.get("criteria")
    if not isinstance(crit, list) or not crit:
        errs.append("criteria empty")
        crit = []
    ids = set()
    out = open(d + "/out.txt", encoding="utf-8", errors="replace").read()
    for c in crit:
        for k in ("id", "claim", "status", "window", "observed"):
            if not c.get(k) and c.get(k) != 0:
                errs.append("criterion %s lacks %s" % (c.get("id"), k))
        if c.get("id") in ids:
            errs.append("duplicate criterion id " + str(c.get("id")))
        ids.add(c.get("id"))
        if not STATUS.match(str(c.get("status", ""))):
            errs.append("criterion %s bad status %r" % (c.get("id"), c.get("status")))
        if c.get("status") == "PASS" and str(c.get("observed", ""))[:60].strip() and not any(
                tok in out for tok in re.findall(r"\d[\d,]*", str(c.get("observed")))[:3] or [""]):
            errs.append("criterion %s PASS but none of its first numbers appear in out.txt" % c.get("id"))
    for c in r.get("connections", []) or []:
        if c.get("basis") not in BASIS:
            errs.append("connection with bad basis %r" % c.get("basis"))
        if not (c.get("edge") and (c["edge"].get("lanes") or c["edge"].get("family"))):
            errs.append("connection lacks edge.lanes or edge.family")
        if c.get("test") and c["test"] not in ids:
            errs.append("connection cites unknown criterion %s" % c["test"])
    for n in r.get("dag", []) or []:
        for k in ("id", "claim", "test", "inputs", "gate", "status", "next"):
            if not n.get(k):
                errs.append("dag node %s lacks %s" % (n.get("id"), k))
        if n.get("status") not in DAGST:
            errs.append("dag node %s bad status" % n.get("id"))
    if not isinstance(r.get("frictions", []), list):
        errs.append("frictions must be a list")
    # exactness of the script itself
    src = open(d + "/run.py", encoding="utf-8").read()
    body = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith("#"))
    if re.search(r"\bfloat\(|\bmath\.(sqrt|log|exp|sin|cos|floor|ceil)|np\.float|dtype=float|\bimport\s+random\b", body):
        errs.append("run.py uses a float/math/random call (A1): label it baseline in prereg or remove it")
    try:
        tree = ast.parse(src)
        fl = sorted({n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)})
        baseline = "BASELINE ONLY" in (ast.get_docstring(tree) or "") or bool(re.search(r"^\s*#\s*BASELINE ONLY\b", src, re.M))
    except SyntaxError:
        fl, baseline = [], False
    if fl and not baseline:
        errs.append("run.py has float literals on lines %s (A1): use integers or Fractions, or declare the script a baseline with a comment line '# BASELINE ONLY' or 'BASELINE ONLY' in its docstring (and say so in prereg.md)" % fl[:8])
    if re.search(r"pow\([^()]*,\s*[^()]*-\s*2\s*,", body) and "MUTANT" not in body.upper():
        errs.append("run.py contains a Fermat inverse pow(x, m-2, m) outside a clearly named MUTANT control")
    if re.search(r"\bgarner\b|\bmixed_radix\b|\bdyncrt\b", body, re.I) and "NEGATIVE" not in body.upper():
        errs.append("run.py mentions Garner/mixed radix/DynCRT outside a negative control")
    return errs


bad = 0
for tid in sys.argv[1:]:
    e = check(tid)
    if e:
        bad += 1
        print("NOT OK", tid)
        for x in e:
            print("  -", x)
    else:
        print("OK", tid)
sys.exit(1 if bad else 0)
