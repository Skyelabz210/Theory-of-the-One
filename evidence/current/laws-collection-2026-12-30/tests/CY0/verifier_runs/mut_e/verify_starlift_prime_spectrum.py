#!/usr/bin/env python3
"""Reproduce the finite checks in StarLift: The Cylindrical Prime Spectrum.

Python 3.10+; standard library only. All primality decisions use a finite
Eratosthenes sieve or exact trial division. No network, floats or random tests.
Run: python3 verify_starlift_prime_spectrum.py > receipt.json
The reference-table claim about global Mordell completeness is not proved here.
"""
from collections import Counter
from math import gcd, isqrt
import json

M, A, P = 36, 37, 1332
BASIS = (2, 3, 5, 7, 11, 13)
LIMIT, KMAX, MMAX = 10_000_000, 100_000, 10**9

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def sieve(limit):
    result = bytearray(b'\1') * (limit + 1)
    result[:2] = b'\0\0'
    for p in range(2, isqrt(limit) + 1):
        if result[p]:
            result[p*p::p] = b'\0' * ((limit-p*p)//p + 1)
    return result

def order(a, m):
    if gcd(a, m) != 1:
        return None
    x = a % m
    n = 1
    while x != 1:
        x = x * a % m
        n += 1
    return n

def main():
    # 1. Adjacent-anchor extraction, winding reversal and CRT sign operations.
    require(M*A == P == 11**3 + 1, 'cubic closure')
    require(37 == 6**2 + 1 and 73 == 2*M+1, 'anchor identities')
    require(73**2 == 4*11**3 + 5, 'doubled-anchor Mordell relation')
    for x in range(P):
        k, r = divmod(x, M)
        s = x % A
        require((r-s) % A == k, 'StarLift')
        y_next = (x+1) % P
        require(y_next//M == (k+int(r==M-1)) % A, 'unit crossing')
        require(((y_next%M)-(y_next%A))%A == y_next//M, 'next StarLift')
        for multiplier, base_sign, anchor_sign in [(1,1,1),(73,1,-1),
                                                  (-73,-1,1),(11**3,-1,-1)]:
            y = (multiplier*x) % P
            require(y % M == (base_sign*r) % M, 'base sign')
            require(y % A == (anchor_sign*s) % A, 'anchor sign')
        y = (11**3*x) % P
        require(y//M == (-k-int(r != 0)) % A, 'negative winding correction')
        z = (73*x) % P
        require(z//M == (2*r-k) % A, 'anchor sign winding')

    # 2. Exhaustive bounded cubic search; c^3+1 = M(M+1).
    # c=10^6 is an inclusive upper bound at M<=10^9.
    cap = MMAX*(MMAX+1)
    cmax = 10**6
    require((cmax+1)**3+1 > cap, 'cubic search cap')
    solutions = []
    for c in range(1, cmax+1):
        d = 4*(c**3+1)+1
        root = isqrt(d)
        if root*root == d and root % 2 == 1:
            m = (root-1)//2
            if 1 <= m <= MMAX:
                require(m*(m+1)==c**3+1, 'cubic solution')
                solutions.append([m,m+1,c])
    require(solutions == [[1,2,1],[36,37,11]], 'cubic search result')
    points = [[x,sign*y] for x,y in [(-4,4),(1,9),(4,12),(44,292)]
              for sign in [-1,1]]
    require(all(y*y == x*x*x+80 for x,y in points), 'point substitution')
    # This is substitution, not proof of completeness of integral-point list.

    # 3. Multiplicative orbit tests.
    logs = {pow(2,r,A):r for r in range(M)}
    require(len(logs)==M, 'primitive root')
    require([pow(2,e,A) for e in (0,9,18,27)]==[1,31,36,6], 'quadrature')
    spectrum = []
    for p in BASIS:
        n, joint = order(p,A), order(p,P)
        spectrum.append(dict(prime=p, log2=logs[p], anchor_order=n,
                             quadratic_sign=1 if pow(p,18,A)==1 else -1,
                             joint_order=joint,
                             joint_half_turn=(pow(p,joint//2,P)
                                              if joint and joint%2==0 else None)))
    require([x['anchor_order'] for x in spectrum] == [36,18,36,9,6,36],
            'anchor order')
    require([x['joint_order'] for x in spectrum] == [None,None,36,18,6,36],
            'joint order')
    require(5**18%P==13**18%P==73 and 7**9%P==667, 'half turns')
    require(7*11%A==3 and pow(3,4,A)==7 and 4*5*13%A==1, 'basis identities')

    # 4. Exact ordinary-prime control and twin winding occupancy.
    prime = sieve(LIMIT)
    cell = Counter()
    signs = Counter()
    twins = Counter()
    qset = {k*k%A for k in range(1,A)}
    for p in range(41,LIMIT+1):
        if prime[p]:
            k,r = divmod(p,M)
            s = p%A
            require(gcd(r,M)==1 and s!=0 and (r-s)%A==k%A,'prime control')
            cell[(r,k%A)] += 1
            signs['quadratic_residue' if s in qset else 'quadratic_nonresidue'] += 1
    for k in range(1,(LIMIT-1)//6+1):
        a,b=6*k-1,6*k+1
        if prime[a] and prime[b]:
            x=a*b
            w=(k*k-1)%A
            require(x%M==35 and x//M==k*k-1 and (35-x%A)%A==w,'twin product')
            require(w!=35,'forbidden twin phase')
            twins[w]+=1
    expected={ (k*k-1)%A for k in range(A) if k not in (6,31) }
    require(set(twins)==expected and len(expected)==18, 'twin phase coverage')
    require(sum(twins.values())==58979, 'twin count')
    require(sum(cell.values())==664567 and len(cell)==432, 'prime control count')

    # 5. Positive-side four-prime recurrence over square shells.
    # All tested values are <=72*KMAX^2+1; exact trial division is exhaustive.
    trial_primes = [p for p in range(2,isqrt(72*KMAX*KMAX+1)+1) if prime[p]]
    def is_prime_exact(n):
        if n<=LIMIT:
            return n>=2 and bool(prime[n])
        for p in trial_primes:
            if p*p>n:
                return True
            if n%p==0:
                return False
        return True  # complete prime list through sqrt(max candidate)
    wheel = (5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)
    masks={p:{k for k in range(p) if all(v%p for v in
             (36*k*k+1,72*k*k+1,36*k*k+5,36*k*k+7))} for p in wheel}
    hits=[]
    wheel_count=0
    for k in range(1,KMAX+1):
        h=36*k*k
        # k=1 is exceptional: some candidates equal small primes.
        if k>=2 and any(k%p not in masks[p] for p in wheel):
            continue
        wheel_count+=1
        if all(is_prime_exact(v) for v in (h+1,2*h+1,h+5,h+7)):
            require(h%5==1 and (4*h+1)%5==0,'chain stop')
            hits.append(dict(k=k,H=h,K_mod37=k*k%37,anchor=h+1,
                             double_anchor=2*h+1,twin=[h+5,h+7]))
    require(len(hits)==32 and wheel_count==2005,'four-prime search')
    require([h['k'] for h in hits[:4]]==[1,6,629,4489],'first alignments')
    require([h['K_mod37'] for h in hits[:4]]==[1,36,0,33],'first phases')

    # 6. Exact digit extension check on a dependent auxiliary observation tower.
    # r_t-s_t is divisible by 37^t; division by this exact known factor
    # extracts the next winding digit; this is NOT a new primary lane.
    depth_checks=0
    for t in range(7):
        q=A**t
        shell=M*q
        anchor=A*q
        for k in range(A):
            for r in (0,1,shell-1,shell//2):
                x=shell*k+r
                delta=(x%shell)-(x%anchor)
                require(delta%q==0 and (delta//q)%A==(k+1)%A,'depth digit')
                depth_checks+=1
    # An adjacent product ladder does not introduce more 37-power depth.
    shell=M
    tower=[]
    for t in range(6):
        val,temp=0,shell
        while temp%A==0:
            temp//=A
            val+=1
        tower.append(val)
        shell*=shell+1
    require(tower==[0,1,1,1,1,1],'adjacent ladder depth')
    return {
        'status':'PASS',
        'ranges':{'prime_upper_inclusive':LIMIT,'square_index_upper_inclusive':KMAX,
                  'cubic_shell_upper_inclusive':MMAX},
        'joint_states':P,'cubic_solutions':solutions,'verified_mordell_points':points,
        'mordell_completeness':'External tabulation, not certified by this script',
        'prime_orders':spectrum,
        'prime_control':{'count':sum(cell.values()),'occupied_cells':len(cell),
                         'min_cell_count':min(cell.values()),'max_cell_count':max(cell.values()),
                         'sign_counts':dict(signs)},
        'twin_products':{'count':sum(twins.values()),'phase_counts':dict(sorted(twins.items()))},
        'square_shells':{'wheel_survivors':wheel_count,'matches':hits},
        'depth_checks':depth_checks,'adjacent_ladder_37_valuations':tower,
    }

if __name__=='__main__':
    print(json.dumps(main(), indent=2, sort_keys=True))
