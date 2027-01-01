"""CRAM research continuity. Python 3.10+, exact arithmetic. See README.md."""
import hashlib
import json
from fractions import Fraction
from itertools import combinations
from math import comb, factorial, gcd, lcm
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent
source = (HERE.parents[2] / "AGENTS.md").read_bytes()
PIN = "8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea"
if hashlib.sha256(source).hexdigest() != PIN:
    raise RuntimeError("Review the changed reference contract before replay.")
if not __debug__:
    raise RuntimeError("Assertions required.")
ref = ModuleType("contract")
exec(compile(source, "AGENTS.md", "exec"), ref.__dict__)
M, S6 = ref.M, ref.S6
DIVISORS = (1, 2, 3, 7, 11, 13, 36, 260)
TARGETS = (2, 7, 11, 13, 22, 37)
NORMAL = (7, 8, 9, 72, 73)
shells = (364, 584, 819)
views = {260, 365, 584, 819, 242, 1331, 169, 23, 36, 37, 1332,
         *(260*q for q in NORMAL), *(p+1 for p in shells), *shells,
         *(d*q for d in DIVISORS for q in TARGETS)}
cfg = ref.Config(sorted(views))
# Every live reading below uses the same configuration and pinned preflight.
out = {"contract_sha256": PIN, "sisters": sorted(views), "controls": ref.run_controls(cfg)}
assert all(out["controls"].values())


def floor_read(st, d, q):
    if d <= 0 or q <= 0:
        raise ValueError("positive divisor and target required")
    st.admit()
    return st.transduce(d*q) // d


