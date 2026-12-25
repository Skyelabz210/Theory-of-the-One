import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cram_contract_v3_2 as A, cram_contract_v3_3 as B
S=(260,365,584,819,242,11960,36,530)
print("== v3_3 controls across configs ==")
for n,kw in {"D8":dict(sisters=(3570,2717)),"D8 unsigned":dict(sisters=(3570,2717),signed=False),"D8 tower2":dict(sisters=(3570,2717),tower_rungs=2),"fixture":dict(sisters=(3570,2717),carried=(37,73,59)),
  "Dresden":dict(sisters=S,carried=(23,37),extension=(17,19)),"Dresden no carried":dict(sisters=S,extension=(17,19)),"no-K sisters":dict(sisters=(210,143)),"no-K sisters unsigned":dict(sisters=(210,143),signed=False)}.items():
    c=B.Config(**kw)
    try: r=B.run_controls(c); print(f"  {n:22s} PASS targets={len(r['oracle_tested_targets'])} samples={r['oracle_samples']} T03f={r['T03f_off_by_one_defect'].split(' over')[0]} sign_resolvable={c.sign_resolvable}")
    except B.ContractViolation as e: print(f"  {n:22s} FAIL {str(e)[:150]}")
print("== exhaustive single-reading corruptions that ADMIT, D8 config (x=12345) ==")
for K,n in ((A,"v3_2"),(B,"v3_3 signed")):
    c=K.Config(sisters=(3570,2717)); st=K.State.ingest(c,12345,"s",0); R=K.Reading
    for a in (3570,2717): print(f"  {n:12s} sister {a}:",sum(not K.State(c,st.lanes,st.g,{**st.sis,a:R(a,st.sis[a].val+d,'s',0)},st.car,st.adj,st.tower_readings,'s',0).violations() for d in range(1,a)),"of",a-1)
    print(f"  {n:12s} A_ADJ 30031:",sum(not K.State(c,st.lanes,st.g,st.sis,st.car,R(30031,st.adj.val+d,'s',0),st.tower_readings,'s',0).violations() for d in range(1,30031)),"of 30030")

print("== same configs under v3_2 (is the failure older than this patch?) ==")
for n,kw in {"D8 tower2":dict(sisters=(3570,2717),tower_rungs=2),"no-K sisters":dict(sisters=(210,143))}.items():
    try: A.run_controls(A.Config(**kw)); print("  ",n,"v3_2 PASS")
    except A.ContractViolation as e: print("  ",n,"v3_2 FAIL",str(e)[:110])
print("== A_ADJ corruptions admitted when a carried rail is added (v3_3 signed) ==")
for car in ((37,),(37,73)):
    c=B.Config(sisters=(3570,2717),carried=car); st=B.State.ingest(c,12345,"s",0)
    print("  carried",car,sum(not B.State(c,st.lanes,st.g,st.sis,st.car,B.Reading(30031,st.adj.val+d,'s',0),st.tower_readings,'s',0).violations() for d in range(1,30031)),"of 30030")
print("== contradicting sisters called directly (admit bypassed), h_b>1 b, fixture config, x=123456789 ==")
from math import gcd
for K,n in ((A,"v3_2"),(B,"v3_3")):
    c=K.Config(sisters=(3570,2717),carried=(37,73,59)); st=K.State.ingest(c,123456789,"s",0); st.car[59]=K.Reading(59,st.car[59].val+1,"s",0)
    L=K.M*c.R; ds=[1]
    for q,e in ((2,1),(3,1),(5,1),(7,1),(11,1),(13,1),(17,1),(19,1),(37,1),(73,1),(59,1),(509,1)): ds=[d*q**k for d in ds for k in range(e+1)]
    ds=[b for b in ds if b//gcd(K.M,b)>1]; ref=wrong=0
    for b in ds:
        try: wrong+= st.transduce(b)!=123456789%b
        except K.ContractViolation: ref+=1
    print(f"  {n}: refused {ref}/{len(ds)}, wrong values {wrong}")
