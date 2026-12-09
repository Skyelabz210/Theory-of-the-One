# Reset digits resolve actual saturated prime-11 returns

The earlier branch classifier left both center readings saturated when the center density vanished modulo \(11^3\) and its momentum vanished modulo \(11^2\). This is not only a synthetic control. Four exact grouped three-plane sources with background 10,000 reach such a packet at input 10. Their preceding unique simple pole is input 7, in plane 1 (zero-based); the authentic post-collision reset is input 8. The two subsequent updates use unit densities and lose no digits.

Use initial balanced coordinates \((d_0,d_1,J_0,J_1)=(-4+\delta/(1+11^{24}),0,-4,2)\). The rational perturbations are real-small, and their denominator is a prime-11 unit. The third density offset and momentum are fixed by balance.

| \(\delta\) | Center density valuation | Center momentum valuation | First decisive reset width | Winners |
|---:|---:|---:|---:|---|
| 0 | 3 | 2 | 4 | sides |
| 5,324 | 4 | 2 | 5 | sides |
| 78,529 | 5 | 2 | 6 | all three |
| 1,205,886 | 6 | 2 | 6 | center |

The width counts base-11 digits. One digit fewer yields a refusal in each case. The first row is an integer seed; its center density is \(9317=7\cdot11^3\bmod11^4\) and its momentum is \(6897\equiv0\bmod11^2\).

## Exact argument

Let \(R,J\) be the scaled center density and momentum and \(S=pJ^2\). Assume both side densities have valuation one and both side momenta are units, so their pressure deficits are one. If \(v_p(R)<v_p(S)\), the sides win; if \(v_p(R)>v_p(S)\), the center wins; if equal, all three win. Zero momentum gives \(v_p(S)=+\infty\); density must be nonzero.

Once a width \(h\) reveals either coordinate of \((R,S)\), their capped valuations modulo \(p^h\) give the correct classification. The first such width for this pair is \(1+\min(v_p(R),v_p(S))\). When both vanish, the reader refuses rather than declaring an exact zero.

Each unit-density step uses only ring operations and inverses of units in \(\mathbb{Z}/p^h\mathbb{Z}\). The reset packet therefore maps to the terminal packet at the same width through the two certified steps. Neither widening at the reader nor replay from the seed is part of the read. The seed prefix is used only to check the reset. There is no rounding, Garner reconstruction, or full pressure reconstruction.

The three perturbed seeds have the same entire reset reading through three digits, despite producing all three outcomes. The tie and center cases share four reset digits too; they separate at five. This is an alias of a deliberately narrowed observer across distinct sources, not of the full source-bound packet. The first-decisive widths in the table are for this paired terminal readout, not lower bounds for all possible reset computations.

The reset width is an input contract, not a proof that a bounded producer always generates it at later poles. Distinct seeds above demonstrate branches of an exact discrete recurrence, not a shared-source collision or a continuum assertion. The readout classifies support only, not magnitude or sufficient successor state.

## Reproduction

Run the adjacent `node replay.cjs` and compare `receipt.json`. The replay checks balance, checks the reset and terminal against source widths 28 and 40, varies only the reader width, and uses modular exponentiation for unit inverses. An independent extended-Euclid recurrence produced the same terminal packets. No Lean claim is made here.
