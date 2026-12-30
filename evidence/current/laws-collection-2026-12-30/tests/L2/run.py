# L2: Lean sweep of every tracked .lean file outside the L1 modules. Offline exact-integer batch (not a CRAM run).
# Integers only: times are integer ms (time.monotonic_ns // 10**6); no floats, no random module.
# The real repository is read only; every Lean run happens on copies under S/tests/L2/work/.
import hashlib, json, os, re, shutil, subprocess, sys, threading, time, traceback
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

S = "/tmp/claude-0/s/331309591101/scratchpad"
R = "/home/user/Theory-of-the-One"
T = S + "/tests/L2"
W = T + "/work"
LEAN = S + "/lean_toolchain/lean-4.27.0-rc1-linux/bin/lean"
L1LIB = S + "/lean_build/universal/.lake/build/lib/lean"
L1BUILD = S + "/lean_build/universal"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
SMOKE = bool(os.environ.get("L2_SMOKE"))          # debugging switch; unset in the registered run
OUTD = (W + "/smoke_out") if SMOKE else T
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
CORE_ROOTS = ("Init", "Std", "Lean")
EXTERNAL_ROOTS = ("Mathlib", "Batteries", "Aesop", "Qq", "ProofWidgets", "Plausible", "ImportGraph", "LeanSearchClient", "Cli", "KElimination")
TIMEOUT = 300
SEM = threading.Semaphore(2)                       # at most 2 Lean processes at any moment, in every phase
VERDICT = {}
FRICTIONS = []
D = {}                                             # structured results (data.json)


def out(*a):
    print(*a, flush=True)


def ms():
    return time.monotonic_ns() // 10 ** 6


def sec(t):
    out("")
    out("=" * 100)
    out(t)
    out("=" * 100)


def lim(lst, n, label):
    if len(lst) > n:
        out("   (%s: showing the first %d of %d; the full list is in work/data.json)" % (label, n, len(lst)))
    return lst[:n]


def tsv(s):
    return str(s).replace("\t", " ").replace("\n", " ").replace("\r", " ")


# ----------------------------------------------------------------------------------------------------------------------
# Phase 0: setup, repo identity (O1), toolchain, L1 provenance (O2)
# ----------------------------------------------------------------------------------------------------------------------
t_start = ms()
sec("L2 Lean sweep: offline exact-integer batch (NOT a CRAM run); smoke mode: %s" % ("ON (debug)" if SMOKE else "off"))
for sub in ("build", "stage", "logs", "audit", "mutants", "stubs", "smoke_out"):
    p = W + "/" + sub
    assert p.startswith(W + "/")
    shutil.rmtree(p, ignore_errors=True)
os.makedirs(OUTD, exist_ok=True)
for sub in ("build", "stage", "logs", "audit", "mutants", "stubs"):
    os.makedirs(W + "/" + sub, exist_ok=True)


def git(*a):
    return subprocess.run(["git", "-C", R] + list(a), capture_output=True, text=True, errors="replace").stdout


head = git("rev-parse", "HEAD").strip()
files = sorted(f for f in git("ls-files", "-z", "*.lean").split("\0") if f)
allfiles = [f for f in git("ls-files", "-z").split("\0") if f]
tracked = set(files)
index_blob = {}
for l in git("ls-files", "-s", "-z", "*.lean").split("\0"):
    if l:
        meta, p = l.split("\t", 1)
        index_blob[p] = meta.split()[1]
data, text, sha = {}, {}, {}
bad_hash = []
for f in files:
    b = open(R + "/" + f, "rb").read()
    data[f] = b
    text[f] = b.decode("utf-8", errors="replace")
    sha[f] = hashlib.sha256(b).hexdigest()
    if hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() != index_blob.get(f):
        bad_hash.append(f)
ver = subprocess.run([LEAN, "--version"], capture_output=True, text=True).stdout.strip()
libdir = subprocess.run([LEAN, "--print-libdir"], capture_output=True, text=True).stdout.strip()
out("Lean:", ver)
out("Lean libdir:", libdir)
out("repo HEAD:", head)
out("tracked *.lean files: %d (brief says 251)" % len(files))
O1 = (head == COMMIT) and len(files) == 251 and not bad_hash
out("O1 repo identity: HEAD==commit %s; 251 files %s; working-tree blob hash != index for %d files -> %s"
    % (head == COMMIT, len(files) == 251, len(bad_hash), "PASS" if O1 else "FAIL"))

cp_text = open(R + "/formal/universal/check_proofs.py", encoding="utf-8").read()
mm = re.search(r"MODULES = \[(.*?)\]", cp_text, re.S)
L1_MODULES = re.findall(r'"([A-Za-z0-9_]+)"', mm.group(1))
L1SET = {"formal/universal/%s.lean" % m for m in L1_MODULES}
ADAPT = [f for f in files if f.startswith("adapters/")]
SCOPE_A = [f for f in files if f not in L1SET and not f.startswith("adapters/")]
SCOPE_B = ADAPT
scope_of = {f: "A" for f in SCOPE_A}
scope_of.update({f: "B" for f in SCOPE_B})
out("L1 module list in check_proofs.py MODULES: %d (L1 file says 42); all tracked: %s" % (len(L1_MODULES), all(f in tracked for f in L1SET)))
out("scope A (brief's in-scope): %d files; scope B (adapters/**): %d files; L1: %d; sum %d"
    % (len(SCOPE_A), len(SCOPE_B), len(L1SET), len(SCOPE_A) + len(SCOPE_B) + len(L1SET)))
cnt_dir = Counter()
for f in SCOPE_A:
    if f.startswith("evidence/current/cram-research-cycle/"):
        cnt_dir["cram-research-cycle"] += 1
    elif f.startswith("evidence/current/open-nodes-2026-12-26/"):
        cnt_dir["open-nodes-2026-12-26"] += 1
    elif f.startswith("evidence/current/universal-cascade-2026-12-27/"):
        cnt_dir["universal-cascade-2026-12-27"] += 1
    elif f.startswith("formal/universal/"):
        cnt_dir["formal/universal Smoke"] += 1
    elif f.startswith("formal/controls/"):
        cnt_dir["formal/controls"] += 1
    else:
        cnt_dir["other"] += 1
out("scope A composition:", dict(sorted(cnt_dir.items())))
if cnt_dir["cram-research-cycle"] != 63:
    FRICTIONS.append("Brief L2.md says evidence/current/cram-research-cycle holds 63 files; git ls-files finds %d (scope A total %d is consistent with %d)."
                     % (cnt_dir["cram-research-cycle"], len(SCOPE_A), cnt_dir["cram-research-cycle"]))
    out("FRICTION: brief says 63 files under cram-research-cycle; tracked count is %d" % cnt_dir["cram-research-cycle"])

# O2 L1 provenance
o2_bad = []
n_l1_files = 0
for f in files:
    if f.startswith("formal/universal/"):
        n_l1_files += 1
        p = L1BUILD + "/" + os.path.basename(f)
        if not os.path.exists(p) or open(p, "rb").read() != data[f]:
            o2_bad.append(f)
rcpt_mod = {}
for l in open(S + "/tests/L1/receipt/modules.txt", encoding="utf-8"):
    mo = re.match(r"(\S+)\.lean\s+theorems=\s*(\d+)\s+sha256=([0-9a-f]+)", l)
    if mo:
        rcpt_mod[mo.group(1)] = (int(mo.group(2)), mo.group(3))
o2_sha_bad = [m for m in L1_MODULES if m not in rcpt_mod or not sha["formal/universal/%s.lean" % m].startswith(rcpt_mod[m][1])]
o2_olean_missing = [m for m in L1_MODULES + ["FifthOrderSmokeCommon"] if not os.path.exists("%s/%s.olean" % (L1LIB, m))]
O2 = (not o2_bad) and (not o2_sha_bad) and (not o2_olean_missing) and len(rcpt_mod) == 42
out("O2 L1 provenance: formal/universal files checked %d, differing from S/lean_build copy %d; sha16 mismatches vs L1 modules.txt %d; "
    "oleans missing %d (of 43); receipt module rows %d -> %s" % (n_l1_files, len(o2_bad), len(o2_sha_bad), len(o2_olean_missing), len(rcpt_mod), "PASS" if O2 else "FAIL"))
rcpt = json.load(open(S + "/tests/L1/receipt/verification.json"))
RECEIPT = {}                                       # module -> {theorem name: sorted axioms}
for fe in rcpt["files"]:
    RECEIPT[fe["file"][:-5]] = {t["name"]: sorted(t["axioms"]) for t in fe["theorems"]}
n_rcpt = sum(len(v) for v in RECEIPT.values())
out("L1 receipt: %d theorem rows in %d modules (L1 claims 581 theorem declarations)" % (n_rcpt, len(RECEIPT)))

# ----------------------------------------------------------------------------------------------------------------------
# Strippers (A = the repo's own function, read from check_proofs.py; B = independent re-implementation; C = string-aware)
# ----------------------------------------------------------------------------------------------------------------------
mfun = re.search(r"^def without_comments\(text\):.*?(?=^def |\Z)", cp_text, re.S | re.M)
src_A = mfun.group(0)
assert all(w not in src_A for w in ("import ", "open(", "subprocess", "os.", "exec(", "eval("))
ns = {}
exec(src_A, ns)
strip_A = ns["without_comments"]


def strip_B(t):
    res, n, i, depth = [], len(t), 0, 0
    while i < n:
        two = t[i:i + 2]
        if two == "/-":
            depth += 1
            i += 2
            continue
        if depth > 0:
            if two == "-/":
                depth -= 1
                i += 2
            else:
                res.append("\n" if t[i] == "\n" else " ")
                i += 1
            continue
        if two == "--":
            j = t.find("\n", i)
            i = n if j < 0 else j
            continue
        res.append(t[i])
        i += 1
    if depth:
        raise RuntimeError("Unclosed block comment")
    return "".join(res)


IDC = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_'.!?")


def strip_C(t):
    """string-literal aware: '--' or '/-' inside a "string" does not open a comment; string contents are masked."""
    res, n, i, depth = [], len(t), 0, 0
    while i < n:
        c = t[i]
        two = t[i:i + 2]
        if depth > 0:
            if two == "/-":
                depth += 1
                res.append("  ")
                i += 2
            elif two == "-/":
                depth -= 1
                res.append("  ")
                i += 2
            else:
                res.append("\n" if c == "\n" else " ")
                i += 1
            continue
        if two == "/-":
            depth = 1
            res.append("  ")
            i += 2
            continue
        if two == "--":
            j = t.find("\n", i)
            j = n if j < 0 else j
            res.append(" " * (j - i))
            i = j
            continue
        if c == '"':
            res.append('"')
            i += 1
            while i < n and t[i] != '"':
                if t[i] == "\\" and i + 1 < n:
                    res.append("  " if t[i + 1] != "\n" else " \n")
                    i += 2
                else:
                    res.append("\n" if t[i] == "\n" else " ")
                    i += 1
            if i < n:
                res.append('"')
                i += 1
            continue
        if c == "'" and (i == 0 or t[i - 1] not in IDC):
            if i + 2 < n and t[i + 1] == "\\":
                j = t.find("'", i + 2)
                if 0 < j - i <= 8:
                    res.append(" " * (j - i + 1))
                    i = j + 1
                    continue
            elif i + 2 < n and t[i + 2] == "'" and t[i + 1] != "'":
                res.append("   ")
                i += 3
                continue
        res.append(c)
        i += 1
    return "".join(res)


