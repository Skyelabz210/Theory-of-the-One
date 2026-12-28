"""Mechanical extraction of declarations from tracked files at pinned SHAs.
Every record carries repo, path, line and the exact source line text."""
import json, re, subprocess, sys, os
ROOT = sys.argv[1]
REPOS = ["ns-lean", "NS-Regularity", "NS-3D-solver_n32-ntt6"]

def files(repo):
    out = subprocess.run(["git", "-C", f"{ROOT}/{repo}", "ls-files", "-z"], capture_output=True).stdout
    return [p for p in out.decode().split("\0") if p]

def read(repo, path):
    try:
        with open(f"{ROOT}/{repo}/{path}", encoding="utf-8") as f:
            return f.read().split("\n")
    except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
        return None

def strip_lean_comments(lines):
    """Blank out -- and nested /- -/ comments, preserving line count."""
    out, depth = [], 0
    for ln in lines:
        res, i = [], 0
        in_str = False
        while i < len(ln):
            two = ln[i:i+2]
            if depth == 0 and not in_str and ln[i] == '"':
                in_str = True; res.append(ln[i]); i += 1; continue
            if in_str:
                if ln[i] == '\\': res.append(ln[i:i+2]); i += 2; continue
                if ln[i] == '"': in_str = False
                res.append(ln[i]); i += 1; continue
            if two == "/-": depth += 1; i += 2; continue
            if depth and two == "-/": depth -= 1; i += 2; continue
            if depth: i += 1; continue
            if two == "--": break
            res.append(ln[i]); i += 1
        out.append("".join(res))
    return out

def strip_rs_comments(lines):
    out, depth = [], 0
    for ln in lines:
        res, i, in_str = [], 0, False
        while i < len(ln):
            two = ln[i:i+2]
            if depth == 0 and not in_str and ln[i] == '"':
                in_str = True; res.append(ln[i]); i += 1; continue
            if in_str:
                if ln[i] == '\\': res.append(ln[i:i+2]); i += 2; continue
                if ln[i] == '"': in_str = False
                res.append(ln[i]); i += 1; continue
            if two == "/*": depth += 1; i += 2; continue
            if depth and two == "*/": depth -= 1; i += 2; continue
            if depth: i += 1; continue
            if two == "//": break
            res.append(ln[i]); i += 1
        out.append("".join(res))
    return out

LEAN_DECL = re.compile(r'^\s*(?:@\[[^\]]*\]\s*)?(?:(?:private|noncomputable|protected|partial|unsafe|nonrec)\s+)*(axiom|opaque|def|abbrev|structure|class|inductive|theorem|lemma|instance)\b\s*([^\s:({\[⦃]*)')
LEAN_NS = re.compile(r'^\s*(namespace|section|end)\b\s*(\S*)')
RS_PUB = re.compile(r'^\s*pub(?:\([^)]*\))?\s+(?:(?:const|unsafe|async|extern\s+"[^"]*")\s+)*(fn|struct|enum|type|const|static|trait|mod)\s+([A-Za-z_][A-Za-z0-9_]*)')
RS_PRIV_CONST = re.compile(r'^\s*(const|static)\s+([A-Z_][A-Z0-9_]*)\s*:')
RS_TEST = re.compile(r'^\s*#\[test\]')
RS_FN = re.compile(r'^\s*(?:pub(?:\([^)]*\))?\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)')
PY_ARG = re.compile(r'add_argument\(\s*"(--?[A-Za-z0-9_-]+)"')
PY_SUB = re.compile(r'add_parser\(\s*"([A-Za-z0-9_-]+)"')
PY_DEF = re.compile(r'^(def|class)\s+([A-Za-z_][A-Za-z0-9_]*)')
PY_CONST = re.compile(r'^([A-Z][A-Z0-9_]*)\s*=\s*(.+)$')

