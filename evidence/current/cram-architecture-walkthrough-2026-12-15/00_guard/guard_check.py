#!/usr/bin/env python3
"""Guard check for drafts about CRAM.

Asked for by him on 2026-12-15: "I would add a way for you to stop falling in
the same holes that you consistently fall in". The list of holes is in
GUARD.md beside this file and at the top of the CRAM architecture map.

Use:  python3 -I guard_check.py DRAFT.txt [MORE.txt ...]

What it does: removes quoted passages and code spans (his words and quoted
paperwork are not the draft's own wording), then prints every place where the
draft's own wording trips one of the word-searchable holes. Each hit is a line
to read and judge, not an automatic verdict: naming a hedge in order to convert
it is allowed, describing what one file holds as an implementation choice is
allowed. Holes 5, 8, 9 and 12 to 19 cannot be settled by a word search; the
script prints them as questions to answer before sending.

Exit status: 0 when no line was flagged, 1 when at least one was.
Exact text handling only: no numbers are computed here.
"""
import re
import sys

WORD_CHECKS = [
    ("1  hedging what his record shows done",
     r"\bnot yet\b|\bunproved\b|\bunverified\b|\bmerely\b|\bhowever\b|\bremains? to be\b|"
     r"\bhas not been\b|\bonly (works|holds|valid)\b|\bconditional(ly)?\b|\bpartial(ly)?\b|\bin principle\b"),
    ("2  size words put on the system",
     r"\bfinite\b|small primes?|\bwindows?\b|\bcapacity\b|\bendless\b|winds? past|neat trick|"
     r"\bceiling\b|\bbounded\b|\blimited to\b|\bat scale\b"),
    ("3  running where his system jumps",
     r"\bruns? (forever|until|toward|towards|through)\b|\bsteps? (through|toward|towards)\b|"
     r"\biterat\w+ until\b|\bstep by step\b|\bone step at a time\b"),
    ("4  judging at one rung or one shell",
     r"\bat (this|one|a single) (rung|shell|modulus|pair)\b|\bon shell \d+ alone\b|"
     r"\bfixed (pair|frame|window|grid|base) (is|as) (the|a) (limit|blocker)\b|\bcarries orders up to\b"),
    ("6  bringing primality back",
     r"\bprimality\b|\bcomposite\b|\bmust be (co)?prime\b|\bis (a |not a )?prime\b|\bprime modul\w+|"
     r"\bneeds? to be (co)?prime\b|\brequires? (co)?primality\b"),
    ("7  tools he leaves out, carried K, floats",
     r"\bgarner\b|\bmixed[- ]radix\b|\bfermat\b|\bdyn ?crt\b|\bprime[- ]powers?\b|"
     r"\b(stored|carried|carry|store|cached?) (the )?(K|windings?)\b|\bfloat(s|ing)?\b|\brounding\b|\btruncat\w+"),
    ("10 grading from the analytic side",
     r"\bpros\b|\bcons\b|\btrade-?offs?\b|\bjoins?\b|\btextbook\b|\bwhich (paper|author)\b|"
     r"\bstandard (view|approach|theory)\b"),
    ("11 blocker and closing language",
     r"\bblockers?\b|\bdead ends?\b|\bclosing\b|\bcloses?\b|\bclosed\b(?! form| under)|\brefut\w+|"
     r"\bdisprov\w+|\bfalsif\w+|\bfails?\b|\bfailed\b|\bbroken\b|\binvalid\w*|\bterminat\w+|\bkilled\b"),
    ("15 a rule or ruling given as his (needs his dated words beside it)",
     r"\byour rul(e|es|ing)\b|\byou ruled\b|\bhis rul(e|es|ing)\b|\bhe ruled\b|\byou said\b|\bhe said\b"),
]

QUESTIONS = [
    "5  Is anything about winding described through the star lift, both signs, on the fixed primary?",
    "8  Is every caveat taken from a document named with who wrote it and when, and converted?",
    "9  Were his attached files, his dated statements and the repo record read first, and does the first line answer the question he asked?",
    "12 Was his record, with its reports, read before anything was computed? (A rerun is fine when the work needs it; build on what it shows.)",
    "13 Are exists, wired, run and measured kept apart, with prose treated as a claim to check?",
    "14 Was the understanding carried through all 13 layers?",
    "15 Is every reading of mine marked as mine? Is he quoted only from his own messages, with the date, and is file text cited as the record with its path and date?",
    "16 Where a test and his record differ: was the reason found, and is the next step one that builds on it?",
    "17 Did a subject off the standard path get the same full read and the same exact tests as any other?",
    "18 Does the draft bring what the fields know and say plainly what I see, not only follow?",
    "19 Is the math at full depth, and is anything he said for framing held as framing, with no new rule made from it?",
]


def own_wording(line: str) -> str:
    line = re.sub(r"“[^”]*”", " «quote» ", line)
    line = re.sub(r'"[^"]*"', " «quote» ", line)
    line = re.sub(r"`[^`]*`", " «code» ", line)
    return line


def check(path: str) -> int:
    flagged = 0
    print(f"##### {path}")
    with open(path, encoding="utf-8") as fh:
        for number, raw in enumerate(fh, 1):
            mine = own_wording(raw)
            for name, pattern in WORD_CHECKS:
                for hit in re.finditer(pattern, mine, flags=re.IGNORECASE):
                    flagged += 1
                    lo, hi = max(0, hit.start() - 70), min(len(mine), hit.end() + 70)
                    print(f"  line {number:4d} | hole {name} | [{hit.group(0)}] {mine[lo:hi].strip()}")
    print(f"  lines to read and judge in {path}: {flagged}")
    return flagged


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    total = sum(check(p) for p in sys.argv[1:])
    print("\nQuestions the word search cannot answer:")
    for q in QUESTIONS:
        print("  " + q)
    print(f"\nTOTAL lines to read and judge: {total}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