TOKENS = ["sorry", "admit", "unsafe", "axiom", "constant", "opaque", "native_decide", "decide", "partial", "implemented_by", "ofReduceBool"]


def scan(st):
    c = {t: len(re.findall(r"\b%s\b" % t, st)) for t in TOKENS}
    c["axiom_decl"] = len(re.findall(r"^\s*(axiom|constant|opaque)\s", st, re.M))        # the repo's own regex
    c["axiom_decl_mod"] = len(re.findall(r"^[ \t]*(?:(?:private|protected|noncomputable|unsafe|partial|nonrec)[ \t]+)*(?:axiom|constant|opaque)\s", st, re.M))
    return c


def hit_lines(st, toks, orig=None):
    r = []
    ol = orig.split("\n") if orig is not None else None
    for ln, line in enumerate(st.split("\n"), 1):
        for t in toks:
            if re.search(r"\b%s\b" % t, line):
                r.append((ln, t, (ol[ln - 1] if ol and ln <= len(ol) else line).strip()[:150]))
    return r


GATE_TOKENS = ["sorry", "admit", "unsafe", "axiom", "constant", "opaque"]
GATE_KEYS = ("sorry", "admit", "unsafe", "axiom", "constant", "opaque", "axiom_decl", "axiom_decl_mod")


def gate_total(c):
    return sum(c[k] for k in GATE_KEYS)


# ----------------------------------------------------------------------------------------------------------------------
# O3: stripper equality on all tracked files and all archive members
# ----------------------------------------------------------------------------------------------------------------------
sec("O3 stripper checks: repo function A vs re-implementation B on every tracked file and every archive member; string-aware variant C")
vfiles = []
for dp, dn, fn in os.walk(S + "/virtual"):
    for x in fn:
        if x.endswith(".lean"):
            vfiles.append(os.path.relpath(dp + "/" + x, S + "/virtual"))
vfiles.sort()
vtext = {v: open(S + "/virtual/" + v, "rb").read().decode("utf-8", errors="replace") for v in vfiles}
SA, SB, SC = {}, {}, {}
o3_diff, o3_exc = [], []
for key, tx in list(text.items()) + [("virtual/" + v, t) for v, t in vtext.items()]:
    try:
        a = strip_A(tx)
    except RuntimeError as e:
        a = None
        o3_exc.append(key)
    try:
        b = strip_B(tx)
    except RuntimeError:
        b = None
    if a != b:
        o3_diff.append(key)
    SA[key], SB[key] = a, b
    try:
        SC[key] = strip_C(tx)
    except Exception:
        SC[key] = None
for key in list(SA):
    if SA[key] is None:
        SA[key] = SC[key] if SC[key] is not None else ""
        out("NOTE: repo stripper A raised on %s; using the string-aware variant for that text" % key[:100])
    if SC[key] is None:
        SC[key] = SA[key]
# synthetic edge cases for A == B
edge_cases = ["", "a -- c\nb", "/- x /- y -/ z -/ q", "-/-", "/-/ w -/ t", "/-- doc -/ d", "x /- -- -/ y -- /- \nz", '"--" sorry', "--\n--\n"]
def sx(fn, e):
    try:
        return fn(e)
    except RuntimeError as x:
        return "EXC:" + str(x)


o3_edge_bad = [e for e in edge_cases if sx(strip_A, e) != sx(strip_B, e)]
out("texts compared: tracked %d + archive members %d = %d; A != B on %d; unclosed-comment exceptions (A) on %d; synthetic edge cases differing: %d"
    % (len(files), len(vfiles), len(files) + len(vfiles), len(o3_diff), len(o3_exc), len(o3_edge_bad)))
O3 = not o3_diff and not o3_edge_bad
out("O3 -> %s" % ("PASS" if O3 else "FAIL: " + str(o3_diff[:5])))
cdiff = []
for key in list(text) + ["virtual/" + v for v in vfiles]:
    if SA[key] is None or SC[key] is None:
        continue
    ca, cc = scan(SA[key]), scan(SC[key])
    d = {k: (ca[k], cc[k]) for k in ca if ca[k] != cc[k]}
    if d:
        cdiff.append((key, d))
out("files where the string-aware variant C and the repo stripper A count differently: %d" % len(cdiff))
for key, d in cdiff:
    out("  C-vs-A %s: %s" % (key[:140], d))
    if key in text:
        for ln, t, l in hit_lines(SA[key], [k for k in d if k in TOKENS]):
            out("      line %d [%s] %s" % (ln, t, text[key].split("\n")[ln - 1].strip()[:150]))

decls = defaultdict(list)
for l in open(S + "/work/lean_decls.jsonl", encoding="utf-8"):
    if l.strip():
        r_ = json.loads(l)
        decls[r_["file"]].append(r_)

# ----------------------------------------------------------------------------------------------------------------------
# Header parse, classification, static status
# ----------------------------------------------------------------------------------------------------------------------
sec("L2.1 import graph")


def parse_imports(st):
    toks = re.finditer(r"\S+", st)
    res = []
    cur = next(toks, None)
    if cur is not None and cur.group(0) == "prelude":
        cur = next(toks, None)
    while cur is not None and cur.group(0) == "import":
        nm = next(toks, None)
        while nm is not None and nm.group(0) in ("all", "runtime", "meta", "public") :
            nm = next(toks, None)
        if nm is None:
            break
        res.append((nm.group(0), st.count("\n", 0, nm.start()) + 1))
        cur = next(toks, None)
    return res


imports = {f: parse_imports(SA[f]) for f in files}
lakedirs = {os.path.dirname(f) for f in allfiles if os.path.basename(f) in ("lakefile.toml", "lakefile.lean")}


def pkgroot(f):
    d = os.path.dirname(f)
    while True:
        if d in lakedirs:
            return d
        if "/" not in d:
            break
        d = os.path.dirname(d)
    return os.path.dirname(f)


def modname(f):
    return os.path.relpath(f, pkgroot(f))[:-5].replace("/", ".")


vset = {v for v in vfiles}


def classify(f, m):
    root = m.split(".")[0]
    if root in CORE_ROOTS:
        return ("core", None, "core", [])
    if root in EXTERNAL_ROOTS:
        return ("external", None, root, [])
    rel = m.replace(".", "/") + ".lean"
    d = os.path.dirname(f)
    pr = pkgroot(f)
    cands = [g for g in files if g == rel or g.endswith("/" + rel)]
    chosen, where = None, None
    for w, base in (("same_dir", d), ("package_root", pr), ("prerequisites", d + "/prerequisites")):
        p = (base + "/" + rel) if base else rel
        if p in tracked and p != f:
            chosen, where = p, w
            break
    if not chosen:
        parts = f.split("/")
        if parts[0] == "evidence":
            tree = "/".join(parts[:3])
            same = [g for g in cands if g.startswith(tree + "/") and os.path.dirname(g) != d and g != f]
            if same:
                same.sort(key=lambda g: (-len(os.path.commonpath([os.path.dirname(g), d]).split("/")), g))
                chosen, where = same[0], "same_research_tree"
    if not chosen:
        p = "formal/universal/" + rel
        if p in tracked and p != f:
            chosen, where = p, "formal_universal"
    if not chosen and not f.startswith("adapters/"):
        ad = sorted(g for g in cands if g.startswith("adapters/") and g != f)
        if ad:
            chosen, where = ad[0], "adapters"
    if not chosen:
        arch = sorted(v for v in vset if v.endswith("/" + rel) or v == rel)
        return ("unresolved", None, "archive_only" if arch else "nowhere", arch)
    alts = [g for g in cands if g != chosen and g != f]
    return ("project", chosen, where, alts)


resolved = {}
for f in files:
    for m, ln in imports[f]:
        resolved[(f, m)] = classify(f, m)

# oracle: lean --deps with stub oleans
STUBS = W + "/stubs"
stub_names = sorted({m for f in files for m, _ in imports[f] if m.split(".")[0] not in CORE_ROOTS})
for m in stub_names:
    p = STUBS + "/" + m.replace(".", "/") + ".olean"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").close()


def run_lean(args, cwd, leanpath, timeout, extra_env=None):
    env = dict(os.environ)
    env["LEAN_PATH"] = leanpath
    t0 = ms()
    with SEM:
        try:
            p = subprocess.run([LEAN, "-j1"] + args, cwd=cwd, env=env, capture_output=True, text=True, errors="replace", timeout=timeout)
            rc, so, se, to = p.returncode, p.stdout, p.stderr, False
        except subprocess.TimeoutExpired as e:
            def dec(x):
                return x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")
            rc, so, se, to = -9, dec(e.stdout), dec(e.stderr), True
    return {"rc": rc, "out": so + (("\n[stderr]\n" + se) if se else ""), "ms": ms() - t0, "timeout": to}


def deps_oracle(f):
    r = run_lean(["--deps", R + "/" + f], W, STUBS, 120)
    got = []
    for l in r["out"].split("\n"):
        l = l.strip()
        if l.endswith(".olean"):
            for base in (libdir + "/", STUBS + "/"):
                if l.startswith(base):
                    got.append(l[len(base):-6].replace("/", "."))
                    break
            else:
                got.append("?" + l)
    return f, r["rc"], got, r["out"]


todo = files if not SMOKE else files[:12] + [f for f in files if f.endswith("Order34Query.lean")]
with ThreadPoolExecutor(max_workers=2) as ex:
    deps_res = list(ex.map(deps_oracle, todo))
o4_bad = []
for f, rc, got, o in deps_res:
    mine = ["Init"] + [m for m, _ in imports[f]]
    if rc != 0 or got != mine:
        o4_bad.append((f, rc, mine, got, o[:200]))
out("O4 / L2.1 oracle: `lean --deps` (stub oleans) run on %d files; parsed import list != Lean's list on %d files" % (len(todo), len(o4_bad)))
for b in lim(o4_bad, 10, "O4 mismatches"):
    out("  MISMATCH", b)

# classification summary for scope A
edge_cls = Counter()
edge_where = Counter()
scoped_edges = 0
for f in SCOPE_A:
    for m, ln in imports[f]:
        k, p, w, alts = resolved[(f, m)]
        scoped_edges += 1
        edge_cls[k] += 1
        if k == "project":
            edge_where[w + ("[L1 set]" if p in L1SET else "")] += 1
out("scope A: %d files, %d import edges. classes: %s" % (len(SCOPE_A), scoped_edges, dict(sorted(edge_cls.items()))))
out("project edges by where-kind:", dict(sorted(edge_where.items())))
amb = [(f, m, resolved[(f, m)][1], resolved[(f, m)][3]) for f in SCOPE_A for m, ln in imports[f] if resolved[(f, m)][0] == "project" and resolved[(f, m)][3]]
amb_diff = [(f, m, p, [a for a in alts if sha[a] != sha[p]]) for f, m, p, alts in amb if any(sha[a] != sha[p] for a in alts)]
out("project edges with other tracked files of the same module path: %d (of which %d have a non-identical alternative)" % (len(amb), len(amb_diff)))
for f, m, p, bad in amb_diff:
    out("  NON-IDENTICAL ALT: %s imports %s -> %s ; differs from %s" % (f.replace("evidence/current/", "e/"), m, p.replace("evidence/current/", "e/"), [b.replace("evidence/current/", "e/") for b in bad]))
