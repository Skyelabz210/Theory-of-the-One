import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mkresult import build
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prereg.md")).read()


def claim(nid):
    m = re.search(r"\*\*%s\*\* (.+?)(?:Predicted|Gate|\n\s*-\s+\*\*|\n#|$)" % re.escape(nid), pre, re.S)
    return " ".join(m.group(1).split())[:400] if m else nid


ids = ["P8.1a", "P8.1b", "P8.1c", "P8.2a", "P8.2b", "P8.2c", "P8.3a", "P8.3b", "P8.3c", "P8.3d", "P8.6a"]
rid = {"P8.1a": ["U05-fifth2-offbyone:0037", "U05-fifth2-offbyone:0183"], "P8.1b": ["U06-briefing-cascade:0019", "U06-briefing-cascade:0038"], "P8.1c": ["U02-register-V-VII:0046"],
       "P8.2a": ["U04-prime-family:0136", "U05-fifth2-offbyone:0047"], "P8.2b": ["U05-fifth2-offbyone:0284"], "P8.2c": ["U03-fifth-operator:0131", "U05-fifth2-offbyone:0047"],
       "P8.3a": ["U05-fifth2-offbyone:0037", "U05-fifth2-offbyone:0075", "U05-fifth2-offbyone:0281"], "P8.3b": ["U05-fifth2-offbyone:0047"], "P8.3c": ["U05-fifth2-offbyone:0047"],
       "P8.3d": ["docs-reviews-01:0446", "docs-reviews-01:0448"], "P8.6a": ["U05-fifth2-offbyone:0037", "U05-fifth2-offbyone:0047"]}
win = {"P8.1": "the eight outer primes; primes <= 1000", "P8.2": "Dresden configuration; 426 targets x 4096 sources", "P8.3": "five-sister schedule and four extensions; 4096 sources", "P8.6": "uploads"}
lanes = {"P8.1": ["2", "3", "5", "7", "11", "13"], "P8.2": ["2", "5", "13", "11"], "P8.3": ["2", "11"], "P8.6": ["2"]}
kind = {"P8.1": "offline", "P8.2": "CRAM", "P8.3": "CRAM", "P8.6": "-"}
note = {"P8.2c": "Under the Dresden configuration 154 of the 426 targets are readable by one reading each; every other target is refused with the sister that would read it. 484 needs K mod 22, which no single reading gives (242 gives K mod 11): sister_for(484) = 484 (F2).",
        "P8.3d": "Holds on the five configurations: the order-34 query is readable exactly when 17 divides R.",
        "P8.6a": "Waiting on the uploads."}
sp = {n: dict(claim=claim(n), rids=rid[n], window=win[n[:4]], edge={"lanes": lanes[n[:4]]}, note=(note.get(n, "") + (" [CRAM run]" if kind[n[:4]] == "CRAM" else "")).strip()) for n in ids}
dag = [
 {"id": "P8-D1", "claim": "The outer prime 23 relates to S6 through 23 - 1 = 2 * 11 (lanes 2 and 11) and 23 + 1 = 2^3 * 3.", "test": "P8.1a", "inputs": "eight outer primes", "gate": "exact", "status": "PASS",
  "next": "if the rim role of 23 is meant to rest on 22 = 2 * 11 (the lanes the sisters phase-lock to), state it and test it against 17 and 19 (16, 18)"},
 {"id": "P8-D2", "claim": "Dresden readability: 154 of 426 targets readable under the Dresden configuration.", "test": "P8.2c", "inputs": "4096 sources", "gate": "0 disagreements", "status": "PASS",
  "next": "decide with Acid which of the refused targets the Dresden domain needs (e.g. 484, 1955), and declare their sister_for values"},
 {"id": "P8-D3", "claim": "Anchor re-read of the outer-prime statements in the uploads.", "test": "P8.6a", "inputs": "uploads", "gate": "anchor found", "status": "BLOCKED", "next": "attach Arbitrary_Moduli_in_CRAM and the skill text"},
]
fr = ["F1. 23 and 37 are declared as d = 1 sisters, the AGENTS.md form of the corrected contract's 'declared carried/dependent register'; nothing beyond the readings is kept in State.",
      "F2. 484 is refused under the Dresden configuration although 242 is a sister; a sister at 484 reads it."]
build("P8", "Order 34, the outer primes, the Dresden sister and configuration, readability of the 426 targets", "CRAM run", sp, dag, fr)
