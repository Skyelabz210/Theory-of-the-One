# N9a run.py -- offline exact-integer batch: static scan of source text at a pinned commit.
# NOT a CRAM run: no lanes, no sisters, no tray readings, no preflight. Registered preregistration: tests/N9a/prereg.md (unchanged).
# Exact integers only (counts, set algebra). Nothing is sampled: every unit is scanned, in sorted path order.
# The snippet tables below (MUTANT_*, NEGATIVE_*) are string data that the scanner must flag or must not flag; they are parsed, never executed.
import ast
import bisect
import collections
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tokenize
import warnings

warnings.filterwarnings("ignore")
sys.dont_write_bytecode = True

REPO = "/tmp/claude-0/s/331309591101/scratchpad/replay/repo"
COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
HERE = os.getcwd()
WORK = os.path.join(HERE, "work")
SRC = os.path.join(WORK, "src")
S = {}                       # shared state of the run
VERD = collections.OrderedDict()   # node id -> (status, observed text)
FL = "flo" + "at"            # spelled in pieces so that the labels below stay plain text
MA = "ma" + "th"


def P(*a):
    print(*a)


def banner(t):
    P()
    P("=" * 110)
    P(t)
    P("=" * 110)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def trim(s, n=110):
    s = s.strip()
    return s if len(s) <= n else s[: n - 3] + "..."


# ------------------------------------------------------------------------------------------------ git access (read-only)
def git_bytes(*args, inp=None):
    r = subprocess.run(["git", "-C", REPO] + list(args), input=inp, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace")[:300]))
    return r.stdout


def read_blobs(paths):
    spec = "".join("%s:%s\n" % (COMMIT, p) for p in paths).encode("utf-8")
    data = git_bytes("cat-file", "--batch", inp=spec)
    pos, out = 0, {}
    for p in paths:
        nl = data.index(b"\n", pos)
        hdr = data[pos:nl].split(b" ")
        if len(hdr) != 3 or hdr[1] != b"blob":
            raise RuntimeError("bad blob header for %s: %r" % (p, data[pos:nl][:80]))
        size = int(hdr[2])
        out[p] = data[nl + 1: nl + 1 + size]
        pos = nl + 1 + size + 1
    return out


# ------------------------------------------------------------------------------------------------ definitions of the prereg
W = re.compile(r"garner|mixed.?radix|(?<![a-z0-9])mrc(?![a-z0-9])|dyncrt|epoch|rollover", re.I | re.A)
WORDS_TOOL = re.compile(r"garner|mixed.?radix|\bmrc\b|fermat|dyncrt|epoch|rollover", re.I)   # the repository tool's own regex
FUNC = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
FRAC_TRIG = {"numerator", "denominator", "limit_denominator", "as_integer_ratio"}
INT_MATH = {"gcd", "lcm", "comb", "perm", "factorial", "isqrt", "prod"}
FLOAT_NP = set("float float16 float32 float64 double sqrt exp log log2 log10 sin cos tan arctan arctan2 pi mean std var linspace".split())
CLAIM = ("R1", "R2", "R3", "R4", "R5c", "R6")
CONTRACT_MARK = re.compile(r"ContractViolation|cram_contract|instance_contract|AGENTS\.md|run_controls|cram_preflight")
CRAM_HDR = re.compile(r"(?i)\bcram\b|\bcontract\b|\btrays?\b|\bharness\b|\bkernel\b")
STATED_EXACT = re.compile(r"(?i)exact[- ]integers?|exact integers?|integers? only|integer arithmetic|integers? and fractions?|ints?/fractions?|no float|without float|zero float|\bA1\b|exact[- ]rationals?|exact arithmetic|python integers|all arithmetic is integral|pure integer|exact finite|exact (check|replay|control|computation|enclosure)|fractions? only|integer fixed[- ]point|integer[- ]endpoint")
BASE_SCOPE = re.compile(r"(?i)baseline|ieee")
CTRL_SCOPE = re.compile(r"(?i)mutant|negative")
CTRL_LINE = re.compile(r"(?i)mutant|negative control|must fail|must refuse|expected to fail")
ROLES = ("KERNEL", "BASELINE", "ANALYTIC", "DISPLAY", "NEG_CONTROL", "CRAM_PATH", "STATED_EXACT", "UNSTATED")


def header_of(src, tree):
    doc = ast.get_docstring(tree, clean=False)
    if doc:
        return doc
    lead = []
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("#!"):
            continue
        if s == "":
            if lead:
                break
            continue
        if s.startswith("#"):
            lead.append(s.lstrip("#").strip())
        else:
            break
    return "\n".join(lead)


def imports_of(tree):
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                out.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom) and n.module:
            out.add(n.module.split(".")[0])
    return out


def role_of(path, src, tree):
    """Ordered rules of prereg 2.6, first match wins. Returns (role, evidence)."""
    Hh = header_of(src, tree)
    imp = imports_of(tree)
    base = os.path.basename(path)
    first = (Hh.strip().splitlines() or [""])[0]
    if path == "AGENTS.md":
        return "KERNEL", "path AGENTS.md"
    if re.match(r"(?i)\s*(CRAM INSTANCE CONTRACT|\[v3\.|\[SIGNED-WINDOW)", Hh) or "class ContractViolation" in src:
        return "KERNEL", "header or class ContractViolation"
    if "baseline" in base.lower():
        return "BASELINE", "base name has baseline"
    m = re.search(r"(?i)baseline(?!_ieee754)", first)
    if m:
        return "BASELINE", "first header line: " + trim(first, 60)
    exactish = re.search(r"(?i)exact integers?|integers only|no float", Hh)
    m = re.search(r"(?i)mpmath|python-flint|ball.arithmetic|\barb\b", Hh)
    if (imp & {"mpmath", "flint"} or m) and not exactish:
        return "ANALYTIC", "imports %s / header %s" % (sorted(imp & {"mpmath", "flint"}), m.group(0) if m else "-")
    if re.search(r"(?i)floating[- ]point display", Hh):
        return "DISPLAY", "header"
    m = re.search(r"(?i)(^|[_/\-.])(mutant|mutants|negative|red[_-]?team|fixtures?)([_/\-.]|$)", path)
    if m:
        return "NEG_CONTROL", "path token " + m.group(2)
    if path.startswith("tools/"):
        return "CRAM_PATH", "path tools/"
    m = CONTRACT_MARK.search(src)
    if m:
        return "CRAM_PATH", "source marker " + m.group(0)
    m = CRAM_HDR.search(Hh)
    if m:
        return "CRAM_PATH", "header word " + m.group(0).lower()
    m = re.match(r"(?i)(check|verify|replay|control)", base)
    if m:
        return "CRAM_PATH", "base name " + m.group(1).lower()
    m = STATED_EXACT.search(Hh)
    if m:
        return "STATED_EXACT", "header: " + m.group(0)
    return "UNSTATED", ""


def classify(role, scope_names, line, lines):
    """Hit class of a CODE hit (prereg 2.6). Returns (class, sublabel)."""
    if role in ("BASELINE", "ANALYTIC", "DISPLAY", "NEG_CONTROL"):
        return "ALLOWED", "role:" + role
    if any(BASE_SCOPE.search(n) for n in scope_names):
        return "ALLOWED", "baseline-scope"
    ctx = " ".join(lines[max(0, line - 2): line + 1])
    if any(CTRL_SCOPE.search(n) for n in scope_names) or CTRL_LINE.search(ctx):
        return "ALLOWED", "control-scope"
    if role in ("KERNEL", "CRAM_PATH"):
        return "CANDIDATE", ""
    if role == "STATED_EXACT":
        return "ATTENTION", ""
    return "OWNER", ""


# ------------------------------------------------------------------------------------------------ the scanner (AST side)
def build_parents(tree):
    par = {}
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            par[c] = n
    return par


def frac_names(tree):
    names = {"Fraction"}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module == "fractions":
            for a in n.names:
                if a.name == "Fraction" and a.asname:
                    names.add(a.asname)
    changed = True
    while changed:
        changed = False
        for n in tree.body:
            if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                    and isinstance(n.value, ast.Name) and n.value.id in names and n.targets[0].id not in names):
                names.add(n.targets[0].id)
                changed = True
    return names


def identifiers(tree):
    """(line, identifier, kind) for every identifier occurrence in code, from the syntax tree."""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            out.append((n.lineno, n.id, "Name"))
        elif isinstance(n, ast.Attribute):
            out.append((n.end_lineno, n.attr, "Attribute"))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append((n.lineno, n.name, "def"))
        elif isinstance(n, ast.ClassDef):
            out.append((n.lineno, n.name, "class"))
        elif isinstance(n, ast.arg):
            out.append((n.lineno, n.arg, "arg"))
        elif isinstance(n, ast.keyword) and n.arg:
            out.append((n.lineno, n.arg, "keyword"))
        elif isinstance(n, ast.alias):
            for part in n.name.split("."):
                out.append((n.lineno, part, "alias"))
            if n.asname:
                out.append((n.lineno, n.asname, "alias"))
        elif isinstance(n, ast.ImportFrom) and n.module:
            for part in n.module.split("."):
                out.append((n.lineno, part, "importfrom"))
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            for nm in n.names:
                out.append((n.lineno, nm, "global"))
        elif isinstance(n, ast.ExceptHandler) and n.name:
            out.append((n.lineno, n.name, "except"))
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            out.append((n.lineno, n.name, "match"))
        elif isinstance(n, ast.MatchMapping) and n.rest:
            out.append((n.lineno, n.rest, "match"))
        elif hasattr(ast, "TypeVar") and isinstance(n, (ast.TypeVar, ast.ParamSpec, ast.TypeVarTuple)):
            out.append((n.lineno, n.name, "typeparam"))
    return out


def docstring_spans(tree):
    sp = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            b = n.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                v = b[0].value
                sp.append(((v.lineno, v.col_offset), (v.end_lineno, v.end_col_offset)))
    return sp


def in_spans(pos, spans):
    for a, b in spans:
        if a <= pos < b:
            return True
    return False


def is_float_token(text):
    t = text.lower()
    if t.startswith(("0x", "0o", "0b")) or t.endswith("j"):
        return False
    return "." in t or "e" in t


def is_complex_token(text):
    return text.lower().endswith("j")


