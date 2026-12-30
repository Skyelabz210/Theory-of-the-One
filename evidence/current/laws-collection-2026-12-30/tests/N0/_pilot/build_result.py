# Builds S/tests/N0/result.json from out.txt (verbatim excerpts) and the hand-written parts below.  Not part of the test; run after the runner.
import hashlib, json, re, sys

D = "/tmp/claude-0/s/331309591101/scratchpad/tests/N0"
out = open(D + "/out.txt", encoding="utf-8").read()
lines = out.splitlines()
meta = json.load(open(D + "/run_meta.json"))
SHA = hashlib.sha256(open(D + "/prereg.md", "rb").read()).hexdigest()
assert SHA == meta["prereg_sha256"], "prereg hash differs from the run's hash"

G = {}
for l in lines:
    m = re.match(r"GATE (\S+) (PASS|FAIL): (.*)$", l)
    if m:
        G[m.group(1)] = (m.group(2), m.group(3), l)
NODE = {}
for l in lines:
    m = re.match(r"NODE (N0\.\d) (PASS|FAIL) ", l)
    if m:
        NODE[m.group(1)] = m.group(2)
assert sorted(NODE) == ["N0.%d" % i for i in range(1, 8)], NODE


def g(gid, cut=None):
    """Verbatim gate line (without the leading 'GATE '), optionally cut before a marker."""
    st, text, line = G[gid]
    s = line[len("GATE "):]
    if cut:
        assert cut in s, (gid, cut)
        s = s[:s.index(cut)].rstrip(" ;")
    assert ("GATE " + s) in out
    return s


def rec(prefix, cut=None):
    for l in lines:
        if l.startswith("RECORD " + prefix):
            s = l[len("RECORD "):]
            if cut:
                assert cut in s
                s = s[:s.index(cut)].rstrip(" ;")
            assert ("RECORD " + s) in out
            return s
    raise KeyError(prefix)


def ln(prefix):
    """A verbatim indented output line starting with the given text (after stripping leading blanks)."""
    for l in lines:
        if l.strip().startswith(prefix):
            assert l.strip() in out
            return l.strip()
    raise KeyError(prefix)


def status(nid):
    return "PASS" if NODE[nid] == "PASS" else "FAIL"


def join(*xs):
    return " || ".join(xs)


RUN_NOTE = "run_meta.json: rc %d, %d ms, started %s, registered %s; WINDOW MODE: FULL (no sampling flag, no shard)" % (meta["rc"], meta["ms"], meta["run_started"], meta["registered_at"])

criteria = []

criteria.append({
    "id": "N0.1",
    "claim": "T21 baseline: the 30,030 primary addresses of S6 map one-to-one onto distinct six-tuples (x mod 2, 3, 5, 7, 11, 13); every residue pattern over every lane subset occurs the expected number of times; Lane 1 (x mod 1) adds no coordinate; dropping any one prime lane collapses the address space to 30,030/p (negative control that the distinctness gate can fail, 6 of 6 mutants)",
    "rids": ["U03-fifth-operator:0091", "U03-fifth-operator:0095", "U03-fifth-operator:0011", "U03-fifth-operator:0001", "U03-fifth-operator:0002", "U05-fifth2-offbyone:0013"],
    "status": status("N0.1"),
    "window": "every x in [0, 30030) for the tuple counts; Lane 1 arithmetic on all x in [-30030, 30030); all 63 non-empty lane subsets (96,767 subset-pattern pairs); six single-lane drops (offline exact-integer parts of the CRAM run; the contract's own tuple check is also in the preflight: 'distinct primary tuples 30030')",
    "observed": join(g("N0.1a"), g("N0.1b"), g("N0.1c"), ln("drop lane  2:"), ln("drop lane 13:"), g("N0.1d"), rec("N0.1e")),
    "note": "Holds for the whole address range; nothing sampled. The 210,210 of the source is reproduced only as a computed reconciliation (7 passes x 30030, six prime drops = 180180; RECORD N0.1e); what the ledger run T21 enumerated is not observed because the ledger is absent from the repository (DAG N0-H1, N0-H2)."
})

