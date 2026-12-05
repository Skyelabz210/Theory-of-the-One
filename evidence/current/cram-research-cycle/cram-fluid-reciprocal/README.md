# Option 2: fixed-divisor reciprocal collision, with authentic rounding

Run node replay.cjs, or node replay.cjs --lane-only to omit the scalar comparison. All arithmetic in the operators is integer or modular. These are exact replays and a classical proof, not a newly checked Lean build.

## The correction that makes it work

For \(\rho=b+d\), \(b=10000\), define \(P_0=1\), \(P_{m+1}=b^{m+1}-dP_m\), and \(D=b^{m+1}\). Induction gives \((b+d)P_m=D-(-d)^{m+1}\). For \(N=j^2P_m+D/2\), the rounded answer is \(q=\lfloor N/D\rfloor\). If \(r=N\bmod D\) is the canonical remainder, then \(N-r=Dq\) and a coprime lane reads \(q_p=(N_p-r)D^{-1}\bmod p\). Inverting \(D\) on \(N\) **without first removing the remainder** gives a field value, not a rounded integer. The code finds an exact failure: \(\rho=10050,j=50,m=2\), where the rounded answer is 0 but naive mod 17 says 8.

For the isolated term, the parking factors are \(2^{4(m+1)}\) and \(5^{4(m+1)}\), or one fixed composite parking view modulo \(D\). Mod 2 and mod 5 alone do not suffice. The transport lanes 3, 7, 11, 13, and the mod-17 check can use the corrected operation. This is fixed-divisor remainder elimination, not a division by physical density. The core need never reconstruct \(N\).

For \(|j|\le J\), \(|d|\le \Delta<b\), the exact pre-round error has magnitude \(j^2|d|^{m+1}/(\rho D)\). Including rounding gives the non-strict bound \(1/2+[J^2/(b-\Delta)](\Delta/b)^{m+1}\). It is a local error certificate, not a guarantee of matching integer rounding at a half-integer boundary or following the same nonlinear trajectory forever. In the replay's explicitly defined 861-point rectangular grid, degrees 1, 2, 3 all gave 861 matches at 1%. At 5% they gave 837, 855, 857 matches respectively. The grid is stated in the code; it is not represented as a byte-for-byte rerun of the supplied table.

## A fully conservative D1Q3 collision

In standard isothermal D1Q3, let \(S=f_-+f_+\), \(j=f_+-f_-\), and \(\rho=f_-+f_0+f_+\). At half relaxation the unrounded increment in each moving population is \(\rho/12-S/4+j^2/(4\rho)\). Quantize the increment once, and apply \((+k,-2k,+k)\) in velocity order \((-1,0,+1)\). Mass and momentum are then conserved identically, including for odd rounded integers. Independently rounding each population or splitting an odd integer into two integer halves does not supply that guarantee.

Compute \(k=\lfloor[((\rho-3S)D+3j^2P_m)+G/2]/G\rfloor\) with \(G=12D\). The standard pressure term introduces a factor of 3: 3 is not a unit of \(G\). The full replay therefore parks the factor of 3 too, and uses 7, 11, 13 and independent sisters 19, 23, 29 for bounded transport. Mod 17 is held out of every reconstruction and checks the declared reads. This check covers discrepancies in the lane observations under its fault model, not coherent errors such as every lane receiving the wrong remainder.

Two implementations reached the same 192 endpoint values as the exact density-division reference under the same conservative rounding rule: 64 cells, 256 steps, all 16384 nonlinear collisions; mass 640000, total momentum 0. The maximum density offset encountered was 438 despite the initial wave being under 1%; an initial bound must not be silently used for the whole trajectory.
- Fixed-horizon execution shifts one parking digit per update, starting with 11167 bits of reserved precision; no scalar reference in lane-only mode.
- Bounded rebase execution reads the three low-order moments into a certified window, then computes only the residue modulo \(G\). It validates positivity with the bounded signed increment before streaming and holds parking at 44 bits. The guard rejects unsupported states. It does read out small moments and the small signed increment; neither the full numerator nor a growing scalar density denominator is carried. Nonnegative mass conservation gives the broad moment window used to select the lifts; the tighter admissibility window is checked on each step.

This records an alternative to the exact rational collision experiment, not a replacement proof of its model. The next physical obligation is an integer D3Q19 collision design that preserves the same conservation and tests pressure, isotropy, stress and the accumulated approximation error. No wall-clock speed, general continuum convergence or production claim follows from this fixture.