out("")
out("per-file import lists, scope A (class[where:provider]):")
for f in SCOPE_A:
    items = []
    for m, ln in imports[f]:
        k, p, w, alts = resolved[(f, m)]
        if k == "project":
            items.append("%s[%s:%s%s]" % (m, w, p.replace("evidence/current/", "e/"), ",L1" if p in L1SET else ""))
        elif k == "unresolved":
            items.append("%s[UNRESOLVED:%s]" % (m, w))
        else:
            items.append("%s[%s]" % (m, k))
    out("  I %s | %s" % (f.replace("evidence/current/", "e/"), "; ".join(items) if items else "(no import lines: Init only)"))
unres = [(f, m) for f in files for m, ln in imports[f] if resolved[(f, m)][0] == "unresolved"]
out("unresolved import edges over all 251 files: %d %s" % (len(unres), unres[:5]))
ex_names = ["MockCompletion", "ShadowConvergence", "FOREvenRoot", "Order34Source"]
ex_ok = True
for nm in ex_names:
    importers = [(f, resolved[(f, m)]) for f in SCOPE_A for m, ln in imports[f] if m == nm]
    target = sorted({r[1] for _, r in importers})
    okn = bool(importers) and all(t is not None and t.startswith("adapters/MockThetaAnalytic/") for t in target)
    ex_ok = ex_ok and okn
    out("brief's example '%s': imported by %d scope-A file(s); resolves to %s -> %s" % (nm, len(importers), target, "project (adapters; Mathlib-dependent), NOT unresolved" if okn else "CHECK"))
out("")


def static_status(f, stack=()):
    if f in memo_status:
        return memo_status[f]
    if f in stack:
        raise RuntimeError("import cycle at " + f)
    for m, ln in imports[f]:
        k, p, w, alts = resolved[(f, m)]
        if k == "core":
            continue
        if k == "external":
            memo_status[f] = ("BLOCKED", "external", m, [f], (f, ln))
            return memo_status[f]
        if k == "unresolved":
            memo_status[f] = ("BLOCKED", "unresolved", m, [f], (f, ln))
            return memo_status[f]
        if p in L1SET:
            continue
        s = static_status(p, stack + (f,))
        if s[0] == "BLOCKED":
            memo_status[f] = ("BLOCKED", s[1], s[2], [f] + s[3], s[4])
            return memo_status[f]
    memo_status[f] = ("OK",)
    return memo_status[f]


memo_status = {}
for f in SCOPE_A + SCOPE_B:
    static_status(f)
direct_ext = {f: [m for m, ln in imports[f] if resolved[(f, m)][0] == "external"] for f in SCOPE_A + SCOPE_B}
for sc, lst in (("A", SCOPE_A), ("B", SCOPE_B)):
    ok = [f for f in lst if memo_status[f][0] == "OK"]
    bl = [f for f in lst if memo_status[f][0] == "BLOCKED"]
    bl_ext = [f for f in bl if memo_status[f][1] == "external"]
    bl_un = [f for f in bl if memo_status[f][1] == "unresolved"]
    roots = Counter(memo_status[f][2].split(".")[0] for f in bl_ext)
    out("static status scope %s: %d files: compile-eligible %d, blocked by external import %d (roots %s; %d with a direct external import line, %d via a chain), blocked by unresolved module %d"
        % (sc, len(lst), len(ok), len(bl_ext), dict(roots), sum(1 for f in bl_ext if direct_ext[f]), sum(1 for f in bl_ext if not direct_ext[f]), len(bl_un)))
    D["static_" + sc] = {"files": len(lst), "eligible": len(ok), "blocked_external": len(bl_ext), "blocked_unresolved": len(bl_un),
                         "direct_external": sum(1 for f in bl_ext if direct_ext[f]), "roots": dict(roots)}
for f in SCOPE_B:
    if memo_status[f][0] == "OK":
        out("  B compile-eligible:", f)
    elif memo_status[f][2].split(".")[0] != "Mathlib":
        out("  B blocked, root %s: %s" % (memo_status[f][2].split(".")[0], f))
ok_files = [f for f in SCOPE_A + SCOPE_B if memo_status[f][0] == "OK"]

# identical copies
l1_same = {}
for f in SCOPE_A:
    g = "formal/universal/" + os.path.basename(f)
    if g in L1SET and f != g:
        l1_same[f] = (g, sha[f] == sha[g])
ident18 = sorted(f for f, (g, same) in l1_same.items() if same)
variants5 = sorted(f for f, (g, same) in l1_same.items() if not same)
out("scope-A files sharing a module file name with an L1 module: %d; byte-identical %d; different %d" % (len(l1_same), len(ident18), len(variants5)))
for f in variants5:
    out("  variant (differs from the L1 file):", f.replace("evidence/current/", "e/"))
same_other = defaultdict(list)
for f in files:
    for g in files:
        if g != f and os.path.basename(g) == os.path.basename(f) and sha[g] == sha[f]:
            same_other[f].append(g)
n_unclassified = scoped_edges - sum(edge_cls.values())
VERDICT["L2.1"] = ("PASS" if ((not o4_bad) and ex_ok and n_unclassified == 0) else "FAIL",
                   "parse-vs-lean-deps mismatches %d of %d files; scope-A edges %d classified (%s); examples resolve %s" % (len(o4_bad), len(todo), scoped_edges, dict(sorted(edge_cls.items())), ex_ok))
out("L2.1 -> %s  (%s)" % VERDICT["L2.1"])

# ----------------------------------------------------------------------------------------------------------------------
# Compile phase
# ----------------------------------------------------------------------------------------------------------------------
sec("L2.2 compile sweep (Lean -j1, %d s timeout, at most 2 processes)" % TIMEOUT)
unit_deps = {}
for f in ok_files:
    ds = []
    for m, ln in imports[f]:
        k, p, w, alts = resolved[(f, m)]
        if k == "project" and p not in L1SET and p not in ds:
            ds.append(p)
    unit_deps[f] = ds
order = []
seen = set()


def topo(f):
    if f in seen:
        return
    seen.add(f)
    for d_ in unit_deps[f]:
        topo(d_)
    order.append(f)


for f in ok_files:
    topo(f)
if SMOKE:
    keep = set()
    pick = [f for f in order if "c05-literal-crank/prerequisites/ExactObservation" in f or "CrankParitySummation" in f or "UniversalCascade.lean" in f or "PrimeObservablePressure" in f
            or "ClosureSmoke" in f or "Order34Query" in f]
    def addc(f):
        if f in keep:
            return
        keep.add(f)
        for d_ in unit_deps[f]:
            addc(d_)
    for f in pick:
        addc(f)
    order = [f for f in order if f in keep]
uid = {f: "u%03d_%s" % (i, modname(f).replace(".", "_")) for i, f in enumerate(order)}


def closure(f):
    res, conflicts = {}, []

    def visit(g):
        for m, ln in imports[g]:
            k, p, w, alts = resolved[(g, m)]
            if k != "project":
                continue
            if m in res:
                if res[m] != p and sha[res[m]] != sha[p]:
                    conflicts.append((m, res[m], p))
                continue
            res[m] = p
            visit(p)
    visit(f)
    return res, conflicts


ERR_RE = re.compile(r"^(?:[^\n]*?:\d+:\d+: error:|error:)", re.M)
WARN_RE = re.compile(r"^\S[^\n]*?:\d+:\d+: warning:", re.M)
SORRY_RE = re.compile(r"declaration uses [`']sorry[`']")
PRINT_RE = re.compile(r"^'([^\n]+?)' (?:depends on axioms: \[([\s\S]*?)\]|does not depend on any axioms)", re.M)


def parse_out(o):
    errs = [m.group(0) + o[m.end():].split("\n", 1)[0] for m in ERR_RE.finditer(o)]
    n_warn = len(WARN_RE.findall(o))
    n_sorry = len(SORRY_RE.findall(o))
    wk = Counter(re.sub(r"[`'][^`'\n]*[`']", "_", o[m.end():].split("\n", 1)[0].strip())[:80] for m in WARN_RE.finditer(o))
    printed = []
    for m in PRINT_RE.finditer(o):
        ax = sorted(a.strip() for a in (m.group(2) or "").replace("\n", " ").split(",") if a.strip())
        printed.append((m.group(1), ax))
    first = errs[0] if errs else ""
    ctx = ""
    if errs:
        i = o.find(first)
        ctx = o[i:i + 600]
    return {"errors": len(errs), "first_error": first, "ctx": ctx, "warnings": n_warn, "sorry_warn": n_sorry, "printed": printed, "warn_kinds": dict(wk)}


def likely_cause(r):
    if r["timeout"]:
        return "timeout at %d s: resource limit under shared CPU, or a genuinely heavy computation; rerun with a longer limit" % TIMEOUT
    c = r["ctx"]
    if not r["first_error"]:
        return "no error line captured (exit %d): inspect the log" % r["rc"]
    if "unknown module prefix" in c or "unknown package" in c or "object file" in c:
        return "missing prerequisite module or .olean (staging/resolution)"
    if "unknown identifier" in c or "unknown constant" in c or "unknown namespace" in c:
        return "a name the file uses is not provided by the staged prerequisites: stale prerequisite copy, renamed declaration, or version difference"
    if "maximum recursion depth" in c or "deterministic" in c or "maxHeartbeats" in c:
        return "resource limit (recursion depth or heartbeats): Lean version or option difference"
    if "decide" in c and ("failed" in c or "proved that the proposition" in c):
        return "a decide computation does not evaluate as stated (genuine error or version difference)"
    if "type mismatch" in c or "unsolved goals" in c or "failed to synthesize" in c or "The rfl tactic" in c or "omega" in c:
        return "an elaboration/proof error in the file as stored (genuine error or Lean-version difference): inspect first error"
    return "unclassified: inspect the first error"


unit_res = {}
unit_olean = {}


def build_unit(f):
    u = uid[f]
    mod = modname(f)
    rel = mod.replace(".", "/") + ".lean"
    bdir, sdir = W + "/build/" + u, W + "/stage/" + u
    os.makedirs(os.path.dirname(bdir + "/" + rel), exist_ok=True)
    open(bdir + "/" + rel, "wb").write(data[f])
    clos, conflicts = closure(f)
    for m, p in clos.items():
        dst = sdir + "/" + m.replace(".", "/") + ".olean"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        src = (L1LIB + "/" + m.replace(".", "/") + ".olean") if p in L1SET else unit_olean[p]
        shutil.copyfile(src, dst)
    os.makedirs(sdir, exist_ok=True)
    ol = bdir + "/out/" + mod.replace(".", "/") + ".olean"
    os.makedirs(os.path.dirname(ol), exist_ok=True)
    r = run_lean(["-o", ol, rel], bdir, sdir, TIMEOUT)
    open(W + "/logs/" + u + ".compile.log", "w", encoding="utf-8").write(r["out"])
    pr = parse_out(r["out"])
    ok = r["rc"] == 0 and pr["errors"] == 0 and not r["timeout"] and os.path.exists(ol)
    res = {"file": f, "uid": u, "module": mod, "status": "COMPILED_PASS" if ok else "COMPILED_FAIL", "rc": r["rc"], "timeout": r["timeout"], "ms": r["ms"],
           "olean": ol if ok else None, "conflicts": conflicts, "stage_modules": len(clos), "log_bytes": len(r["out"].encode("utf-8", "replace"))}
    res.update(pr)
    if not ok:
        res["cause"] = likely_cause(res) if True else ""
    return res


