# Cell 14 of the session notebook (notebook.ipynb in this folder).
# Rule 2 coefficient test rerun with the pair-doubling bug in my comparison code fixed
# Run run_s1bxfs1pv5jsans5a0nbre6915, admitted 2026-12-29 13:39:53 UTC, 36.9 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

LOG = os.path.join(CACHE, 'log_n7_rule2_fixed.txt'); open(LOG,'w').close()
def P(*a):
    s = ' '.join(str(x) for x in a); print(s)
    with open(LOG,'a') as f: f.write(s+'\n')
P('RERUN of RULE 2. The rule text is unchanged; sha256 of its preregistration:', hashlib.sha256(PRE.encode()).hexdigest())
P('What changed: my comparison code in the last cell added the weight once for +nu and once for -nu, doubling every pair (it produced 5 and -1 where the rule says 3 and 0).')
P('Here each pair {nu, -nu} is entered once. The finite-field check, which is separate code, did not have this slip.')
P()
def rule2(p, scale=2, div=3, sigma_plus=False, scramble=None):
    i24 = inv_mod(24, p); sigma = 1 if (sigma_plus or p % 3 == 1) else -1
    c = np.ones(p, dtype=np.int64)
    c[i24 % p] = 1 + sigma
    for nu in range(1, (p-1)//2 + 1):                    # one entry per pair {nu, -nu}
        i = ((1 - (scale*nu)**2)*i24) % p
        c[i] = 1 + sigma*(2 if nu % div == 0 else -1)
    if scramble is not None: c = c[scramble]
    return c
t0 = time.time(); tot = 0; mism = 0; bad_primes = []; twomod = 0; cnt_ok = 0; oos = 0; oos_m = 0
mut = {'root n itself (rule 1)': 0, 'nu = n/3': 0, 'nu = n/4': 0, 'divisor 2': 0, 'divisor 4': 0, 'divisor 5': 0, 'sigma = +1': 0, 'scrambled': 0}
mutp = {k: 0 for k in mut}; rng = np.random.default_rng(11); keep = {}; hist = {1: {}, 2: {}}
for p in ps:
    W1 = W_mod(p, Q1); W2 = W_mod(p, Q2)
    sq = set(n*n % p for n in range(1, p))
    ref = next(i for i in range(p) if (1 - 24*i) % p not in sq and (1 - 24*i) % p != 0)
    c = centred(W1 - W1[ref], Q1) + 1; c2 = centred(W2 - W2[ref], Q2) + 1
    twomod += (not np.array_equal(c, c2))
    r = rule2(p); d = int((c != r).sum()); tot += p; mism += d
    if p not in (7, 11, 13): oos += p; oos_m += d
    if d: bad_primes.append((p, d))
    sigma = 1 if p % 3 == 1 else -1
    cnt_ok += (int((c == 1 + 2*sigma).sum()) == (p - 1)//6 and int((c == 1 - sigma).sum()) == (p - 1)//2 - (p - 1)//6)
    for v, k in zip(*np.unique(c, return_counts=True)): hist[p % 3][int(v)] = hist[p % 3].get(int(v), 0) + int(k)
    perm = rng.permutation(p)
    for name, rr in [('root n itself (rule 1)', rule2(p, scale=1)), ('nu = n/3', rule2(p, scale=3)), ('nu = n/4', rule2(p, scale=4)), ('divisor 2', rule2(p, div=2)), ('divisor 4', rule2(p, div=4)), ('divisor 5', rule2(p, div=5)), ('sigma = +1', rule2(p, sigma_plus=True)), ('scrambled', rule2(p, scramble=perm))]:
        dd = int((c != rr).sum()); mut[name] += dd; mutp[name] += (dd > 0)
    if p in (7, 11, 13, 17, 37, 73): keep[p] = (c.copy(), r.copy())
P(f'{len(ps)} primes, {tot} coefficients, {time.time()-t0:.1f} s; two moduli disagree at {twomod} primes')
P('RULE 2: mismatching coefficients', mism, 'of', tot, '; primes with a mismatch:', bad_primes[:10])
P('out of sample (all primes except 7, 11, 13):', oos, 'coefficients, mismatches', oos_m)
P('special count floor((p-1)/6) and plain count hold at', cnt_ok, 'of', len(ps), 'primes')
P('values seen, p = 1 mod 3:', dict(sorted(hist[1].items())), '| p = 2 mod 3:', dict(sorted(hist[2].items())))
P('mutants (mismatching coefficients; primes where the mutant fails, of', len(ps), '):')
for k in mut: P(f'   {k}: {mut[k]} coefficients, {mutp[k]} primes')
for p in (7, 11, 13, 17):
    P(f'p = {p}: measured c = {keep[p][0].tolist()} ; rule 2 = {keep[p][1].tolist()}')
for p in (37, 73):
    c = keep[p][0]
    P(f'p = {p}: W_p coefficients c_0..c_{p-1} = {c.tolist()}')
P()
print('log sha256', hashlib.sha256(open(LOG,'rb').read()).hexdigest())
