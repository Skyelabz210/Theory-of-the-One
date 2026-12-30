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

REPO = "/home/user/Theory-of-the-One"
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