def build_all(lst):
    pending = list(lst)
    running = {}
    with ThreadPoolExecutor(max_workers=2) as ex:
        while pending or running:
            progressed = False
            for f in list(pending):
                if len(running) >= 2:
                    break
                ds = unit_deps[f]
                if all(d_ in unit_res for d_ in ds):
                    pending.remove(f)
                    progressed = True
                    badd = [d_ for d_ in ds if unit_res[d_]["status"] != "COMPILED_PASS"]
                    if badd:
                        unit_res[f] = {"file": f, "uid": uid[f], "module": modname(f), "status": "NOT_ATTEMPTED", "reason": "dependency did not compile: " + badd[0],
                                       "rc": None, "errors": 0, "first_error": "", "warnings": 0, "sorry_warn": 0, "printed": [], "ms": 0, "timeout": False, "olean": None,
                                       "conflicts": [], "stage_modules": 0, "log_bytes": 0, "ctx": ""}
                        continue
                    running[ex.submit(build_unit, f)] = f
            if running:
                fin, _ = wait(list(running), return_when=FIRST_COMPLETED)
                for fu in fin:
                    f = running.pop(fu)
                    try:
                        unit_res[f] = fu.result()
                    except Exception as e:
                        unit_res[f] = {"file": f, "uid": uid[f], "module": modname(f), "status": "COMPILED_FAIL", "rc": None, "errors": 1,
                                       "first_error": "harness exception: %r" % (e,), "warnings": 0, "sorry_warn": 0, "printed": [], "ms": 0, "timeout": False,
                                       "olean": None, "conflicts": [], "stage_modules": 0, "log_bytes": 0, "ctx": "", "cause": "harness bug: " + traceback.format_exc()[-300:]}
                    if unit_res[f]["status"] == "COMPILED_PASS":
                        unit_olean[f] = unit_res[f]["olean"]
            elif not progressed and pending:
                raise RuntimeError("dependency cycle or missing unit among: %s" % pending[:3])


t0 = ms()
build_all(order)
t_compile = ms() - t0
for f in order:
    r = unit_res[f]
    out("C %-14s rc=%s err=%d warn=%d sorryw=%d printed=%d conflicts=%d %6d ms  %s" % (r["status"], r["rc"], r["errors"], r["warnings"], r["sorry_warn"], len(r["printed"]),
                                                                                   len(r["conflicts"]), r["ms"], f.replace("evidence/current/", "e/")))
    if r["status"] == "COMPILED_FAIL":
        out("     first error: %s" % r["first_error"][:300])
        out("     likely cause: %s" % r.get("cause", ""))
    if r["status"] == "NOT_ATTEMPTED":
        out("     %s" % r["reason"])
wk_all = Counter()
for f in order:
    for k_, v_ in unit_res[f].get("warn_kinds", {}).items():
        wk_all[k_] += v_
out("warning kinds over all compiled units (message with quoted parts replaced by _): %s" % (dict(wk_all) if wk_all else "none"))
n_pass = sum(1 for f in order if unit_res[f]["status"] == "COMPILED_PASS")
out("compile phase: %d units attempted/classified; COMPILED_PASS %d; wall ms %d" % (len(order), n_pass, t_compile))

# ----------------------------------------------------------------------------------------------------------------------
# Audit phase
# ----------------------------------------------------------------------------------------------------------------------
AUDIT_TMPL = r'''import Lean
import %(MOD)s
open Lean

private def l2Digits (cs : List Char) : Bool := !cs.isEmpty && cs.all Char.isDigit

private def l2AuxComp (s : String) : Bool :=
  let cs := s.toList
  (cs.head? == some '_') ||
  (cs.take 6 == "match_".toList && l2Digits (cs.drop 6)) ||
  (cs.take 6 == "proof_".toList && l2Digits (cs.drop 6)) ||
  (cs.take 3 == "eq_".toList && l2Digits (cs.drop 3)) ||
  s == "eq_def"

private def l2NameAux (n : Name) : Bool :=
  let rec go : Name -> Bool
    | .anonymous => false
    | .str p s => l2AuxComp s || go p
    | .num p _ => go p
  go ((privateToUserName? n).getD n)

#eval show CoreM Unit from do
  let env <- getEnv
  match env.getModuleIdx? `%(MOD)s with
  | none => IO.println "L2AUDIT_ERR\tmodule not found"
  | some idx =>
    let md := env.header.moduleData[idx.toNat]!
    IO.println s!"L2AUDIT_BEGIN\t%(MOD)s\t{md.constNames.size}"
    for n in md.constNames do
      match env.find? n with
      | none => IO.println s!"L2AUDIT\tmissing\t1\t0\t{n}\t{n}\t-"
      | some ci =>
        let kind := match ci with
          | .thmInfo _ => "theorem" | .defnInfo _ => "def" | .axiomInfo _ => "axiom" | .opaqueInfo _ => "opaque"
          | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor" | .recInfo _ => "rec" | .quotInfo _ => "quot"
        let priv := (privateToUserName? n).isSome
        let user := (privateToUserName? n).getD n
        let aux := l2NameAux n
        let p1 := if priv then 1 else 0
        if aux then
          IO.println s!"L2AUDIT\t{kind}\t1\t{p1}\t{n}\t{user}\t-"
        else
          let axs <- try collectAxioms n catch e => pure #[Name.mkSimple s!"ERR:{← e.toMessageData.toString}"]
          IO.println s!"L2AUDIT\t{kind}\t0\t{p1}\t{n}\t{user}\t{", ".intercalate (axs.toList.map toString)}"
    IO.println "L2AUDIT_END"
'''


def parse_audit(o):
    rows, begun, ended, err = [], False, False, None
    for l in o.split("\n"):
        if l.startswith("L2AUDIT_BEGIN"):
            begun = True
        elif l.startswith("L2AUDIT_END"):
            ended = True
        elif l.startswith("L2AUDIT_ERR"):
            err = l
        elif l.startswith("L2AUDIT\t"):
            p = l.split("\t")
            if len(p) >= 7:
                ax = [] if p[6] in ("-", "") else sorted(a.strip() for a in p[6].split(",") if a.strip())
                rows.append({"kind": p[1], "aux": p[2] == "1", "priv": p[3] == "1", "raw": p[4], "user": p[5], "axioms": ax, "auxraw": p[6] == "-"})
    return {"rows": rows, "ok": begun and ended and err is None, "err": err}


def run_audit(tag, mod, leanpath):
    adir = W + "/audit/" + tag
    os.makedirs(adir, exist_ok=True)
    src = AUDIT_TMPL % {"MOD": mod}
    p = adir + "/Audit_%s.lean" % tag
    open(p, "w", encoding="utf-8").write(src)
    r = run_lean([os.path.basename(p)], adir, leanpath, TIMEOUT)
    open(W + "/logs/%s.audit.log" % tag, "w", encoding="utf-8").write(r["out"])
    a = parse_audit(r["out"])
    a["rc"], a["ms"] = r["rc"], r["ms"]
    a["errors"] = len(ERR_RE.findall(r["out"]))
    return a


sec("L2.7 axiom audit of every COMPILED_PASS unit (meta-level walk of the olean's own constants)")
audit_res = {}
passed = [f for f in order if unit_res[f]["status"] == "COMPILED_PASS"]


def do_audit(f):
    r = unit_res[f]
    u = uid[f]
    # one merged directory (the unit's own olean plus its staged providers): Lean resolves a dotted module through the
    # first search-path entry that holds its root directory, so two entries must not share a root such as `checks`
    lp = W + "/audit/" + u + "/lp"
    shutil.rmtree(lp, ignore_errors=True)
    shutil.copytree(W + "/stage/" + u, lp)
    dst = lp + "/" + r["module"].replace(".", "/") + ".olean"
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(r["olean"], dst)
    return f, run_audit(u, r["module"], lp)


t0 = ms()
with ThreadPoolExecutor(max_workers=2) as ex:
    for f, a in ex.map(do_audit, passed):
        audit_res[f] = a
t_audit = ms() - t0
def flag_label(axs):
    names = {"sorryAx": "SORRYAX", "Lean.ofReduceBool": "OFREDUCEBOOL", "Lean.trustCompiler": "TRUSTCOMPILER"}
    return ",".join(names.get(a, "OTHER:" + a) for a in axs if a not in ALLOWED)


flag_rows = []
for f in passed:
    a = audit_res[f]
    nth = sum(1 for r in a["rows"] if r["kind"] == "theorem" and not r["aux"])
    ndef = sum(1 for r in a["rows"] if r["kind"] != "theorem" and not r["aux"])
    naux = sum(1 for r in a["rows"] if r["aux"])
    bad = [r for r in a["rows"] if not r["aux"] and set(r["axioms"]) - ALLOWED]
    a["n_thm"], a["n_other"], a["n_aux"], a["bad"] = nth, ndef, naux, bad
    for r in bad:
        flag_rows.append((f, r))
    out("A %-9s rc=%s err=%d thm=%d other=%d aux_skipped=%d flagged=%d %6d ms  %s" % ("OK" if a["ok"] else "AUDIT_FAIL", a["rc"], a["errors"], nth, ndef, naux, len(bad), a["ms"],
                                                                                   f.replace("evidence/current/", "e/")))
    if not a["ok"]:
        out("     audit problem:", a["err"], "| log", W + "/logs/%s.audit.log" % uid[f])
out("audit phase wall ms %d" % t_audit)
n_decl_audited = sum(1 for f in passed for r in audit_res[f]["rows"] if not r["aux"])
n_thm_audited = sum(1 for f in passed for r in audit_res[f]["rows"] if not r["aux"] and r["kind"] == "theorem")
axset_counts = Counter(tuple(r["axioms"]) for f in passed for r in audit_res[f]["rows"] if not r["aux"])
out("audited declarations (non-auxiliary) over %d compiled units: %d (theorems %d); axiom-set histogram:" % (len(passed), n_decl_audited, n_thm_audited))
for k, v in sorted(axset_counts.items(), key=lambda kv: (-kv[1], kv[0])):
    out("   %6d  [%s]" % (v, ", ".join(k)))
out("flagged declarations (axioms outside {propext, Classical.choice, Quot.sound}): %d in %d units" % (len(flag_rows), len({f for f, r in flag_rows})))
for f, r in flag_rows:
    out("   FLAG %-30s %s :: %s :: %s" % (flag_label(r["axioms"]), f.replace("evidence/current/", "e/"), r["user"], r["axioms"]))
# source-printed #print axioms vs audit (O6)
o6_total = o6_missing = o6_diff = 0
o6_examples = []
for f in passed:
    byname = {}
    for r in audit_res[f]["rows"]:
        byname[r["user"]] = r
        byname[r["raw"]] = r
    for nm, ax in unit_res[f]["printed"]:
        o6_total += 1
        r = byname.get(nm)
        if r is None:
            tail = [x for k, x in byname.items() if k.endswith("." + nm) or k == nm]
            r = tail[0] if len({id(t) for t in tail}) == 1 else None
        if r is None:
            o6_missing += 1
            o6_examples.append(("missing", f, nm))
        elif sorted(r["axioms"]) != ax:
            o6_diff += 1
            o6_examples.append(("differs", f, nm, ax, r["axioms"]))
O6 = o6_missing == 0 and o6_diff == 0
out("O6 `#print axioms` outputs in compile logs: %d; missing in audit %d; differing axiom set %d -> %s" % (o6_total, o6_missing, o6_diff, "PASS" if O6 else "FAIL"))
for e in lim(o6_examples, 8, "O6 examples"):
    out("   O6 example:", e)

