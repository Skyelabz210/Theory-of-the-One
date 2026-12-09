from itertools import product
def val(x,p):
    if x==0:return 10**6
    v=0
    while x%p==0:
        x//=p
        v+=1
    return v
def mu(p,a,b):
    return min(a,b)+(p==2 and a==b)
def exps(p,R,J,a,b):
    r=val(R,p)
    return (a+mu(p,val(R*R-3*J*J,p),r+a)-val(6,p)-2*r,
      b+mu(p,val(2*J-R,p),b)-val(2,p)-r,
      a+b+mu(p,val(2*J,p),b)-val(2,p)-2*r)
def num(R,J,u,v):
    def f(r,j): return r*r-3*j*r+3*j*j
    return f(R+u,J+v)*R-f(R,J)*(R+u)
n=0; tie=0; strict=0; first=None
for p,R,J,da,b in product((2,3,5,7,11,13,29),range(-12,13),range(-12,13),range(1,4),range(4)):
    if not R:continue
    r=val(R,p);a=r+da
    A,B,C=exps(p,R,J,a,b)
    target=min(A,B,C)
    if C==min(A,B):tie+=1
    if C<min(A,B):strict+=1;first=first or (p,R,J,a,b,A,B,C)
    physical=min(val(num(R,J,p**a*x,p**b*y),p)-val(6,p)-2*r for x,y in product(range(-2,3), repeat=2))
    axes=min(min(val(num(R,J,p**a*x,0),p),val(num(R,J,0,p**b*x),p))-val(6,p)-2*r for x in range(-2,3))
    assert axes==min(A,B)==physical, (p,R,J,a,b,A,B,C,axes,physical)
    assert physical==target, (p,R,J,a,b,A,B,C,physical)
    n+=1
print(n, tie, strict, first)