def closure(st, p, t=260):
    st.admit()
    s, f = gcd(p, t), gcd(p+1, t)
    if s*f != t or st.transduce(t) != 0:
        raise ValueError("full lock and zero offset required")
    return ((-st.transduce(p+1) // f) % ((p+1)//f),
            (-st.transduce(p) // s) % (p//s))


def refused(f, error):
    try:
        f()
    except error:
        return True
    raise AssertionError("expected refusal")


def signed():
    # Independent written sources at I/O. Full integers only in the comparison oracle.
    cases = list(range(-521, 522))
    cases.extend(sign * ((1 << n) + k) for sign in (-1, 1)
                 for n in (30, 63, 127, 511, 1024) for k in (-1, 0, 1))
    for i, x in enumerate(cases):
        st = ref.State.ingest(cfg, x, "signed", i)
        for d in DIVISORS:
            for q in TARGETS:
                assert floor_read(st, d, q) == (x//d) % q
        assert (st.transduce(22) - st.transduce(1365)) % 22 == (x//1365) % 22
        for j, step in enumerate((0, -1, 1, M+11, -M-11, 9360, -9360)):
            y = st.step_add(step, (i, j))
            assert y.boundary_X() == x+step
            assert y.step_add(-step, (i, j, "inverse")).boundary_X() == x
    st = ref.State.ingest(cfg, 0, "boundary", 0)
    assert refused(lambda: floor_read(st, 0, 13), ValueError)
    assert refused(lambda: floor_read(st, 7, 0), ValueError)
    assert refused(lambda: st.transduce(89), ref.ContractViolation)
    # Disambiguate equality in a fixed ring from equality of signed sources.
    assert st.g.val == ref.State.ingest(cfg, M, "boundary", 1).g.val
    assert st.transduce(37) != ref.State.ingest(cfg, M, "boundary", 1).transduce(37)
    out["signed"] = dict(sources=len(cases), floor_reads=len(cases)*len(DIVISORS)*len(TARGETS),
                         additive_round_trips=7*len(cases), phase_lock_22=len(cases), refusals=3)


def closures():
    table = {}
    for p in shells:
        a, b = p//gcd(260,p), (p+1)//gcd(260,p+1)
        c, d = lcm(260,p), lcm(260,p+1)
        seen = set()
        for n in range(b):
            for j in range(a):
                st = ref.State.ingest(cfg, n*c-j*d, "closures", (p,n,j))
                assert closure(st, p) == (n,j)
                seen.add((st.transduce(p), st.transduce(p+1)))
        assert len(seen) == a*b
        table[p] = [c, d, len(seen)]
    assert refused(lambda: closure(ref.State.ingest(cfg, 1, "test", 0), 584), ValueError)
    assert refused(lambda: closure(ref.State.ingest(cfg, 0, "test", 1), 116), ValueError)
    out["dual_closures"] = table
    full = partial = 0
    for p in range(2, 701):
        for t in range(2, 201):
            h = t // (gcd(p,t)*gcd(p+1,t))
            c, d = lcm(t,p), lcm(t,p+1)
            assert c*d == t*lcm(c,d) == t*h*p*(p+1)
            assert gcd(c,d) == t
            if h == 1:
                full += 1
            else:
                partial += 1
    out["closure_control"] = dict(full=full, partial=partial)


def hidden():
    # No counter is passed to a read routine. Loop indices label events and oracle checks.
    A, B = 16380, 9565920
    assert B == 260*lcm(*NORMAL)
    assert A % M == B % M and A % 1331 != B % 1331
    st = origin = ref.State.ingest(cfg, -119, "cycle-II", "initial")
    count = [set(), set(), set()]
    for j in range(121):
        for bucket, q in zip(count, (M,121,1331)):
            bucket.add(st.transduce(q))
        st = st.step_add(B, ("forward",j)).step_add(-A, ("difference",j))
    assert [len(v) for v in count] == [1,11,121]
    for j in range(121):
        st = st.step_add(A, ("backward",j)).step_add(-B, ("reverse",j))
    assert st.boundary_X() == origin.boundary_X()
    # Two independent shifts on the same fixed visible signature.
    H = lcm(M, B, 1332, 37, 23)
    u, v = 13*H, 121*H
    def visible(s):
        return tuple(s.transduce(q) for q in (M, 23, 36, 37, 1332)) + tuple(
            floor_read(s, 260, q) for q in NORMAL)
    signature = visible(origin)
    U = pow(u//11, -1, 121)
    V = pow(v//13, -1, 13)
    def observe(s):
        s.admit()
        x = (s.transduce(1331) - origin.transduce(1331)) % 1331
        y = (s.transduce(169) - origin.transduce(169)) % 169
        if x%11 or y%13:
            raise ValueError("outside calibration class")
        return (x//11*U % 121, y//13*V % 13)
    pairs=set()
    for j in range(13):
        for i in range(121):
            assert visible(st) == signature
            pair = observe(st)
            assert pair == (i,j)
            pairs.add(pair)
            st = st.step_add(u, (j,i,"u"))
        st = st.step_add(v, (j,"v"))
    assert len(pairs) == 1573 and observe(st) == (0,0)
    for j in range(13):
        st = st.step_add(-v, (j,"-v"))
        for i in range(121):
            st = st.step_add(-u, (j,i,"-u"))
    assert st.boundary_X() == origin.boundary_X()
    out["hidden"] = dict(A=A, B=B, distinct=[len(v) for v in count], H=H,
                         phase_pairs=len(pairs), reverse_boundary=st.boundary_X())


def arithmetic_oracles():
    h = 9360
    assert h == next(x for x in range(lcm(36,260),h+1,lcm(36,260)) if (x+1)%37==0)
    assert [h%p for p in S6] == [0,0,0,1,10,0]
    assert h*h%M == 12090 and h**3%M == h
    tripotents = sum(x**3%M == x for x in range(M))
    assert tripotents == 486
    for x in range(M):
        assert (h*h*x-x)%77 == 0 and (h*h*x)%390 == 0
    out["seam"] = dict(h=h, projector=h*h%M, tripotents=tripotents, checked=M)
    counts = {"unit":0, "nonunit":0, "zero":0}
    for a in range(M):
        d = gcd(a,M)
        counts["zero" if a==0 else "unit" if d==1 else "nonunit"] += 1
        if d == 1:
            assert a*pow(a, -1, M)%M == 1
        else:
            assert (a*(M//d))%M==0 and 0<M//d<M
    assert counts == {"unit":5760, "nonunit":24269, "zero":1}
    out["multipliers"] = counts
    roots = {q:[i for i in range(q) if (6*i*(i-1)+1)%q==0]
             for q in (11,121,1331,14641,13,169,2197)}
    assert roots[169] == [67,103] and roots[1331] == [126,1206]
    assert all(len(r)==2 for r in roots.values())
    assert 36*37-1 == 11**3 and 3*36**2-1 == 23*13**2
    assert 73**2-4*11**3 == 5
    assert sum((Fraction(1,p) for p in S6 if p!=11), Fraction(-691,2730)) == 1
    out["star_roots"] = roots


def beats():
    H = out["hidden"]["H"]
    st = ref.State.ingest(cfg, -119, "beat", "initial")
    def read(y):
        a = {p:floor_read(y, p, 121) for p in S6}
        return {(p,q):(a[p]-a[q])%121 for p,q in combinations(S6,2)}
    start = read(st)
    delta = {(p,q):(H//p - H//q)%121 for p,q in start}
    seen = {key:set() for key in start}
    for i in range(121):
        for key, x in read(st).items():
            assert (x-start[key])%121 == i*delta[key]%121
            seen[key].add(x)
        st = st.step_add(H, ("next",i))
    assert read(st) == start
    for i in range(121):
        st = st.step_add(-H, ("previous",i))
    assert st.boundary_X() == -119
    for key in seen:
        assert len(seen[key]) == (121 if 11 in key else 1 if key==(2,13) else 11)
    out["beats_increment_and_period"] = {
        f"{p},{q}":[delta[p,q],len(seen[p,q])] for p,q in start
    }


def extra_oracles():
    # Enumerate the actual permutation cycles first, then compare to lane orders.
    from collections import Counter
    orders = {3:1, 5:2, 7:3, 11:5, 13:6}
    histogram = Counter()
    six = []
    visited = set()
    for x in range(M//2):
        if x in visited:
            continue
        y, cycle = x, []
        while y not in visited:
            cycle.append(y)
            visited.add(y)
            y = 4*y % (M//2)
        assert y == x
        for z in cycle:
            assert len(cycle)==lcm(*(a for p,a in orders.items() if z%p))
        histogram[len(cycle)] += len(cycle)
        if len(cycle)==6:
            six.extend(cycle)
    assert len(six)==1332 and histogram[30]==13320
    images = [len({(x//d)%1332 for x in six}) for d in (1,11)]
    assert images==[1300,1300]
    out["times_four"] = dict(counts={str(k):v for k,v in histogram.items()},
                             period_six_image_sizes=images)
    shifts = 0
    for p in (36,364,584,819):
        for g in range(p):
            x=g-3*p
            for d in (-p-1,-1,0,1,p+1):
                y=x-d*(p+1)
                assert y//p-x//p == -d+(g-d)//p
                assert (y-x)%(p+1)==0 and (y-x+2*d)%(p-1)==0
                shifts+=1
    out["signed_shadow_shifts"] = shifts
    stored = 8071275789473682240000
    literal = 13*144000*sum(20**j for j in range(13))
    assert literal-stored == 1872000
    assert (stored%169,literal%169)==(0,156)
    out["page_52_candidates"] = [str(stored),str(literal)]


def factorial_oracle():
    # Independent Stirling recurrence and finite differences. Exact nonunit scaling.
    checks=0
    row=[1]
    for n in range(1,36):
        row=[0]+[row[k-1]+(k*row[k] if k<len(row) else 0) for k in range(1,n+1)]
        for k in range(1,min(16,n)+1):
            for p in S6:
                unit, scale = factorial(k), 1
                while unit%p==0:
                    unit//=p
                    scale*=p
                for e in (1,2):
                    target=p**e
                    mod=target*scale
                    fd=sum((-1)**(k-j)*comb(k,j)*pow(j,n,mod) for j in range(k+1))%mod
                    assert fd%scale==0
                    assert (fd//scale*pow(unit,-1,target))%target==row[k]%target
                    checks+=1
    out["factorial_oracle_checks"] = checks


if __name__ == "__main__":
    signed()
    closures()
    hidden()
    beats()
    arithmetic_oracles()
    extra_oracles()
    factorial_oracle()
    print(json.dumps(out, indent=2, sort_keys=True))