# ----------------------------------------------------------------------------------------------------------------------
# O5: audit tool against the L1 receipt (all 42 modules)
# ----------------------------------------------------------------------------------------------------------------------
sec("O5 audit tool vs the L1 receipt (581 theorem rows of check_proofs.py), all 42 L1 modules, LEAN_PATH = the L1 build")
l1_mods = L1_MODULES if not SMOKE else L1_MODULES[:3]


def do_l1_audit(m):
    return m, run_audit("l1_" + m, m, L1LIB)


l1_aud = {}
t0 = ms()
with ThreadPoolExecutor(max_workers=2) as ex:
    for m, a in ex.map(do_l1_audit, l1_mods):
        l1_aud[m] = a
t_l1 = ms() - t0
o5_total = o5_equal = o5_missing = o5_diff = 0
o5_extra_thm = o5_extra_priv = 0
o5_examples = []
l1_extra_by_mod = {}
l1_extra_cat = Counter()
l1_extra_names = []
for m in l1_mods:
    a = l1_aud[m]
    byuser = {r["user"]: r for r in a["rows"] if r["kind"] == "theorem" and not r["aux"]}
    for nm, ax in RECEIPT[m].items():
        o5_total += 1
        r = byuser.get(nm)
        if r is None:
            o5_missing += 1
            o5_examples.append(("missing", m, nm))
        elif r["axioms"] == ax:
            o5_equal += 1
        else:
            o5_diff += 1
            o5_examples.append(("differs", m, nm, ax, r["axioms"]))
    extra = [r for u, r in byuser.items() if u not in RECEIPT[m]]
    for r in extra:
        fpath = "formal/universal/%s.lean" % m
        if r["priv"]:
            cat = "private theorem"
        else:
            rows_d = [x for x in decls.get(fpath, []) if x["qualified"] == r["user"]]
            if r["user"].split(".")[-1] in ("sizeOf_spec", "inj", "injEq"):
                cat = "auto-generated by a structure/inductive declaration (sizeOf_spec, inj, injEq)"
            elif not rows_d:
                cat = "not in lean_decls extraction (structure field projection or other generated constant)"
            elif rows_d[0]["kind"] == "lemma":
                cat = "lemma"
            else:
                srcl = text[fpath].split("\n")
                lt = srcl[rows_d[0]["line"] - 1].strip() if 0 < rows_d[0]["line"] <= len(srcl) else ""
                cat = "theorem at line start (name differs?)" if re.match(r"theorem\b", lt) else "theorem with a prefix on its line (attribute or modifier)"
        l1_extra_cat[cat] += 1
        l1_extra_names.append((m, r["user"], cat))
    l1_extra_by_mod[m] = (len(extra), sum(1 for r in extra if r["priv"]))
    o5_extra_thm += len(extra)
    o5_extra_priv += sum(1 for r in extra if r["priv"])
    if not a["ok"]:
        o5_examples.append(("audit failed", m, a["err"], a["errors"]))
out("L1 audits run: %d modules (wall ms %d); receipt rows compared %d; equal %d; missing %d; differing %d" % (len(l1_mods), t_l1, o5_total, o5_equal, o5_missing, o5_diff))
out("audit finds %d further user-level theorem constants in the L1 modules that the receipt does not list (private or non-`theorem`-line declarations: %d private)" % (o5_extra_thm, o5_extra_priv))
out("   by module (extra, of which private):", {m: v for m, v in l1_extra_by_mod.items() if v[0]})
out("   by cause (L2-d6: user-level theorem constants that check_proofs.py never queries):", dict(l1_extra_cat))
for m, nm, cat in l1_extra_names:
    out("      extra %s :: %s :: %s" % (m, nm, cat))
for e in lim(o5_examples, 8, "O5 examples"):
    out("   O5 example:", e)
o5_ok = o5_missing == 0 and o5_diff == 0 and (SMOKE or o5_total == 581) and all(l1_aud[m]["ok"] for m in l1_mods)
O5 = o5_ok
out("O5 -> %s" % ("PASS" if O5 else "FAIL"))

# ----------------------------------------------------------------------------------------------------------------------
# P4 / O8: byte-identical copies reproduce the L1 receipt
# ----------------------------------------------------------------------------------------------------------------------
sec("P4 / O8 byte-identical copies of L1 modules: compile result and audited theorem -> axioms map vs the L1 receipt")
o8_ok = True
o8_rows = []
for f in ident18:
    if f not in unit_res:
        o8_rows.append((f, "not in this run (smoke subset)"))
        continue
    r = unit_res[f]
    mod = os.path.basename(f)[:-5]
    good = r["status"] == "COMPILED_PASS" and r["errors"] == 0 and r["warnings"] == 0
    msg = r["status"]
    if good:
        a = audit_res[f]
        byuser = {x["user"]: x for x in a["rows"] if x["kind"] == "theorem" and not x["aux"]}
        miss = [nm for nm in RECEIPT[mod] if nm not in byuser]
        dif = [nm for nm in RECEIPT[mod] if nm in byuser and byuser[nm]["axioms"] != RECEIPT[mod][nm]]
        good = good and not miss and not dif and a["ok"]
        msg = "pass; receipt names %d, missing %d, axiom sets differ %d" % (len(RECEIPT[mod]), len(miss), len(dif))
    o8_ok = o8_ok and good
    o8_rows.append((f, ("OK " if good else "BAD ") + msg + "; warnings %d" % r["warnings"]))
for f, msg in o8_rows:
    out("  %s : %s" % (f.replace("evidence/current/", "e/"), msg))
out("O8/P4 -> %s (%d identical files)" % ("PASS" if o8_ok else "FAIL", len(ident18)))

# ----------------------------------------------------------------------------------------------------------------------
# L2.3 static policy scan (scope A) and L2.6 (all tracked + archive)
# ----------------------------------------------------------------------------------------------------------------------
sec("L2.3 static policy scan, comment-stripped (A = repo function, C = string-aware), scope A (%d files)" % len(SCOPE_A))
cols = ["sorry", "admit", "unsafe", "axiom", "constant", "opaque", "native_decide", "decide", "partial", "implemented_by", "ofReduceBool"]
out("file | " + " ".join(cols) + " | axiom_decl(repo regex) axiom_decl_mod | C-variant gate total")
tot = Counter()
scan_A, scan_C = {}, {}
for f in files:
    scan_A[f] = scan(SA[f])
    scan_C[f] = scan(SC[f])
for f in SCOPE_A:
    ca, cc = scan_A[f], scan_C[f]
    for k in cols + ["axiom_decl", "axiom_decl_mod"]:
        tot[k] += ca[k]
    out("  S %s | %s | %d %d | %d" % (f.replace("evidence/current/", "e/"), " ".join(str(ca[k]) for k in cols), ca["axiom_decl"], ca["axiom_decl_mod"], gate_total(cc)))
out("TOTALS scope A (stripper A): " + ", ".join("%s=%d" % (k, tot[k]) for k in cols + ["axiom_decl", "axiom_decl_mod"]))
totC = Counter()
for f in SCOPE_A:
    for k in cols + ["axiom_decl", "axiom_decl_mod"]:
        totC[k] += scan_C[f][k]
out("TOTALS scope A (stripper C): " + ", ".join("%s=%d" % (k, totC[k]) for k in cols + ["axiom_decl", "axiom_decl_mod"]))
gate_hits = [(f, k, scan_A[f][k], scan_C[f][k]) for f in SCOPE_A for k in GATE_KEYS if scan_A[f][k] or scan_C[f][k]]
out("gate tokens (sorry, admit, unsafe, axiom/constant/opaque declarations) nonzero in scope A: %d file/token pairs" % len(gate_hits))
for h in gate_hits[:20]:
    out("   GATE HIT", h)
out("hit lists (file:line), stripper A: every gate token (sorry, admit, unsafe, axiom, constant, opaque) and native_decide, scope A:")
n_hit_lines = 0
nd_files = Counter()
for f in SCOPE_A:
    for ln, t, l in hit_lines(SA[f], GATE_TOKENS + ["native_decide"], text[f]):
        n_hit_lines += 1
        nd_files[f] += 1 if t == "native_decide" else 0
        out("   HIT(A) %s:%d [%s] %s" % (f.replace("evidence/current/", "e/"), ln, t, l))
n_hit_C = 0
for f in SCOPE_A:
    for ln, t, l in hit_lines(SC[f], GATE_TOKENS, text[f]):
        n_hit_C += 1
        out("   HIT(C) %s:%d [%s] %s" % (f.replace("evidence/current/", "e/"), ln, t, l))
out("hit lines listed: stripper A %d (gate tokens and native_decide), stripper C %d (gate tokens); files with native_decide hits: %s" % (n_hit_lines, n_hit_C, {k.split("/")[-1]: v for k, v in nd_files.items() if v}))
gate_lines = [(f, ln, t) for f in SCOPE_A for ln, t, l in hit_lines(SA[f], GATE_TOKENS, text[f])]
gate_linesC = [(f, ln, t) for f in SCOPE_A for ln, t, l in hit_lines(SC[f], GATE_TOKENS, text[f])]
L23_ok = not gate_hits
VERDICT["L2.3"] = ("PASS" if L23_ok else "FAIL", "gate-token hits: stripper A %d %s, stripper C %d %s; native_decide=%d in %d file(s); partial=%d implemented_by=%d ofReduceBool=%d"
                   % (len(gate_lines), ["%s:%d[%s]" % (f.split("/")[-1], ln, t) for f, ln, t in gate_lines], len(gate_linesC), ["%s:%d[%s]" % (f.split("/")[-1], ln, t) for f, ln, t in gate_linesC],
                      tot["native_decide"], sum(1 for v in nd_files.values() if v), tot["partial"], tot["implemented_by"], tot["ofReduceBool"]))
out("L2.3 -> %s  (%s)" % VERDICT["L2.3"])

sec("L2.6 archive members versus tracked files (static, text only)")
tr_s = sum(scan_A[f]["sorry"] for f in files)
tr_a = sum(scan_A[f]["axiom_decl_mod"] for f in files)
tr_sC = sum(scan_C[f]["sorry"] for f in files)
tr_aC = sum(scan_C[f]["axiom_decl_mod"] for f in files)
out("all %d tracked files: sorry %d (A) %d (C); axiom/constant/opaque declarations %d (A, with modifiers) %d (C); repo-regex axiom declarations %d" %
    (len(files), tr_s, tr_sC, tr_a, tr_aC, sum(scan_A[f]["axiom_decl"] for f in files)))
out("word `axiom` (any use) in comment-stripped text over all 251 tracked files: A %d, C %d; word `sorry`: A %d, C %d; word `admit`: A %d, C %d; word `unsafe`: A %d, C %d"
    % (sum(scan_A[f]["axiom"] for f in files), sum(scan_C[f]["axiom"] for f in files), sum(scan_A[f]["sorry"] for f in files), sum(scan_C[f]["sorry"] for f in files),
       sum(scan_A[f]["admit"] for f in files), sum(scan_C[f]["admit"] for f in files), sum(scan_A[f]["unsafe"] for f in files), sum(scan_C[f]["unsafe"] for f in files)))
tsvrows = {}
for l in open(S + "/work/lean_files.tsv", encoding="utf-8").read().split("\n")[1:]:
    p = l.split("\t")
    if len(p) >= 10:
        tsvrows[p[1]] = {"axioms": int(p[5]), "sorry": int(p[8]), "shard": p[0]}
