# Cell 16 of the session notebook (notebook.ipynb in this folder).
# Two wording fixes in the report (proof sentence in section 15, a heading in section 17)
# Run run_y3vjpby55vnyp79zb1czjepmzf, admitted 2026-12-29 13:44:50 UTC, 0.0 s, status succeeded.
# Claude wrote this code. Read it before you run it. Below this header is the cell as it ran.

import hashlib
REP = 'OP2_winding_report.md'; t = open(REP).read()
a = "So J M^n is a polynomial in M. Its M^n term is the current of Pi_0 = (ones)(pi), which is zero, so the degree is at most n-1 and there is no constant term."
b = "So J M^n = sum over k = 0..n-1 of A_k M^(n-k), with A_k the current of Pi_k: a polynomial in M with no constant term. Its M^n term A_0 is the current of Pi_0 = (ones)(pi), which is zero, so the degree is at most n-1."
assert t.count(a) == 1; t = t.replace(a, b)
c = "**Two findings about the contract itself, measured, for your ruling.**"
d = "**Three findings about the contract itself, measured, for your ruling.**"
assert t.count(c) == 1; t = t.replace(c, d)
open(REP, 'w').write(t)
print(len(t), hashlib.sha256(t.encode()).hexdigest())
i = t.index('## 19.'); print(t[i:i+2600])
