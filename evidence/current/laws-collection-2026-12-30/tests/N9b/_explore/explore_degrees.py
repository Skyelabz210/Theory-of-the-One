# exploration only (not the registered run): reduced polynomial degrees of the 12 kernel operators over F_p
from itertools import product
def red_coeffs_1(f, p):
    # unary f: F_p -> F_p, reduced polynomial coefficients c_0..c_{p-1}
    c = [0]*p
    c[0] = f(0) % p
    for i in range(1, p):
        # c_i = - sum_a f(a) a^{p-1-i}   (0^0 = 1 only when exponent 0, i.e. i = p-1)
        s = 0
        for a in range(p):
            e = p-1-i
            pw = 1 if e == 0 else (a**e) % p
            s += f(a)*pw
        c[i] = (-s) % p
    return c
def red_coeffs_2(f, p):
    # binary f(a,b): coefficient c_{ij} = product of the two 1-D transforms
    c = {}
    def coef(i, a_vals, j, b_vals):
        pass
    # c_{ij} = sum_{a,b} f(a,b) * w_i(a) * w_j(b) with w_0(a)=[a==0]... use: w_0(a) = 1-a^{p-1}, w_i(a) = -a^{p-1-i}
    def w(i, a):
        if i == 0: return (1 - (a**(p-1))) % p if a else 1
        e = p-1-i
        return (-(1 if e == 0 else a**e)) % p
    for i in range(p):
        for j in range(p):
            s = 0
            for a in range(p):
                wa = w(i, a)
                if wa == 0: continue
                for b in range(p):
                    s += f(a, b)*wa*w(j, b)
            c[(i, j)] = s % p
    return c
def deg1(c): 
    d = [i for i, v in enumerate(c) if v]
    return max(d) if d else None
def deg2(c):
    d = [(i+j) for (i, j), v in c.items() if v]
    return max(d) if d else None
def mdeg2(c):
    di = [i for (i, j), v in c.items() if v]; dj = [j for (i, j), v in c.items() if v]
    return (max(di), max(dj)) if di else None
for p in (2, 3, 5, 7, 11, 13):
    inv = lambda a: 0 if a % p == 0 else pow(a, -1, p)
    un = {
      '_': lambda a: a, 'N': lambda a: (-a) % p, 'Q': lambda a: a*a % p, 'I': lambda a: inv(a),
      'C': lambda a: 1 if 2*a >= p else 0,
    }
    bi = {
      'A': lambda a, b: (a+b) % p, 'S': lambda a, b: (a-b) % p, 'M': lambda a, b: a*b % p,
      'D0': lambda a, b: (a*inv(b)) % p if b else 0,   # polynomial reading: D(a,0)=0
      'Dpass': lambda a, b: (a*inv(b)) % p if b else a % p,  # kernel passthrough value a
      'X': lambda a, b: max(a, b) % p, 'Y': lambda a, b: min(a, b) % p,
    }
    row = []
    for k, f in un.items():
        row.append('%s:%s' % (k, deg1(red_coeffs_1(f, p))))
    for k, f in bi.items():
        c = red_coeffs_2(f, p)
        row.append('%s:%s%s' % (k, deg2(c), mdeg2(c)))
    print('p=%d  p-1=%d p-2=%d p+1=%d  ' % (p, p-1, p-2, p+1), ' '.join(row))
