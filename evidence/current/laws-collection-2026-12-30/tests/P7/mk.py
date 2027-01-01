import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P7.1a", "P7.1b", "P7.1c", "P7.1d", "P7.2a", "P7.2b", "P7.2c", "P7.3a", "P7.3b", "P7.3c", "P7.4a", "P7.4b", "P7.4c", "P7.6a"]
ROLE = ["U04-prime-family:0031", "U04-prime-family:0144", "U06-briefing-cascade:0015", "U06-briefing-cascade:0016", "U06-briefing-cascade:0017", "U06-briefing-cascade:0018", "U06-briefing-cascade:0019"]
rid = {"P7.1a": ["U04-prime-family:0138"], "P7.1b": ["U04-prime-family:0138"], "P7.1c": ["U04-prime-family:0138"], "P7.1d": ["U04-prime-family:0138"],
       "P7.2a": ["U02-register-V-VII:0006", "core-laws-01:0011"], "P7.2b": ["core-laws-01:0011"], "P7.2c": ["core-laws-01:0011", "U02-register-V-VII:0006"],
       "P7.3a": ["U04-prime-family:0031"], "P7.3b": ["U04-prime-family:0003"], "P7.3c": ROLE, "P7.4a": ["U04-prime-family:0026", "U04-prime-family:0028", "U05-fifth2-offbyone:0028"],
       "P7.4b": ["U04-prime-family:0024", "U05-fifth2-offbyone:0027"], "P7.4c": ["U06-briefing-cascade:0017", "U06-briefing-cascade:0039", "U04-prime-family:0031"], "P7.6a": ROLE}
win = {"P7.1": "S6; primes <= 100 (table) and <= 1000 (divisibility)", "P7.2": "p in S6", "P7.3": "S6; units mod 30030", "P7.4": "results P2, P3, P4", "P7.6": "skill text"}
lanes = {"P7.1": ["2", "3", "5", "7", "11", "13"], "P7.2": ["2", "3", "5", "7", "11", "13"], "P7.3": ["2", "3", "5", "7", "11", "13"], "P7.4": ["7", "11", "13"], "P7.6": ["7", "11", "13"]}
note = {"P7.2c": "Read through core-laws-01:0011 (presence = l inert in Q(sqrt d)), the inert reading would place B at lanes 2 and 3 and G at lane 5; the register states its rules for primes where its Legendre symbol is defined, and the reading at 2 is outside it.",
        "P7.4c": "As the brief wrote it ('7 is the only lane both Ramanujan and transport') the set is {7, 11}; adding the weight-12 Bernoulli condition (VSC(12)) leaves 7 alone (F1).",
        "P7.3c": "Roles are the owner's labels; nothing here computes them.",
        "P7.6a": "Waiting on the skill text."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win[n[:4]], edge={"lanes": lanes[n[:4]]}, note=note.get(n, "")) for n in ids}
dag = [
 {"id": "P7-D1", "claim": "7 and 11 are the lanes with composite Fibonacci entry (F(8) = 3 * 7, F(10) = 5 * 11).", "test": "P7.1a", "inputs": "S6", "gate": "exact", "status": "PASS",
  "next": "the skill's 'analyzability is a composite phenomenon' needs an arithmetic statement before a test; ask Acid for one"},
 {"id": "P7-D2", "claim": "The presence fields ramify only at dark lanes; 11 and 13 are unramified everywhere among the five fields.", "test": "P7.2c", "inputs": "S6", "gate": "exact", "status": "PASS", "next": "none in this window"},
 {"id": "P7-D3", "claim": "'7 bridge' in arithmetic form: {5, 7, 11} meet {3, 7, 11, 13} meet VSC(12) = {7}.", "test": "P7.4c", "inputs": "sets, P4", "gate": "exact", "status": "PASS",
  "next": "confirm with Acid that this is the reading of 'bridge' wanted; the brief's shorter form names {7, 11}"},
 {"id": "P7-D4", "claim": "Anchor re-read of the skill's Fibonacci table and tiers.", "test": "P7.6a", "inputs": "skill text", "gate": "anchor found", "status": "BLOCKED", "next": "attach the skill text"},
]
fr = ["F1. The brief's '7 is the only lane both Ramanujan and in the transport core' names {7, 11}; the form with VSC(12) names 7 alone. The brief's wording is corrected; the role stays as the owner states it.",
      "F2. 'Stability is a prime phenomenon; analyzability is a composite phenomenon' has no arithmetic form here and is recorded as STATED."]
build("P7", "Lane arithmetic of S6: Fibonacci entry, Pisano, characters and splitting, groups, roles by cross-reference", "offline exact-integer batch", sp, dag, fr)
