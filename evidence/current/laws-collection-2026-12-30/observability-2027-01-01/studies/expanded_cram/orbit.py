"""Constructive transport between the period-six sector and 36|37.
All operations on the live representation are residue operations and table lookups.
"""
from dataclasses import dataclass

def cycle(p, seed, length):
    c=tuple(seed*pow(4,k,p)%p for k in range(length))
    assert len(set(c))==length and 4*c[-1]%p==c[0]
    return c
C5=tuple(cycle(5, a,2) for a in (1,2))
C7=tuple(cycle(7, a,3) for a in (1,3))
C13=tuple(cycle(13,a,6) for a in (1,2))
# Verify chosen representatives cover the respective nonzero lanes.
for p,c in [(5,C5),(7,C7),(13,C13)]:
    assert sorted(x for row in c for x in row)==list(range(1,p))
D5={v:(c,k) for c,row in enumerate(C5) for k,v in enumerate(row)}
D7={v:(c,k) for c,row in enumerate(C7) for k,v in enumerate(row)}
D13={v:(c,k) for c,row in enumerate(C13) for k,v in enumerate(row)}
RANK={a*7+b:(a,b) for a in range(5) for b in range(7)}
DEC36={r:(r%6, (r-r%6)//6) for r in range(36)} # static table
ORDER=(3,5,7,11,13)
def lanes(x):
    return tuple(x%p for p in ORDER)
@dataclass(frozen=True)
class Orbit:
    r:int  # coordinate mod 36
    s:int  # coordinate mod 37
    rank11:int=0
    def __post_init__(self):
        if not all(type(a) is int and 0<=a<p for a,p in zip((self.r,self.s,self.rank11),(36,37,11))):
            raise ValueError('coordinate outside ring')
    @property
    def label(self):
        return (*DEC36[self.r],self.s,self.rank11)
    def step(self):
        return Orbit((self.r+6)%36,self.s,4*self.rank11%11)
    def inverse_step(self):
        return Orbit((self.r-6)%36,self.s,3*self.rank11%11) # 4*3=1 mod 11
    def winding(self):
        return (self.r-self.s)%37
    def transported_add(self,b):
        """Addition transported from 36|37|11. Distinct from original lane addition."""
        e,k=DEC36[self.r];f,l=DEC36[b.r]
        carry=int(e+f>=6)
        return Orbit((e+f)%6+6*((k+l+carry)%6),(self.s+b.s)%37,(self.rank11+b.rank11)%11)
    def transported_negate(self):
        return Orbit(-self.r%36,-self.s%37,-self.rank11%11)
    def product_group_add(self,b):
        """Untwisted comparison: direct product of orbit labels and phase."""
        e,k=DEC36[self.r];f,l=DEC36[b.r]
        return Orbit((e+f)%6+6*((k+l)%6),(self.s+b.s)%37,(self.rank11+b.rank11)%11)

def encode(v):
    if not isinstance(v,(tuple,list)) or len(v)!=5 or not all(type(x) is int and 0<=x<p for x,p in zip(v,ORDER)):
        raise ValueError('invalid lane')
    a,b,c,h,d=v
    if d:
        sheet,k=D13[d]
        # normalize the other lanes by the inverse phase; 4^6=1 on 5 and 7.
        j=(b*pow(4,(-k)%6,5)%5)*7+c*pow(4,(-k)%6,7)%7
    elif b and c:
        sheet,k2=D5[b];t,k3=D7[c]
        k=(3*k2+4*k3)%6
        j=35+t
    else:
        raise ValueError('outside the period-six/period-thirty sector')
    # e carries the 3 lane and the two orbit sheets.
    e=(4*a+3*sheet)%6
    return Orbit(e+6*k,j,h)
def decode(o):
    e,k=DEC36[o.r]
    a=e%3;sheet=e%2
    if o.s<35:
        b,c=RANK[o.s]
        return a,b*pow(4,k,5)%5,c*pow(4,k,7)%7,o.rank11,C13[sheet][k]
    return a,C5[sheet][k%2],C7[o.s-35][k%3],o.rank11,0