criteria.append({
    "id": "N0.2",
    "claim": "The four mandatory controls (T05 incompatible pair, T08b single-tray step, O8 foreign-source splice, T03f off-by-one) pass with zero violations on the contract for SIX = (260, 365, 584, 819, 242, 1332) and for FIVE = (260, 365, 584, 819, 242), printed before any data; and each control can fail: with its guard switched off in a private copy of the contract text run_controls raises",
    "rids": ["U03-fifth-operator:0115", "U03-fifth-operator:0116", "U03-fifth-operator:0117", "U03-fifth-operator:0118", "docs-root-01:0079", "docs-root-01:0081", "docs-root-01:0082", "docs-root-01:0083", "docs-root-01:0084", "U05-fifth2-offbyone:0064"],
    "status": status("N0.2"),
    "window": "the contract's own control windows (T05, T08b at x = 12345; O8 against foreign x = 54321; T03f over range(-100000, 100000, 97) = 2062 states plus 34 states s * 10^n, n = 9..57 step 3, s = +-1, all past the first lift = 2096 states); tight-tag accounting on the same 2096 states; guard-off copies for both schedules; T08b-mutant sweep over range(0, 30030, 97) = 310 states x every sister",
    "observed": join(ln("all four controls ran and passed"), g("N0.2a-SIX", cut="; other entries"), g("N0.2a-FIVE", cut="; other entries"), ln("SIX class P reading +1"), ln("SIX class P+1 reading +1"), ln("SIX class P-1 reading +1"), ln("SIX class adj+1            lifted=False"), ln("SIX class adj+1            lifted=True"), ln("SIX class low+1            lifted=False"), ln("SIX class low+1            lifted=True"), g("N0.2b-SIX"), g("N0.2b-FIVE"), g("N0.2c1-SIX"), g("N0.2c2-SIX"), g("N0.2c3-SIX"), g("N0.2c4-SIX"), g("N0.2c4-FIVE"), rec("N0.2c table SIX: guard lane_vs_shell"), rec("N0.2c table SIX: guard primary_lock"), rec("N0.2c table SIX: guard pairwise_lock"), rec("N0.2c table SIX: guard lifted_lock")),
    "note": "Holds on both schedules. Observation (not a claim of the source): with the primary lock alone, the pairwise lock alone or the lane-versus-shell consistency check alone switched off, run_controls still returns all four controls passed, so the four controls do not exercise the lane-versus-shell guard and the two phase locks cover each other (FRICTION F10; N0.6e shows what the lane guard guards). The contract's T03f control accepts either gate through the loose tag 'gate 4 (T0'; the tight accounting above shows which gate refuses which class (FRICTION F8)."
})

criteria.append({
    "id": "N0.3",
    "claim": "Single-lane fault signatures: for all 1,051,050 single-lane faults of each schedule (every x in [0, 30030), every lane p of S6, every u in 1..p-1) the set of sisters whose phase lock fails equals the stated set of lane p; for SIX the six sets {260, 584, 242, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819} are pairwise distinct (15 of 15 pairs) and the decoder is unique and correct for every fault; the contract's State.admit() refuses every fault at (T05) naming the first guarded sister; with 1332 removed (FIVE, the localization control) lanes 3 and 7 coincide ({819}) and the decoder is ambiguous for exactly 240,240 faults",
    "rids": ["U03-fifth-operator:0093", "U03-fifth-operator:0103", "U03-fifth-operator:0082", "U03-fifth-operator:0067", "U03-fifth-operator:0025", "U03-fifth-operator:0026", "U03-fifth-operator:0113"],
    "status": status("N0.3"),
    "window": "single-lane faults: all 30030 addresses x 35 (lane, u) pairs = 1,051,050 per schedule, no sampling; double-lane faults: x in range(0, 30030, 101) (298 addresses) x 462 (u, w) pairs per address = 137,676 of the 13,873,860 double-lane faults (a stride window, not exhaustive)",
    "observed": join(ln("faults per schedule"), g("N0.3a-SIX"), g("N0.3b-SIX"), g("N0.3c-SIX"), g("N0.3d-SIX"), g("N0.3e-SIX"), g("N0.3f-SIX"), g("N0.3a-FIVE"), g("N0.3b-FIVE"), g("N0.3c-FIVE"), g("N0.3e-FIVE"), g("N0.3f-FIVE"), g("N0.3m-swap_lanes_3_and_7"), g("N0.3m-1332_added_to_lane_13"), g("N0.3m-819_added_to_lane_11"), g("N0.3cal")),
    "note": "Holds. Not observed: the full double-lane window (13,873,860 faults), triple-lane faults, and faults that also corrupt a sister reading; the stride-101 double-lane window shows aliasing of double faults onto single-lane signatures (SIX: lane pairs (2, 11), (3, 7), (7, 13); FIVE additionally (3, 13); the full union table is printed as RECORD N0.3f), so localization is a statement about single-lane faults only (DAG N0-H6). The fault model is the brief's: g' = x + e_p * u (mod M), confined to lane p; calibration against the source's own count (a single sister A = 11 misses 750,750 of 1,051,050) is printed in N0.3cal."
})

criteria.append({
    "id": "N0.4",
    "claim": "Coverage gate and capacity: the contract Config accepts SIX and FIVE (union of primes of gcd(M, A) = S6, lanes 2 and 11 hooked); R = lcm(A/gcd(M, A)) = 9,636 and L = M * R = 289,369,080 for FIVE (356,532 and 10,706,655,960 for SIX) by three methods; the contract's Config.R is a different number (it also folds in 30,031 and 30,029); the coverage gate fails and names the missing primes when 242 (names 11) or 819 (names 3 and 7 in FIVE, 7 in SIX) is dropped; and when the gate is skipped the unguarded lane's faults pass the lock gate and are caught only by the end-to-end defect check",
    "rids": ["U03-fifth-operator:0025", "U03-fifth-operator:0026", "U03-fifth-operator:0034", "U03-fifth-operator:0111", "U03-fifth-operator:0112", "U03-fifth-operator:0119", "U05-fifth2-offbyone:0055", "U05-fifth2-offbyone:0056", "docs-root-01:0032", "docs-root-01:0050", "docs-root-01:0051", "docs-root-01:0052"],
    "status": status("N0.4"),
    "window": "SIX and FIVE; all 64 subsets of SIX; six least-larger-coprime swaps per schedule; over all 1,051,050 faults per schedule for the three coverage-skipping mutants (FIVE minus 242, FIVE minus 819, SIX minus 819) and for the two complete schedules with the defect guard off",
    "observed": join(g("N0.4a-SIX"), g("N0.4b-SIX"), g("N0.4c-SIX"), g("N0.4a-FIVE"), g("N0.4b-FIVE"), g("N0.4c-FIVE"), ln("FIVE without 242"), ln("FIVE without 819"), ln("SIX without 242"), ln("SIX without 819"), g("N0.4d"), g("N0.4e-FIVE_minus_242"), g("N0.4f-FIVE_minus_242"), g("N0.4e-FIVE_minus_819"), g("N0.4f-FIVE_minus_819"), g("N0.4e-SIX_minus_819"), g("N0.4f-SIX_minus_819"), g("N0.4f-complete-SIX"), g("N0.4f-complete-FIVE")),
    "note": "Holds. The brief's 'dropping 819 names {3, 7}' is the FIVE case; with 1332 present only 7 is named (FRICTION F4). Two different R exist (FRICTION F3). The contract's explicit 'lane not hooked' branch is unreachable after the S6 coverage check (0 occurrences over 64 subsets, FRICTION F6). Missing-guard behaviour: the lock gate (T05) is blind to the unguarded lane (0 of 300,300 / 240,240 / 180,180 refused there) while the 30029 reading refuses all of them at (T03f); with the defect guard also off they are admitted, so the coverage gate protects lock-level localization and the defect check protects end-to-end refusal (DAG N0-H5). Every swap and drop is a negative control; the Safe Basis is untouched."
})