def scan_source(path, src, mut=frozenset(), want_oracle=True):
    """The scanner of the prereg (rules R1-R6, context rows, R5 layers, F1 and the variants) plus the token-side oracle."""
    tree = ast.parse(src)
    lines = src.split("\n")
    par = build_parents(tree)
    names = frac_names(tree)

    def chain(n):
        out, c = [], par.get(n)
        while c is not None:
            if isinstance(c, FUNC):
                out.append(c)
            c = par.get(c)
        return out          # innermost first

    def scope_names(n):
        out, c = [], par.get(n)
        while c is not None:
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.append(c.name)
            elif isinstance(c, ast.Lambda):
                out.append("<lambda>")
            c = par.get(c)
        return list(reversed(out))

    f_sub, f_own, f_sub4 = {}, {}, {}
    mod_ment = False
    for n in ast.walk(tree):
        m1 = (isinstance(n, ast.Name) and n.id in names) or (isinstance(n, ast.Attribute) and n.attr == "Fraction")
        m4 = m1 or (isinstance(n, ast.Attribute) and n.attr in FRAC_TRIG)
        if m1:
            mod_ment = True
        if m1 or m4:
            ch = chain(n)
            for f in ch:
                if m1:
                    f_sub[f] = True
                f_sub4[f] = True
            if ch and m1:
                f_own[ch[0]] = True

    hits, ctxh = [], []     # claim hits / context hits (dicts)

    def add(lst, rule, node, **kw):
        d = dict(rule=rule, line=node.lineno, col=node.col_offset, scope=scope_names(node), text=trim(lines[node.lineno - 1]))
        d.update(kw)
        lst.append(d)

    def divflags(n):
        ch = chain(n)
        return dict(F1=any(f_sub.get(f) for f in ch), narrow=bool(ch) and bool(f_own.get(ch[0])),
                    S3p=bool(ch) and mod_ment, S4=any(f_sub4.get(f) for f in ch), S5=mod_ment)

    for n in ast.walk(tree):
        if isinstance(n, ast.Constant):
            if type(n.value) is float and "no_R1" not in mut:
                add(hits, "R1", n, lit=repr(n.value))
            elif type(n.value) is complex and "no_R2" not in mut:
                add(hits, "R2", n, lit=repr(n.value))
        elif isinstance(n, (ast.BinOp, ast.AugAssign)) and isinstance(n.op, (ast.Div, ast.FloorDiv)):
            fl = divflags(n)
            kind = "Div" if isinstance(n.op, ast.Div) else "FloorDiv"
            add(ctxh, "R3x" if kind == "Div" else "R4x", n, kind=kind, **fl)
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name) and f.id == "float":
                add(ctxh, "Cfl", n)
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "math" and f.attr not in INT_MATH:
                add(ctxh, "Cm", n, attr=f.attr)
            if isinstance(f, ast.Name) and f.id == "pow":
                mod = None
                if len(n.args) == 3:
                    mod = n.args[2]
                elif len(n.args) == 2:
                    for k in n.keywords:
                        if k.arg == "mod":
                            mod = k.value
                if mod is not None:
                    e = n.args[1]
                    neg = (isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub) and isinstance(e.operand, ast.Constant)
                           and e.operand.value == 1)
                    add(ctxh, "Cp", n, euclid=neg)
                    sub2 = (isinstance(e, ast.BinOp) and isinstance(e.op, ast.Sub) and isinstance(e.right, ast.Constant)
                            and type(e.right.value) is int and e.right.value == 2)
                    if sub2 and ast.dump(e.left) == ast.dump(mod):
                        if "no_R6" not in mut:
                            add(hits, "R6", n, form="strict")
                    elif sub2:
                        add(ctxh, "R6l", n)
                    elif (isinstance(e, ast.Constant) and isinstance(mod, ast.Constant) and type(e.value) is int
                          and type(mod.value) is int and mod.value >= 3 and e.value == mod.value - 2):
                        if "no_R6" not in mut:
                            add(hits, "R6", n, form="numeric")
        if isinstance(n, ast.keyword) and n.arg == "dtype" and isinstance(n.value, ast.Name) and n.value.id == "float":
            add(ctxh, "Cn", n, attr="dtype=" + FL)
        if (isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in ("np", "numpy") and n.attr in FLOAT_NP):
            add(ctxh, "Cn", n, attr=n.attr)
        if (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod) and isinstance(n.left, ast.BinOp) and isinstance(n.left.op, ast.Pow)):
            e = n.left.right
            if (isinstance(e, ast.BinOp) and isinstance(e.op, ast.Sub) and isinstance(e.right, ast.Constant)
                    and type(e.right.value) is int and e.right.value == 2 and ast.dump(e.left) == ast.dump(n.right)):
                if "no_R6" not in mut:
                    add(hits, "R6", n, form="operator")

    # R3 / R4 are the context Div / FloorDiv hits that pass F1 (or a mutated rule)
    for d in ctxh:
        if d["rule"] in ("R3x", "R4x"):
            r = "R3" if d["rule"] == "R3x" else "R4"
            on = d["F1"]
            if r == "R3" and "R3_anywhere" in mut:
                on = True
            if (r == "R3" and "no_frac_R3" in mut) or (r == "R4" and "no_frac_R4" in mut):
                on = False
            if on:
                dd = dict(d)
                dd["rule"] = r
                hits.append(dd)

    # R5: identifiers (code layer) from the tree, and text layers from the tokens
    ids = identifiers(tree)
    r5c = []
    for line, ident, kind in ids:
        for m in W.finditer(ident):
            r5c.append(dict(rule="R5c", line=line, col=0, scope=[], text=trim(lines[line - 1]), ident=ident, kind=kind, word=m.group(0).lower()))
    spans = docstring_spans(tree)
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    r5t = []
    for t in toks:
        if t.type in (tokenize.COMMENT, tokenize.STRING, tokenize.FSTRING_MIDDLE):
            if t.type == tokenize.COMMENT:
                layer = "comment"
            elif t.type == tokenize.STRING and in_spans(t.start, spans):
                layer = "docstring"
            else:
                layer = "string"
            for m in W.finditer(t.string):
                line = t.start[0] + t.string.count("\n", 0, m.start())
                r5t.append(dict(rule="R5t", line=line, col=0, scope=[], text=trim(lines[line - 1]), layer=layer, word=m.group(0).lower()))
    if "no_R5c" not in mut:
        hits.extend(r5c)
    if "comment_as_code" in mut:
        for d in r5t:
            if d["layer"] == "comment":
                dd = dict(d)
                dd["rule"] = "R5c"
                hits.append(dd)
    # scope of an R5c hit: names of enclosing defs/classes are needed for the allowed-by-scope rule; recompute by line
    # (identifier hits carry only a line; the enclosing def/class chain is taken from the innermost def/class whose span holds the line)
    spans_def = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            spans_def.append((n.lineno, n.end_lineno, n.name))
    for d in hits:
        if d["rule"] == "R5c":
            d["scope"] = [nm for (a, b, nm) in sorted(spans_def) if a <= d["line"] <= b]

    res = dict(hits=hits, ctx=ctxh, r5t=r5t, nlines=len(lines), mod_ment=mod_ment)
    cnt = collections.Counter()
    for d in hits:
        cnt[d["rule"]] += 1
        if d["rule"] == "R6":
            cnt["R6_" + d["form"]] += 1
    for d in ctxh:
        cnt[d["rule"]] += 1
        if d["rule"] in ("R3x", "R4x"):
            r = "R3" if d["rule"] == "R3x" else "R4"
            for v in ("F1", "narrow", "S3p", "S4", "S5"):
                if d[v]:
                    cnt["%s_%s" % (r, v)] += 1
    for d in r5t:
        cnt["R5t_" + d["layer"]] += 1
        cnt["R5t"] += 1
    res["counts"] = cnt
    res["ids"] = ids
    if want_oracle:
        ora = dict(R1_lines=[], R2_lines=[], div=0, floor=0, R5c_lines=[])
        for t in toks:
            if t.type == tokenize.NUMBER:
                if is_complex_token(t.string):
                    ora["R2_lines"].append(t.start[0])
                elif is_float_token(t.string):
                    ora["R1_lines"].append(t.start[0])
            elif t.type == tokenize.OP:
                if t.string in ("/", "/="):
                    ora["div"] += 1
                elif t.string in ("//", "//="):
                    ora["floor"] += 1
            elif t.type == tokenize.NAME:
                for m in W.finditer(t.string):
                    ora["R5c_lines"].append(t.start[0])
        posonly = sum(1 for n in ast.walk(tree) if isinstance(n, ast.arguments) and n.posonlyargs)
        ora["div"] -= posonly
        ora["posonly"] = posonly
        res["oracle"] = ora
        # AST side values to compare with
        res["ast_side"] = dict(
            R1_lines=sorted(d["line"] for d in hits if d["rule"] == "R1"),
            R2_lines=sorted(d["line"] for d in hits if d["rule"] == "R2"),
            div=sum(1 for d in ctxh if d["rule"] == "R3x"),
            floor=sum(1 for d in ctxh if d["rule"] == "R4x"),
            R5c_lines=sorted(d["line"] for d in r5c))
        res["name_tool"] = sum(1 for (ln, ident, kind) in ids if kind == "Name" and WORDS_TOOL.search(ident))
    res["tree"] = None
    return res


# ------------------------------------------------------------------------------------------------ corpus
def load_corpus():
    tree_paths = [p for p in git_bytes("ls-tree", "-r", "-z", "--name-only", COMMIT).decode("utf-8").split("\0") if p]
    exts = [".py", ".sh", ".rs", ".js", ".cjs", ".mjs", ".c", ".inc", ".lean"]
    by_ext = {e: sorted(p for p in tree_paths if p.endswith(e)) for e in exts}
    paths = sorted(set(sum(by_ext.values(), [])) | {"AGENTS.md"})
    blobs = read_blobs(paths)
    shutil.rmtree(SRC, ignore_errors=True)
    for p in paths:
        fp = os.path.join(SRC, p)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "wb") as f:
            f.write(blobs[p])
    S.update(tree_paths=tree_paths, by_ext=by_ext, blobs=blobs, paths=paths)
    S["units"] = by_ext[".py"] + ["AGENTS.md"]


def scan_units():
    U = {}
    parse_fail, scan_fail = [], []
    for p in S["units"]:
        src = S["blobs"][p].decode("utf-8")
        try:
            tree = ast.parse(src)
        except Exception as e:
            parse_fail.append((p, repr(e)))
            continue
        role, ev = role_of(p, src, tree)
        try:
            res = scan_source(p, src)
        except Exception as e:
            scan_fail.append((p, repr(e)))
            continue
        lines = src.split("\n")
        for d in res["hits"] + res["ctx"]:
            d["cls"], d["sub"] = classify(role, d["scope"], d["line"], lines)
        for d in res["r5t"]:
            d["cls"], d["sub"] = "TEXT", d["layer"]
        U[p] = dict(role=role, ev=ev, res=res, lines=lines)
    S["U"] = U
    S["parse_fail"], S["scan_fail"] = parse_fail, scan_fail


def claim_hits(u):
    return [d for d in u["res"]["hits"] if d["rule"] in CLAIM]


def cand_counts(u):
    c = collections.Counter()
    for d in claim_hits(u):
        if d["cls"] == "CANDIDATE":
            c[d["rule"]] += 1
    return c


def row(c):
    return " ".join("%s=%d" % (r, c.get(r, 0)) for r in CLAIM)


def hit_line(path, d):
    extra = ""
    if d["rule"] in ("R3", "R4", "R3x", "R4x"):
        extra = "F1=%d nar=%d S3=%d S4=%d S5=%d " % (d["F1"], d["narrow"], d["S3p"], d["S4"], d["S5"])
    elif d["rule"] == "R5c":
        extra = "%s:%s " % (d["kind"], d["ident"])
    elif d["rule"] == "R5t":
        extra = "%s:%s " % (d["layer"], d["word"])
    elif d["rule"] == "R6":
        extra = d["form"] + " "
    elif d["rule"] in ("R1", "R2"):
        extra = d["lit"] + " "
    cl = d.get("cls", "")
    sub = ("/" + d["sub"]) if d.get("sub") else ""
    return "%-4s %s:%d:%d [%s%s] %s{%s} %s" % (d["rule"], path, d["line"], d["col"], cl, sub, extra, ".".join(d["scope"]) or "<module>", d["text"])


