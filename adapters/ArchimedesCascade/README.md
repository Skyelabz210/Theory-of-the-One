# Archimedes / Universal Cascade reference adapter

This folder is the small, standalone mathematical interface between the CRAM observation model and the exact image-profile feature added to Archimedes. It is deliberately separate from the production image engine: no image operators, recovery recipes, NINE65 register layouts, or runtime source bindings are imported here.

## What is implemented

- The generalized modular inverse for \`M*K = B (mod A)\`, returning \`K\` only modulo the exact reduced period \`A/gcd(M,A)\` and refusing when the gcd does not divide \`B\`.
- A generalized CRT merge for compatible composite moduli with shared factors.
- Ramanujan's triangular-basis series using \`A(q)=theta(q)^2\` and
  \`t(q)=q (q;q)^24 (q^4;q^4)^24 / (q^2;q^2)^48\`.
- Exact truncated cascade coordinates, universal multipliers, the binomial-in-s structure, inverse basis matrices, and the commuting Toeplitz transfer matrices.

The parameter \`s\` is restricted to exact half-integers in this integer reference (\`s in 1/2 Z\`). No decimal approximation is accepted. The functions do not claim to certify infinite-series identities beyond their exact truncation order.

## Mathematical contract

For one tray observation \`M*K = B (mod A)\`, let \`g = gcd(M,A)\`. A solution exists iff \`g\` divides \`B\`. If admitted, the solution is the unique class

\`K = (B/g) * inverse(M/g, A/g) (mod A/g)\`.

The universal cascade is

\`q*A(q)^(-s) = sum_{j>=1} u_j(s) t^j\`,

where \`A=theta^2\` and \`t\` is the theta-group Hauptmodul above. The matrices satisfy

\`L_s^(-1) = Rev * T_(-s)\` and \`T_sigma*T_tau = T_(sigma+tau)\`.

The corrected distinction is essential: the transfer matrices \`T_sigma\` commute; the individual inverse basis matrices \`L_s^(-1)\` need not commute.

## Relation to Archimedes

Archimedes uses this math as an optional analysis coordinate system for a deterministic integer row/column profile extracted from an image. It does not assert that an image profile is modular or mock modular, and it does not alter pixel recovery. The local Archimedes package contains the fuller image-profile CLI, modular arithmetic diagnostics, blind-lane checks, Lucas factorization, and slip-residual gcd helpers.

The bridge is a data-interface proposal, not an application certification. A useful next experiment is to compare these finite coordinates across labelled, held-out scan regions and compare them against existing image measures before using them as a detector or recovery selector.

## Evidence and formal status

The local Archimedes reference reproduced the paper's \`u(17)\` prefix, the third-order mock-theta coordinate prefix at \`s=1/2\`, the inverse-basis identity, the transfer-group law, and the noncommutativity correction in exact integer arithmetic. The local focused suite has 16 exact tests. This adapter's local smoke tests are run with:

\`\`\`sh
python -m unittest test_reference.py -v
\`\`\`

The supplied cascade paper's page 15 states that its proposed Lean file was not compiled. This adapter does not claim a Lean theorem or add to Theory-of-the-One's existing formal theorem count. It is an executable exact-integer reference; formalizing the all-order series and image-profile interface remains a separate step.
