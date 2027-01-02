"""Exact finite checks of the universal carry-threshold induction."""
from math import comb
from fractions import Fraction
from pathlib import Path
import json
count=0
for b in range(2,121):
    t=b-1
    for n in range(2,121):
        T=Fraction(2**n)+Fraction(n*(n+1),t)
        R=Fraction(comb(2*b+n-1,n),comb(b+n-2,n))
        assert (R==T if n<=3 else R<T)
        r=Fraction(2*t+2+n,t+n)
        Tn=Fraction(2**(n+1))+Fraction((n+1)*(n+2),t)
        assert Tn-r*T==Fraction((n-2)*(2**n-n-1),t+n)
        count+=1
out={'induction_and_sign_checks':count,'n_range':[2,120],'base_range':[2,120]}
Path('induction.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