criteria.append({
    "id": "N0.5",
    "claim": "Zero violations on clean states and under the Update Law (T08): State.ingest raises for none of the 30,030 clean addresses of either schedule, boundary_X() = x and K_signed() = 0 on all of them, on 206 signed states crossing the first lift and on 63 edge states of the lift boundary; every step_add (all trays move by the same map, the star pair lifts itself) is admitted and boundary_X() = x + v; the plain/lifted boundary falls at 450,900,450 and -450,870,421",
    "rids": ["U03-fifth-operator:0092", "U03-fifth-operator:0083", "docs-root-01:0068"],
    "status": status("N0.5"),
    "window": "every x in [0, 30030) for both schedules; 206 signed states (c * (M(M+1)//8) + r, c in -24..24, r in -1, 0, 1, 12345; s * 10^n, n = 12, 21, 30, 45, 57, s = +-1); 63 edge states around 15015*M, -15014*M, -15015*M; steps v in (1, -1, 2, 30030, 30031, -30030, 450915465, 901830930, 10^12) for SIX = 270,270 steps and (1, 30030, 901830930) for FIVE = 90,090 steps over all addresses; 252 edge steps per schedule; four chains of 500 steps per schedule (closed-form oracle x + i*v)",
    "observed": join(g("N0.5a-SIX"), g("N0.5c-SIX"), g("N0.5b-SIX"), g("N0.5d-SIX"), g("N0.5e-SIX"), g("N0.5f-SIX"), g("N0.5g-SIX"), g("N0.5a-FIVE"), g("N0.5c-FIVE"), g("N0.5b-FIVE"), g("N0.5d-FIVE"), g("N0.5f-FIVE"), g("N0.5g-FIVE"), rec("N0.5 address steps")),
    "note": "Holds. Not observed: states beyond 10^57 (second lift not reached), sequences longer than 500 steps, and any step that is not a single common integer shift. The canary (sister 260 wrong by +1, 30 of 30 refused at T05 per schedule) shows the sweep can fail."
})

criteria.append({
    "id": "N0.6",
    "claim": "The source's literal control forms, tray by tray: (a) any wrong sister reading is refused (0 admitted) and the gate that refuses it follows a lock-visible modulus rule (T05 if Lambda_A does not divide the error, else T03f); (b) T08b single-tray step: refused at T05 or T03f for every step v not divisible by the sister's own modulus, admitted only when A divides v (the tray did not move); (c) O8 foreign-source and stale-event splices are refused at (O8) for 100%, forged binding is caught at (T03f) when the values differ; (d) +-1 mutants on every tray: sisters at T05, the 30031 and 30029 readings at T03f, prime lanes and the shell at T05, 0 admitted; (e) the lane-versus-shell guard is what refuses prime-lane +-1 mutants (24,744 of 24,744 admitted when it is off); (f) the T03f toy-ring count 26,040 of 26,040",
    "rids": ["U03-fifth-operator:0116", "U03-fifth-operator:0117", "U03-fifth-operator:0118", "U03-fifth-operator:0087", "U05-fifth2-offbyone:0064", "docs-root-01:0081", "docs-root-01:0082", "docs-root-01:0083", "docs-root-01:0084"],
    "status": status("N0.6"),
    "window": "(a) range(-60000, 60000, 1201) = 100 states plus 12 lifted states s * 10^n (n = 9, 12, 21, 30, 45, 57; s = +-1), every sister, every delta in 1..A-1; (b) range(-60000, 60000, 6007) = 20 states, every sister, every v in 1..A; (c) range(0, 30030, 97) = 310 states x foreign x+30030, x+30031, x+30029, x+1 on the 30031 and 30029 readings = 2480 splices; (d) range(-100000, 100000, 97) = 2062 states, +-1 on every tray; (e) same 2062 states; (f) the toy ring M = 30, A = 31, a in (4, 6, 10, 12), X in [0, 930) (offline exact-integer, not a basis)",
    "observed": join(g("N0.6a-SIX-plain"), g("N0.6a-SIX-lifted"), g("N0.6b-SIX"), g("N0.6c-SIX"), g("N0.6d-SIX"), g("N0.6e-SIX"), g("N0.6a-FIVE-plain"), g("N0.6a-FIVE-lifted"), g("N0.6b-FIVE"), g("N0.6c-FIVE"), g("N0.6d-FIVE"), g("N0.6e-FIVE"), g("N0.6f")),
    "note": "Holds on the windows. The Lambda rule used for the gate classes of (a) and (b) is this test's own prediction rule (prereg section 2), not a statement of the source; it had 0 mismatches over 359,600 + 43,152 + 72,040 SIX and 226,500 + 27,180 + 45,400 FIVE cases. The 'admitted' cases of (b) are expected: a tray that moves by a multiple of its own modulus has not moved (SIX 120 = 20 states x 6 sisters, FIVE 100). The T03f-only cases are lock-compatible heterogeneous updates (same map on Z/d, different on Z/A), refused by the defect check, not by the phase lock (FRICTION F14). The independent defect function does not read prime-lane readings (recorded). 26,040 is the toy-ring count (FRICTION F11); the contract's T03f window on S6 counts 4,294 mutants (N0.2)."
})

