#!/usr/bin/env python3
"""Rebuild or check the inputs that are NOT pushed (the repository is public): the extracted texts of the owner's uploads and the emission-census archive.

Usage:
  python3 -I restore_inputs.py --check [--scratch DIR] [--verbose]       compare what is on disk with the recorded sha256 values
  python3 -I restore_inputs.py --uploads DIR [--scratch DIR]             rebuild uploads_txt/ and the census extract from the owner's original files in DIR

DIR holds the original uploads under any file names; files are matched by sha256 (work/upload_dedupe.tsv). PDFs are extracted with `pdftotext -layout`,
the docx with `pandoc -t plain --wrap=none`, exactly as the first run did. Every file is compared with work/inputs_manifest.tsv (uploaded texts) and
work/inputs_emission_census_MANIFEST.sha256 (the census archive, unpacked member by member; a member name with '..' or an absolute path is refused)
and reported OK, MISMATCH (the bytes differ from the recorded sha256: say so, do not hide it) or MISSING. Exit status 0 only if every file is OK.
The scratch root defaults to the parent of this script's folder. Exact integers only; no network access."""
import hashlib, os, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CENSUS = "emission-census-2026-12-28"


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_tsv(p, header):
    rows = []
    for i, ln in enumerate(open(p, encoding="utf-8")):
        ln = ln.rstrip("\n")
        if ln and not (header and i == 0):
            rows.append(ln.split("\t"))
    return rows


def arg(a, name, default=None):
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def status(p, sha, label):
    if not os.path.exists(p):
        return ("MISSING", label, "")
    got = sha_file(p)
    return ("OK", label, "") if got == sha else ("MISMATCH", label, "sha256 %s expected %s" % (got[:16], sha[:16]))


def verify(scratch, work):
    out = []
    mp = os.path.join(work, "inputs_manifest.tsv")
    if os.path.exists(mp):
        for name, nbytes, sha in read_tsv(mp, True):
            out.append(status(os.path.join(scratch, "uploads_txt", name), sha, "uploads_txt/" + name))
    else:
        out.append(("MISSING", "work/inputs_manifest.tsv", "(restore.py copies it from the checkpoint folder)"))
    cp = os.path.join(work, "inputs_emission_census_MANIFEST.sha256")
    if os.path.exists(cp):
        for ln in open(cp, encoding="utf-8"):
            ln = ln.rstrip("\n")
            if ln:
                sha, rel = ln.split("  ", 1)
                rel = rel[2:] if rel.startswith("./") else rel
                out.append(status(os.path.join(scratch, "emission_census_zip", CENSUS, rel), sha, "emission_census_zip/%s/%s" % (CENSUS, rel)))
    return out


def rebuild(updir, scratch, work):
    by_sha = {}
    for root, dirs, files in os.walk(updir):
        for fn in files:
            p = os.path.join(root, fn)
            try:
                if os.path.getsize(p) <= 200 * 1024 * 1024:
                    by_sha.setdefault(sha_file(p), p)
            except OSError:
                continue
    orig = [(r[0], r[2]) for r in read_tsv(os.path.join(work, "upload_dedupe.tsv"), False)]       # (original upload name, sha256)
    os.makedirs(os.path.join(scratch, "uploads_txt"), exist_ok=True)
    for name, nbytes, sha in read_tsv(os.path.join(work, "inputs_manifest.tsv"), True):
        stem = name[:-4] if name.endswith(".txt") else name
        cand = [(n, s) for n, s in orig if os.path.splitext(n)[0] == stem]
        hit = next(((n, by_sha[s]) for n, s in cand if s in by_sha), None)
        if hit is None:
            print("MISSING   original for %s (re-attach: %s)" % (name, ", ".join(n for n, _ in cand) or "no row in upload_dedupe.tsv"))
            continue
        ext = os.path.splitext(hit[0])[1].lower()
        dst = os.path.join(scratch, "uploads_txt", name)
        tmp = dst + ".part"
        try:
            if ext == ".pdf":
                r = subprocess.run(["pdftotext", "-layout", hit[1], tmp], capture_output=True, text=True)
            elif ext == ".docx":
                r = subprocess.run(["pandoc", "-t", "plain", "--wrap=none", "-o", tmp, hit[1]], capture_output=True, text=True)
            else:
                shutil.copyfile(hit[1], tmp); r = None
        except FileNotFoundError as e:
            print("ERROR     %s: tool missing (%s); install poppler-utils (pdftotext) and pandoc" % (name, e.filename)); continue
        if r is not None and r.returncode != 0:
            print("ERROR     %s: %s" % (name, r.stderr.strip()[:200])); continue
        os.replace(tmp, dst)
    zsha = next((s for n, s in orig if n.endswith(CENSUS + ".zip")), None)
    zsrc = arg(sys.argv, "--census-zip") or (by_sha.get(zsha) if zsha else None)
    if not zsrc:
        print("MISSING   original %s.zip (re-attach it)" % CENSUS)
        return
    base = os.path.abspath(os.path.join(scratch, "emission_census_zip"))
    os.makedirs(base, exist_ok=True)
    with zipfile.ZipFile(zsrc) as z:
        infos = z.infolist()
        if sum(i.file_size for i in infos) > 50 * 1024 * 1024 or len(infos) > 2000:
            print("ERROR     the census zip is larger than expected (%d members); not unpacked" % len(infos)); return
        for i in infos:
            if i.is_dir():
                continue
            dest = os.path.abspath(os.path.join(base, i.filename))
            if not dest.startswith(base + os.sep):
                print("REFUSED   unsafe member name %r" % i.filename); continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(i) as fi, open(dest, "wb") as fo:
                shutil.copyfileobj(fi, fo)


def main():
    a = sys.argv[1:]
    scratch = os.path.abspath(arg(a, "--scratch", os.path.dirname(HERE)))
    work = os.path.join(scratch, "work")
    up = arg(a, "--uploads")
    if "--check" not in a and up is None:
        print(__doc__); return 2
    if up:
        rebuild(os.path.abspath(up), scratch, work)
    counts = {}
    for st, label, detail in verify(scratch, work):
        counts[st] = counts.get(st, 0) + 1
        if st != "OK" or "--verbose" in a:
            print("%-9s %s %s" % (st, label, detail))
    print("inputs: " + ", ".join("%s %d" % (k, counts[k]) for k in sorted(counts)))
    bad = sum(v for k, v in counts.items() if k != "OK")
    if bad:
        print("To restore: python3 -I work/restore_inputs.py --uploads DIR   (DIR holds the owner's original files; they are matched by sha256)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
