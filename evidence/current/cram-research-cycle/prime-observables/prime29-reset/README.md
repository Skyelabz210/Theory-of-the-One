# Prime 29: three actual return supports from source-bound reset readings

Use the exact grouped three-plane recurrence and the balanced initial coordinates
`(d0,d1,J0,J1)=(-3+δ0/(1+29^20),-1+δ1/(1+29^20),-2,-1)`, with background 10,000. The three named seeds below have their only earlier pole at input 17, a simple pole in plane 1 (zero-based). Their reset is state 18; the subsequent nine updates before input 27 use unit densities.

| (δ0,δ1) | Central density depth | Central momentum depth | First decisive paired width | Decisive (R_c, 29 J_c²) modulo that width | Pressure support |
| --- | ---: | ---: | ---: | --- | --- |
| (841,0) | 2 | 1 | 3 | (6728,0) | sides |
| (0,0) | 3 | 1 | 4 | (512169,170723) | all three |
| (0,487780) | 4 | 1 | 4 | (0,170723) | center |

Both side densities have valuation one and both side momenta are units at input 27. Thus both side pressure deficits are one; the center wins over them, ties, or loses according as the valuation of its supplied density exceeds, equals, or falls below that of 29 times its momentum square. At one digit less, both entries of the named pair vanish. That means refusal for this reader, not an exact zero. The tie and center seeds share their entire width-two reset, but their width-three resets already differ; **their paired width-three terminal observations still coincide**. This distinction rules out declaring four digits necessary for every possible observer of the reset. The width here is the first sufficient for this particular paired terminal read.

The read preserves precision through all nine unit updates because only ring operations and unit inverses are used. It does not reconstruct the pressure or the full fraction, round, widen a fixed producer, or replay from the seed as part of the read. The separate seed replay produces reference reset packets and checks agreement at two high widths. It is not an online fixed-width acquisition protocol, a cost benchmark, or a global guarantee on later returns.

## Positive real densities in the named prefix

For the unscaled real recurrence let `B=max(4 max|d|/7, max|J|)`. All three seeds begin with B≤3. If B≤50, then all real densities exceed 9912, and the magnitude of each nonlinear term J²/(2ρ) is at most B²/(2·9912). From the exact density and momentum updates, the next normalized density-offset bound is at most (15/14)B+(8/7)B²/9912, and the next momentum bound is at most (13/12)B+B²/9912. Each is strictly below (11/10)B for 0<B≤50. As 3(11/10)^27<50, the prefix has positive densities independently of the finite residue checks.

## Reproduce

From any working directory, run `node path/to/replay.cjs` and compare its output with `receipt.json`. The reader uses a three-plane scaled state and modular exponentiation to invert units. Run `node path/to/referee.cjs` for the independent four-coordinate path with extended Euclidean inverses; it verifies all six reset and terminal packet pairs against the shared receipt. This is an exact replay with a classical scope argument, not a Lean or continuum result.