criteria.append({
    "id": "N0.7",
    "claim": "Lane to controls matrix (computed): for every lane p of S6 a lane-p fault is refused at the lock gate (T05) for 100% of its faults and by the defect witness (the 30029 view) for 100% of 1,051,050 faults, never by O8; a stale single-tray reading (T08b, v = 1, event unchanged) shows a lock mismatch at lane p exactly in the sisters of the stated signature of p; Lane 1, carried by the contract as the event/epoch tag, is guarded by O8 only: tag-only mutants are refused at (O8) for 100% (9,300 of 9,300 SIX, 8,680 of 8,680 FIVE) while the independent lock and defect evaluations fire for none, and on a copy with the binding guard off all are admitted; Config refuses a declared modulus 1",
    "rids": ["U03-fifth-operator:0093", "U03-fifth-operator:0082", "U03-fifth-operator:0083", "U03-fifth-operator:0002", "docs-root-01:0043", "docs-root-01:0061"],
    "status": status("N0.7"),
    "window": "all 30030 addresses x 35 (lane, u) pairs = 1,051,050 faults per schedule for the lane rows; stale-reading localization at all 30030 addresses for each of the six lanes; Lane 1 tag-only mutants on base states range(0, 30030, 97) = 310 states x every reading (adj, low, shell, each sister, each lane) x two tag changes (foreign source; stale event)",
    "observed": join(ln("SIX lane  2:"), ln("SIX lane  7:"), ln("SIX lane 11:"), g("N0.7a-SIX"), rec("N0.7 SIX lane 7: histogram"), rec("N0.7 SIX lane 11: histogram"), g("N0.7b-SIX"), ln("FIVE lane  3:"), ln("FIVE lane  7:"), g("N0.7a-FIVE"), g("N0.7b-FIVE"), g("N0.7c")),
    "note": "Holds. 'at 180180 of 180180 addresses per lane' in the printed gate text counts address-lane pairs (30030 per lane x 6 lanes), the per-lane rows print 30030 of 30030. The reading of Lane 1 as the event/epoch tag is the contract's (docs-root-01:0043 calls it Claude's reading of 'hook Lane 1'); the test shows what the contract does with the tag, not what the source intends by Lane 1 (DAG N0-H3)."
})

conn = []


def C(rid, lanes, basis, test, result, window, note=None, family=None):
    e = {"lanes": [str(x) for x in lanes]} if lanes is not None else {"family": family}
    c = {"rid": rid, "edge": e, "basis": basis, "test": test, "result": result, "window": window}
    if note:
        c["note"] = note
    conn.append(c)


SIGS = {2: "{260, 584, 242, 1332}", 3: "{819, 1332}", 5: "{260, 365}", 7: "{819}", 11: "{242}", 13: "{260, 819}"}
W_FAULT = "all 30030 addresses x all u in 1..p-1 (single-lane faults of lane p), both schedules"
for p in (2, 3, 5, 7, 11, 13):
    nf = 30030 * (p - 1)
    C("U03-fifth-operator:0093", [p], "COMPUTED", "N0.3", "holds",
      W_FAULT + " (%d faults)" % nf,
      "lane %d -> failing sisters %s (SIX) for %d of %d faults; the source states the same set" % (p, SIGS[p], nf, nf) + ("; in FIVE (no 1332) lanes 3 and 7 both give {819}" if p in (3, 7) else ""))
C("U03-fifth-operator:0093", [2, 3, 5, 7, 11, 13], "STATED", "N0.3", "holds",
  "the six sets stated by the source are the six computed sets (N0.3a to N0.3e, SIX)",
  "source quote: \"single-lane fault signatures across {2, 3, 5, 7, 11, 13} must be pairwise distinct ({260, 584, 242, 1332}, {819, 1332}, {260, 365}, {819}, {242}, {260, 819})\"")
CTRL = {2: "260 mod 130", 3: "819 mod 273", 5: "260 mod 130", 7: "819 mod 273", 11: "242 mod 22", 13: "260 mod 130"}
for p in (2, 3, 5, 7, 11, 13):
    C("U03-fifth-operator:0082", [p], "COMPUTED", "N0.7", "holds",
      W_FAULT + (" (%d faults)" % (30030 * (p - 1))),
      "lane %d fault: refused at (T05) for 100%% (first refusal 'sister %s'), defect witness (30029 view) fires for 100%%, (O8) for 0; stale single-tray reading shows a lock mismatch at lane %d in sisters %s" % (p, CTRL[p], p, SIGS[p] if p != 3 and p != 7 else ("{819, 1332} (SIX), {819} (FIVE)" if p == 3 else "{819}")))