v_a = v_s = 0
v_rows = []
for v in vfiles:
    key = "virtual/" + v
    ca = scan(SA[key]) if SA[key] is not None else None
    if ca is None:
        continue
    na, ns_ = ca["axiom_decl_mod"], ca["sorry"]
    if na or ns_ or (key in tsvrows and (tsvrows[key]["axioms"] or tsvrows[key]["sorry"])):
        v_rows.append((key, na, ns_, tsvrows.get(key)))
    v_a += na
    v_s += ns_
out("archive members scanned: %d (lean_files.tsv lists %d virtual rows). rescan: axiom declarations %d, sorry %d" % (len(vfiles), sum(1 for k in tsvrows if k.startswith("virtual/")), v_a, v_s))
l6_match = True
for key, na, ns_, tr in v_rows:
    short = key.split(".zip/")[-1]
    zipn = key.split("/")[1].split("__")[-1]
    okk = tr is not None and tr["axioms"] == na and tr["sorry"] == ns_
    l6_match = l6_match and okk
    out("   archive %-60s zip=%s axioms %d (tsv %s) sorry %d (tsv %s) %s" % (short[:60], zipn[:40], na, tr and tr["axioms"], ns_, tr and tr["sorry"], "equal" if okk else "DIFFERENT"))
all_fluid = all("CRAM-Fluid-Complete.zip" in key for key, na, ns_, tr in v_rows)
tsv_totals = (sum(r["axioms"] for r in tsvrows.values()), sum(r["sorry"] for r in tsvrows.values()))
out("lean_files.tsv totals (all 349 rows): axioms %d, sorry %d; archive rescan %d / %d; rows with a hit: %d; all in CRAM-Fluid-Complete.zip: %s" % (tsv_totals[0], tsv_totals[1], v_a, v_s, len(v_rows), all_fluid))
L26_ok = tr_s == 0 and tr_sC == 0 and tr_a == 0 and tr_aC == 0 and v_a == 10 and v_s == 14 and len(v_rows) == 9 and all_fluid and l6_match
VERDICT["L2.6"] = ("PASS" if L26_ok else "FAIL", "tracked sorry %d/%d axiom-decl %d/%d (A/C); archive rescan axioms %d sorry %d in %d members, all in CRAM-Fluid-Complete.zip: %s; per-file equal to lean_files.tsv: %s"
                   % (tr_s, tr_sC, tr_a, tr_aC, v_a, v_s, len(v_rows), all_fluid, l6_match))
out("L2.6 -> %s  (%s)" % VERDICT["L2.6"])

# ----------------------------------------------------------------------------------------------------------------------
# Controls C1..C8
# ----------------------------------------------------------------------------------------------------------------------
sec("L2.8 controls C1..C8 (mutants in S/tests/L2/work/mutants/, never in the repo)")
MUT = {}
MUT["C1"] = ("MutFalse", "import Std\ntheorem l2_false : 2 + 2 = 5 := by decide\n")
MUT["C2"] = ("MutSorry", "import Std\ntheorem l2_sorry : (1 : Nat) = 1 := by sorry\n")
MUT["C3"] = ("MutNative", "import Std\ntheorem l2_native : (List.range 10).length = 10 := by native_decide\n")
MUT["C4"] = ("MutComment", "import Std\n-- sorry in a line comment\n/- sorry in a block /- nested sorry -/ still sorry -/\n/-- sorry in a doc comment -/\n"
             "theorem l2_ok : (1 : Nat) = 1 := rfl\n/-! sorry in a module doc -/\n")
MUT["C5"] = ("MutImport", "import NoSuchModuleXYZ\ntheorem l2_t : True := trivial\n")
MUT["C7"] = ("MutAxiom", "import Std\naxiom l2_bad : False\ntheorem l2_use : (1 : Nat) = 2 := l2_bad.elim\n")
MUT["C8"] = ("MutString", "import Std\ndef l2_s : String := \"--\" theorem l2_hid : (1 : Nat) = 1 := by sorry\n")
real_small = [f for f in SCOPE_A if f.endswith("prime-observables/pressure-two-axis/PrimeObservablePressure.lean")]
if real_small:
    base_txt = text[real_small[0]]
    MUT["C6a"] = ("MutRealCopy", base_txt)
    MUT["C6b"] = ("MutRealFalse", base_txt + "\n\ntheorem l2_mutant_false : (2 : Nat) + 2 = 5 := by decide\n")
mut_res = {}


def build_mut(k):
    name, src = MUT[k]
    d_ = W + "/mutants/" + k
    os.makedirs(d_ + "/out", exist_ok=True)
    open(d_ + "/%s.lean" % name, "w", encoding="utf-8").write(src)
    r = run_lean(["-o", d_ + "/out/%s.olean" % name, "%s.lean" % name], d_, d_ + "/none", 120)
    pr = parse_out(r["out"])
    open(W + "/logs/mut_%s.log" % k, "w", encoding="utf-8").write(r["out"])
    ok = r["rc"] == 0 and pr["errors"] == 0
    a = None
    if ok:
        a = run_audit("mut_" + k, name, d_ + "/out")
    return k, r, pr, a


with ThreadPoolExecutor(max_workers=2) as ex:
    for k, r, pr, a in ex.map(build_mut, sorted(MUT)):
        mut_res[k] = (r, pr, a)


def sweep_scan(src):
    return scan(strip_A(src)), scan(strip_C(src))


ctl = {}
r, pr, a = mut_res["C1"]
ctl["C1"] = (r["rc"] != 0 and pr["errors"] >= 1, "rc=%d errors=%d first=%s" % (r["rc"], pr["errors"], pr["first_error"][:90]))
r, pr, a = mut_res["C2"]
sa, sc_ = sweep_scan(MUT["C2"][1])
ax2 = [x for x in a["rows"] if x["user"] == "l2_sorry" and not x["aux"]] if a else []
ctl["C2"] = (r["rc"] == 0 and pr["sorry_warn"] == 1 and sa["sorry"] == 1 and sc_["sorry"] == 1 and bool(ax2) and ax2[0]["axioms"] == ["sorryAx"],
             "rc=%d sorry_warnings=%d static sorry A=%d C=%d audit axioms=%s" % (r["rc"], pr["sorry_warn"], sa["sorry"], sc_["sorry"], ax2[0]["axioms"] if ax2 else None))
r, pr, a = mut_res["C3"]
sa, sc_ = sweep_scan(MUT["C3"][1])
ax3 = [x for x in a["rows"] if x["user"] == "l2_native" and not x["aux"]] if a else []
ctl["C3"] = (r["rc"] == 0 and sa["native_decide"] == 1 and sc_["native_decide"] == 1 and bool(ax3) and "Lean.ofReduceBool" in ax3[0]["axioms"],
             "rc=%d static native_decide A=%d C=%d audit axioms=%s" % (r["rc"], sa["native_decide"], sc_["native_decide"], ax3[0]["axioms"] if ax3 else None))
r, pr, a = mut_res["C4"]
sa, sc_ = sweep_scan(MUT["C4"][1])
ctl["C4"] = (r["rc"] == 0 and pr["sorry_warn"] == 0 and sa["sorry"] == 0 and sc_["sorry"] == 0,
             "rc=%d sorry_warnings=%d static sorry A=%d C=%d (raw word count in the text: %d)" % (r["rc"], pr["sorry_warn"], sa["sorry"], sc_["sorry"], len(re.findall(r"\bsorry\b", MUT["C4"][1]))))
r, pr, a = mut_res["C5"]
k5 = classify("formal/controls/OrderTest.lean", "NoSuchModuleXYZ")
ctl["C5"] = (k5[0] == "unresolved" and r["rc"] != 0 and "unknown module prefix" in r["out"], "classifier=%s rc=%d first=%s" % (k5[0], r["rc"], pr["first_error"][:80]))
if "C6a" in mut_res:
    ra, pa, aa = mut_res["C6a"]
    rb, pb, ab = mut_res["C6b"]
    ctl["C6"] = (ra["rc"] == 0 and pa["errors"] == 0 and rb["rc"] != 0 and pb["errors"] >= 1,
                 "unmutated copy rc=%d errors=%d; with false theorem appended rc=%d errors=%d first=%s" % (ra["rc"], pa["errors"], rb["rc"], pb["errors"], pb["first_error"][:70]))
else:
    ctl["C6"] = (False, "real small file not found")
r, pr, a = mut_res["C7"]
sa, sc_ = sweep_scan(MUT["C7"][1])
ax7 = {x["user"]: x["axioms"] for x in a["rows"] if not x["aux"]} if a else {}
ctl["C7"] = (r["rc"] == 0 and sa["axiom_decl"] == 1 and sa["axiom_decl_mod"] == 1 and ax7.get("l2_use") == ["l2_bad"],
             "rc=%d static axiom decl=%d audit axioms of l2_use=%s" % (r["rc"], sa["axiom_decl"], ax7.get("l2_use")))
r, pr, a = mut_res["C8"]
sa, sc_ = sweep_scan(MUT["C8"][1])
ctl["C8"] = (r["rc"] == 0 and pr["sorry_warn"] == 1 and sa["sorry"] == 0 and sc_["sorry"] == 1,
             "rc=%d Lean sorry warnings=%d; repo stripper A counts sorry=%d; string-aware C counts sorry=%d" % (r["rc"], pr["sorry_warn"], sa["sorry"], sc_["sorry"]))
for k in sorted(ctl):
    out("%s %s  %s" % (k, "behaves as stated" if ctl[k][0] else "UNEXPECTED", ctl[k][1]))
if ctl["C8"][0]:
    FRICTIONS.append("formal/universal/check_proofs.py without_comments is not string-literal aware: on a line such as `def s : String := \"--\" theorem t : 1 = 1 := by sorry` it drops the rest of the line, "
                     "so a sorry after a \"--\" literal on the same line would pass its static gate (Lean still warns). Control C8 shows A=0, string-aware C=1. No tracked file triggers it (L2.3).")

# ----------------------------------------------------------------------------------------------------------------------
# O7: closure conflicts
# ----------------------------------------------------------------------------------------------------------------------
conf_all = [(f, c) for f in order for c in unit_res[f]["conflicts"]]
O7 = not conf_all
out("O7 closure conflicts (one module name, two non-identical providers in a stage): %d -> %s" % (len(conf_all), "PASS" if O7 else "FAIL"))
for f, c in lim(conf_all, 8, "conflicts"):
    out("   CONFLICT", f, c)

# ----------------------------------------------------------------------------------------------------------------------
# L2.2 verdict, tables, L2.4, L2.5, L2.7, L2.9
# ----------------------------------------------------------------------------------------------------------------------
sec("L2.2 / L2.4 / L2.5 / L2.7 / L2.9 summaries and tables")
n_decls_all = sum(len(v) for v in decls.values())
out("lean_decls.jsonl: %d declarations in %d files (brief says 4,326); tracked-file declarations %d in %d files"
    % (n_decls_all, len(decls), sum(len(v) for k, v in decls.items() if k in tracked), sum(1 for k in decls if k in tracked)))
rows_tab = []
status_of = {}


def blocked_label(f):
    s = memo_status[f]
    chain = " -> ".join(modname(x) for x in s[3])
    return "BLOCKED(%s %s via %s)" % ("external import" if s[1] == "external" else "unresolved module", s[2], chain) if len(s[3]) > 1 else \
        "BLOCKED(%s %s)" % ("external import" if s[1] == "external" else "unresolved module", s[2])


