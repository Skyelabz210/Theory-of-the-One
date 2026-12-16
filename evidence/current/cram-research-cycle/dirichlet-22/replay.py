"""Exact, independent checks for the odd character, induced Euler factor and Gauss sums."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import gcd, prod

PRIMARY = (2, 3, 5, 7, 11, 13)
M = prod(PRIMARY)
SQUARES = {i*i % 11 for i in range(1,11)}
PHI11 = [1]*11
PHI22 = [(-1)**k for k in range(11)]


def chi(n):
    if n % 11 == 0:
        return 0
    return 1 if n % 11 in SQUARES else -1


def induced(n):
    return chi(n) if gcd(n,22)==1 else 0


def verify_character():
    assert SQUARES == {1,3,4,5,9}
    for r in range(11):
        assert chi(r)%11 == pow(r,5,11)
    for q, char in [(11,chi),(22,induced)]:
        for a,b in product(range(q),repeat=2):
            assert char(a*b)==char(a)*char(b)
        assert all(char(-a)==-char(a) for a in range(q))
        assert [d for d in range(1,q+1) if all(char(a)==char(a+d) for a in range(q))] == [q]
    assert induced(1)!=induced(13) and 1%2==13%2
    print('Character tables: 121 and 484 products; least value periods 11 and 22; primitive conductor 11.')


@dataclass(frozen=True)
class Lane:
    event: object
    modulus: int
    residue: int


def acquire(x):
    if type(x) is not int:
        raise ValueError('signed source must be an integer')
    event = object()
    return event, tuple(Lane(event,b,x%b) for b in PRIMARY)


def primary_read(event, lanes):
    if len(lanes)!=6 or any(type(r.modulus) is not int for r in lanes) or tuple(r.modulus for r in lanes)!=PRIMARY:
        raise ValueError('primary layout incomplete')
    if any(r.event is not event for r in lanes):
        raise ValueError('different source event')
    if any(type(r.residue) is not int or not 0 <= r.residue < r.modulus for r in lanes):
        raise ValueError('noncanonical residue')
    p,u=lanes[0].residue,lanes[4].residue
    return (u+11*((p-u)%2))%22


def require_refusal(action):
    try:
        action()
    except ValueError:
        return
    raise AssertionError('expected refusal')


def route_controls():
    signed=range(-M//2, M//2)
    for x in signed:
        ev, lanes=acquire(x)
        r=primary_read(ev,lanes)
        assert r==x%22==(x%M)%22 and (chi(r),induced(r))==(chi(x),induced(x))
    for x in (-10**100-11, -M-1, M, 10**100+11):
        ev, lanes=acquire(x)
        assert primary_read(ev,lanes)==x%22
    for a,b,p in [(1,15016,2),(5,2735,11)]:
        _,u=acquire(a)
        _,v=acquire(b)
        assert [i.modulus for i,j in zip(u,v) if i.residue!=j.residue]==[p]
        assert induced(a)!=induced(b)
    ev,lanes=acquire(1)
    _,same=acquire(M+1)
    require_refusal(lambda: primary_read(ev,lanes[:4]+(same[4],)+lanes[5:]))
    require_refusal(lambda: primary_read(ev,lanes[1:]))
    for bad in (Fraction(1, 2), Fraction(1), True):
        require_refusal(lambda: acquire(bad))
    for bad_lane in (Lane(ev, 2, Fraction(1, 2)), Lane(ev, 2, True), Lane(ev, Fraction(2), 1)):
        require_refusal(lambda: primary_read(ev, (bad_lane,) + lanes[1:]))
    assert {primary_read(*acquire(x)) for x in signed}==set(range(22))
    print('Fifth operator: 30,030 signed full-primary addresses + four boundary/large controls; all 22 images.')
    print('Six non-integer source, residue and modulus fixtures refused.')
    print('Restricted collisions: remove parity, 1/15016; remove 11, 5/2735. Foreign equal-value event and missing lane refused.')


def values():
    def moments(q,w):
        return tuple(sum(a**j*w(a) for a in range(1,q+1)) for j in range(3))
    def b1(q,w):
        return -sum(w(a)*(Fraction(a,q)-Fraction(1,2)) for a in range(1,q+1))
    assert moments(11,chi)==(0,-11,-121)
    assert moments(22,induced)==(0,-44,-968)
    assert chi(2)==-1
    assert all(induced(n)==chi(n)-(chi(2)*chi(n//2) if n%2==0 else 0) for n in range(-88,89))
    assert (b1(11,chi),b1(22,induced))==(1,2)
    assert b1(22,induced)==(1-chi(2))*b1(11,chi)
    print('Moments S0,S1,S2: (0,-11,-121); (0,-44,-968). Bernoulli evaluations 1 and 2; Euler factor at zero 2.')


def remainder(values, modulus):
    """Descending monic division on ordinary integer polynomials, low degree first."""
    coeff=list(values)
    degree=len(modulus)-1
    assert modulus[-1]==1
    for i in range(len(coeff)-1,degree-1,-1):
        c=coeff[i]
        for j,coef in enumerate(modulus):
            coeff[i-degree+j]-=c*coef
    coeff.extend([0]*degree)
    return tuple(coeff[:degree])


def times(a,b,modulus):
    raw=[0]*(len(a)+len(b)-1)
    for i,ai in enumerate(a):
        for j,bj in enumerate(b):
            raw[i+j]+=ai*bj
    return remainder(raw,modulus)


def fourier(w,q,k,modulus):
    v=[0]*q
    for a in range(q):
        v[k*a%q]+=w(a)
    return remainder(v,modulus)


def gauss_sums():
    one=tuple([1]+[0]*9)
    tau=fourier(chi,11,1,PHI11)
    minus11=tuple(-11*c for c in one)
    assert times(tau,tau,PHI11)==minus11
    # Lift an eleventh root to t² in the order-22 polynomial basis.
    def at_t_square(v):
        z=[0]*(2*len(v)-1)
        z[::2]=v
        return remainder(z,PHI22)
    lifted=at_t_square(tau)
    imprimitive=fourier(induced,22,1,PHI22)
    assert imprimitive==lifted
    assert times(imprimitive,imprimitive,PHI22)==minus11
    for k in range(11):
        assert fourier(chi,11,k,PHI11)==tuple(chi(k)*v for v in tau)
    for k in range(22):
        base=chi(k)*(-1 if k%2==0 else 1)
        assert fourier(induced,22,k,PHI22)==tuple(base*c for c in imprimitive)
    assert fourier(induced,22,2,PHI22)==lifted and induced(2)==0 and lifted!=tuple(0 for _ in one)
    assert fourier(induced,22,-1,PHI22)==tuple(-v for v in imprimitive)
    # Independent cyclic convolution before imposing Φ11 gives -10 at zero and 1 elsewhere.
    assert [sum(chi(a)*chi(s-a) for a in range(11)) for s in range(11)]==[-10]+[1]*10
    print('Gauss sums: primitive and induced squares = -11; all 11+22 additive frequencies checked.')
    print('Phi11 basis for tau11:',tau)
    print('Phi22 basis for tau22 and embedded tau11:',imprimitive)
    print('Imprimitive frequency two survives with psi(2)=0; reversing the root conjugates the sign.')


def phase_calibration():
    # Compute the generator orbit by companion recurrence in the power basis.
    # This path is independent of the transform's polynomial division.
    for q, modulus in [(11, PHI11), (22, PHI22)]:
        one = (1,) + (0,) * (len(modulus) - 2)
        powers = []
        value = one
        for _ in range(q):
            powers.append(value)
            shifted = (0,) + value[:-1]
            value = tuple(c - value[-1] * m for c, m in zip(shifted, modulus[:-1]))
        assert value == one and len(set(powers)) == q
        for a in range(q):
            for k in range(q):
                assert fourier(lambda n: int(n == a), q, k, modulus) == powers[(a*k) % q]
    print('Positive generator calibrated on 605 impulse/frequency pairs in the two cyclotomic rings.')


def routed_outputs():
    # Acquire signed representatives in a separate event for each position.
    # Consume only the ordered lane data. The independent oracle below uses actual squares.
    prim, ind = {}, {}
    for a in range(22):
        ev, lanes = acquire(a - 22)
        r = primary_read(ev,lanes)
        fifth_power = pow(r,5,11)
        value = {0:0, 1:1, 10:-1}[fifth_power]
        prim[a] = value
        ind[a] = value if r%2 else 0
    f = lambda a: prim[a%22]
    g = lambda a: ind[a%22]
    for q, source, reference in [(11,f,chi),(22,g,induced)]:
        assert all(source(n)==reference(n) for n in range(-44,45))
        sums=[sum(a**j*source(a) for a in range(1,q+1)) for j in range(3)]
        assert sums==([0,-11,-121] if q==11 else [0,-44,-968])
        modulus=PHI11 if q==11 else PHI22
        for k in range(q):
            assert fourier(source,q,k,modulus)==fourier(reference,q,k,modulus)
    print('Signed primary events supply both moment triples and all 33 exact additive packets; direct square-lattice referee agrees.')


def shadow():
    weights=lambda m: (m if m%6==1 else -m if m%6==5 else 0)
    degree={m*m%11 for m in range(66) if weights(m)}
    excluded=set(range(11))-{(-d)%11 for d in degree}
    assert degree=={0,1,3,4,5,9} and excluded==SQUARES
    assert chi(1)==chi(23)==induced(1)==induced(23)==1
    assert (weights(1),weights(23),weights(11))==(1,-23,-11) and chi(11)==0
    print('Positive-degree support 0,1,3,4,5,9. The differential shadow of the projected completion vanishes on 1,3,4,5,9.')
    print('Same mod-22 reading and character for roots 1/23; actual unary weights +1/-23.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    verify_character()
    route_controls()
    values()
    gauss_sums()
    phase_calibration()
    routed_outputs()
    shadow()