recs, sorries, lean_modules, rs_mods, unreadable = [], [], [], [], []
for repo in REPOS:
    for path in files(repo):
        ext = os.path.splitext(path)[1]
        if ext not in (".lean", ".rs", ".py"):
            continue
        lines = read(repo, path)
        if lines is None:
            unreadable.append({"repo": repo, "path": path}); continue
        if ext == ".lean":
            lean_modules.append({"repo": repo, "path": path, "lines": len(lines) - (1 if lines and lines[-1] == "" else 0)})
            code = strip_lean_comments(lines)
            decls, ns = [], []
            for i, ln in enumerate(code):
                m = LEAN_NS.match(ln)
                if m:
                    kw, name = m.groups()
                    if kw == "namespace":
                        ns.append(name)
                        recs.append(dict(repo=repo, path=path, line=i+1, lang="lean", decl="namespace", name=name, text=lines[i].strip()))
                    elif kw == "end" and ns and name == ns[-1]:
                        ns.pop()
                m = LEAN_DECL.match(ln)
                if m:
                    decls.append((i, m.group(1), m.group(2), ".".join(ns)))
                if re.search(r'(?<![A-Za-z0-9_.])(sorry|admit)(?![A-Za-z0-9_])', ln):
                    sorries.append(dict(repo=repo, path=path, line=i+1, token=re.search(r'(?<![A-Za-z0-9_.])(sorry|admit)(?![A-Za-z0-9_])', ln).group(1), text=lines[i].strip()))
            for n, (i, kw, name, nsname) in enumerate(decls):
                end = decls[n+1][0] if n+1 < len(decls) else len(code)
                body = "\n".join(code[i:end])
                has_sorry = bool(re.search(r'(?<![A-Za-z0-9_.])(sorry|admit)(?![A-Za-z0-9_])', body))
                # trim trailing blank lines for end line
                e = end
                while e > i+1 and not code[e-1].strip(): e -= 1
                recs.append(dict(repo=repo, path=path, line=i+1, end_line=e, lang="lean", decl=kw, name=name,
                                 namespace=nsname, text=lines[i].strip(), sorry=has_sorry,
                                 body_compact=" ".join(body.split())[:400]))
        elif ext == ".rs":
            code = strip_rs_comments(lines)
            pending_test = False
            for i, ln in enumerate(code):
                if re.search(r'\btodo!|\bunimplemented!', ln):
                    sorries.append(dict(repo=repo, path=path, line=i+1, token=re.search(r'todo!|unimplemented!', ln).group(0), text=lines[i].strip()))
                if RS_TEST.match(ln):
                    pending_test = True; continue
                if pending_test:
                    m = RS_FN.match(ln)
                    if m:
                        recs.append(dict(repo=repo, path=path, line=i+1, lang="rust", decl="test", name=m.group(1), text=lines[i].strip()))
                        pending_test = False
                        continue
                    if ln.strip() and not ln.strip().startswith("#["):
                        pending_test = False
                m = RS_PUB.match(ln)
                if m:
                    kind, name = m.groups()
                    r = dict(repo=repo, path=path, line=i+1, lang="rust", decl=kind, name=name, text=lines[i].strip()[:220])
                    recs.append(r)
                    if kind == "mod": rs_mods.append(r)
                    continue
                m = RS_PRIV_CONST.match(ln)
                if m:
                    recs.append(dict(repo=repo, path=path, line=i+1, lang="rust", decl=m.group(1)+"(private)", name=m.group(2), text=lines[i].strip()[:220]))
        else:
            for i, ln in enumerate(lines):
                for m in PY_ARG.finditer(ln):
                    recs.append(dict(repo=repo, path=path, line=i+1, lang="python", decl="cli_flag", name=m.group(1), text=ln.strip()[:220]))
                for m in PY_SUB.finditer(ln):
                    recs.append(dict(repo=repo, path=path, line=i+1, lang="python", decl="cli_subcommand", name=m.group(1), text=ln.strip()[:220]))
                m = PY_DEF.match(ln)
                if m:
                    recs.append(dict(repo=repo, path=path, line=i+1, lang="python", decl=m.group(1), name=m.group(2), text=ln.strip()[:220]))
                m = PY_CONST.match(ln)
                if m:
                    recs.append(dict(repo=repo, path=path, line=i+1, lang="python", decl="const", name=m.group(1), text=ln.strip()[:220]))
json.dump(dict(records=recs, sorries=sorries, lean_modules=lean_modules, rs_mods=rs_mods, unreadable=unreadable),
          open(sys.argv[2], "w"), indent=1)
from collections import Counter
print(len(recs), "records;", len(sorries), "sorry/todo lines;", len(unreadable), "unreadable")
print(Counter((r["repo"], r["lang"], r["decl"]) for r in recs).most_common(60))