# ------------------------------------------------------------------------------------------------ N9a.1
def node_1():
    banner("N9a.1  Coverage, parse and role inventory")
    U = S["U"]
    npy = len(S["by_ext"][".py"])
    P("tracked paths at COMMIT %s: %d" % (COMMIT, len(S["tree_paths"])))
    P("tracked .py files: %d (pilot count 535); units = tracked .py + AGENTS.md = %d; units scanned = %d" % (npy, npy + 1, len(U)))
    P("parse failures: %d %s" % (len(S["parse_fail"]), S["parse_fail"][:3]))
    P("scan/tokenize failures: %d %s" % (len(S["scan_fail"]), S["scan_fail"][:3]))
    P("AGENTS.md sha256 of the blob read: %s" % sha_bytes(S["blobs"]["AGENTS.md"]))
    rc = collections.Counter(u["role"] for u in U.values())
    P("roles (units): " + ", ".join("%s %d" % (r, rc.get(r, 0)) for r in ROLES) + "   sum %d" % sum(rc.values()))
    P("pilot role counts for comparison (not a gate): KERNEL 14, BASELINE 5, ANALYTIC 19, DISPLAY 1, NEG_CONTROL 1, CRAM_PATH 158, STATED_EXACT 171, UNSTATED 166 (+ AGENTS.md as KERNEL)")
    P()
    P("-- every unit: role | evidence | claim-hit counts (all classes) | R5t | context R3x R4x")
    nrows = 0
    for p in S["units"]:
        u = U.get(p)
        if not u:
            P("%s | PARSE/SCAN FAILURE" % p)
            continue
        c = u["res"]["counts"]
        P("%s | %s | %s | %s | R5t=%d | R3x=%d R4x=%d" % (p, u["role"], u["ev"], row(c), c.get("R5t", 0), c.get("R3x", 0), c.get("R4x", 0)))
        nrows += sum(c.get(r, 0) for r in CLAIM) + c.get("R5t", 0)
    S["annex_rows_expected"] = nrows
    ok_roles = all(u["role"] in ROLES for u in U.values()) and sum(rc.values()) == len(U)
    ok = (len(U) == npy + 1 and npy == 535 and not S["parse_fail"] and not S["scan_fail"] and ok_roles)
    S["n1_pre"] = ok
    S["n1_info"] = "units %d (tracked .py %d + AGENTS.md); parse failures %d; tokenize/scan failures %d; roles sum %d" % (
        len(U), npy, len(S["parse_fail"]), len(S["scan_fail"]), sum(rc.values()))


def print_tables():
    banner("TABLES: claimed number versus observed number, per rule, per scope and class")
    U = S["U"]
    P("The doc states no hit counts: the claimed number of every rule is 0 (Phase 9 item 4: 'zero ... across all source modules').")
    for scope_name, roles in (("A (KERNEL+CRAM_PATH)", ("KERNEL", "CRAM_PATH")), ("B (A + STATED_EXACT)", ("KERNEL", "CRAM_PATH", "STATED_EXACT")), ("C (all units)", ROLES)):
        P("-- scope %s: units %d" % (scope_name, sum(1 for u in U.values() if u["role"] in roles)))
        for cls in ("CANDIDATE", "ATTENTION", "OWNER", "ALLOWED"):
            c = collections.Counter()
            for u in U.values():
                if u["role"] in roles:
                    for d in claim_hits(u):
                        if d["cls"] == cls:
                            c[d["rule"]] += 1
            P("   %-9s claimed 0 each | observed %s | total %d" % (cls, row(c), sum(c.values())))
        c = collections.Counter()
        for u in U.values():
            if u["role"] in roles:
                for d in u["res"]["r5t"]:
                    c[d["layer"]] += 1
        P("   TEXT      (R5 word in comment/docstring/string; never counted) %s" % dict(c))
    P()
    P("-- ALLOWED hits by sub-label and rule (all scopes):")
    c = collections.Counter()
    for u in U.values():
        for d in claim_hits(u):
            if d["cls"] == "ALLOWED":
                c[(d["sub"], d["rule"])] += 1
    for k in sorted(c):
        P("   %-24s %-4s %d" % (k[0], k[1], c[k]))
    P("   why allowed: BASELINE modules compare with IEEE 754 on purpose; ANALYTIC scripts use arbitrary precision (mpmath/flint); DISPLAY code draws figures;")
    P("   NEG_CONTROL files plant bad code on purpose; baseline-scope = inside a def/class named baseline*/ieee*; control-scope = inside a def/class named *mutant*/*negative* or next to a 'must fail' line.")
    P()
    P("-- TABLE (scope A, class CANDIDATE): file x rule x count; units with at least one candidate, then the total row")
    tot = collections.Counter()
    nfiles = 0
    rows = []
    for p in S["units"]:
        u = U.get(p)
        if u and u["role"] in ("KERNEL", "CRAM_PATH"):
            c = cand_counts(u)
            if sum(c.values()):
                rows.append((p, u["role"], c))
                tot.update(c)
                nfiles += 1
    for p, role, c in rows:
        P("   %-100s %-9s %s" % (p, role, row(c)))
    P("   TOTAL scope A candidates: %s | units with a candidate: %d | total %d" % (row(tot), nfiles, sum(tot.values())))
    S["candA"], S["candA_files"] = tot, nfiles
    P()
    P("-- scope A_strict (KERNEL + units whose source matches the contract markers): CANDIDATE counts")
    tot2, n2 = collections.Counter(), 0
    for p in S["units"]:
        u = U.get(p)
        if u and (u["role"] == "KERNEL" or (u["role"] == "CRAM_PATH" and CONTRACT_MARK.search(S["blobs"][p].decode("utf-8")))):
            n2 += 1
            tot2.update(cand_counts(u))
    P("   units %d | %s | total %d" % (n2, row(tot2), sum(tot2.values())))
    S["candA_strict"] = (n2, tot2)


# ------------------------------------------------------------------------------------------------ N9a.2
FOUR = ["AGENTS.md", "tools/check_instance_contract.py", "tools/check_winding_engine.py", "tools/check_sister_schedule.py"]


def node_2():
    banner("N9a.2  The four named files (AGENTS.md parsed from its text; three tools)")
    U = S["U"]
    totc = 0
    for p in FOUR:
        u = U[p]
        c = u["res"]["counts"]
        cc = cand_counts(u)
        totc += sum(cc.values())
        P("-- %s | role %s (%s)" % (p, u["role"], u["ev"]))
        P("   claim hits all classes: %s | candidates: %s | R5t text: comment %d docstring %d string %d | R6l %d" % (
            row(c), row(cc), c.get("R5t_comment", 0), c.get("R5t_docstring", 0), c.get("R5t_string", 0), c.get("R6l", 0)))
        P("   context rows: R3x(true division anywhere)=%d R4x(floor division anywhere)=%d Cfl(%s-call)=%d Cm(%s.* non-integer)=%d Cn(numpy %s names)=%d Cp(3-arg pow)=%d (euclid %d)" % (
            c.get("R3x", 0), c.get("R4x", 0), FL, c.get("Cfl", 0), MA, c.get("Cm", 0), FL, c.get("Cn", 0), c.get("Cp", 0),
            sum(1 for d in u["res"]["ctx"] if d["rule"] == "Cp" and d["euclid"])))
        for d in sorted(claim_hits(u) + u["res"]["r5t"], key=lambda d: (d["line"], d["rule"])):
            P("   HIT " + hit_line(p, d))
        for d in sorted(u["res"]["ctx"], key=lambda d: (d["line"], d["rule"])):
            P("   ctx " + hit_line(p, d))
    ok = totc == 0
    S["n2"] = (ok, totc)
    P()
    P("N9a.2 gate: CANDIDATE hits of R1,R2,R3,R4,R5c,R6 in the four units = %d (gate PASS iff 0)" % totc)
    for p in FOUR:
        cc = cand_counts(U[p])
        P("   %-45s %s" % (p, row(cc)))


