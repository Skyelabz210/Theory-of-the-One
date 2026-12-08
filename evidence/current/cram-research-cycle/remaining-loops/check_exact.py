"""Exact controls for the remaining CRAM cycle. Uses Python's standard library."""
from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product
from math import gcd, isqrt, lcm, prod

PRIMARY = (2, 3, 5, 7, 11, 13)
M = prod(PRIMARY)
S8_PAYLOAD = 2*3*5*7*13*17*19


def quotient(shell, sister, base, anchor):
    d = gcd(base, anchor)
    if (sister-shell) % d:
        raise ValueError("incompatible overlap")
    a = anchor//d
    return 0 if a == 1 else (((sister-shell)//d) * pow(base//d, -1, a)) % a


def winding_windows():
    tested = 0
    for base, anchor in [(6,8),(12,18),(30,29),(30,31),(30,59),(30,61),
                         (M,4),(M,11),(M,121),(M,60061)]:
        p = lcm(base,anchor)
        a = p//base
        for lo in [-p-5,-7,0,13]:
            for x in [lo-1, lo, lo+1, lo+p-2, lo+p-1, lo+p, 10**80+1,-10**80-1]:
                r,s = x % base,x % anchor
                k = quotient(r,s,base,anchor)
                assert k == (x//base) % a
                # At a declared boundary for X, recover the representative in [lo,lo+p).
                inside = lo + (r+base*k-lo) % p
                assert lo <= inside < lo+p and (inside-x) % p == 0
                assert (inside==x) == (lo<=x<lo+p)
                assert ((x+p)%base,(x+p)%anchor)==(r,s)
                if anchor in (base-1,base+1,2*base-1,2*base+1):
                    c = round_star_multiple(base,anchor)
                    eps = anchor-c*base
                    assert (-eps*c*(s-r)) % anchor == k
                tested += 1
        # A signed quotient window can be chosen independently of the shell.
        for left in [-a-3,-1,0,5]:
            for k in [left-1,left,left+a-1,left+a]:
                x=base*k+base-1
                kmod=quotient(x%base,x%anchor,base,anchor)
                assert (left+(kmod-left)%a == k) == (left<=k<left+a)
    for base, anchor, r, s in [(77,143,0,1),(M,4,0,1),(M,121,0,12)]:
        try: quotient(r,s,base,anchor)
        except ValueError: pass
        else: raise AssertionError('inconsistent overlap accepted')
    for b,a in [(6,8),(12,18),(30,31)]:
        domain=range(lcm(b,a))
        assert len({(x%b,x%a) for x in domain}) == lcm(b,a)
    print("F02/F03:",tested,"signed source-window checks; adjacent, scaled, overlapping and trivial quotient lanes")


def round_star_multiple(base,anchor):
    return (anchor+base//2)//base


@dataclass(frozen=True)
class Evidence:
    source: object
    op: str
    phase: int
    epoch: int


@dataclass(frozen=True,eq=False)
class Observation:
    event: Evidence
    before: int
    after: int


def read(event,observation):
    if observation is None or observation.event is not event:
        raise ValueError("foreign or missing issuance")
    return (7*(observation.after-observation.before)) % 11


def overlap():
    image = {(x%77,x%143) for x in range(1001)}
    assert image == {(r,s) for r in range(77) for s in range(143) if (r-s)%11==0}
    assert (0,1) not in image and len(image)==1001
    e = Evidence('A','identity',0,3)
    raw = (0,0)
    for foreign in [replace(e,source='B'),replace(e,op='shift by 1001'),
                    replace(e,phase=1),replace(e,epoch=4)]:
        assert ((1001%77,1001%143)==raw) and raw in image
        try: read(e,Observation(foreign,*raw))
        except ValueError: pass
        else: raise AssertionError('accepted foreign issuance')
    print('F04: 1,001 compatible pairs of 11,011; four equal-value foreign contexts refused by reference identity check')


def partitions(n,bound):
    if n==0:
        yield ()
    for j in range(min(n,bound),0,-1):
        for tail in partitions(n-j,j):
            yield (j,) + tail


def crank(p):
    ones=p.count(1)
    return (p[0] if p else 0) if ones==0 else sum(j>ones for j in p)-ones


def seventh(row,N):
    result=[0]*N
    for j in range(N):
        e=[j*j,(j+1)**2,j*(j+1)][row]
        if e>=N: break
        terms=[1]+[0]*(N-1-e)
        for step in range(j+1,j+1+j+(row!=0)):
            for d in range(step,len(terms)):
                terms[d]+=terms[d-step]
        for d,x in enumerate(terms): result[e+d]+=x
    return result


def characters():
    assert S8_PAYLOAD==881790 and (7*S8_PAYLOAD)%11==1
    ranks=[seventh(row,8) for row in range(3)]
    assert [a[6] for a in ranks]==[0,2,3]
    a=ranks[2]
    assert a==[1,1,2,1,2,2,3,2]
    bins=Counter(crank(p)%11 for p in partitions(6,6))
    residues=list(range(11))
    assert all(bins[r]==1 for r in residues)
    vals=[sum(pow(2,j*r,23)*bins[r] for r in residues)%23 for j in residues]
    assert vals==[11]+[0]*10
    paired=direct=reversed_all=swapped_one=0
    for n in range(8):
        for p in partitions(n,n):
            c=crank(p)
            event=Evidence(p,'signed crank increment',0,n)
            before=len(p)-5
            obs=Observation(event,before%11,(before+S8_PAYLOAD*c)%11)
            readout=read(event,obs)
            assert readout == c%11
            direct+=a[n]*3**n*pow(2,c%11,23)
            paired+=a[n]*3**n*pow(2,readout,23)
            reversed_all+=a[n]*3**n*pow(2,(-readout)%11,23)
            bad=(-readout)%11 if n==1 else readout
            swapped_one+=a[n]*3**n*pow(2,bad,23)
    assert paired%23==direct%23==15
    assert swapped_one%23 != direct%23
    # A single signed crank can change parity under reduction modulo 11.
    plus=(7,); minus=(3,1,1,1,1)
    assert [crank(plus),crank(minus)] == [7,-4]
    assert (7%11)==(-4%11) and (7%2)!=(-4%2)
    # Substitute a separately issued pair on the singleton at the same size.
    ev=Evidence((1,),'signed crank increment',1,1)
    other=replace(ev,source='foreign singleton observation')
    try: read(ev,Observation(other,7,7))
    except ValueError: pass
    else: raise AssertionError('foreign character sample')
    print('C03/C04: degree-six coefficient inputs 0,2,3; ten nontrivial character values zero; trivial factor 11 mod 23')
    print('C04: F2 paired = direct =',paired%23,'; singleton orientation reversed =',swapped_one%23,
          '; all signs reversed =',reversed_all%23,'; crank parity alias +7/-4')


def roots():
    # Vary every quadratic polynomial over F17. The three nodes are distinct eighth roots.
    nodes=[1,2,4]
    assert all(pow(x,8,17)==1 for x in nodes)
    obs=set(); smaller=set()
    for a,b,c in product(range(17),repeat=3):
        values=tuple((a+b*x+c*x*x)%17 for x in nodes)
        obs.add(values); smaller.add(values[:2])
    assert (len(obs),len(smaller))==(17**3,17**2)
    assert all((x*x-3*x+2)%17==0 for x in nodes[:2]) and (4*4-3*4+2)%17!=0
    print('R01:',len(obs),'distinct three-node signatures;',len(smaller),'two-node signatures for the same 4,913 polynomials')


def rational_phases():
    passed=failed=0
    for anchors in [(),(4,),(121,),(4,121),(4,4,121),(60061,),(77,143)]:
        p=lcm(M,*anchors)
        rr=lcm(1,*(a//gcd(M,a) for a in anchors))
        assert p==M*rr
        for a,b in [(1,34),(2,34),(3,84),(6,84),(11,121),(1,484),(1,16),(0,91),(-3,25)]:
            order=b//gcd(a,b)
            for x in [-p-1,-1,0,p+1]:
                assert all(x%m==(x+p)%m for m in (M,*anchors))
                same=(Fraction(a*x,b)%1 == Fraction(a*(x+p),b)%1)
                assert same==(p%order==0)
            if p%order: failed+=1
            else: passed+=1
    print('R02:',passed,'covered rational-phase cases;',failed,'explicit alias cases')


def pentagon():
    cap=512
    p=[1]+[0]*cap
    for j in range(1,cap+1):
        for n in range(j,cap+1): p[n]+=p[n-j]
    for n in range(cap+1):
        total=int(n==0)
        for k in range(1,isqrt(2*n)+1):
            for j in [k*(3*k-1)//2,k*(3*k+1)//2]:
                if j<=n: total+=(1 if k%2 else -1)*p[n-j]
        assert p[n]==total
    assert p[:6]==[1,1,2,3,5,7]
    print('P01: 513 exact coefficients vs independent multiplicity DP; p(512) =',p[-1])


if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions must be on')
    winding_windows(); overlap(); characters(); roots(); rational_phases(); pentagon()
