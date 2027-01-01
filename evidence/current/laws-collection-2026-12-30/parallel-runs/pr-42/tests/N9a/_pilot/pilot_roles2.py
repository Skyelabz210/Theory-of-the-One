# pilot only: role classifier on header/imports/path; NO rule hits counted.
import ast, re, subprocess, os, collections
REPO = "/home/user/Theory-of-the-One"; COMMIT = "4f1ea6198712233ea602472cf4925887bbb9adc7"
files = [f for f in subprocess.run(["git","-C",REPO,"ls-files","*.py"],capture_output=True,text=True).stdout.split("\n") if f]
def blob(p): return subprocess.run(["git","-C",REPO,"show",COMMIT+":"+p],capture_output=True).stdout.decode("utf-8")
def header(src, tree):
    doc = ast.get_docstring(tree, clean=False)
    if doc: return doc
    lead=[]
    for line in src.splitlines():
        s=line.strip()
        if s.startswith("#!") : continue
        if s=="" :
            if lead: break
            continue
        if s.startswith("#"): lead.append(s.lstrip("#").strip())
        else: break
    return "\n".join(lead)
def imports(tree):
    out=set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: out.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom) and n.module: out.add(n.module.split(".")[0])
    return out
CONTRACT_MARK = re.compile(r"ContractViolation|cram_contract|instance_contract|AGENTS\.md|run_controls|cram_preflight")
STATED_EXACT = re.compile(r"(?i)exact[- ]integers?|exact integers?|integers? only|integer arithmetic|integers? and fractions?|ints?/fractions?|no float|without float|zero float|\bA1\b|exact[- ]rationals?|exact arithmetic|python integers|all arithmetic is integral|pure integer|exact finite|exact (check|replay|control|computation|enclosure)|fractions? only|integer fixed[- ]point|integer[- ]endpoint")
CRAM_HDR = re.compile(r"(?i)\bcram\b|\bcontract\b|\btrays?\b|\bharness\b|\bkernel\b")
rows=[]
for p in files:
    src=blob(p); tree=ast.parse(src); H=header(src,tree); imp=imports(tree)
    base=os.path.basename(p); first=(H.strip().splitlines() or [""])[0]
    why=None
    if re.match(r"(?i)\s*(CRAM INSTANCE CONTRACT|\[v3\.|\[SIGNED-WINDOW)", H) or re.search(r"class ContractViolation", src): role,why="KERNEL","header/ContractViolation"
    elif "baseline" in base.lower() or re.search(r"(?i)baseline(?!_ieee754)", first): role,why="BASELINE","name/title says baseline"
    elif (imp & {"mpmath","flint"} or re.search(r"(?i)mpmath|python-flint|ball.arithmetic|\barb\b", H)) and not re.search(r"(?i)exact integers?|integers only|no float", H): role,why="ANALYTIC","mpmath/flint "+str(sorted(imp&{'mpmath','flint'}))
    elif re.search(r"(?i)floating[- ]point display", H): role,why="DISPLAY","header"
    elif re.search(r"(?i)(^|[_/\-.])(mutant|mutants|negative|red[_-]?team|fixtures?)([_/\-.]|$)", p): role,why="NEG_CONTROL","path"
    elif p.startswith("tools/") or CONTRACT_MARK.search(src) or CRAM_HDR.search(H) or re.match(r"(?i)(check|verify|replay|control)", base): role,why="CRAM_PATH","path/marker/header/name"
    elif STATED_EXACT.search(H): role,why="STATED_EXACT","header"
    else: role,why="UNSTATED",""
    rows.append((p,role,why,first[:90]))
c=collections.Counter(r[1] for r in rows); print(c)
for role in ["KERNEL","BASELINE","ANALYTIC","DISPLAY","NEG_CONTROL","CRAM_PATH","STATED_EXACT","UNSTATED"]:
    print("=====",role,c[role])
    if role in ("CRAM_PATH",): 
        import itertools
        d=collections.Counter(os.path.dirname(r[0]).split("/")[2] if r[0].startswith("evidence/current/") and len(os.path.dirname(r[0]).split("/"))>2 else os.path.dirname(r[0]).split("/")[0] for r in rows if r[1]==role); print(d)
    else:
        for r in rows:
            if r[1]==role: print("  ",r[0],"|",r[2],"|",r[3])