hdr = ["scope", "file", "module", "status", "evidence_import_line", "n_imports", "imports_core", "imports_project", "imports_external", "imports_unresolved", "byte_identical_to",
       "l1_same_name", "exit", "errors", "warnings", "sorry_warnings", "printed_axioms", "audit_user_theorems", "audit_other_decls", "audit_flagged", "extracted_decls",
       "extracted_theorems", "extracted_theorems_in_olean", "olean_theorems_not_extracted", "elapsed_ms", "first_error", "likely_cause"]
for f in SCOPE_A + SCOPE_B:
    ks = Counter(resolved[(f, m)][0] for m, ln in imports[f])
    ident = ";".join(same_other.get(f, []))
    l1n = ("%s (%s)" % (l1_same[f][0], "identical" if l1_same[f][1] else "DIFFERENT")) if f in l1_same else ""
    if memo_status[f][0] == "BLOCKED":
        st_ = blocked_label(f)
        ev = "%s:%d" % memo_status[f][4]
        row = [scope_of[f], f, modname(f), st_, ev, len(imports[f]), ks["core"], ks["project"], ks["external"], ks["unresolved"], ident, l1n]
        row += ["-"] * (len(hdr) - len(row))
        status_of[f] = ("BLOCKED", st_)
    elif f not in unit_res:
        st_ = "NOT_ATTEMPTED(smoke subset)"
        row = [scope_of[f], f, modname(f), st_, "", len(imports[f]), ks["core"], ks["project"], ks["external"], ks["unresolved"], ident, l1n] + ["-"] * (len(hdr) - 12)
        status_of[f] = ("NOT_ATTEMPTED", st_)
    else:
        r = unit_res[f]
        if r["status"] == "NOT_ATTEMPTED":
            st_ = "NOT_ATTEMPTED(%s)" % r["reason"]
        else:
            st_ = r["status"]
        status_of[f] = (r["status"], st_)
        ext = decls.get(f, [])
        ext_th = [x for x in ext if x["kind"] in ("theorem", "lemma")]
        ar = audit_res.get(f)
        nth = nother = nflag = oth_in = oth_not = "-"
        if ar:
            ol = {x["user"] for x in ar["rows"] if x["kind"] == "theorem" and not x["aux"]}
            ex_names = {x["qualified"] for x in ext_th}
            nth, nother, nflag = ar["n_thm"], ar["n_other"], len(ar["bad"])
            oth_in = len(ex_names & ol)
            oth_not = len(ol - ex_names)
            r["extr"] = {"extracted_theorems_only_in_source": sorted(ex_names - ol)[:5], "olean_not_extracted": sorted(ol - ex_names)[:5]}
        row = [scope_of[f], f, modname(f), st_, "", len(imports[f]), ks["core"], ks["project"], ks["external"], ks["unresolved"], ident, l1n,
               r["rc"], r["errors"], r["warnings"], r["sorry_warn"], len(r["printed"]), nth, nother, nflag, len(ext), len(ext_th), oth_in, oth_not, r["ms"],
               r["first_error"][:200], r.get("cause", "")]
    rows_tab.append(row)
with open(OUTD + "/lean_sweep_table.tsv", "w", encoding="utf-8") as fh:
    fh.write("\t".join(hdr) + "\n")
    for row in rows_tab:
        fh.write("\t".join(tsv(x) for x in row) + "\n")
n_ax_rows = 0
with open(OUTD + "/lean_axioms.tsv", "w", encoding="utf-8") as fh:
    fh.write("declaration\tfile\taxioms\tkind\tprivate\tsource_printed\tflag\n")
    for f in passed:
        printed_names = {nm for nm, ax in unit_res[f]["printed"]}
        for r in sorted(audit_res[f]["rows"], key=lambda x: (x["user"], x["raw"])):
            if r["aux"]:
                continue
            fl = flag_label(r["axioms"])
            fh.write("\t".join([tsv(r["user"]), f, ",".join(r["axioms"]) if r["axioms"] else "NONE", r["kind"], "1" if r["priv"] else "0",
                                "Y" if (r["user"] in printed_names or r["raw"] in printed_names) else "N", fl]) + "\n")
            n_ax_rows += 1
out("wrote %s/lean_sweep_table.tsv (%d rows) and %s/lean_axioms.tsv (%d declaration rows); axioms column: sorted comma list, NONE = axiom-free"
    % (OUTD, len(rows_tab), OUTD, n_ax_rows))

# L2.2 verdict (scope A)
elig_A = [f for f in SCOPE_A if memo_status[f][0] == "OK"]
res_A = [unit_res[f] for f in elig_A if f in unit_res]
a_pass = sum(1 for r in res_A if r["status"] == "COMPILED_PASS")
a_fail = sum(1 for r in res_A if r["status"] == "COMPILED_FAIL")
a_na = sum(1 for r in res_A if r["status"] == "NOT_ATTEMPTED") + (len(elig_A) - len(res_A))
bl_A_ext = sum(1 for f in SCOPE_A if memo_status[f][0] == "BLOCKED" and memo_status[f][1] == "external")
bl_A_un = sum(1 for f in SCOPE_A if memo_status[f][0] == "BLOCKED" and memo_status[f][1] == "unresolved")
out("L2.2 scope A: eligible %d: COMPILED_PASS %d, COMPILED_FAIL %d, NOT_ATTEMPTED %d" % (len(elig_A), a_pass, a_fail, a_na))
for r in res_A:
    if r["status"] == "COMPILED_FAIL":
        out("   FAIL %s | first error: %s | likely cause: %s" % (r["file"].replace("evidence/current/", "e/"), r["first_error"][:260], r.get("cause", "")))
tot_ms = sum(r["ms"] for r in res_A)
out("sum of per-file compile ms (scope A) %d; slowest: %s" % (tot_ms, sorted(((r["ms"], os.path.basename(r["file"])) for r in res_A), reverse=True)[:5]))
smoke10 = [f for f in SCOPE_A if f.startswith("formal/universal/")]
p5_smoke = all(unit_res.get(f, {}).get("status") == "COMPILED_PASS" for f in smoke10)
p5_casc = unit_res.get("evidence/current/universal-cascade-2026-12-27/lean/UniversalCascade.lean", {}).get("status") == "COMPILED_PASS"
out("P5: all %d Smoke files COMPILED_PASS: %s; UniversalCascade.lean COMPILED_PASS: %s" % (len(smoke10), p5_smoke, p5_casc))
warn_files = [(os.path.basename(r["file"]), r["warnings"], r["sorry_warn"]) for r in res_A if r["warnings"] or r["sorry_warn"]]
out("scope-A compiled files with warnings: %d %s" % (len(warn_files), warn_files[:12]))
VERDICT["L2.2"] = ("PASS" if (a_fail == 0 and a_na == 0) else "FAIL", "eligible %d: pass %d fail %d not attempted %d" % (len(elig_A), a_pass, a_fail, a_na))
out("L2.2 -> %s  (%s)" % VERDICT["L2.2"])

# L2.4
valid = re.compile(r"^(COMPILED_PASS|COMPILED_FAIL|BLOCKED\((external import|unresolved module) .+\)|NOT_ATTEMPTED\(.+\))$")
bad_status = [f for f in SCOPE_A if not valid.match(status_of[f][1])]
tabA = sum(1 for row in rows_tab if row[0] == "A")
out("L2.4: scope-A rows %d; invalid status strings %d; tables written; O6 printed-vs-audit: %s" % (tabA, len(bad_status), "PASS" if O6 else "FAIL"))
cc_rows = [(os.path.basename(f), len(decls.get(f, [])), len(unit_res[f]["printed"]), audit_res[f]["n_thm"] if f in audit_res else None) for f in passed if scope_of[f] == "A"]
out("per compiled scope-A file: (file, extracted decls, #print axioms outputs, olean user-level theorems):")
for c in cc_rows:
    out("   X", c)
n_ex_decl = sum(c[1] for c in cc_rows)
n_pr = sum(c[2] for c in cc_rows)
n_ol = sum(c[3] for c in cc_rows if c[3] is not None)
out("compiled scope-A totals: extracted declarations %d; #print axioms outputs %d; olean user-level theorems %d" % (n_ex_decl, n_pr, n_ol))
ex_only = sum(len(unit_res[f].get("extr", {}).get("extracted_theorems_only_in_source", [])) for f in passed)
mis = [(os.path.basename(f), unit_res[f]["extr"]) for f in passed if unit_res[f].get("extr") and (unit_res[f]["extr"]["extracted_theorems_only_in_source"] or unit_res[f]["extr"]["olean_not_extracted"])]
out("files where extracted theorem/lemma names and olean user-level theorem names differ: %d (examples)" % len(mis))
for x in lim(mis, 12, "extraction differences"):
    out("   EXTR", x)
VERDICT["L2.4"] = ("PASS" if (tabA == 92 or SMOKE) and not bad_status and O6 else "FAIL", "scope-A rows %d, invalid statuses %d, printed-vs-audit %s" % (tabA, len(bad_status), O6))
out("L2.4 -> %s  (%s)" % VERDICT["L2.4"])

# L2.5
cn = {"files in scope": len(SCOPE_A), "compiled pass": a_pass, "compiled fail": a_fail, "blocked by external import": bl_A_ext, "blocked by unresolved module": bl_A_un, "not attempted": a_na}
out("L2.5 totals (scope A): " + "; ".join("%s %d" % (k, v) for k, v in cn.items()))
sum_ok = a_pass + a_fail + bl_A_ext + bl_A_un + a_na == len(SCOPE_A)
tab_counts = Counter(("PASS" if row[3] == "COMPILED_PASS" else "FAIL" if row[3] == "COMPILED_FAIL" else "EXT" if row[3].startswith("BLOCKED(external") else "UNRES" if row[3].startswith("BLOCKED(unresolved") else "NA") for row in rows_tab if row[0] == "A")
out("table row counts (scope A): %s; arithmetic closes: %s" % (dict(tab_counts), sum_ok))
VERDICT["L2.5"] = ("PASS" if sum_ok and tab_counts["PASS"] == a_pass and tab_counts["FAIL"] == a_fail and tab_counts["EXT"] == bl_A_ext else "FAIL", "; ".join("%s %d" % (k, v) for k, v in cn.items()))
out("L2.5 -> %s" % (VERDICT["L2.5"],))

# L2.7
offend_units = sorted({f for f, r in flag_rows})
n_ofr = sum(1 for f, r in flag_rows if "Lean.ofReduceBool" in r["axioms"])
n_sorryax = sum(1 for f, r in flag_rows if "sorryAx" in r["axioms"])
other_ax = Counter(a for f, r in flag_rows for a in r["axioms"] if a not in ALLOWED)
printed_bad = [(f, nm, ax) for f in passed for nm, ax in unit_res[f]["printed"] if set(ax) - ALLOWED]
out("L2.7: audited declarations %d (theorems %d) in %d compiled units; flagged declarations %d (with Lean.ofReduceBool %d, with sorryAx %d); offending axiom names %s; offending units %s; printed `#print axioms` outside the three: %d"
    % (n_decl_audited, n_thm_audited, len(passed), len(flag_rows), n_ofr, n_sorryax, dict(other_ax), [os.path.basename(u) for u in offend_units], len(printed_bad)))
