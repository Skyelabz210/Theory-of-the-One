# exploration only (timing of the exact pentagonal recurrence); not part of the registered test
import sys, time
def table(N):
    pos=[]; neg=[]
    k=1
    while True:
        g1=k*(3*k-1)//2
        if g1>N: break
        (pos if k%2==1 else neg).append(g1)
        g2=k*(3*k+1)//2
        if g2<=N: (pos if k%2==1 else neg).append(g2)
        k+=1
    pos.sort(); neg.sort()
    p=[0]*(N+1); p[0]=1
    from bisect import bisect_right
    for n in range(1,N+1):
        ip=bisect_right(pos,n); ineg=bisect_right(neg,n)
        t=0
        for g in pos[:ip]: t+=p[n-g]
        for g in neg[:ineg]: t-=p[n-g]
        p[n]=t
    return p
N=int(sys.argv[1])
t0=time.time()
p=table(N)
print(N, 'secs', round(time.time()-t0,2), 'p(N) digits', len(str(p[N])), 'bits', p[N].bit_length())
