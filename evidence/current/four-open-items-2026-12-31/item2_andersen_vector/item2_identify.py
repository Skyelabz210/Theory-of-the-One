"""Item 2 follow-up (written after the first W-run): (i) name the entries of S on the seventh-order span in closed form;
(ii) read the Hecke eigenvalue lambda_p = (p/7) s_p, where s_p is the component-map sign of W4, and find the character it is. Exact, in F_p."""
src = open('item2_weil_L42_lanes.py').read()
pre = src.split("p1 = field(1)")[0].replace("P(PREREG); P('sha256 of preregistration:', hashlib.sha256(PREREG.encode()).hexdigest()); P()", "")
exec(pre)
for p in (field(1), field(field(1)//120120 + 1)):
    res, e, s84 = run(p)
    if not res['W1'][1]: res, e, s84 = run(p, True)
    Smat = res['W2'][2]
    i_ = e(1, 4); e8 = e(1, 8)
    s7 = None
    # sqrt(7) consistent with s84 = 2 sqrt(21)... use sqrt(84) = 2 sqrt(3) sqrt(7); just test entries against c * sin(pi k/7) with c = e8 * 2 / sqrt(7) for both roots
    r7 = sqrt_mod(7, p)
    found = []
    for sgn7 in (1, -1):
        c = e(-1, 8) * 2 * pow(sgn7 * r7 % p, -1, p) % p
        sins = {k: (e(k, 14) - e(-k, 14)) * pow(2 * i_ % p, -1, p) % p for k in range(1, 7)}
        for a in range(3):
            for b in range(3):
                x = Smat[a][b]
                for k, sk in sins.items():
                    for sg in (1, -1):
                        if x == sg * c * sk % p: found.append((sgn7, a, b, sg, k))
    print('field', p, ': entries of S on span = e(-1/8) (2/sqrt7) (+-) sin(pi k/7):', sorted(set(found)))
# lambda_p
def comp_map(pr):
    out = {}
    for j in range(3):
        img = {}
        for h in H[j]:
            ph = (pr * h) % 84
            for jj in range(3):
                if ph in H[jj]: img.setdefault(jj, []).append(CH[j](h) * CH[jj](ph))
                if (84 - ph) in H[jj]: img.setdefault(jj, []).append(-CH[j](h) * CH[jj](84 - ph))
        (jj, signs), = img.items(); assert len(set(signs)) == 1
        out[j] = (jj, signs[0])
    return out
def leg(a, q): a %= q; return 0 if a == 0 else (1 if a in {(x * x) % q for x in range(1, q)} else -1)
rows = []
for pr in range(5, 500):
    if not is_prime(pr) or pr == 7: continue
    m = comp_map(pr); s = {m[j][1] for j in range(3)}
    assert len(s) == 1; s = s.pop()
    lam = leg(pr, 7) * s
    rows.append((pr, pr % 84, s, leg(pr, 7), lam, leg(7, pr)))
cands = {'(-1/p)': lambda q: 1 if q % 4 == 1 else -1, '(3/p)': lambda q: leg(3, q), '(-3/p)': lambda q: 1 if q % 3 == 1 else -1,
         '(12/p)': lambda q: 1 if q % 12 in (1, 11) else -1, '(2/p)': lambda q: 1 if q % 8 in (1, 7) else -1, '(p/7)': lambda q: leg(q, 7),
         '(7/p)': lambda q: leg(7, q), '(21/p)': lambda q: leg(21, q), '(-21/p)': lambda q: kron_m21(q), '(28/p)': lambda q: leg(7, q)}
print('component sign s_p for primes p < 500 prime to 84: all signs equal per prime: True')
for name, f in cands.items():
    print('  s_p = %s on %d of %d ; lambda_p = (p/7) s_p = %s on %d of %d' % (name, sum(1 for r in rows if r[2] == f(r[0])), len(rows), name, sum(1 for r in rows if r[4] == f(r[0])), len(rows)))
print('  first rows (p, p mod 84, s_p, (p/7), lambda_p, (7/p)):', rows[:12])
