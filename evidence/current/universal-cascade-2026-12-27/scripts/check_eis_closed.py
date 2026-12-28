import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as F
from eisenstein_fit import decompose, euler_numbers, bernoulli
OUT = {'eis_closed_form': {}, 'top_law': {}}
for s in range(3, 62):
    r = decompose(s, 4*((s-1)//4)+40)
    assert r['verified_to_q^N']
    if s % 2:
        E = euler_numbers(s)[(s-1)//2]
        pred = [F(4, E), F(4, E)*(-1)**((s-1)//2)*2**(s-1)]
    else:
        eps = (-1)**(s//2)
        pred = [F(eps, 2**s-1), F(-(1+eps), 2**s-1), F(2**s, 2**s-1)]
    OUT['eis_closed_form'][s] = r['eis_coeffs'] == pred
    if s >= 5:
        d = r['d']; kd = r['k'][-1]
        if s % 4 == 1: p = F((-1)**(d+1)*2**s, abs(euler_numbers(s)[(s-1)//2]))
        elif s % 4 == 3: p = F((-1)**(d+1)*2**(s-6)*(3**(s-1)-1), abs(euler_numbers(s)[(s-1)//2]))
        elif s % 4 == 0: p = F((-1)**d*2**(2*s-12)*2*s)/((2**s-1)*bernoulli(s)[s])
        else: p = F((-1)**(d+1)*2**(s-5)*2*s)/((2**s-1)*bernoulli(s)[s])
        OUT['top_law'][s] = kd == p
print(all(OUT['eis_closed_form'].values()), all(OUT['top_law'].values()), len(OUT['top_law']))
json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outputs', 'check_eis_closed.json'), 'w'), indent=1)