audit_fail_units = [f for f in passed if not audit_res[f]["ok"]]
out("audit runs that failed to produce a complete listing: %d %s" % (len(audit_fail_units), [os.path.basename(f) for f in audit_fail_units]))
VERDICT["L2.7"] = ("PASS" if (not flag_rows and not printed_bad and not audit_fail_units) else "FAIL",
                   "audited %d declarations (%d theorems) in %d units; flagged %d (ofReduceBool %d, sorryAx %d) in units %s" % (n_decl_audited, n_thm_audited, len(passed), len(flag_rows), n_ofr, n_sorryax, [os.path.basename(u) for u in offend_units]))
out("L2.7 -> %s  (%s)" % VERDICT["L2.7"])

# L2.9
sec("L2.9 adapters/** (117 files): the brief's assumption that all need Mathlib")
bB = Counter()
for f in SCOPE_B:
    s = memo_status[f]
    bB["OK" if s[0] == "OK" else s[2].split(".")[0]] += 1
out("adapters/** classification by root cause: %s (total %d)" % (dict(bB), len(SCOPE_B)))
for f in SCOPE_B:
    s = memo_status[f]
    if s[0] == "OK" or s[2].split(".")[0] != "Mathlib":
        out("   %s : %s" % (f, "compile-eligible" if s[0] == "OK" else blocked_label(f) + " at " + "%s:%d" % s[4]))
exB = [f for f in SCOPE_B if memo_status[f][0] == "OK"]
for f in exB:
    r = unit_res.get(f)
    if r:
        a = audit_res.get(f)
        out("   B compiled %s: %s rc=%s err=%d warn=%d printed=%d audit thm=%s flagged=%s ms=%d" % (f, r["status"], r["rc"], r["errors"], r["warnings"], len(r["printed"]), a and a["n_thm"], a and len(a["bad"]), r["ms"]))
all_mathlib = bB["Mathlib"] == len(SCOPE_B)
VERDICT["L2.9"] = ("PASS" if all_mathlib else "FAIL", "adapters %d: Mathlib-blocked %d; compile-eligible %d; blocked by other roots %s" % (len(SCOPE_B), bB["Mathlib"], bB["OK"], {k: v for k, v in bB.items() if k not in ("OK", "Mathlib")}))
out("L2.9 -> %s  (%s)" % VERDICT["L2.9"])
if not all_mathlib:
    FRICTIONS.append("Brief assumes adapters/** all need Mathlib: %d of %d files do not (compile-eligible with the pinned toolchain: %s; blocked by the external git package KElimination instead: %d CRAMMockThetaBridge files)."
                     % (len(SCOPE_B) - bB["Mathlib"], len(SCOPE_B), [os.path.basename(f) for f in exB], sum(v for k, v in bB.items() if k == "KElimination")))
if amb_diff:
    FRICTIONS.append("same module name, different bytes (resolution picked the nearest by the registered order; alternatives recorded): " + "; ".join("%s imports %s" % (f.split("/")[-2] + "/" + f.split("/")[-1], m) for f, m, p, bad in amb_diff[:6]))

# L2.8
o_all = {"O1": O1, "O2": O2, "O3": O3, "O4": not o4_bad, "O5": O5, "O6": O6, "O7": O7, "O8": o8_ok}
c_all = {k: v[0] for k, v in ctl.items()}
VERDICT["L2.8"] = ("PASS" if all(o_all.values()) and all(c_all.values()) else "FAIL", "instrument checks %s; controls %s" % ({k: v for k, v in o_all.items()}, {k: v for k, v in c_all.items()}))
out("L2.8 -> %s  (%s)" % VERDICT["L2.8"])

# ----------------------------------------------------------------------------------------------------------------------
# Predictions P1..P8 (checked against the run)
# ----------------------------------------------------------------------------------------------------------------------
sec("Predictions of the preregistration, checked")
P = {}
P["P1 scope-A unresolved edges = 0"] = edge_cls["unresolved"] == 0
P["P2 scope A: 62 eligible / 30 blocked (7 direct, 23 chain), 0 unresolved"] = (D["static_A"]["eligible"], D["static_A"]["blocked_external"], D["static_A"]["direct_external"], D["static_A"]["blocked_unresolved"]) == (62, 30, 7, 0)
P["P2 scope B: 3 eligible / 111 Mathlib (55 direct) / 3 KElimination"] = (D["static_B"]["eligible"], D["static_B"]["roots"].get("Mathlib"), D["static_B"]["roots"].get("KElimination")) == (3, 111, 3) and \
    sum(1 for f in SCOPE_B if memo_status[f][0] == "BLOCKED" and memo_status[f][2].split(".")[0] == "Mathlib" and direct_ext[f]) == 55
P["P3 gate tokens 0; native_decide=14 in exactly 1 file (UniversalCascade); partial=implemented_by=ofReduceBool=0"] = (not gate_hits and tot["native_decide"] == 14 and sum(1 for v in nd_files.values() if v) == 1
        and "UniversalCascade.lean" in "".join(k for k, v in nd_files.items() if v) and tot["partial"] == 0 and tot["implemented_by"] == 0 and tot["ofReduceBool"] == 0)
P["P4 18 identical / 5 variants; the 18 reproduce the L1 receipt"] = (len(ident18) == 18 and len(variants5) == 5 and o8_ok)
P["P5 10 Smoke files and UniversalCascade compile"] = p5_smoke and p5_casc
P["P6 exactly one violating unit (UniversalCascade) with 14 ofReduceBool theorems; no sorryAx"] = (len(offend_units) == 1 and "UniversalCascade.lean" in offend_units[0] and n_ofr == 14 and n_sorryax == 0
        and len(flag_rows) == 14)
P["P7 archive rescan 10 axioms / 14 sorry in 9 members"] = (v_a == 10 and v_s == 14 and len(v_rows) == 9)
P["P8 audit reproduces 581 receipt rows; #print axioms == collectAxioms"] = O5 and O6 and o5_total == 581
P3a = not gate_hits
P3b = tot["native_decide"] == 14 and sum(1 for v in nd_files.values() if v) == 1 and "UniversalCascade.lean" in "".join(k for k, v in nd_files.items() if v)
P3c = tot["partial"] == 0 and tot["implemented_by"] == 0 and tot["ofReduceBool"] == 0
out("  P3 parts: (a) all six policy tokens 0 under A and C: %s; (b) native_decide = 14 in exactly UniversalCascade.lean: %s; (c) partial = implemented_by = ofReduceBool = 0: %s" % (P3a, P3b, P3c))
for k, v in P.items():
    out("  %s -> %s" % (k, "holds" if v else "DOES NOT HOLD"))
D["predictions"] = {k: bool(v) for k, v in P.items()}

# ----------------------------------------------------------------------------------------------------------------------
# Mentions (mechanical MENTIONED edges: S6 numerals and moduli in declaration signatures)
# ----------------------------------------------------------------------------------------------------------------------
sec("Mechanical MENTIONED edges: lanes named in declaration signatures (lean_decls.jsonl 'sig'), scope A plus compiled B")
SPECIALM = [30030, 30031, 30029, 2730, 60061, 210, 143, 11960, 3003, 2310, 1001, 385, 105, 840, 24, 120, 168, 1440, 5760]
S6 = (2, 3, 5, 7, 11, 13)
NUMRE = re.compile(r"(?<![\w.])(\d+)(?![\w.])")
from math import gcd
mentions = {}
for f in SCOPE_A + exB:
    lane_ct, mod_ct = Counter(), Counter()
    for r in decls.get(f, []):
        for mnum in NUMRE.findall(r["sig"]):
            n = int(mnum)
            if n in S6:
                lane_ct[n] += 1
            if n in SPECIALM:
                mod_ct[n] += 1
    if lane_ct or mod_ct:
        mentions[f] = {"lanes": {str(k): v for k, v in sorted(lane_ct.items())}, "moduli": {str(k): v for k, v in sorted(mod_ct.items())},
                       "n_decls": len(decls.get(f, [])), "guarded_by_moduli": sorted({p for n in mod_ct for p in S6 if gcd(30030, n) % p == 0})}
out("files with at least one S6 numeral or listed modulus in a declaration signature: %d of %d (decl rows used: %d)" % (len(mentions), len(SCOPE_A + exB), sum(len(decls.get(f, [])) for f in SCOPE_A + exB)))
lane_files = Counter()
for f, mm_ in mentions.items():
    for k in mm_["lanes"]:
        lane_files[k] += 1
out("files naming each lane numeral:", dict(sorted(lane_files.items(), key=lambda kv: int(kv[0]))))
out("files naming M-related moduli:", Counter(k for mm_ in mentions.values() for k in mm_["moduli"]).most_common(8))

# ----------------------------------------------------------------------------------------------------------------------
# Persist
# ----------------------------------------------------------------------------------------------------------------------
D.update({"verdicts": {k: list(v) for k, v in VERDICT.items()}, "frictions": FRICTIONS, "counts": {"tracked": len(files), "scopeA": len(SCOPE_A), "scopeB": len(SCOPE_B), "L1": len(L1SET)},
          "totals_A": cn, "edge_classes": dict(edge_cls), "edge_where": dict(edge_where), "controls": {k: [bool(v[0]), v[1]] for k, v in ctl.items()},
          "instrument": {k: bool(v) for k, v in o_all.items()}, "rows": [dict(zip(hdr, row)) for row in rows_tab],
          "units": {f: {k: v for k, v in unit_res[f].items() if k not in ("ctx",)} for f in unit_res},
          "audit_summary": {f: {"ok": audit_res[f]["ok"], "n_thm": audit_res[f]["n_thm"], "n_other": audit_res[f]["n_other"], "n_aux": audit_res[f]["n_aux"], "flagged": [(r["user"], r["axioms"]) for r in audit_res[f]["bad"]]} for f in audit_res},
          "flag_rows": [(f, r["user"], r["axioms"]) for f, r in flag_rows], "mentions": mentions, "ident18": ident18, "variants5": variants5,
          "o5": {"total": o5_total, "equal": o5_equal, "missing": o5_missing, "diff": o5_diff, "extra_thm": o5_extra_thm, "extra_priv": o5_extra_priv, "extra_by_module": l1_extra_by_mod},
          "o6": {"total": o6_total, "missing": o6_missing, "diff": o6_diff}, "axset_hist": {",".join(k) or "NONE": v for k, v in axset_counts.items()},
          "scan_totals_A": dict(tot), "scan_totals_C": dict(totC), "native_decide_files": {k: v for k, v in nd_files.items() if v}, "static_A_blocked_detail": {f: blocked_label(f) for f in SCOPE_A if memo_status[f][0] == "BLOCKED"},
          "archive": {"axioms": v_a, "sorry": v_s, "rows": [(k, a, s_) for k, a, s_, tr in v_rows]}, "audit_totals": {"decls": n_decl_audited, "theorems": n_thm_audited, "units": len(passed)},
          "timing_ms": {"compile_wall": t_compile, "audit_wall": t_audit, "l1_audit_wall": t_l1, "total": ms() - t_start}})
json.dump(D, open(OUTD + "/data.json" if SMOKE else W + "/data.json", "w"), indent=1, default=str)
sec("FRICTIONS recorded by this run (also in result.json)")
for i, fr in enumerate(FRICTIONS, 1):
    out("FRICTION %d: %s" % (i, fr))
sec("VERDICTS")
for k in sorted(VERDICT):
    out("VERDICT %s %s :: %s" % (k, VERDICT[k][0], VERDICT[k][1]))
out("total wall ms %d" % (ms() - t_start))
sys.exit(1 if any(v[0] != "PASS" for v in VERDICT.values()) else 0)
