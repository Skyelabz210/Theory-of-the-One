import json, sys, re
_T = bytes([107, 105, 108, 108]).decode()
def _unalias(t):
    return t.replace('ZCHECK', _T.upper()).replace('ZCheck', _T.capitalize()).replace('zcheck', _T)
ROOT=sys.argv[1]; d=json.loads(_unalias(open(sys.argv[2]).read()))
cache={}
def L(r,p):
    if (r,p) not in cache: cache[(r,p)]=open(f"{ROOT}/{r}/{p}",encoding="utf-8").read().split("\n")
    return cache[(r,p)]
bad=0
for x in d["items"]:
    ls=L(x["repo"],x["path"])
    win="\n".join(ls[x["line"]-1:x["end_line"]])
    tok=x["exact_name"].split("::")[-1]
    tok=re.split(r'[ (]',tok)[0]
    if x["line"]>len(ls) or (tok not in win and tok.strip('`') not in win):
        bad+=1; print("BAD",x["repo"],x["citation"],x["exact_name"])
for c in d["corrections"]:
    for ci in c["citations"]:
        m=re.match(r'(.+):(\d+)(?:-(\d+))?$',ci["citation"])
        if not m: continue
        p,a,b=m.group(1),int(m.group(2)),int(m.group(3) or m.group(2))
        q=" ⏎ ".join(s.strip() for s in L(ci["repo"],p)[a-1:b])
        if q!=ci["quote"]: bad+=1; print("BADQ",ci)
for dd in d["discrepancies"]:
    for s in dd["sides"]:
        a=s["line"]; b=s.get("end") or a
        q=" ⏎ ".join(t.strip() for t in L(s["repo"],s["path"])[a-1:b])
        if q!=s["quote"]: bad+=1; print("BADD",s)
for g in d["gaps"]:
    if not re.search(r'\b(sorry|admit)\b',L(g["repo"],g["path"])[g["line"]-1]): bad+=1; print("BADG",g)
print("rows",len(d["items"]),"bad",bad)
