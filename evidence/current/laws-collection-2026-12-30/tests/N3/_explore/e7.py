from math import gcd, lcm
M=30030
def isolate(S, j, i):
    """smallest delta in [1, S[j]) shifting sister j so that all locks hold except the (i,j) pair lock"""
    n=len(S); gij=gcd(S[i],S[j])
    d=gcd(M,S[j])
    for delta in range(1, S[j]):
        if delta % d: continue
        ok=True
        for k in range(n):
            if k==j: continue
            g=gcd(S[j],S[k])
            if k==i:
                if delta % g==0: ok=False;break
            else:
                if delta % g: ok=False;break
        if ok: return delta
    return None
for name,S in (("A",(260,365,584,819,242)),("B",(260,365,584,819,242,1332))):
    print("CFG",name)
    for i in range(len(S)):
        for j in range(len(S)):
            if i==j: continue
            g=gcd(S[i],S[j])
            if g>1:
                print("  lock (%d,%d) mod %d: shift sister %d by"%(S[i],S[j],g,S[j]), isolate(S,j,i))
# readability predictions
def classify(S):
    red=[a//gcd(M,a) for a in S]+[30031,30029]
    def readable(n):
        h=n//gcd(M,n)
        return any(a%h==0 for a in red)
    return readable
rdA=classify((260,365,584,819,242))
T=(77,143,242,484,260,365)
F2=[(d,n//d) for n in T for d in range(1,n+1) if n%d==0]
print("F2 pairs",len(F2),"gcd>1:",sum(1 for d,b in F2 if gcd(d,b)>1))
print("F2 readable:",[ (n,rdA(n)) for n in T])
F1=[(d,b) for b in T for d in range(1,41)]
print("F1 pairs",len(F1),"readable",sum(1 for d,b in F1 if rdA(d*b)),"gcd>1",sum(1 for d,b in F1 if gcd(d,b)>1), "gcd>1 & readable", sum(1 for d,b in F1 if gcd(d,b)>1 and rdA(d*b)))
Rp=9636
pooled=lambda n: Rp % (n//gcd(M,n))==0
print("F1 pooled readable",sum(1 for d,b in F1 if pooled(d*b)), "pooled-only", sum(1 for d,b in F1 if pooled(d*b) and not rdA(d*b)))
print("distinct n in F1 readable", len({d*b for d,b in F1 if rdA(d*b)}))