# ------------------------------------------------------------------------------------------------ N9a.3  snippet tables (data; parsed, never executed)
# (id, source, expected). Keys of CLAIM are compared exactly (absent = 0); other keys are compared when named.
MUTANT_BAD = [
    ("B1", "x = 0.5", {"R1": 1}),
    ("B2", "z = 1 + 2j", {"R2": 1}),
    ("B3", "from fractions import Fraction\ndef f(a):\n    return Fraction(a) / 3", {"R3": 1}),
    ("B4", "from fractions import Fraction\ndef g(a):\n    return Fraction(a) // 3", {"R4": 1}),
    ("B5", "def garner(a, b):\n    return a", {"R5c": 1}),
    ("B6", "epoch = 0\nepoch += 1", {"R5c": 2}),
    ("B7", "def rollover(x):\n    return x", {"R5c": 1}),
    ("B8", "def inv(a, m):\n    return pow(a, m - 2, m)", {"R6": 1}),
]
NEGATIVE_CLEAN = [
    ("G1", "x = 5\ny = 0x1e5\nz = 1_000", {}),
    ("G2", "z = (1, 2)\nj = 3\nk = 2 * j", {}),
    ("G3", "from fractions import Fraction\ndef f(a):\n    return Fraction(a, 3)", {}),
    ("G4", "def g(a):\n    return a // 3\ndef h(a):\n    return a / 3", {"R3x": 1, "R4x": 1}),
    ("G5", "def gather(a, b):\n    return a\ngarnet = 1", {}),
    ("G6", "epic = 0\nepic += 1", {}),
    ("G7", "def roll(x):\n    return x\nrolled_over = 1", {}),
    ("G8", "def inv(a, m):\n    return pow(a, -1, m)", {}),
]
MUTANT_EXT_BAD = [
    ("X1", "x = -1.5", {"R1": 1}), ("X2", "x = .5", {"R1": 1}), ("X3", "x = 5.", {"R1": 1}), ("X4", "x = 1e3", {"R1": 1}),
    ("X5", "x = 1E-3", {"R1": 1}), ("X6", "s = f\"{y * 3.5}\"", {"R1": 1}), ("X7", "def f(a=0.5):\n    return a", {"R1": 1}),
    ("X8", "x = 1e3j", {"R2": 1}), ("X9", "x = 2.5J", {"R2": 1}),
    ("X10", "from fractions import Fraction\ndef f(a):\n    a = Fraction(a)\n    a /= 3\n    return a", {"R3": 1}),
    ("X11", "from fractions import Fraction\nf = lambda a: Fraction(a) / 3", {"R3": 1}),
    ("X12", "from fractions import Fraction\ndef outer(a):\n    x = Fraction(a)\n    def inner(b):\n        return b / 3\n    return inner(x)", {"R3": 1, "R3_narrow": 0}),
    ("X13", "from fractions import Fraction\nclass C:\n    def m(self, a):\n        return Fraction(a) / 3", {"R3": 1}),
    ("X14", "import fractions\ndef f(a):\n    return fractions.Fraction(a) / 3", {"R3": 1}),
    ("X15", "from fractions import Fraction as Q\ndef f(a):\n    return Q(a) / 3", {"R3": 1}),
    ("X16", "from fractions import Fraction\nF = Fraction\ndef f(a):\n    return F(a) / 3", {"R3": 1}),
    ("X17", "from fractions import Fraction\ndef f(a):\n    a = Fraction(a)\n    a //= 3\n    return a", {"R4": 1}),
    ("X18", "from fractions import Fraction\nf = lambda a: Fraction(a) // 3", {"R4": 1}),
    ("X19", "def f(r):\n    return r.numerator // 2", {"R4": 0, "R4_S4": 1}),
    ("X20", "def f(epoch):\n    return epoch", {"R5c": 2}), ("X21", "y = obj.rollover", {"R5c": 1}), ("X22", "f(epoch=1)", {"R5c": 1}),
    ("X23", "class MRC:\n    pass", {"R5c": 1}), ("X24", "mrc_table = {}", {"R5c": 1}), ("X25", "mixed_radix_digits = []", {"R5c": 1}),
    ("X26", "class MixedRadix:\n    pass", {"R5c": 1}), ("X27", "dyncrt = 1", {"R5c": 1}),
    ("X28", "y = pow(x, p - 2, p)", {"R6": 1}), ("X29", "y = (lambda x, m: pow(x, m - 2, m))(3, 7)", {"R6": 1}),
    ("X30", "y = x ** (p - 2) % p", {"R6": 1}), ("X31", "y = pow(3, 11, 13)", {"R6": 1}),
    ("X32", "y = pow(x, p - 2, mod=p)", {"R6": 1}), ("X33", "y = pow(x, (p - 2), p)", {"R6": 1}),
]
NEGATIVE_EXT_CLEAN = [
    ("Y1", "s = \"0.5\"\n# 0.5", {}), ("Y2", "x = obj.attr5\ny = a1 + b2", {}), ("Y3", "s = \"2j\"\nj = 1", {}),
    ("Y4", "from fractions import Fraction\nHALF = Fraction(1, 2)\ndef f(a):\n    return a / 3", {"R3": 0, "R3_S3p": 1, "R3_S5": 1}),
    ("Y5", "from fractions import Fraction\nx = Fraction(1) / 3", {"R3": 0, "R3_S5": 1}),
    ("Y6", "x = \"garner\"", {"R5t_string": 1}), ("Y7", "# Garner mixed radix", {"R5t_comment": 2}),
    ("Y8", "def f():\n    \"\"\"no Garner here\"\"\"\n    return 1", {"R5t_docstring": 1}),
    ("Y9", "a = pow(x, 2, m)\nb = pow(x, p - 1, m)\nc = pow(x, e, p)", {"R6l": 0}),
    ("Y10", "a = pow(x, k - 2, m)", {"R6": 0, "R6l": 1}),
    ("Y11", "x = 1 / 3  # a / b", {"R3": 0, "R3x": 1}), ("Y12", "def f(a, /, b):\n    return a + b", {"R3x": 0}),
    ("Y13", "s = f\"{x:.2f}\"", {}), ("Y14", "d = {\"epoch\": 1}", {"R5t_string": 1}),
]
MUTANT_SCANNERS = [("SM1", {"no_R1"}, ["B1"]), ("SM2", {"no_R2"}, ["B2"]), ("SM3", {"no_frac_R3"}, ["B3"]), ("SM4", {"no_frac_R4"}, ["B4"]),
                   ("SM5", {"no_R5c"}, ["B5", "B6", "B7"]), ("SM6", {"no_R6"}, ["B8"]), ("SM7", {"comment_as_code"}, ["Y7"]), ("SM8", {"R3_anywhere"}, ["G4"])]


def claim_counts(res):
    return {k: res["counts"].get(k, 0) for k in CLAIM}


def meets(res, exp):
    """exact claim counts (absent = 0) plus the named extra keys"""
    for k in CLAIM:
        if res["counts"].get(k, 0) != exp.get(k, 0):
            return False
    for k, v in exp.items():
        if k not in CLAIM and res["counts"].get(k, 0) != v:
            return False
    return True


def oracle_agree(res):
    o, a = res["oracle"], res["ast_side"]
    return (sorted(o["R1_lines"]) == a["R1_lines"] and sorted(o["R2_lines"]) == a["R2_lines"] and o["div"] == a["div"]
            and o["floor"] == a["floor"] and sorted(o["R5c_lines"]) == a["R5c_lines"])


def node_3():
    banner("N9a.3  Mutation test of the scanner (8 bad + 8 clean required; extended variants; scanner-mutants; planted in the real AGENTS.md)")
    table = {}
    fails = []
    ora_ok = ora_n = 0
    for grp, items in (("B", MUTANT_BAD), ("G", NEGATIVE_CLEAN), ("X", MUTANT_EXT_BAD), ("Y", NEGATIVE_EXT_CLEAN)):
        okc = 0
        for sid, src, exp in items:
            res = scan_source("<%s>" % sid, src)
            table[sid] = (src, exp)
            ok = meets(res, exp)
            ora_n += 1
            ora_ok += 1 if oracle_agree(res) else 0
            okc += 1 if ok else 0
            if not ok:
                fails.append(sid)
            c = res["counts"]
            extra = {k: c.get(k, 0) for k in exp if k not in CLAIM}
            P("  %-4s %-4s observed %s extras %s | expected %s extras %s | oracle %s | %s" % (
                grp, sid, row(claim_counts(res)), extra, row({k: exp.get(k, 0) for k in CLAIM}), {k: v for k, v in exp.items() if k not in CLAIM},
                "agree" if oracle_agree(res) else "DISAGREE", "OK" if ok else "FAIL"))
        P("  group %s: %d / %d as expected" % (grp, okc, len(items)))
        S["n3_" + grp] = (okc, len(items))
    # B flagged by intended rule and G flagged by none of the claim rules
    bflag = sum(1 for sid, src, exp in MUTANT_BAD if all(scan_source("<b>", src)["counts"].get(k, 0) >= 1 for k in exp))
    gflag = sum(1 for sid, src, exp in NEGATIVE_CLEAN if any(scan_source("<g>", src)["counts"].get(k, 0) for k in CLAIM))
    P("  required bad flagged by the intended rule: %d / 8 | required clean flagged by any claim rule: %d / 8" % (bflag, gflag))
    S["n3_bflag"], S["n3_gflag"] = bflag, gflag
    # scanner-mutants: the harness must detect each
    P()
    P("  scanner-mutants (a rule or layer broken in a private copy of the scanner): the expectation of the named snippet must fail")
    det = 0
    for mid, mut, sids in MUTANT_SCANNERS:
        d_all = True
        parts = []
        for sid in sids:
            src, exp = table[sid]
            res = scan_source("<%s-%s>" % (mid, sid), src, frozenset(mut), want_oracle=False)
            broken = not meets(res, exp)
            parts.append("%s: observed %s expected %s -> %s" % (sid, row(claim_counts(res)), row({k: exp.get(k, 0) for k in CLAIM}), "DETECTED" if broken else "NOT DETECTED"))
            d_all = d_all and broken
        det += 1 if d_all else 0
        P("  %s %s | %s" % (mid, sorted(mut), " ; ".join(parts)))
    P("  scanner-mutants detected: %d / %d" % (det, len(MUTANT_SCANNERS)))
    S["n3_sm"] = (det, len(MUTANT_SCANNERS))
    # planted in the real AGENTS.md text
    P()
    base_src = S["blobs"]["AGENTS.md"].decode("utf-8").rstrip("\n")
    base = scan_source("AGENTS.md", base_src + "\n", want_oracle=False)
    P("  planted P1-P8: AGENTS.md alone: %s" % row(claim_counts(base)))
    pok = 0
    for sid, src, exp in MUTANT_BAD:
        res = scan_source("AGENTS.md+" + sid, base_src + "\n" + src + "\n", want_oracle=False)
        delta = {k: res["counts"].get(k, 0) - base["counts"].get(k, 0) for k in CLAIM}
        good = all(delta[k] == exp.get(k, 0) for k in CLAIM)
        pok += 1 if good else 0
        P("  P%s planted %s: delta %s expected %s -> %s" % (sid[1:], sid, row(delta), row({k: exp.get(k, 0) for k in CLAIM}), "OK" if good else "FAIL"))
    P("  planted as expected: %d / 8" % pok)
    S["n3_p"] = pok
    S["n3_fails"] = fails
    S["snip_oracle"] = (ora_ok, ora_n)
    S["snip_table"] = table
    ok = (S["n3_B"] == (8, 8) and S["n3_G"] == (8, 8) and bflag == 8 and gflag == 0 and S["n3_X"][0] == S["n3_X"][1]
          and S["n3_Y"][0] == S["n3_Y"][1] and det == 8 and pok == 8)
    S["n3"] = ok
    P()
    P("N9a.3 gate: B %d/8 | G flagged %d/8 | X %d/%d | Y %d/%d | scanner-mutants detected %d/8 | planted %d/8 -> %s" % (
        S["n3_B"][0], gflag, S["n3_X"][0], S["n3_X"][1], S["n3_Y"][0], S["n3_Y"][1], det, pok, "PASS" if ok else "FAIL"))


# ------------------------------------------------------------------------------------------------ N9a.5, N9a.6, N9a.8
def gate_candidates(units):
    n = 0
    for role, src in units:
        r = scan_source("<gl>", src, want_oracle=False)
        lines = src.split("\n")
        for d in r["hits"]:
            if d["rule"] in CLAIM and classify(role, d["scope"], d["line"], lines)[0] == "CANDIDATE":
                n += 1
    return n


