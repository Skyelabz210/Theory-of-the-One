"""General cycle law and bounded observations. Integer-only; not a primary-lane kernel."""
from math import gcd, lcm
from dataclasses import dataclass

@dataclass(frozen=True)
class Closure:
    P: int
    T: int
    def __post_init__(self):
        if type(self.P) is not int or type(self.T) is not int or self.P < 2 or self.T < 2:
            raise ValueError("expected P,T >= 2")
    @property
    def s(self): return gcd(self.P,self.T)
    @property
    def f(self): return gcd(self.P+1,self.T)
    @property
    def h(self): return self.T//(self.s*self.f)
    @property
    def seat(self): return lcm(self.T,self.P)
    @property
    def flank(self): return lcm(self.T,self.P+1)
    @property
    def period(self): return lcm(self.T,self.P,self.P+1)
    @property
    def locked(self): return self.h == 1
    def coordinates(self, seat, flank):
        """Return n mod B,j mod A from compatible same-event residues of X=0 mod T.
        Caller must enforce source/epoch binding via CRAM admission first.
        No reconstruction; exact divisions by known common factors.
        Refuse when full split lock is absent."""
        if not self.locked:
            raise ValueError("missing split factor")
        if not (0 <= seat < self.P and 0 <= flank < self.P+1 and seat%self.s == 0 and flank%self.f == 0):
            raise ValueError("incompatible residue observations")
        A,B=self.P//self.s,(self.P+1)//self.f
        return (-(flank//self.f))%B, (-(seat//self.s))%A
    def null_count(self): return self.T//self.f

def winding_classes(P, lower, seat, upper):
    if P<3 or not (0<=lower<P-1 and 0<=seat<P and 0<=upper<P+1):
        raise ValueError("invalid flank observations")
    kl,ku=(lower-seat)%(P-1),(seat-upper)%(P+1)
    if (kl-ku)%gcd(P-1,P+1):
        raise ValueError("inconsistent flank observations")
    return kl,ku

def winding_on_window(P,lower,seat,upper,lo,hi):
    """Single upper read followed by independent lower witness; refuse if
    window is wider than upper capacity. hi is exclusive. Not general CRT."""
    if not lo < hi or hi-lo>P+1:
        raise ValueError("window exceeds upper flank capacity")
    kl,ku=winding_classes(P,lower,seat,upper)
    k=lo+(ku-lo)%(P+1)
    if k>=hi or k%(P-1)!=kl:
        raise ValueError("window/witness mismatch")
    return k
