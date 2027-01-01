import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build

FAM = ["U04-prime-family:0014", "U04-prime-family:0054", "U04-prime-family:0057", "U04-prime-family:0146", "U06-briefing-cascade:0019"]
LN = ["2", "3", "5", "7", "11", "13"]
sp = {
    "P4b.1": dict(claim="The sieve to 2,000,003 agrees with trial division (n <= 20,000) and with Miller-Rabin (every 61st n up to 2,000,003).", rids=FAM[:1], window="n <= 2,000,003", edge={"family": "SG", "lanes": LN}),
    "P4b.2": dict(claim="The SG flag count for p <= 10^6 with the partner searched in the whole table is 7,746 = 7,742 (P5.2b) + 4 (p = 2, 3, 5, 11); an independent recount agrees.", rids=FAM, window="p <= 10^6; partner <= 2,000,001", edge={"family": "SG", "lanes": LN}),
    "P4b.3": dict(claim="The window effect: 4,324 SG flags have 2p + 1 <= 1,000,100 (P4's recorded value, equal to the safe-prime count) and 3,422 have a larger partner.", rids=FAM[:2], window="p <= 10^6", edge={"family": "SG", "lanes": LN}),
    "P4b.4": dict(claim="The other seven flags of P4.3b recomputed in the full table equal P4's recorded values; only the SG flag was affected.", rids=FAM, window="p <= 10^6", edge={"family": "twin", "lanes": LN}),
    "P4b.5": dict(claim="The eight flags on W = primes 17 <= p <= 10^6 equal the counts printed by P5.2b.", rids=FAM[:2], window="17 <= p <= 10^6", edge={"family": "SG", "lanes": LN}),
    "P4b.6": dict(claim="Forcing statements over all 7,746 SG flags: p > 3 has p = 2 mod 3 and p > 5 has p mod 5 in {1, 3, 4}.", rids=FAM[1:3], window="7,746 SG primes", edge={"family": "SG", "lanes": ["3", "5"]}),
}
dag = [{"id": "P4b-D1", "claim": "P4's recorded SG count of 4,324 in the 'flags' line is the pair count; the flag count the P4 preregistration defines is 7,746.", "test": "P4b.2-P4b.4", "inputs": "sieve to 2,000,003",
        "gate": "exact counts and an independent recount", "status": "PASS", "next": "none for P4 (its gates never used the SG flag count); tests/P4/ERRATUM_2026-12-31.md points here"}]
fr = ["F1. The preregistration says '(32,787 numbers)' for range(20001, 2000004, 61); the exact size is 32,460. A counting slip in a stated size, not in a gate. The registered text is not edited.",
      "F2. Source of the finding: the automated reviewer of PR 40 (comment on tests/P4/run.py line 142). It was checked against the code first. P4 itself is not edited; its result.json says 'SG 4324 pairs', which is right for pairs."]
build("P4b", "Sophie Germain flags for p <= 10^6 with the partner searched through 2,000,003 (follow-up to P4.3b)", "offline exact-integer batch", sp, dag, fr)