def node_5():
    banner("N9a.5  The claim on CRAM-path files (scope A = KERNEL + CRAM_PATH), class CANDIDATE")
    U = S["U"]
    tot = S["candA"]
    P("per rule: claimed 0 | observed %s | total %d | units with a candidate %d" % (row(tot), sum(tot.values()), S["candA_files"]))
    P("(R3 and R4 under F1; operand types not read: every R3/R4 candidate is a syntactic candidate)")
    P()
    P("-- short list of files that need attention and why (scope A, most candidates first)")
    rows = []
    for p in S["units"]:
        u = U.get(p)
        if u and u["role"] in ("KERNEL", "CRAM_PATH"):
            c = cand_counts(u)
            if sum(c.values()):
                rows.append((-sum(c.values()), p, u, c))
    rows.sort()
    for neg, p, u, c in rows:
        P("%s | role %s (%s) | candidates %d: %s" % (p, u["role"], u["ev"], -neg, row(c)))
        shown = 0
        for d in sorted(claim_hits(u), key=lambda d: (d["line"], d["rule"])):
            if d["cls"] == "CANDIDATE" and shown < 3:
                P("      " + hit_line(p, d))
                shown += 1
        P("      reading: syntactic candidate (operand types not read); needs a human read before it is called a violation")
    P()
    P("-- scope B (STATED_EXACT, class ATTENTION: the file states an exact discipline and still has a code hit)")
    nb = 0
    for p in S["units"]:
        u = U.get(p)
        if u and u["role"] == "STATED_EXACT":
            c = collections.Counter(d["rule"] for d in claim_hits(u) if d["cls"] == "ATTENTION")
            if sum(c.values()):
                nb += 1
                P("   %-100s %s" % (p, row(c)))
    P("   units: %d" % nb)
    P("-- scope C (UNSTATED, class OWNER: no stated role; the owner decides)")
    nc, tc = 0, collections.Counter()
    for p in S["units"]:
        u = U.get(p)
        if u and u["role"] == "UNSTATED":
            c = collections.Counter(d["rule"] for d in claim_hits(u) if d["cls"] == "OWNER")
            if sum(c.values()):
                nc += 1
                tc.update(c)
    P("   units with an OWNER hit: %d | totals %s (per-hit rows are in the annex and in hits_all.tsv)" % (nc, row(tc)))
    P()
    P("-- gate-logic controls (the gate must be able to fail, and must not fail on allowed or text-only cases)")
    gl = [("GL1 planted R1 in a CRAM_PATH unit", [("CRAM_PATH", "x = 0.5\n")], "FAIL"),
          ("GL2 the same in a BASELINE unit", [("BASELINE", "x = 0.5\n")], "PASS"),
          ("GL3 inside def baseline_ieee754_x in a CRAM_PATH unit", [("CRAM_PATH", "def baseline_ieee754_x():\n    return 0.5\n")], "PASS"),
          ("GL4 inside def negative_control in a CRAM_PATH unit", [("CRAM_PATH", "def negative_control():\n    return 0.5\n")], "PASS"),
          ("GL5 only in a comment in a CRAM_PATH unit", [("CRAM_PATH", "# 0.5\nx = 5\n")], "PASS")]
    glok = 0
    for name, units, want in gl:
        n = gate_candidates(units)
        got = "PASS" if n == 0 else "FAIL"
        glok += 1 if got == want else 0
        P("   %-58s candidates %d -> gate %s (expected %s) %s" % (name, n, got, want, "OK" if got == want else "WRONG"))
    S["n5_gl"] = glok
    ok = sum(tot.values()) == 0
    S["n5"] = (ok, sum(tot.values()))
    P()
    P("N9a.5 gate: CANDIDATE hits of R1+R2+R3+R4+R5c+R6 in scope A = %d (%s) | gate-logic controls as expected %d / 5 -> %s" % (
        sum(tot.values()), row(tot), glok, "PASS" if ok and glok == 5 else ("FAIL" if glok == 5 else "FAIL (controls)")))
    S["n5_status"] = "PASS" if ok and glok == 5 else "FAIL"


def node_6():
    banner("N9a.6  The claim read literally: all units, no role excusal (all classes except TEXT)")
    U = S["U"]
    c = collections.Counter()
    byrole = collections.defaultdict(collections.Counter)
    for u in U.values():
        for d in claim_hits(u):
            c[d["rule"]] += 1
            byrole[u["role"]][d["rule"]] += 1
    P("claimed 0 each | observed %s | total %d" % (row(c), sum(c.values())))
    for r in ROLES:
        P("   role %-13s units %-4d %s total %d" % (r, sum(1 for u in U.values() if u["role"] == r), row(byrole[r]), sum(byrole[r].values())))
    units_with = sum(1 for u in U.values() if claim_hits(u))
    P("units with at least one code hit: %d of %d" % (units_with, len(U)))
    S["n6"] = (sum(c.values()) == 0, sum(c.values()), c, units_with)
    P("N9a.6 gate: total code hits (R1+R2+R3+R4+R5c+R6) over all %d units = %d -> %s" % (len(U), sum(c.values()), "PASS" if sum(c.values()) == 0 else "FAIL"))


VARIANTS = (("F1", "F1 (primary)"), ("narrow", "narrow"), ("S3p", "S3'"), ("S4", "S4"), ("S5", "S5"))


def node_8():
    banner("N9a.8  Sensitivity to the definition of 'Fraction function'")
    U = S["U"]
    incl_bad = 0
    nhits = 0
    for u in U.values():
        for d in u["res"]["ctx"]:
            if d["rule"] in ("R3x", "R4x"):
                nhits += 1
                if not ((not d["narrow"] or d["F1"]) and (not d["F1"] or d["S3p"]) and (not d["S3p"] or d["S5"]) and (not d["F1"] or d["S4"])):
                    incl_bad += 1
    P("inclusion sanity over %d division hits (narrow <= F1 <= S3' <= S5 and F1 <= S4): violations %d" % (nhits, incl_bad))
    base_cand = collections.Counter()
    for u in U.values():
        if u["role"] in ("KERNEL", "CRAM_PATH"):
            for d in claim_hits(u):
                if d["cls"] == "CANDIDATE" and d["rule"] in ("R1", "R2", "R5c", "R6"):
                    base_cand[d["rule"]] += 1
    P("variant-independent candidates in scope A (R1,R2,R5c,R6): %s total %d" % (row(base_cand), sum(base_cand.values())))
    outs = {}
    P("%-14s | scope A candidates R3 | R4 | gate outcome | scope C (all classes) R3 | R4" % "variant")
    for key, label in VARIANTS:
        c3 = c4 = a3 = a4 = 0
        for u in U.values():
            for d in u["res"]["ctx"]:
                if d["rule"] in ("R3x", "R4x") and d[key]:
                    if d["rule"] == "R3x":
                        a3 += 1
                    else:
                        a4 += 1
                    if u["role"] in ("KERNEL", "CRAM_PATH") and d["cls"] == "CANDIDATE":
                        if d["rule"] == "R3x":
                            c3 += 1
                        else:
                            c4 += 1
        tot = sum(base_cand.values()) + c3 + c4
        outs[key] = tot == 0
        P("%-14s | %6d | %6d | %s (total %d) | %6d | %6d" % (label, c3, c4, "PASS" if tot == 0 else "FAIL", tot, a3, a4))
    same = len(set(outs.values())) == 1
    P("N9a.5 outcome identical under all five definitions: %s (%s)" % (same, ", ".join("%s=%s" % (k, "PASS" if v else "FAIL") for k, v in outs.items())))
    S["n8"] = (incl_bad == 0 and same, incl_bad, same, outs)
    P("N9a.8 gate: inclusion violations %d, outcome identical %s -> %s" % (incl_bad, same, "PASS" if incl_bad == 0 and same else "FAIL"))


# ------------------------------------------------------------------------------------------------ N9a.4  lint recipes of the skill, grep versus python re on bytes
REC_A1PY = r"\b" + FL + r"\(|\b" + MA + r"\.|np\." + FL + "|dtype=" + FL + r"|[0-9]\.[0-9]|[0-9]e-?[0-9]"   # the skill's recipe, spelled in pieces
REC_A1JS = r"parseFloat|Math\.(sin|cos|tan|exp|log|sqrt|pow|random|atan|hypot)|Float(32|64)Array|[0-9]\.[0-9]"
REC_A2 = r"garner|mixed.?radix|\bmrc\b|fermat|pow\([^)]*, *-1|prime.?power|epoch|rollover|dyncrt"
RUNS = [  # (name, grep argv after 'grep', python regex flags, file filter)
    ("A1-Py", ["-rnE", REC_A1PY, "--include=*.py", "."], 0, lambda p: p.endswith(".py")),
    ("A1-JS", ["-rnE", REC_A1JS, "--include=*.js", "."], 0, lambda p: p.endswith(".js")),
    ("A2", ["-rniE", REC_A2, "."], re.I, lambda p: True),
    ("A1-Py on AGENTS.md (extension)", ["-HnE", REC_A1PY, "./AGENTS.md"], 0, lambda p: p == "AGENTS.md"),
    ("A1-JS over *.cjs, *.mjs (extension)", ["-rnE", REC_A1JS, "--include=*.cjs", "--include=*.mjs", "."], 0, lambda p: p.endswith((".cjs", ".mjs"))),
]


def grep_run(argv, root):
    r = subprocess.run(["grep"] + argv, cwd=root, capture_output=True, env=dict(os.environ, LC_ALL="C"))
    if r.returncode not in (0, 1):
        raise RuntimeError("grep failed %r: %s" % (argv, r.stderr[:300]))
    out = {}
    for ln in r.stdout.split(b"\n"):
        if not ln:
            continue
        m = re.match(rb"^\./(.+?):([0-9]+):(.*)$", ln, re.S)
        if not m:
            raise RuntimeError("unparsed grep line %r" % ln[:120])
        out[(m.group(1).decode("utf-8"), int(m.group(2)))] = m.group(3)
    return out, r.stderr


def re_run(rx, filt, root):
    out = {}
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for f in sorted(fn):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, root)
            if not filt(rel):
                continue
            data = open(full, "rb").read()
            parts = data.split(b"\n")
            if parts and parts[-1] == b"":
                parts = parts[:-1]
            for i, ln in enumerate(parts, 1):
                if rx.search(ln):
                    out[(rel, i)] = ln
    return out


def token_index(src):
    """absolute char offsets of every token, for the layer of a match start"""
    lines = src.split("\n")
    off = [0]
    for ln in lines:
        off.append(off[-1] + len(ln) + 1)
    tree = ast.parse(src)
    spans = docstring_spans(tree)
    toks = []
    for t in tokenize.generate_tokens(io.StringIO(src).readline):
        a = off[t.start[0] - 1] + t.start[1]
        b = off[t.end[0] - 1] + t.end[1]
        toks.append((a, b, t))
    starts = [a for a, b, t in toks]
    return dict(off=off, toks=toks, starts=starts, spans=spans)


def tok_at(ix, pos):
    i = bisect.bisect_right(ix["starts"], pos) - 1
    while i >= 0:
        a, b, t = ix["toks"][i]
        if a <= pos < b:
            return t
        if b <= pos:
            return None
        i -= 1
    return None


def layer_of_tok(ix, t):
    if t is None:
        return None
    if t.type == tokenize.COMMENT:
        return "text:comment"
    if t.type == tokenize.STRING:
        return "text:docstring" if in_spans(t.start, ix["spans"]) else "text:string"
    if t.type in (tokenize.FSTRING_START, tokenize.FSTRING_MIDDLE, tokenize.FSTRING_END):
        return "text:string"
    return None


def classify_a1(ix, t, mtext):
    lay = layer_of_tok(ix, t)
    if lay:
        return lay
    if t is None:
        return "other"
    if t.type == tokenize.NUMBER:
        return "code:float-literal" if is_float_token(t.string) else "code:name-or-int-token"
    if t.type == tokenize.NAME:
        if mtext.startswith(FL + "("):
            return "code:call-float"
        if mtext.startswith(MA + "."):
            return "code:math-attr"
        if mtext.startswith("np." + FL):
            return "code:np-float"
        if mtext.startswith("dtype=" + FL):
            return "code:dtype-float"
        if mtext[:1].isdigit():
            return "code:name-or-int-token"
    return "other"


def classify_a2(ix, t, mtext):
    lay = layer_of_tok(ix, t)
    if lay:
        return lay
    if t is None:
        return "other"
    if t.type == tokenize.NAME:
        if mtext.lower().startswith("pow("):
            return "code:pow-neg1"
        return "code:identifier"
    return "other"


