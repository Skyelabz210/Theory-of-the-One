# The precise pole into step 2050

Pinned three-plane pulse and [two-slice pressure chart](../pole-support/README.md). Run `node replay.cjs`. This is an exact fixed-horizon observation certificate and separate local alias tests, not a fixed-capacity online implementation. No rounding or complete scalar fractions appear in the replay. The wide referee does use additional residue digits. This does not identify the other run's chart.

## Which digit does the collision need?

At 2049 the declared normalized scale is 11^500. Density valuations are (0,0,1); all momenta are units. The next scale is 11^501. Only the nonlinear pressure on plane 2 survives in its outgoing leading digit, since the rest acquires a factor 11. The needed input is rho_2/11 mod 11, not the whole density. The referee reads 6 and J_2=1 mod 11, so that pressure digit is 1/[2·6]=1 mod 11. It streams to (d,J)=((1,1,9),(1,10,0)) modulo 11.

Add 11(0,1,−1) to the normalized densities and keep momentum. Both inputs share the width-one direct and two-slice packets and all valuations. The pressure digit becomes 10 and the output becomes ((10,10,2),(10,1,0)). The perturbation is balanced and has positive real realizations arbitrarily close to the base: divide by an arbitrarily large positive integer congruent to 1 modulo the full witness packet. This defeats only the named width-one packet, not any enriched chart.

The ordinary stepwise chart with 320 initial digits, in contrast, first refuses at state 1356 with one digit and scale exponent 319. The wider reference sees density valuations (1,1,1), and the same balanced edit changes the next leading outputs from ((9,8,5),(1,6,4)) to ((8,10,4),(2,6,3)). These are distinct limits: the 2049 alias need not be reached by the standard 320-digit updater.

## Initial information suffices for considerably more

At step 6, the 320-digit seed has retained 319 digits. Let L_t accumulate sufficient local width losses from that point, and C_i be the one-step quadratic remainder bound of [the tangent identity](../recurrent-precision/README.md). The product of the 11^ell-cleared tangent matrices is checked modulo 11^370, with authentic source units. Its minimum entry valuation gives h_t = L_t − min v_11. At step 2050, L=500 and h=246 (minimum entry valuation 254); max_t h_t=246.

Here is a stronger nonlinear certificate than spending the summed loss at each prefix. For source differences divisible by 11^M, inductively impose v_11(delta_i)≥M−h_i. Keep the valuation itinerary by requiring M−h_i>max_i(r_i,s_i) at each source time (maximum over its planes). The exact one-step quadratic remainder then has valuation at least 2(M−h_i)−C_i. Transport each remainder from i+1 to t with the safe suffix loss L_t−L_(i+1). Summing cannot lower the minimum valuation. If
     
    M >= max_{i<t}[L_t−h_t+2h_i+C_i−L_(i+1)]

for all checked t, every remainder has output valuation at least M−h_t, so the induction closes. The exact prefix maxima give thresholds M≥258 for this inequality and M≥247 for the itinerary check. Thus 319 source digits determine at least 319−246=73 output digits at every checked step through 2050 among admissible states with that source reading.

For sharpness, replay a balanced canonical representative of the 319-digit source and the wider live reference. Their first discrepancy is at exponent 73. Each of four separate perturbations of the representative by 11^319 in a coordinate basis likewise first differs at exponent 73. Difference under composition can be much less lossy than the sum of local guards. But the ordinary carried width-one packet really forgets a digit, and the computation here does not provide an online mechanism to keep it. The wider operations exist only in the proof and independent referee.
