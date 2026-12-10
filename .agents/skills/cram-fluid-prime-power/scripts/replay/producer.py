"""Shared and factored denominator producers for one terminal pressure contrast."""

from dataclasses import dataclass
from functools import lru_cache
from math import isqrt

from supplied.cram_native_f import hstep


@lru_cache(maxsize=4096)
def power(p, e):
    return p**e


def val(x, p, cap):
    if x == 0:
        return cap
    k = 0
    while x % p == 0:
        x //= p
        k += 1
    return k


def triple(pair, mod):
    x, y = pair
    return (x % mod, y % mod, (-x-y) % mod)


class Guard(Exception):
    pass


@dataclass
class Work:
    variable_products: int = 0
    product_digit_pairs: int = 0
    quotient_digits: int = 0
    trial_subtractions: int = 0

    def products(self, count, width):
        self.variable_products += count
        self.product_digit_pairs += count*width**2

    def __add__(self, other):
        return Work(self.variable_products + other.variable_products,
                    self.product_digit_pairs + other.product_digit_pairs,
                    self.quotient_digits + other.quotient_digits,
                    self.trial_subtractions + other.trial_subtractions)


@dataclass
class Split:
    d: tuple                  # Two independent density numerators
    j: tuple                  # Two independent momentum numerators
    a: int                    # The actual denominator is p**a times unit
    unit: int
    nw: int                   # Absolute precision of the four numerators
    uw: int                   # Precision of the denominator unit

    def densities(self, p):
        width = min(self.nw, self.a+self.uw+val(10_000,p,self.nw))
        m = power(p,width)
        # Form the shifted denominator only inside the requested residue window.
        shift = 0 if self.a >= width else power(p,self.a)
        background = 10_000*shift*self.unit % m
        R = [(background+di) % m for di in triple(self.d,m)]
        if 0 in R:
            raise Guard("density unit unresolved")
        return width, R, [val(x,p,width) for x in R]

    def advance(self, p, work):
        width, R, r = self.densities(p)
        m = power(p,width)
        d, j = triple(self.d,m), triple(self.j,m)
        parts = [R[i-1]*R[(i+1)%3] % m for i in range(3)]
        P = parts[0]*R[0] % m
        q = [((d[i]-3*j[i])*P + 3*(j[i]*j[i] % m)*parts[i]) % m for i in range(3)]
        dn = [(6*P*(d[i]+j[i-1]-j[i])+q[i-1]+q[i+1]-2*q[i]) % m for i in range(2)]
        jn = [(6*P*j[i-1]+q[i-1]-q[i+1]) % m for i in range(2)]
        work.products(17,width)
        c = val(6,p,3)
        den_order = self.a+c+sum(r)
        shift = min(den_order, *(val(x,p,width) for x in dn+jn))
        if shift >= width:
            raise Guard("common shift exhausts numerator window")
        uw = min(self.uw, width-max(r))
        umod = power(p,uw)
        unit = (6//power(p,c))*self.unit % umod
        for ri, vi in zip(R,r):
            unit = unit*((ri//power(p,vi)) % umod) % umod
        work.products(3,uw)
        assert unit % p
        scale = power(p,shift)
        return Split(tuple(x//scale for x in dn), tuple(x//scale for x in jn),
                     den_order-shift, unit, width-shift, uw)


def strict_fields(d, j, D_visible, t):
    if not D_visible:
        raise Guard("denominator unit unresolved")
    for i, x in enumerate((*d,*j)):
        # charts.py certifies nonvanishing for every other (t,i) on the named pulse.
        if x == 0 and (t,i) != (1,2):
            raise Guard(f"field {i} unresolved")


def quotient(n, unit, p, digits, work):
    """Read a unit quotient one base-p digit at a time by compatible subtraction."""
    assert unit % p and digits > 0
    result, place = 0, 1
    for _ in range(digits):
        c = 0
        while n % p:
            n -= unit
            c += 1
        assert c < p
        work.trial_subtractions += c
        work.quotient_digits += 1
        result += c*place
        place *= p
        n //= p
    return result


def contrast(state, p, digits, work, pair=(0,2)):
    """Read p**(a+beta)*(g_left-g_right) with g_i=J_i**2/(2*rho_i)."""
    rw, R, r = state.densities(p)
    j = triple(state.j,power(p,state.nw))
    s = [val(x,p,state.nw) for x in j]
    beta = max(0, *(ri-2*si for ri,si in zip(r,s)))
    total = 0
    for i, sign in ((pair[0],1),(pair[1],-1)):
        order = beta+2*s[i]-r[i]
        need = digits-order
        if need <= 0:
            continue
        if min(state.nw-s[i], rw-r[i], state.uw) < need:
            raise Guard("pressure contrast unit unresolved")
        m = power(p,need)
        ju = j[i]//power(p,s[i]) % m
        ru = R[i]//power(p,r[i]) % m
        num, den = ju*ju % m, (2*(state.unit % m)*ru) % m
        work.products(2,need)
        total += sign*power(p,order)*quotient(num,den,p,need,work)
    return state.a, beta, total % power(p,digits)


@dataclass
class Result:
    ok: bool
    step: int
    detail: object
    work: Work


def execute(kind, p, T, e, *, strict=False, seed=(1,-1), digits=5, pair=(0,2)):
    """Advance at a prime p. The pressure read uses an odd prime and a unit factor 2."""
    if p < 2 or any(p % q == 0 for q in range(2,isqrt(p)+1)) or (not strict and p == 2):
        raise ValueError("strict reads require a prime and pressure reads require an odd prime")
    if strict and seed != (1,-1):
        raise ValueError("the exact-zero certificate covers the named pulse")
    if kind not in ("shared","split") or not (T >= 1 and e >= 1 and digits >= 1):
        raise ValueError("invalid producer, horizon, or width")
    m = power(p,e)
    d, j, D = triple(seed,m), (0,0,0), 1
    state = Split(tuple(d[:2]),(0,0),0,1,e,e)
    work = Work()
    for t in range(1,T+1):
        try:
            if kind == "split":
                state = state.advance(p,work)
                if strict:
                    mod = power(p,state.nw)
                    strict_fields(triple(state.d,mod),triple(state.j,mod),True,t)
            else:
                d,j,D = hstep(d,j,D,m)
                work.products(20,e)
                k = min(val(x,p,e) for x in (*d,*j,D))
                if k >= e:
                    raise Guard("common shift exhausts shared window")
                f = power(p,k)
                d,j,D = tuple(v//f for v in d),tuple(v//f for v in j),D//f
                e -= k
                m //= f
                if strict:
                    strict_fields(d,j,D != 0,t)
                if t == T and not strict:
                    if not D:
                        raise Guard("denominator unit unresolved")
                    a = val(D,p,e)
                    state = Split(d[:2],j[:2],a,D//power(p,a),e,e-a)
            if t == T:
                out = "all fields readable" if strict else contrast(state,p,digits,work,pair)
                return Result(True,t,out,work)
        except Guard as problem:
            return Result(False,t,str(problem),work)


def budget(kind, p, T, strict):
    # First charge all work of a genuinely cold geometrically widening run.
    e, low, cold = 8, 0, Work()
    attempts = []
    while True:
        run = execute(kind,p,T,e,strict=strict)
        cold = cold+run.work
        attempts.append([e,run.ok,run.step])
        if run.ok:
            break
        low, e = e, 2*e
    high = e
    while high-low > 1:
        middle = (low+high)//2
        if execute(kind,p,T,middle,strict=strict).ok:
            high = middle
        else:
            low = middle
    at = execute(kind,p,T,high,strict=strict)
    below = execute(kind,p,T,high-1,strict=strict)
    assert at.ok and not below.ok and at.detail == run.detail
    return {"minimum":high, "one_short_at":below.step, "one_short_reason":below.detail,
            "output":at.detail, "work_at_minimum":vars(at.work),
            "cold_attempts":attempts, "cold_work":vars(cold)}
