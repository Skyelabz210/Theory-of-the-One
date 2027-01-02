# Reversible 37-sign lift preserving the primary and calendar trays

This is a post-observation extension to `Dresden_Bearer_StarLift_Rings.md`. The first check showed that multiplying the source by 73 is an involution on the 36/37 chart but destroys the 73 component on the larger 72/73 chart. We can construct an operation that has the same 36/37 action while preserving the declared other observations.

Let the unchanged-tray moduli be `(30030, 72, 260, 365, 584, 11960)` and let

    L = lcm(30030,72,260,365,584,11960) = 605,044,440
    G = 1 + 23 L = 13,916,022,121
    P = 37 L = 22,386,644,280.

Direct calculation gives

    G ≡ 1  (mod L)
    G ≡ −1 (mod 37)
    G ≡ 73 (mod 1332)
    G² ≡ 1 (mod P).

Thus on a compatible same-source state, the specification `X → G X (mod P)` preserves each listed tray, including the six-primary 30030 tray, the 72 phase, the 73 residue (because 73 divides 584), and the four historical ring residues. It flips only the 37 phase among these declared views. It performs the exact same action as multiplication by 73 on the restricted 36/37 chart. Acting twice returns every observed value modulo P.

Why the value 23? L≡16 mod37. To enforce `1+Lt≡−1 mod37`, solve `16t≡−2 mod37`, which gives t≡23 mod37. This is a calculation about this chosen observation packet, not a claim that 23 was selected by the historical authors or that it uniquely determines the mathematical mechanism. A boundary implementation may predeclare the constant; a residue-native implementation can specify the operation directly per lane by preserving each listed view and replacing the mod37 view by its additive inverse. For one source/event, the listed unchanged views are mutually phase-locked, while 37 is coprime to L. The map is a mathematical specification; production CRAM configuration, source-event binding, and mandatory admission controls have not been executed here.

The condition `G≡73 mod1332` means this is a genuine lift of the old 36/37 action. The condition `G≡1 mod584` shows why this lift avoids the destructive collapse caused by multiplying by 73 on the expanded chart. On r=X mod36, s=X mod37, and k=(r−s) mod37, the operation sends `(r,s,k)` to `(r,−s,2r−k)` modulo 37. The 72 winding query and mod73 anchor remain unchanged because both their source coordinates remain unchanged.

The companion `involution_checks.py` verifies the exact modulus identities and 5,010 signed/boundary source cases including a 101-digit example. Its one-time construction of G uses a public modular inverse on small public constants; it does not reconstruct a source or use Garner at runtime. The construction is an algebraic theorem via the displayed congruences, not a physical or historical claim. Full Lean verification and CRAM operational gates remain open.