def classify_hits(found, rxs, kind):
    """per Python-file hit line, the class of the token at each match start"""
    cats = collections.Counter()
    per_line_text_only = 0
    other_rows = []
    cache = {}
    for (p, ln), text in sorted(found.items()):
        if not (p.endswith(".py") or p == "AGENTS.md"):
            continue
        if p not in cache:
            cache[p] = token_index(S["blobs"][p].decode("utf-8"))
        ix = cache[p]
        line_s = S["blobs"][p].decode("utf-8").split("\n")[ln - 1]
        kinds = []
        for m in rxs.finditer(line_s):
            pos = ix["off"][ln - 1] + m.start()
            t = tok_at(ix, pos)
            c = classify_a1(ix, t, m.group(0)) if kind == "A1" else classify_a2(ix, t, m.group(0))
            cats[c] += 1
            kinds.append(c)
            if c == "other":
                other_rows.append("%s:%d %r in token %s" % (p, ln, m.group(0), (tokenize.tok_name[t.type], t.string[:30]) if t else None))
        if kinds and all(k.startswith("text:") for k in kinds):
            per_line_text_only += 1
    return cats, per_line_text_only, other_rows


def miss_class_r1(tokstr):
    if tokstr.startswith("."):
        return "starts-with-dot"
    if "E" in tokstr and "e" not in tokstr:
        return "uppercase-E-exponent"
    if "+" in tokstr:
        return "exponent-plus-sign"
    if re.search(r"\.[eE]", tokstr):
        return "dot-then-exponent"
    if tokstr.endswith("."):
        return "ends-with-dot"
    return "other"


def misses(units_src, a1set, a2set):
    """lines with an AST/token-side hit (R1, R2, R5c, R6) that the matching recipe did not report"""
    cats = collections.Counter()
    other_rows = []
    for p, src in units_src:
        res = scan_source(p, src, want_oracle=False)
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        numtok = collections.defaultdict(list)
        for t in toks:
            if t.type == tokenize.NUMBER and is_float_token(t.string) and not is_complex_token(t.string):
                numtok[t.start[0]].append(t.string)
        seen = set()
        for d in res["hits"]:
            r, ln = d["rule"], d["line"]
            if (r, ln) in seen:
                continue
            seen.add((r, ln))
            if r in ("R1", "R2") and (p, ln) not in a1set:
                if r == "R1":
                    c = miss_class_r1((numtok.get(ln) or [""])[0])
                else:
                    c = "complex-literal-not-targeted"
            elif r == "R5c" and (p, ln) not in a2set:
                lw = S_line(src, ln)
                c = "mrc-adjacent-underscore-or-digit" if re.search(r"(?i)mrc", lw) and not re.search(r"(?i)garner|mixed.?radix|\bmrc\b|epoch|rollover|dyncrt", lw) else "other"
            elif r == "R6" and (p, ln) not in a2set:
                c = "fermat-form-without-keyword"
            else:
                continue
            cats["%s:%s" % (r, c)] += 1
            if c == "other":
                other_rows.append("%s:%d %s %s" % (p, ln, r, trim(S_line(src, ln), 90)))
    return cats, other_rows


def S_line(src, ln):
    return src.split("\n")[ln - 1]


def node_4():
    banner("N9a.4  Lint recipes of the skill (section 5) on the exported tree: grep (LC_ALL=C) versus python re on bytes, hit and miss classes")
    results = {}
    agree_all = True
    for name, argv, fl, filt in RUNS:
        g, err = grep_run(argv, SRC)
        pat = argv[1].encode("ascii")
        rx = re.compile(pat, fl)
        r = re_run(rx, filt, SRC)
        same = (set(g) == set(r)) and all(g[k] == r[k] for k in g if k in r)
        agree_all = agree_all and same
        files = len({p for p, _ in g})
        P("  %-40s grep lines %6d in %5d files | re lines %6d | sets equal and texts equal: %s%s" % (
            name, len(g), files, len(r), same, (" | grep stderr: " + err.decode("utf-8", "replace")[:120]) if err else ""))
        if not same:
            for k in sorted(set(g) ^ set(r))[:10]:
                P("     differs: %s:%d in %s" % (k[0], k[1], "grep only" if k in g else "re only"))
        results[name] = (g, r, rx)
    a1py = results["A1-Py"][0]
    a1ag = results["A1-Py on AGENTS.md (extension)"][0]
    a2 = results["A2"][0]
    a1set = set(a1py) | set(a1ag)
    a2set = set(a2)
    # per alternative counts
    P()
    P("  -- matches per alternative (python re, per line, first-alternative counting by finditer)")
    for name, (alts, key, fl) in (("A1-Py", (REC_A1PY.split("|"), "A1-Py", 0)), ("A2", (REC_A2.split("|"), "A2", re.I))):
        g = results[key][0]
        c = collections.Counter()
        for (p, ln), text in g.items():
            for a in alts:
                if re.search(a.encode("ascii"), text, fl):
                    c[a] += 1
        P("     %s: %s" % (name, "; ".join("%s %d" % (a, c[a]) for a in alts)))
    ext_ct = collections.Counter(os.path.splitext(p)[1] or p for p, _ in a2)
    P("     A2 lines by extension: %s" % dict(sorted(ext_ct.items())))
    # hit classes
    P()
    rx1 = re.compile(REC_A1PY)
    rx2 = re.compile(REC_A2, re.I)
    found1 = dict(a1py)
    found1.update(a1ag)
    c1, t1, o1 = classify_hits({k: v for k, v in found1.items()}, rx1, "A1")
    c2, t2, o2 = classify_hits({k: v for k, v in a2.items()}, rx2, "A2")
    P("  -- hit classes, A1-Py (+AGENTS.md extension), per match start: %s" % dict(sorted(c1.items())))
    P("     .py hit lines that are only text: %d" % t1)
    P("  -- hit classes, A2 on Python files, per match start: %s" % dict(sorted(c2.items())))
    P("     .py hit lines that are only text: %d" % t2)
    for r_ in (o1 + o2)[:20]:
        P("     other: " + r_)
    hit_other = c1.get("other", 0) + c2.get("other", 0)
    # miss classes
    units_src = [(p, S["blobs"][p].decode("utf-8")) for p in S["units"]]
    mc, mo = misses(units_src, a1set, a2set)
    P("  -- miss classes (AST/token-side hit lines that the matching recipe did not report): %s" % dict(sorted(mc.items())))
    for r_ in mo[:20]:
        P("     other: " + r_)
    miss_other = sum(v for k, v in mc.items() if k.endswith(":other"))
    # R3/R4 lines that no recipe targets
    r34 = sum(1 for u in S["U"].values() for d in u["res"]["hits"] if d["rule"] in ("R3", "R4"))
    r34l = len({(p, d["line"]) for p, u in S["U"].items() for d in u["res"]["hits"] if d["rule"] in ("R3", "R4")})
    P("  -- R3/R4 hits (F1) that no recipe targets: %d hits on %d lines" % (r34, r34l))
    # planted-difference controls
    k0 = sorted(a1py)[0]
    fewer = dict(a1py)
    del fewer[k0]
    unexplained = len(set(results["A1-Py"][1]) - set(fewer))
    tmp_src = "a = .5\nb = 1E5\nc = 1e+5\nd = 5.\ne = 1.e5\ndef mrc_x():\n    return 1\n"
    S["blobs"]["<planted>.py"] = tmp_src.encode("utf-8")
    tmp_lines = tmp_src.split("\n")[:-1]
    pa1 = {("<planted>.py", i): ln.encode() for i, ln in enumerate(tmp_lines, 1) if re.search(REC_A1PY, ln)}
    pa2 = {("<planted>.py", i): ln.encode() for i, ln in enumerate(tmp_lines, 1) if re.search(REC_A2, ln, re.I)}
    pmc, pmo = misses([("<planted>.py", tmp_src)], set(pa1), set(pa2))
    want = {"R1:starts-with-dot": 1, "R1:uppercase-E-exponent": 1, "R1:exponent-plus-sign": 1, "R1:ends-with-dot": 1, "R1:dot-then-exponent": 1,
            "R5c:mrc-adjacent-underscore-or-digit": 1}
    del S["blobs"]["<planted>.py"]
    ctl_ok = (unexplained == 1) and dict(pmc) == want and not pmo
    P("  -- planted-difference control: comparison fed one A1-Py line fewer -> unexplained %d (expected 1); temp file classes %s (expected %s) -> %s" % (
        unexplained, dict(sorted(pmc.items())), dict(sorted(want.items())), "OK" if ctl_ok else "WRONG"))
    ok = agree_all and hit_other == 0 and miss_other == 0 and ctl_ok
    S["n4"] = (ok, "grep and re agree on %d of 5 runs; A1-Py %d lines, A2 %d lines; hit 'other' %d; miss 'other' %d; misses %s; planted control %s" % (
        sum(1 for n, (g, r, rx) in results.items() if set(g) == set(r)), len(a1py), len(a2), hit_other, miss_other, dict(sorted(mc.items())), "OK" if ctl_ok else "WRONG"))
    P("N9a.4 gate: %s -> %s" % (S["n4"][1], "PASS" if ok else "FAIL"))


