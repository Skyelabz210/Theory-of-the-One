from fractions import Fraction

M, A, Q = 30030, 17, 34
table = {1,2,4,8,9,13,15,16}

def chi(n):
    r = n % A
    return 0 if r == 0 else 1 if r in table else -1

def psi(n):
    return chi(n) if n % 2 else 0

def route(n):
    r, s = n % M, n % A
    k = 15 * (s - r) % A
    return (r + 8*k) % Q

assert table == {i*i % A for i in range(1,A)}
assert all(chi(x*y) == chi(x)*chi(y) for x in range(A) for y in range(A))
assert all(psi(x*y) == psi(x)*psi(y) for x in range(Q) for y in range(Q))
for n in range(-255255, 255255):
    r = route(n)
    assert r == n % Q
    assert (chi(r), psi(r)) == (chi(n), psi(n))
    assert psi(r) == chi(n) - (chi(n//2) if n%2 == 0 else 0)
assert (route(1), route(30031), chi(1), chi(30031)) == (1,9,1,1)
assert 1%17 == 18%17 and (psi(1),psi(18)) == (1,0)
for q,w,expected in [(17,chi,(0,-4)),(34,psi,(0,4)),
                      (17,lambda n:int(n%17 != 0),(0,Fraction(4,3))),
                      (34,lambda n:int(n%17 != 0 and n%2 != 0),(0,Fraction(-4,3)))]:
    a,b,c = (sum(n**j*w(n) for n in range(1,q+1)) for j in range(3))
    vals = (Fraction(a,2)-Fraction(b,q),-Fraction(c,2*q)+Fraction(b,2)-Fraction(q*a,12))
    assert vals == expected
    print(q,(a,b,c),tuple(str(v) for v in vals))
print("510510 signed inputs: route, both weights, and even-deletion identity agree")