C("U03-fifth-operator:0002", [1], "COMPUTED", "N0.7", "holds",
  "tag-only mutants on 310 base states x every reading x 2 tag changes (9300 SIX, 8680 FIVE)",
  "Lane 1 (event/epoch tag) -> O8 binding: refused at (O8) 100%; lock and defect evaluations fire 0; admitted when the binding guard is off. The contract's reading of Lane 1 as a tag is its own (docs-root-01:0043)")
C("U03-fifth-operator:0002", [1], "COMPUTED", "N0.1", "holds",
  "x in [-30030, 30030)",
  "x mod 1 = 0 and x // 1 = x for all 60060 x; six-tuples with and without x mod 1 are the same 30030; Config refuses modulus 1 at gate 1 (N0.7c)")
C("docs-root-01:0043", [1], "STATED", "N0.7", "holds",
  "contract text",
  "source quote (docs-root-01:0043): \"Lane 1 (time): carried here as the event/epoch tag every reading must share (Claude's reading of \"hook Lane 1\").\"")
for p in (2, 3, 5, 7, 11, 13):
    C("U03-fifth-operator:0011", [p], "COMPUTED", "N0.1", "holds",
      "all x in [0, 30030), tuple over the five other lanes",
      "dropping lane %d leaves %d distinct tuples (30030 / %d), every fibre has %d members, x = 0 and x = %d share a fibre; the distinctness gate FAILs for this mutant (negative control only)" % (p, 30030 // p, p, p, 30030 // p))
C("U03-fifth-operator:0119", [11], "COMPUTED", "N0.4", "holds",
  "SIX and FIVE, drop 242 / swap 242 -> 251",
  "lane 11 is guarded only by 242: removing it names missing [11]; with the coverage gate skipped its 300,300 faults (FIVE minus 242) pass the lock gate and are refused only at (T03f)")
C("U03-fifth-operator:0119", [7], "COMPUTED", "N0.4", "holds",
  "SIX and FIVE, drop 819 / swap 819 -> 821",
  "lane 7 is guarded only by 819: removing it names [7] in SIX and [3, 7] in FIVE (1332 guards lane 3 in SIX); SIX minus 819 skipped coverage: 180,180 lane-7 faults pass the lock gate, refused only at (T03f)")
C("U03-fifth-operator:0119", [3], "COMPUTED", "N0.4", "holds",
  "FIVE (no 1332)",
  "lane 3 is guarded only by 819 in FIVE (by 819 and 1332 in SIX); FIVE minus 819 skipped coverage: 60,060 lane-3 and 180,180 lane-7 faults pass the lock gate, refused only at (T03f)")
C("U03-fifth-operator:0112", [2, 3, 5, 7, 11, 13], "COMPUTED", "N0.4", "holds",
  "SIX and FIVE; brute force over t = 1, 2, ...",
  "M -> R, L: R(FIVE) = 9636, L = 289,369,080 = lcm(M, 260, 365, 584, 819, 242); R(SIX) = 356532, L = 10,706,655,960; the contract's Config.R(FIVE) = 8,689,753,462,764 = 9636 * 30031 * 30029 is a different quantity")
C("U03-fifth-operator:0082", [2, 3, 5, 7, 11, 13], "COMPUTED", "N0.6", "holds",
  "range(-100000, 100000, 97), 2062 states x +-1 on every prime-lane reading",
  "the lane-versus-shell consistency check is what refuses prime-lane +-1 mutants: 24,744 of 24,744 refused at (T05) by the contract and 24,744 of 24,744 admitted by a copy with that check off; none of the four mandatory controls exercises it")
C("U03-fifth-operator:0093", [2, 11], "COMPUTED", "N0.3", "holds",
  "x in range(0, 30030, 101) x all (u, w) of the pair (stride window, not exhaustive)",
  "double-lane faults on lanes (2, 11): failing set = {242, 260, 584, 1332} = the single-lane signature of lane 2 (SIX and FIVE: {242, 260, 584}); the double fault is read as a lane-2 fault")
C("U03-fifth-operator:0093", [3, 7], "COMPUTED", "N0.3", "holds",
  "x in range(0, 30030, 101) x all (u, w) of the pair (stride window, not exhaustive)",
  "double-lane faults on lanes (3, 7): union = {819, 1332} = the signature of lane 3 in SIX; in FIVE the union {819} equals both the lane-3 and the lane-7 signature")
C("U03-fifth-operator:0093", [7, 13], "COMPUTED", "N0.3", "holds",
  "x in range(0, 30030, 101) x all (u, w) of the pair (stride window, not exhaustive)",
  "double-lane faults on lanes (7, 13): union = {260, 819} = the single-lane signature of lane 13 (SIX and FIVE); FIVE also aliases lanes (3, 13) onto lane 13")

dag = [
    {"id": "N0-H1", "claim": "The ledger T01..T49 that the source cites (T21: 210,210 checks; T30: 1,051,050 faults with 750,750 missed by A = 11; T03f: 26,040 mutants; T06i, T07, T07s exhaustive counts) exists as run records in the repository or the uploads, so that its enumerated counts can be compared with this run",
     "test": "search the repository and uploads for the ledger or run logs (git grep -w at HEAD 4f1ea6198712233ea602472cf4925887bbb9adc7 finds 0 files for T21, T07s, T06i and T30); then compare the counts line by line with N0.1 (15015 / 10010 / 6006 / 4290 / 2730 / 2310; 210210 vs 180180), N0.3cal (300300 detected, 750750 missed) and N0.6f (26040)",
     "inputs": "source doc lines 38-45, 239-242, 307-309, 374-376; repository at HEAD 4f1ea61; the recomputed counts of out.txt",
     "gate": "pass: a run record is found and every count it records equals the recomputed one; fail: a recorded count differs from its recomputed value (then the difference is reported as a FRICTION with both numbers)",
     "status": "BLOCKED", "next": "ask the owner for the T01..T49 ledger export or run logs; until then the statements themselves are tested directly and each recomputed count equals the number the source states (N0.1, N0.3cal, N0.6f)"},
    {"id": "N0-H2", "claim": "The source's 210,210 T21 checks decompose as seven passes of 30,030 addresses (six prime drops plus the drop of Lane 1, which collapses nothing), the six prime drops alone being 180,180",
     "test": "N0.1d and RECORD N0.1e: run the six prime drops and the Lane 1 drop on all 30030 addresses",
     "inputs": "x in [0, 30030); lanes S6; x mod 1",
     "gate": "pass: 7 x 30030 = 210210 evaluations, 6 x 30030 = 180180 for the prime drops, the Lane 1 pass keeps 30030 distinct tuples; fail: the Lane 1 drop collapses anything or the counts differ",
     "status": "PASS", "next": "this is a computed reconciliation; confirm against the ledger run when N0-H1 is unblocked (what the ledger enumerated is not observed)"},
    {"id": "N0-H3", "claim": "Lane 1 is carried by the contract as the event/epoch tag every reading must share, not as a modulus (x mod 1 = 0 carries zero phase), so the config (S6, Lane 1, A_ADJ) adds the O8 binding and no address coordinate",
     "test": "N0.1c (x mod 1 = 0 and the tuple count is unchanged), N0.7b (tag-only mutants), N0.7c (Config refuses modulus 1)",
     "inputs": "AGENTS.md reference module sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea; register docs-root-01:0043 (the contract calls this reading Claude's), U03-fifth-operator:0002",
     "gate": "pass: 30030 distinct tuples with and without x mod 1; tag-only mutants refused at (O8) 9300 of 9300 (SIX) and 8680 of 8680 (FIVE) with 0 lock or defect firings and all admitted when the binding guard is off; Config refuses modulus 1; fail: any tag-only mutant admitted by the genuine contract or a modulus-1 declaration accepted",
     "status": "PASS", "next": "observed for the contract's reading only; the owner's 22 Dec 2026 clarification (project memory note project_cram_instance_contract.md, not a repository file) resolves Lane 1 = Time with x mod 1 = 0 (trivial modulus, winding equals X), which N0.1c reproduces arithmetically, while the contract module refuses modulus 1 at gate 1 and carries Lane 1 as the tag; ask the owner which form the config (S6, Lane 1, A_ADJ) should use in the module; no test in this window can decide intent"},
    {"id": "N0-H4", "claim": "The sister 1332 is what separates lanes 3 and 7: without it the single-lane signatures of lanes 3 and 7 are both {819}",
     "test": "N0.3 on FIVE versus SIX: pairwise distinctness of the six signatures and decoder ambiguity over all 1,051,050 faults",
     "inputs": "SIX = (260, 365, 584, 819, 242, 1332); FIVE = SIX without 1332; all single-lane faults",
     "gate": "pass: SIX has 15 of 15 distinct pairs and a unique correct decoder for 1051050 faults; FIVE has exactly one coinciding pair (3, 7) and is ambiguous for 240240 faults (lane 3: 60060, lane 7: 180180); fail: any other coinciding pair, or an ambiguity in SIX",
     "status": "PASS", "next": "leave-one-out of each other sister (260, 365, 584, 819, 242) for pairwise distinctness of the six signatures, as the first step of the sequential atom-removal test N1"},
    {"id": "N0-H5", "claim": "The coverage gate protects lock-level localization and not end-to-end refusal: a lane that no sister guards is invisible to the phase locks but its faults are still refused by the defect check on the 30029 reading",
     "test": "N0.4e and N0.4f: coverage gate skipped (Config subclass) for FIVE minus 242, FIVE minus 819, SIX minus 819, over all faults; then the defect guard switched off in a private copy",
     "inputs": "1,051,050 faults per schedule; mutants: Config subclass without the coverage gate, copy of the contract text with the defect guard off",
     "gate": "pass: unguarded-lane faults refused at (T05) for 0 and at (T03f) for all (300300; 240240; 180180), guarded-lane faults at (T05) for all (750750; 810810; 870870), unguarded-lane faults admitted for all when the defect guard is also off; fail: any unguarded-lane fault refused by the lock gate or any guarded-lane fault not refused",
     "status": "PASS", "next": "the sequential atom-removal test N1 (remove sisters one at a time from the full schedule and record which lanes lose lock coverage and which faults only the 30029 or 30031 view catches)"},
    {"id": "N0-H6", "claim": "Double-lane faults alias single-lane signatures (the union of two signatures can equal a third lane's signature), so fault localization by signature is a single-fault statement",
     "test": "N0.3f: x in range(0, 30030, 101), every lane pair, every (u, w)",
     "inputs": "298 addresses x 462 (u, w) pairs = 137,676 double-lane faults per schedule (of 13,873,860)",
     "gate": "pass: the failing set equals the union of the two single-lane signatures for all 137676 faults, and the union table is printed; fail: any double fault whose failing set differs from the union",
     "status": "PASS", "next": "run the full double-lane window (30030 x 462 = 13,873,860 faults, set algebra, a few minutes) as a follow-up test; triple-lane faults; faults that also corrupt one sister reading"},
    {"id": "N0-H7", "claim": "The source's T03f count 26,040 of 26,040 is the toy-ring count (M = 30, A = 31, a in {4, 6, 10, 12}; 930 x (3 + 5 + 9 + 11)) of repository claim A23 and not a count over S6; the contract's T03f window on S6 has 4,294 mutants",
     "test": "N0.6f (toy ring, offline exact-integer) and N0.2a (the contract's T03f window)",
     "inputs": "evidence/current/compendium-audit/claims.json claim A23; the contract's run_controls report",
     "gate": "pass: 930 pairs (g, s) realized, authentic D_a = 0, 26040 of 26040 wrong readings refused (7440 of 7440 for +-1), and the contract reports 4294/4294 for both schedules; fail: any wrong reading with D_a = 0 or a differing contract count",
     "status": "PASS", "next": "confirm in the ledger (N0-H1) that T03f's 26,040 refers to the toy ring; until then both counts are recorded for their own windows"},
    {"id": "N0-D8", "claim": "A control that exercises the lane-versus-shell consistency guard (a prime-lane +-1 reading with the shell unchanged must be refused at T05) closes the gap seen in the four mandatory controls: none of them fails when that guard is removed",
     "test": "add the control in a private copy of the contract text (never in the repository) and run it against the genuine contract and against copies with each single guard off (the single-guard table of N0.2c, N0.6e)",
     "inputs": "AGENTS.md reference module sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea; the 24744 prime-lane +-1 mutants of N0.6d",
     "gate": "pass: the genuine contract passes the new control and a copy with the lane-versus-shell guard off fails it (prime-lane mutants admitted 24744 of 24744 without the guard); fail: the control passes on the copy",
     "status": "PENDING", "next": "report to the owner as a statement about the control set (the law, the program and the basis are untouched); the contract is read only here, so the added control is a proposal"},
]

frictions = [
    "F1 The ledger T01..T49 cited by the source is not in the repository: git grep -w at HEAD 4f1ea6198712233ea602472cf4925887bbb9adc7 finds 0 files for T21, T07s, T06i and T30; the names T05, T08b, T03f, O8 occur in 92, 77, 99 and 94 files as the contract's control names and replay receipts, and T03f also names claim A23. The statements themselves are tested (N0.1, N0.3cal, N0.6f); the ledger is carried as DAG N0-H1 (BLOCKED).",
    "F2 Three different lists of 'the four gates or controls': the Baseline text lists (O8, T05, T03f, T08); Phase 4 lists (T08b single-tray step, T03f, O8, incomplete coverage); the contract's run_controls reports T05, T08b, O8, T03f and treats coverage as configuration gate 3. This test follows the contract, runs coverage as gate 3 (N0.4d) and the update law T08 in N0.5 and N0.6b.",
    "F3 Two different R: the source's R = lcm(A_i / gcd(M, A_i)) = 9,636 for the five-sister schedule (356,532 with 1332), and the contract's Config.R, which also folds in A_ADJ = 30,031 and A_LOW = 30,029 (FIVE 8,689,753,462,764 = 9636 * 30031 * 30029; SIX 321,520,878,122,268), printed by the preflight as 'readability: R'. Both are verified (N0.4b, N0.4c); neither claim changes.",
    "F4 The brief's 'dropping 819 names {3, 7}' holds for the five-sister schedule (FIVE: missing [3, 7]); with 1332 in the schedule (SIX) only lane 7 is named because 1332 guards lane 3. The source's Phase 4 text (U03-fifth-operator:0119) is the FIVE case. Both names are printed (N0.4d).",
    "F5 210,210 = 7 x 30,030 while the six prime drops are 6 x 30,030 = 180,180: the source's T21 count includes a seventh pass (Lane 1, which collapses nothing); reconciled by computation only (RECORD N0.1e, DAG N0-H2).",
    "F6 The contract's explicit 'lane 2 / lane 11 not hooked' branch cannot fire once the S6 coverage check passes: over all 64 subsets of SIX the message occurs 0 times (12 subsets pass, 52 fail with the coverage message).",
    "F7 The source's Test 3B lists pairwise sister locks 'mod 4, mod 9, mod 13, mod 5, mod 2, mod 73' for the schedule {260, 365, 584, 819, 242} (U03-fifth-operator:0113); the five-sister pairwise gcds are 5, 4, 13, 2, 2, 73 (all other pairs 1), and 9 = gcd(819, 1332) appears only when 1332 is in the schedule (the six distinct SIX values 2, 4, 5, 9, 13, 73 are exactly the source's list). The 'mod 11/121 lock' of the Drop-Lane-11 text is not a lock of this schedule: 242 = 2 * 11^2 meets M in 22 and no pairwise gcd is 121 (pairwise gcd table printed in out.txt).",
    "F8 The contract's T03f control passes if either gate refuses (loose tag 'gate 4 (T0'); tight accounting over its 2096-state window shows the split: +1 on the 30029 reading refused at (T03f) for 2096 of 2096; +1 on the 30031 reading at (T03f) for 2062 and at (T05), by the lifted-shell lock, for 34; +1 on the lifted shell reading P at (T05) for 34; +1 on P+1 and on P-1 at (T03f) for 34 each (N0.2b); the control counts 4294 = 2062 x 2 + 34 x 5 mutants. Of these, 4226 fire the defect check itself and 68 (34 on the 30031 reading, 34 on P, all in lifted states) are refused by the T05 lifted-shell lock (with the defect guard off 4226 of 4294 are admitted, N0.2c3); the owner's 22 Dec 2026 harness requirement recorded in the project memory note (each control must fire its own check and not be masked by T05) is met by 4226 of the 4294.",
    "F9 The source's config names A_ADJ = 30,031 only; the contract's Config also carries A_LOW = 30,029 (the P - 1 orientation, the witness) in every configuration (U03-fifth-operator:0090); this run keeps both, and 30029 is the view that refuses every unguarded-lane fault in N0.4e.",
    "F10 None of the four mandatory controls exercises the lane-versus-shell consistency guard: with that guard off in a private copy run_controls still returns T05, T08b, O8, T03f all passed and 24,744 of 24,744 prime-lane +-1 mutants are admitted (N0.6e, both schedules); the primary lock alone off and the pairwise lock alone off also leave all four controls passing, they cover each other (N0.2c table; with the primary, pairwise and lifted-shell locks off together run_controls fails with 'control T05 failed: mismatched sister admitted', N0.2c2). Reported, not repaired (the repository is read only); DAG N0-D8.",
    "F11 T03f '26,040 of 26,040 triples' is a toy-ring count (M = 30, A = 31, a in {4, 6, 10, 12}: 930 x (3 + 5 + 9 + 11), repository claim A23), while the contract's T03f control on S6 counts 4,294 mutants over its window (2062 x 2 + 34 x 5): two windows for one control name; both reproduced (N0.6f, N0.2a).",
    "F12 Correction of the earlier unregistered draft of this test (kept unchanged in _pilot/prereg_DRAFT_earlier_attempt.md): it said the agenda text of section 5 has no register item of its own; it has U03-fifth-operator:0089 to 0093, 0111 to 0113 and 0115 to 0119. The registered prereg.md replaces the draft and was not edited after registration.",
    "F13 cram_preflight loads the contract from the scratch replay clone (replay/repo/AGENTS.md), sha256 8d52b69b92443a948afd5fb85cccf6250daf65c563c605571a22273a9cd8f1ea, byte-identical to /home/user/Theory-of-the-One/AGENTS.md at HEAD 4f1ea61 (the prereg's introduction names the repository path).",
    "F14 The source's T08b rule 'advance one sister alone, must reject' holds for every step v not divisible by the sister's own modulus A, but the gate that refuses depends on the lock-visible modulus Lambda_A: refused at (T05) when Lambda_A does not divide v, refused only at (T03f) when Lambda_A divides v but A does not (lock-compatible heterogeneous update: same map on Z/d, different on Z/A), and admitted when A divides v because that tray has not moved: SIX T05 70,980 / T03f 940 / admitted 120; FIVE 45,040 / 260 / 100 (N0.6b). The contract's own T08b control is the single step v = 1.",
    "F16 Lane 1 has two forms in the record: the owner's 22 Dec 2026 clarification in the project memory note (not a repository file) says Lane 1 = Time with x mod 1 = 0, a trivial modulus with no prime whose winding equals X, with the coverage hook listed as time = modulus 1; the reference module (AGENTS.md) refuses a declared modulus 1 at gate 1, checks only lanes 2 and 11 in its coverage gate, and carries Lane 1 as the event/epoch tag (docs-root-01:0043, calling it Claude's reading). N0.1c verifies the modulus-1 arithmetic (x mod 1 = 0 and x // 1 = x on 60060 integers, tuples unchanged: 30030) and N0.7b, N0.7c the tag reading and the gate-1 refusal; no computed result separates the two readings (DAG N0-H3).",
    "F15 Disclosure: the predictions of this test's own additions (the Lambda rule, the gate classes of N0.2b, N0.5 to N0.7, the guard-off table, the missing-guard behaviour) were piloted on small windows before registration (prereg section 0); the full windows of this run were not run before registration, and no gate was changed after the run.",
]

frictions.sort(key=lambda t: int(t.split()[0][1:]))
result = {
    "tid": "N0",
    "title": "N0 Baseline control: the unbroken Safe Basis graph (nine-phase agenda section 5, 'Baseline Control'), schedules SIX and FIVE",
    "run_kind": "CRAM run",
    "prereg_sha256": SHA,
    "criteria": criteria,
    "connections": conn,
    "dag": dag,
    "frictions": frictions,
}
json.dump(result, open(D + "/result.json", "w"), indent=1, ensure_ascii=True)
print("wrote result.json:", len(criteria), "criteria,", len(conn), "connections,", len(dag), "dag nodes,", len(frictions), "frictions;", RUN_NOTE)
print({c["id"]: c["status"] for c in criteria})
