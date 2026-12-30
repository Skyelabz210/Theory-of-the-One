#!/usr/bin/env python3
"""Recreate work/refs/SKILL_*.md in a fresh container: byte-for-byte copies of the two plugin skills that the engineers read
(cram-instance-contract-corrected, prime-family-spacetime). They are not pushed because the repository is public.
Usage: python3 -I make_refs.py [--scratch DIR]
Copies /root/.claude/plugins/synced/*/<skill>/skills/<skill>/SKILL.md and compares each copy with the sha256 recorded in work/refs/refs_manifest.sha256.
Prints OK, MISMATCH (the plugin text changed since the first run: the copy is still made and the difference is reported) or MISSING. Exact integers only."""
import glob, hashlib, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = {"cram-instance-contract-corrected": "SKILL_cram_instance_contract_corrected.md",
          "prime-family-spacetime": "SKILL_prime_family_spacetime.md"}


def sha_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    a = sys.argv[1:]
    scratch = os.path.abspath(a[a.index("--scratch") + 1]) if "--scratch" in a else os.path.dirname(HERE)
    refs = os.path.join(scratch, "work", "refs")
    os.makedirs(refs, exist_ok=True)
    man = {}
    mp = os.path.join(refs, "refs_manifest.sha256")
    if os.path.exists(mp):
        for ln in open(mp, encoding="utf-8"):
            if ln.strip():
                sha, name = ln.split()
                man[name] = sha
    bad = 0
    for skill, name in SKILLS.items():
        hits = sorted(glob.glob("/root/.claude/plugins/synced/*/%s/skills/%s/SKILL.md" % (skill, skill)))
        if not hits:
            print("MISSING   plugin skill %s is not installed in this container (%s)" % (skill, name)); bad += 1; continue
        dst = os.path.join(refs, name)
        shutil.copyfile(hits[0], dst)
        got = sha_file(dst)
        if got == man.get(name):
            print("OK        %s" % name)
        else:
            print("MISMATCH  %s: sha256 %s, recorded %s (the plugin text changed since the first run; the copy was still made)" % (name, got[:16], (man.get(name) or "none")[:16])); bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