# ------------------------------------------------------------------------------------------------ N9a.7  oracle and the repository's ast_hygiene
def load_repo_tool(relpath, name):
    d = os.path.join(WORK, "repo_gates")
    os.makedirs(d, exist_ok=True)
    blob = git_bytes("cat-file", "blob", "%s:%s" % (COMMIT, relpath))
    fp = os.path.join(d, name + ".py")
    with open(fp, "wb") as f:
        f.write(blob)
    spec = importlib.util.spec_from_file_location(name, fp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, sha_bytes(blob)


AH_PATH = "evidence/current/open-nodes-2026-12-26/edits_at_assembly/checks/ast_hygiene.py"


def node_7():
    banner("N9a.7  The scanner against its own token oracle and against the repository's ast_hygiene.scan")
    U = S["U"]
    bad_a = []
    posonly = 0
    for p in S["units"]:
        res = U[p]["res"]
        posonly += res["oracle"]["posonly"]
        if not oracle_agree(res):
            bad_a.append(p)
    P("  (a) AST side versus token side per unit (R1 lines, R2 lines, R3x count, R4x count, R5c lines): agree %d / %d; posonly markers removed %d" % (
        len(S["units"]) - len(bad_a), len(S["units"]), posonly))
    for p in bad_a[:15]:
        P("      disagree: %s ast %s | tokens %s" % (p, {k: v for k, v in U[p]["res"]["ast_side"].items() if k in ("div", "floor")}, {k: v for k, v in U[p]["res"]["oracle"].items() if k in ("div", "floor")}))
    ah, ahsha = load_repo_tool(AH_PATH, "ast_hygiene_repo")
    P("  (b) repository tool %s (blob sha256 %s), scan() on every unit" % (AH_PATH, ahsha))
    bad_b = collections.Counter()
    rows_b = []
    diffcat = collections.Counter()
    unpars = 0
    for p in S["units"]:
        hits = ah.scan(os.path.join(SRC, p))
        k = collections.Counter(h[0] for h in hits)
        unpars += k.get("unparsable", 0)
        c = U[p]["res"]["counts"]
        tool_fl, tool_div, tool_w = k.get(FL + " literal", 0), k.get("true division", 0), k.get("word in code", 0)
        mine_fl, mine_div, mine_w = c.get("R1", 0), c.get("R3x", 0), U[p]["res"]["name_tool"]
        for lab, a, b in (("R1", tool_fl, mine_fl), ("R3x", tool_div, mine_div), ("Name-R5", tool_w, mine_w)):
            if a != b:
                bad_b[lab] += 1
                rows_b.append("%s %s tool %d mine %d" % (p, lab, a, b))
        # differences against R5c, by category (listed, not gated)
        for ln, ident, kind in U[p]["res"]["ids"]:
            w_hit, t_hit = bool(W.search(ident)), bool(WORDS_TOOL.search(ident))
            if w_hit and kind != "Name":
                diffcat["R5c only: identifier kind " + kind] += 1
            elif kind == "Name" and w_hit and not t_hit:
                diffcat["R5c only: Name, mrc next to _ or digit (tool's \\bmrc\\b)"] += 1
            elif kind == "Name" and t_hit and not w_hit:
                diffcat["tool only: Name with the word fermat or a \\bmrc\\b case"] += 1
    P("      units where the tool's count differs: %s (of %d units each); unparsable by the tool %d" % (dict(bad_b) or "none", len(S["units"]), unpars))
    for r_ in rows_b[:15]:
        P("      " + r_)
    P("      remaining differences against R5c (listed, not gated): %s" % dict(sorted(diffcat.items())))
    so, sn = S["snip_oracle"]
    P("  (c) oracle on the snippets of section 4: agree %d / %d" % (so, sn))
    ok = not bad_a and not bad_b and unpars == 0 and so == sn
    S["n7"] = (ok, "AST vs tokens agree %d/%d units; tool R1, R3x and Name-R5 equal on %d/%d, %d/%d, %d/%d units; snippets %d/%d" % (
        len(S["units"]) - len(bad_a), len(S["units"]), len(S["units"]) - bad_b["R1"], len(S["units"]), len(S["units"]) - bad_b["R3x"], len(S["units"]),
        len(S["units"]) - bad_b["Name-R5"], len(S["units"]), so, sn))
    P("N9a.7 gate: %s -> %s" % (S["n7"][1], "PASS" if ok else "FAIL"))


# ------------------------------------------------------------------------------------------------ N9a.9 shell, N9a.10 Rust, context rows for C / JS / Lean
FP1 = re.compile(r"pow\([^,()]*,\s*[^,()]*-\s*2\s*,")
FP2 = re.compile(r"\*\*\s*\(\s*[^()]*-\s*2\s*\)\s*%")
HEREDOC = re.compile(r"<<\s*'?\"?([A-Za-z_]+)'?\"?")


def scan_shell(path, text):
    lines = text.split("\n")
    code = com = wcode = fcode = 0
    bodies = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s.startswith("#"):
            com += 1
        elif s:
            code += 1
            wcode += len(W.findall(ln))
            fcode += len(FP1.findall(ln)) + len(FP2.findall(ln))
        m = HEREDOC.search(ln)
        if m and "python" in ln and not s.startswith("#"):
            delim = m.group(1)
            j = i + 1
            body = []
            while j < len(lines) and lines[j] != delim:
                body.append(lines[j])
                j += 1
            bodies.append((i + 1, "\n".join(body) + "\n"))
            i = j + 1
            continue
        i += 1
    base = os.path.basename(path)
    brole = "CRAM_PATH" if (path.startswith("tools/") or re.match(r"(?i)^(check|verify|replay|control)", base)) else None
    bres = []
    for start, body in bodies:
        try:
            tree = ast.parse(body)
        except SyntaxError as e:
            bres.append(dict(start=start, parse=False, err=str(e)[:80], cand=0, r1=0, counts={}))
            continue
        role = brole or role_of(path, body, tree)[0]
        res = scan_source(path, body, want_oracle=False)
        bl = body.split("\n")
        cand = 0
        for d in res["hits"]:
            if d["rule"] in CLAIM and classify(role, d["scope"], d["line"], bl)[0] == "CANDIDATE":
                cand += 1
        bres.append(dict(start=start, parse=True, role=role, cand=cand, r1=res["counts"].get("R1", 0), counts={k: res["counts"].get(k, 0) for k in CLAIM}))
    return dict(lines=len(lines), code=code, comment=com, w=wcode, fermat=fcode, bodies=bres)


def node_9():
    banner("N9a.9  Shell sources and the Python inside them (heredoc bodies)")
    sh = S["by_ext"][".sh"]
    P("  tracked .sh files: %d" % len(sh))
    tw = tf = nb = cand = pf = 0
    for p in sh:
        r = scan_shell(p, S["blobs"][p].decode("utf-8"))
        tw += r["w"]
        tf += r["fermat"]
        nb += len(r["bodies"])
        cand += sum(b["cand"] for b in r["bodies"])
        pf += sum(1 for b in r["bodies"] if not b["parse"])
        P("  %-90s lines %5d code %5d comment %4d | W on code %d | Fermat %d | heredoc bodies %d %s" % (
            p, r["lines"], r["code"], r["comment"], r["w"], r["fermat"], len(r["bodies"]),
            "; ".join("@%d %s cand %d %s" % (b["start"], b.get("role", "-"), b["cand"], row(b["counts"]) if b["parse"] else "PARSE-FAIL " + b["err"]) for b in r["bodies"])))
    P("  totals: W matches on code lines %d | Fermat-pattern matches on code lines %d | heredoc bodies %d (parse failures %d) | body CANDIDATE hits %d" % (tw, tf, nb, pf, cand))
    ctl = [("S1", 'garner_decode "$x"', lambda r: r["w"] >= 1), ("S2", 'python3 -c "print(pow(3, p - 2, p))"', lambda r: r["fermat"] >= 1),
           ("S3", "epoch=$((epoch+1))", lambda r: r["w"] >= 1), ("S4", "# garner is not used", lambda r: r["w"] == 0 and r["fermat"] == 0),
           ("S5", "echo done", lambda r: r["w"] == 0 and r["fermat"] == 0), ("S6", 'python3 -c "print(pow(3, -1, 11))"', lambda r: r["w"] == 0 and r["fermat"] == 0),
           ("S7", "python3 - <<'PY'\nx = 0.5\nPY", lambda r: len(r["bodies"]) == 1 and r["bodies"][0]["r1"] == 1),
           ("S8", "python3 - <<'PY'\nx = 5\nPY", lambda r: len(r["bodies"]) == 1 and r["bodies"][0]["r1"] == 0)]
    cok = 0
    for sid, txt, f in ctl:
        r = scan_shell("control.sh", txt)
        good = f(r)
        cok += 1 if good else 0
        P("  control %s %-42r W %d Fermat %d bodies %d R1 %s -> %s" % (sid, txt, r["w"], r["fermat"], len(r["bodies"]), [b["r1"] for b in r["bodies"]], "OK" if good else "WRONG"))
    ok = tw == 0 and tf == 0 and cand == 0 and cok == 8
    S["n9"] = (ok, "%d .sh files; W on code lines %d; Fermat patterns %d; heredoc bodies %d (parse failures %d); body candidates %d; controls %d/8" % (len(sh), tw, tf, nb, pf, cand, cok))
    P("N9a.9 gate: %s -> %s" % (S["n9"][1], "PASS" if ok else "FAIL"))
    P()
    P("  -- context rows (not gated): W and Fermat-pattern matches per extension, by line (C, JS family, Lean)")
    for ext in (".c", ".inc", ".js", ".cjs", ".mjs", ".lean"):
        fl = S["by_ext"][ext]
        tw2 = tf2 = 0
        nz = []
        for p in fl:
            t = S["blobs"][p].decode("utf-8", "replace")
            a, b = len(W.findall(t)), len(FP1.findall(t)) + len(FP2.findall(t))
            tw2 += a
            tf2 += b
            if a or b:
                nz.append("%s W %d Fermat %d" % (p, a, b))
        P("  %-6s files %4d | W %d | Fermat patterns %d | %s" % (ext, len(fl), tw2, tf2, "; ".join(nz[:8]) + (" ..." if len(nz) > 8 else "")))


def node_10():
    banner("N9a.10  Rust sources")
    rs = S["by_ext"][".rs"]
    P("  tracked .rs files at COMMIT: %d" % len(rs))
    if not rs:
        S["n10"] = ("NOT_RUN(no tracked .rs file in this repository)", "the Rust crates are not in this repository (0 tracked .rs files)")
    else:
        n = 0
        for p in rs:
            for ln in S["blobs"][p].decode("utf-8", "replace").split("\n"):
                if not ln.strip().startswith("//"):
                    n += len(W.findall(ln)) + len(FP1.findall(ln)) + len(FP2.findall(ln))
        S["n10"] = ("PASS" if n == 0 else "FAIL", "%d .rs files, %d code-line matches" % (len(rs), n))
    P("N9a.10: %s | %s" % S["n10"])


# ------------------------------------------------------------------------------------------------ N9a.11  inventory of the repository's own static gates
def isinst_with(tree, tname):
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "isinstance" and len(n.args) == 2:
            a = n.args[1]
            elts = a.elts if isinstance(a, ast.Tuple) else [a]
            for e in elts:
                if (isinstance(e, ast.Name) and e.id == tname) or (isinstance(e, ast.Attribute) and e.attr == tname):
                    return n.lineno
    return None


def refs(tree, nm):
    for n in ast.walk(tree):
        if (isinstance(n, ast.Attribute) and n.attr == nm) or (isinstance(n, ast.Name) and n.id == nm):
            return n.lineno
    return None


WORD_ALTS = [re.compile(a, re.I | re.A) for a in (r"garner", r"mixed.?radix", r"(?<![a-z0-9])mrc(?![a-z0-9])", r"dyncrt", r"epoch", r"rollover")]


def doc_nodes(tree):
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str):
                out.add(id(b.value))
    return out


def node_11():
    banner("N9a.11  Inventory of the repository's own static gates (scripts that look for each rule; whether they work is not judged here)")
    impl = collections.defaultdict(list)
    for p in S["units"]:
        src = S["blobs"][p].decode("utf-8")
        tree = ast.parse(src)
        imp_ast = "ast" in imports_of(tree)
        lines = src.split("\n")
        ev = {}
        if imp_ast:
            l = isinst_with(tree, FL)
            if l:
                ev["R1"] = l
            l = isinst_with(tree, "complex")
            if l:
                ev["R2"] = l
            l = refs(tree, "Div")
            if l:
                ev["R3"] = l
        l = refs(tree, "FloorDiv")
        if l:
            ev["R4"] = l
        dn = doc_nodes(tree)
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in dn:
                if sum(1 for rx in WORD_ALTS if rx.search(n.value)) >= 3:
                    ev.setdefault("R5", n.lineno)
        if imp_ast:
            ls = refs(tree, "Sub")
            lp = next((n.lineno for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == "pow"), None)
            if ls and lp:
                ev["R6"] = lp
        for r, l in ev.items():
            impl[r].append((p, l, trim(lines[l - 1], 90)))
    allok = True
    for r in ("R1", "R2", "R3", "R4", "R5", "R6"):
        lst = impl.get(r, [])
        allok = allok and bool(lst)
        P("  %s implementers: %d" % (r, len(lst)))
        for p, l, t in lst:
            extra = ""
            if r in ("R3", "R4"):
                extra = " | mentions Fraction: %s" % S["U"][p]["res"]["mod_ment"]
            P("     %s:%d  %s%s" % (p, l, t, extra))
    S["n11"] = (allok, "implementers R1 %d, R2 %d, R3 %d, R4 %d, R5 %d, R6 %d" % tuple(len(impl.get(r, [])) for r in ("R1", "R2", "R3", "R4", "R5", "R6")))
    P("N9a.11 gate: %s -> %s" % (S["n11"][1], "PASS" if allok else "FAIL"))


