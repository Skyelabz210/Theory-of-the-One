#!/usr/bin/env python3
import json, os, glob
S="/tmp/claude-0/s/331309591101/scratchpad"; W=S+"/work"; C=S+"/collect"
sh=json.load(open(W+"/shards_all.json"))
def n(p):
    return sum(1 for x in open(p,encoding="utf-8") if x.strip()) if os.path.exists(p) else 0
tot_r=tot_l=tot_f=0; done=0; started=0; rows=[]
for sid,d in sh.items():
    r=n("%s/%s.records.jsonl"%(C,sid)); l=n("%s/%s.ledger.jsonl"%(C,sid)); f=len(d["files"])
    tot_r+=r; tot_l+=l; tot_f+=f
    if l>=f: done+=1
    if r or l: started+=1
    rows.append((sid,r,l,f))
print("shards started %d / %d, ledger-complete %d; records %d; ledger lines %d of %d files"%(started,len(sh),done,tot_r,tot_l,tot_f))
print(" ".join("%s:%d/%d(r%d)"%(s,l,f,r) for s,r,l,f in rows if (r or l) and l<f))
print("ledger-complete:", " ".join(s for s,r,l,f in rows if l>=f))
