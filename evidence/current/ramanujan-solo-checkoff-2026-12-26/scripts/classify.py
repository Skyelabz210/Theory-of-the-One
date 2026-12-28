#!/usr/bin/env python3
"""Sort every extracted equation by the form it is written in (features of the TeX only; Claude's sort).

The sort answers one question per equation: as written, are both sides exact integers at an address
(a coefficient index, a value of n), or does the equation need something first (a limit, an integral,
a transcendental constant, an irrational root)?  Output: ramanujan_solo_equations_sorted.csv
"""
import csv, re, sys
from collections import Counter, defaultdict

SRC = sys.argv[1] if len(sys.argv) > 1 else 'out/ramanujan_solo_equations.csv'
DST = sys.argv[2] if len(sys.argv) > 2 else 'out/ramanujan_solo_equations_sorted.csv'

REL = re.compile(r'(=|\\equiv|\\sim|\\approx|\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|<|>|\\neq?(?![a-zA-Z])|\\to(?![a-zA-Z])|\\rightarrow|\\asymp|\\lt(?![a-zA-Z])|\\gt(?![a-zA-Z]))')
F = {
    'cong': re.compile(r'\\pmod|\\bmod|\\equiv'),
    'integral': re.compile(r'\\int|\\oint'),
    'limit': re.compile(r'\\sim(?![a-zA-Z])|\\approx|\\asymp|\\Lim|\\lim(?![a-zA-Z])|\\to(?![a-zA-Z])|\\rightarrow|(?<![a-zA-Z])O\s*\\?[\(\{\[]|(?<![a-zA-Z])o\s*\\?[\(\{\[]|\\epsilon|\\varepsilon'),
    'dirichlet': re.compile(r'\^\{?-\s*s|\^\{-[a-z0-9 ]*s\}|n\^\{?s|\\zeta\s*\(|p\^\{-|\^\{-t\}|\^\{-2t\}|n\^t|\\zeta'),
    'transc': re.compile(r'\\pi(?![a-zA-Z])|\\log|\\gamma(?![a-zA-Z])|\\Gamma|(?<![a-zA-Z])e\^|\\sin|\\cos|\\tan|\\cot|\\sec|\\csc|\\cosh|\\sinh|\\tanh|\\exp|\\arctan|\\coth|\\operatorname\{li\}|Li\b'),
    'radical': re.compile(r'\\sqrt|\^\{\\frac\{1\}|\^\{\\half\}|\^\{1/|\\surd'),
    'series_var': re.compile(r'(?<![a-zA-Z\\])[xq]\^|\(1\s*-\s*[xq]|[xq]\s*\\frac\{d\}|\\frac\{[xq]'),
    'arith': re.compile(r'\\sigma|\\tau|(?<![a-zA-Z])p\s*\(|(?<![a-zA-Z])d\s*\(|(?<![a-zA-Z])r\s*\(|c_\{?[a-z0-9]+\}?\s*\(|\\phi\s*\(|\\varpi|\\delta_|\\Sigma_|E_\{|(?<![a-zA-Z])D\s*\(|(?<![a-zA-Z])N\s*\('),
    'bernoulli': re.compile(r'B_'),
    'ineq': re.compile(r'<|>|\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|\\lt(?![a-zA-Z])|\\gt(?![a-zA-Z])'),
    'infinite': re.compile(r'\\infty|\\cdots|\\ldots|\\cdt|\\dots'),
}
ORDER = ['congruence', 'integral', 'limit or asymptotic', 'Dirichlet series', 'transcendental value',
         'power-series identity', 'arithmetic identity', 'inequality', 'radical (algebraic irrational)',
         'finite algebraic', 'expression without a relation']
NATIVE = {'congruence', 'power-series identity', 'arithmetic identity', 'finite algebraic'}


def sort_one(tex):
    f = {k: bool(v.search(tex)) for k, v in F.items()}
    if not REL.search(tex):
        return 'expression without a relation', f
    if f['cong'] and re.search(r'\\pmod|\\bmod', tex):
        return 'congruence', f
    if f['integral']:
        return 'integral', f
    if f['limit']:
        return 'limit or asymptotic', f
    if f['dirichlet']:
        return 'Dirichlet series', f
    if f['transc']:
        return 'transcendental value', f
    if f['series_var'] and not f['radical']:
        return 'power-series identity', f
    if f['arith'] or f['bernoulli']:
        return 'inequality' if (f['ineq'] and '=' not in tex) else 'arithmetic identity', f
    if f['ineq'] and '=' not in tex:
        return 'inequality', f
    if f['radical']:
        return 'radical (algebraic irrational)', f
    return 'finite algebraic', f


def main():
    rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
    per = defaultdict(Counter)
    tot = Counter()
    for r in rows:
        form, f = sort_one(r['tex'])
        r['form_as_written'] = form
        r['integers_at_an_address_as_written'] = 'yes' if form in NATIVE else ('n/a' if form == ORDER[-1] else 'no')
        per[int(r['paper'])][form] += 1
        tot[form] += 1
    with open(DST, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    short = ['cong', 'integ', 'limit', 'Dir', 'transc', 'series', 'arith', 'ineq', 'radic', 'alg', 'expr']
    print('paper ' + ' '.join(f'{s:>6}' for s in short) + '  total')
    for n in sorted(per):
        print(f'{n:>5} ' + ' '.join(f'{per[n][o]:>6}' for o in ORDER) + f'  {sum(per[n].values()):>5}')
    print('  all ' + ' '.join(f'{tot[o]:>6}' for o in ORDER) + f'  {sum(tot.values()):>5}')
    nat = sum(tot[o] for o in NATIVE); expr = tot[ORDER[-1]]
    print(f'integers at an address as written: {nat}; needs a step first: {sum(tot.values()) - nat - expr}; expressions without a relation: {expr}')


if __name__ == '__main__':
    main()