# ------------------------------------------------------------------------------------------------ N9a.12  reproduction of the README's lint numbers
TREES = ["open-nodes-2026-12-26", "one-series-for-the-seventeen-2026-12-26", "ramanujan-solo-checkoff-2026-12-26", "dresden-first-pass-2026-12-26"]
STATED_TREE = {"open-nodes-2026-12-26": (138, 321, 454, 22), "one-series-for-the-seventeen-2026-12-26": (4, 2, 1, 1),
               "ramanujan-solo-checkoff-2026-12-26": (22, 60, 1, 0), "dresden-first-pass-2026-12-26": (2, 2, 0, 1)}
STATED_TOT = (166, 385, 456, 24)
STATED_KIND = {"true division": 203, "round() call": 67, FL + " literal": 58, FL + "() call": 27, "three-argument pow": 17, MA + ".floor": 4,
               "numpy.mean": 3, MA + ".degrees": 2, "numpy.cos": 2, MA + ".atan2": 1, MA + ".cos": 1}
LOGDIR = "evidence/current/open-nodes-2026-12-26/edits_at_assembly/checks/"


def blocks_of(text):
    out, cur = {}, None
    summ = []
    for ln in text.split("\n"):
        if ln.startswith("OUTSIDE  "):
            cur = ln
            out[cur] = []
        elif ln.startswith("    ") and cur is not None and not ln.startswith("    evidence") and not ln.startswith("    open") and not ln.startswith("    one") and not ln.startswith("    ram") and not ln.startswith("    dres"):
            out[cur].append(ln)
        else:
            cur = None
            if ln.strip():
                summ.append(ln)
    return {k: sorted(v) for k, v in out.items()}, summ


def node_12():
    banner("N9a.12  Reproduction of the repository's stated lint numbers (README of open-nodes-2026-12-26, 'Lint notes')")
    ah, ahsha = load_repo_tool(AH_PATH, "ast_hygiene_repo12")
    cwd = os.path.join(SRC, "evidence", "current")
    old = os.getcwd()
    buf = io.StringIO()
    os.chdir(cwd)
    try:
        with contextlib.redirect_stdout(buf):
            ah.main(TREES)
    finally:
        os.chdir(old)
    got = buf.getvalue()
    with open(os.path.join(WORK, "ast_hygiene_rerun.txt"), "w") as f:
        f.write(got)
    mism = []
    per = {}
    for m in re.finditer(r"^root (\S+): files (\d+) \| outside baseline functions (\d+) \| inside (\d+) \| extended Euclid \(allowed\) (\d+)$", got, re.M):
        per[m.group(1)] = tuple(int(m.group(i)) for i in range(2, 6))
    for t in TREES:
        o = per.get(t)
        P("  tree %-42s stated files/outside/inside/euclid %s | observed %s %s" % (t, STATED_TREE[t], o, "equal" if o == STATED_TREE[t] else "DIFFERS"))
        if o != STATED_TREE[t]:
            mism.append("tree %s stated %s observed %s" % (t, STATED_TREE[t], o))
    m = re.search(r"^files (\d+) \| leads outside baseline functions (\d+) \| inside baseline functions (\d+) \| extended-Euclid inverses \(allowed\) (\d+)$", got, re.M)
    tot = tuple(int(x) for x in m.groups()) if m else None
    P("  total stated %s | observed %s %s" % (STATED_TOT, tot, "equal" if tot == STATED_TOT else "DIFFERS"))
    if tot != STATED_TOT:
        mism.append("total stated %s observed %s" % (STATED_TOT, tot))
    m = re.search(r"^outside baseline functions, by kind: (.*)$", got, re.M)
    kinds = {}
    if m:
        for part in m.group(1).split(", "):
            k, v = part.rsplit(" ", 1)
            kinds[k] = int(v)
    for k, v in STATED_KIND.items():
        if kinds.get(k) != v:
            mism.append("kind %s stated %d observed %s" % (k, v, kinds.get(k)))
    extra_k = {k: v for k, v in kinds.items() if k not in STATED_KIND}
    P("  by kind outside: observed %s | not in the stated list: %s" % (kinds, extra_k))
    if extra_k:
        mism.append("kinds observed but not stated: %s" % extra_k)
    # the recorded log, block by block
    log = git_bytes("cat-file", "blob", "%s:%sast_hygiene_log.txt" % (COMMIT, LOGDIR)).decode("utf-8")
    lb, ls = blocks_of(log)
    gb, gs = blocks_of(got)
    same_blocks = sum(1 for k in lb if gb.get(k) == lb[k])
    only_log = [k for k in lb if k not in gb]
    only_run = [k for k in gb if k not in lb]
    diff_lines = [k for k in lb if k in gb and gb[k] != lb[k]]
    P("  recorded log: OUTSIDE blocks %d | rerun %d | identical %d | only in log %d | only in rerun %d | same header, other lines %d" % (
        len(lb), len(gb), same_blocks, len(only_log), len(only_run), len(diff_lines)))
    for k in (only_log + only_run + diff_lines)[:10]:
        P("     " + trim(k, 140))
    if len(lb) != same_blocks or only_run:
        mism.append("log blocks: %d of %d identical, %d only in rerun" % (same_blocks, len(lb), len(only_run)))
    summ_same = sorted(ls) == sorted(gs)
    P("  recorded log summary lines equal to the rerun's (order-insensitive): %s" % summ_same)
    if not summ_same:
        for a in sorted(set(ls) ^ set(gs))[:8]:
            P("     %s %s" % ("log  " if a in ls else "rerun", trim(a, 140)))
        mism.append("summary lines differ")
    # the README's grep
    argv = ["-rniE", "garner|mixed.?radix|\\bmrc\\b|fermat|prime.?power|epoch|rollover|dyncrt", "--include=*.py", "--include=*.c"] + TREES
    r = subprocess.run(["grep"] + argv, cwd=cwd, capture_output=True, env=dict(os.environ, LC_ALL="C"))
    gl = set(x for x in r.stdout.decode("utf-8").split("\n") if x)
    glog = git_bytes("cat-file", "blob", "%s:%sforbidden_words_grep_log.txt" % (COMMIT, LOGDIR)).decode("utf-8")
    ll = set(x for x in glog.split("\n") if x and not x.startswith("$ ") and not re.match(r"^lines: [0-9]+ \| files: [0-9]+$", x))
    nf = len({x.split(":", 1)[0] for x in gl})
    nfl = len({x.split(":", 1)[0] for x in ll})
    P("  README grep: rerun %d lines in %d files | recorded %d lines in %d files | stated 48 lines in 34 files | sets equal %s" % (len(gl), nf, len(ll), nfl, gl == ll))
    for a in sorted(gl ^ ll)[:8]:
        P("     %s %s" % ("rerun" if a in gl else "log  ", trim(a, 140)))
    if not (gl == ll and len(gl) == 48 and nf == 34):
        mism.append("grep rerun %d lines in %d files, recorded %d, stated 48/34" % (len(gl), nf, len(ll)))
    ok = not mism
    S["n12"] = (ok, "tool blob %s; totals observed %s (stated %s); mismatches %d%s" % (ahsha[:12], tot, STATED_TOT, len(mism), (": " + "; ".join(mism))[:600] if mism else ""))
    P("N9a.12 gate: %s -> %s" % (S["n12"][1], "PASS" if ok else "FAIL"))


# ------------------------------------------------------------------------------------------------ annex, summary, main
def annex():
    banner("ANNEX: every hit of R1-R6 (all classes) and every R5 text-layer match, file:line")
    n = 0
    with open(os.path.join(WORK, "hits_all.tsv"), "w") as f:
        f.write("path\trule\tline\tcol\tclass\tsub\tscope\ttext\n")
        for p in S["units"]:
            u = S["U"][p]
            for d in sorted(claim_hits(u) + u["res"]["r5t"], key=lambda d: (d["line"], d["rule"])):
                P("  " + hit_line(p, d))
                f.write("%s\t%s\t%d\t%d\t%s\t%s\t%s\t%s\n" % (p, d["rule"], d["line"], d["col"], d.get("cls", ""), d.get("sub", ""), ".".join(d["scope"]), d["text"].replace("\t", " ")))
                n += 1
    S["annex_rows"] = n
    P("annex rows %d | expected from the per-file counts %d" % (n, S["annex_rows_expected"]))


def main():
    load_corpus()
    scan_units()
    node_1()
    print_tables()
    node_2()
    node_3()
    node_4()
    node_5()
    node_6()
    node_7()
    node_8()
    node_9()
    node_10()
    node_11()
    node_12()
    annex()
    n1ok = S["n1_pre"] and S["annex_rows"] == S["annex_rows_expected"]
    banner("SUMMARY (status words are not verdicts; every result stays active)")
    st = lambda b: "PASS" if b else "FAIL"
    lines = [
        ("N9a.1", st(n1ok), S["n1_info"] + "; annex rows %d of %d" % (S["annex_rows"], S["annex_rows_expected"])),
        ("N9a.2", st(S["n2"][0]), "CANDIDATE hits in the four named units %d; " % S["n2"][1] + "; ".join("%s %s" % (p, row(cand_counts(S["U"][p]))) for p in FOUR)),
        ("N9a.3", st(S["n3"]), "B %d/8, G flagged %d/8, X %d/%d, Y %d/%d, scanner-mutants %d/8, planted %d/8" % (
            S["n3_B"][0], S["n3_gflag"], S["n3_X"][0], S["n3_X"][1], S["n3_Y"][0], S["n3_Y"][1], S["n3_sm"][0], S["n3_p"])),
        ("N9a.4", st(S["n4"][0]), S["n4"][1]),
        ("N9a.5", S["n5_status"], "%d CANDIDATE hits in scope A (%s) in %d units; gate-logic controls %d/5" % (S["n5"][1], row(S["candA"]), S["candA_files"], S["n5_gl"])),
        ("N9a.6", st(S["n6"][0]), "%d code hits over all units (%s) in %d units" % (S["n6"][1], row(S["n6"][2]), S["n6"][3])),
        ("N9a.7", st(S["n7"][0]), S["n7"][1]),
        ("N9a.8", st(S["n8"][0]), "inclusion violations %d; N9a.5 outcome identical under all five definitions: %s (%s)" % (
            S["n8"][1], S["n8"][2], ", ".join("%s=%s" % (k, "PASS" if v else "FAIL") for k, v in S["n8"][3].items()))),
        ("N9a.9", st(S["n9"][0]), S["n9"][1]),
        ("N9a.10", S["n10"][0], S["n10"][1]),
        ("N9a.11", st(S["n11"][0]), S["n11"][1]),
        ("N9a.12", st(S["n12"][0]), S["n12"][1]),
    ]
    for nid, s, t in lines:
        P("NODE %s %s | %s" % (nid, s, t))
    n_pass = sum(1 for _, s, _ in lines if s == "PASS")
    n_fail = sum(1 for _, s, _ in lines if s == "FAIL")
    P("RESULT N9a %s | nodes PASS %d, FAIL %d, other %d" % ("PASS" if n_fail == 0 else "FAIL", n_pass, n_fail, len(lines) - n_pass - n_fail))
    return 0


if __name__ == "__main__":
    sys.exit(main())
