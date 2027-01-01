# pilot only (not part of the registered test): headers and parse-ability of every tracked .py file at the pinned commit; NO rule hits counted here.
import ast, subprocess, sys, io, tokenize
REPO = "/home/user/Theory-of-the-One"; COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
files = subprocess.run(["git", "-C", REPO, "ls-files", "*.py"], capture_output=True, text=True).stdout.split("\n")
files = [f for f in files if f]
print(len(files))
def blob(p):
    return subprocess.run(["git", "-C", REPO, "show", COMMIT + ":" + p], capture_output=True).stdout
nodoc = 0; fails = []
out = []
for p in files:
    raw = blob(p)
    try:
        src = raw.decode("utf-8")
    except Exception as e:
        fails.append((p, "decode " + str(e))); continue
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        fails.append((p, "syntax " + str(e))); continue
    doc = ast.get_docstring(tree)
    # leading comment block
    lead = []
    for line in src.splitlines():
        s = line.strip()
        if s.startswith("#!") or s == "":
            if lead and s == "": break
            continue
        if s.startswith("#"):
            lead.append(s)
        else:
            break
    hdr = (doc or "") 
    first = (hdr.strip().splitlines() or [""])[0][:150] if hdr.strip() else ("# " + " | ".join(lead)[:150] if lead else "(no header)")
    out.append((p, len(src.splitlines()), "doc" if doc else ("lead" if lead else "NONE"), first))
print("parse fails", len(fails)); 
for f in fails: print("  FAIL", f)
from collections import Counter
print(Counter(o[2] for o in out))
for o in out:
    print("%s\t%d\t%s\t%s" % o)
