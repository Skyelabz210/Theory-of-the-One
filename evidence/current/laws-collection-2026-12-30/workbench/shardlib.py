#!/usr/bin/env python3
"""Shared validators for the collection stage (exact, no floats)."""
import json, os, re, unicodedata

S = "/tmp/claude-0/s/331309591101/scratchpad"
W, C = S + "/work", S + "/collect"
KIND = set("law theorem lemma proposition corollary identity invariant axiom gate control rule definition conjecture prediction observation result test_node decision retraction correction open_question".split())
ORIGIN = set("register repo-doc repo-script repo-log repo-data lean archive skill upload literature-claim".split())
STATUS = set("PROVED VERIFIED PREDICTED-PASSED FITTED PREFIX OPEN PASS FAIL BLOCKED RETRACTED SUPERSEDED STATED UNSTATED".split())
MODES = {"verbatim", "excerpts", "derived"}
LMODES = {"read_full", "read_partial", "scanned", "data_skim"}
_meta = None
_cache = {}


def meta(shard):
    global _meta
    if _meta is None:
        _meta = json.load(open(W + "/shards_all.json"))
    return _meta.get(shard)


def norm(t):
    t = unicodedata.normalize("NFKC", t).replace("\u00a0", " ")
    return re.sub(r"\s+", " ", t).strip()


def text_views(path):
    if path in _cache:
        return _cache[path]
    try:
        raw = open(path, encoding="utf-8", errors="replace").read()
    except FileNotFoundError:
        _cache[path] = None                  # an input that is not restored in this container: reported by the checkers, never guessed
        return None
    views = [norm(raw)]
    if path.endswith((".json", ".jsonl")) or '\\"' in raw[:200000]:
        un = raw.replace('\\"', '"').replace("\\n", " ").replace("\\t", " ").replace("\\\\", "\\")
        views.append(norm(un))
        try:
            obj = json.loads(raw)
            leaves = []

            def walk(o):
                if isinstance(o, str):
                    leaves.append(o)
                elif isinstance(o, dict):
                    for k, v in o.items():
                        leaves.append(str(k))
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
                else:
                    leaves.append(str(o))

            walk(obj)
            views.append(norm("\n".join(leaves)))
        except Exception:
            pass
    _cache[path] = (views, raw.count("\n") + 1)
    return _cache[path]


def contains(path, needle):
    n = norm(needle)
    tv = text_views(path)
    return tv is not None and (len(n) < 3 or any(n in v for v in tv[0]))


def validate_record(r, shard, files, ranges):
    errs = []
    for key in ("kind", "origin", "statement", "statement_mode", "anchor", "source", "status_norm"):
        if key not in r or r[key] in (None, ""):
            errs.append("missing %s" % key)
    if errs:
        return errs
    if r["kind"] not in KIND:
        errs.append("bad kind %r (allowed: %s)" % (r["kind"], " ".join(sorted(KIND))))
    if r["origin"] not in ORIGIN:
        errs.append("bad origin %r (allowed: %s)" % (r["origin"], " ".join(sorted(ORIGIN))))
    if r["status_norm"] not in STATUS:
        errs.append("bad status_norm %r (allowed: %s)" % (r["status_norm"], " ".join(sorted(STATUS))))
    if r["statement_mode"] not in MODES:
        errs.append("bad statement_mode %r" % r["statement_mode"])
    st, an = str(r["statement"]), str(r["anchor"])
    if len(st) > 1500:
        errs.append("statement longer than 1500 chars (%d)" % len(st))
    if len(an) > 240:
        errs.append("anchor longer than 240 chars (%d)" % len(an))
    src = r["source"] if isinstance(r["source"], dict) else {}
    f = src.get("file")
    if f not in files:
        errs.append("source.file is not one of the shard's files: %r" % f)
        return errs
    tv = text_views(f)
    if tv is None:
        errs.append("input missing: %s" % f)
        return errs
    views, nl = tv
    ln = src.get("line")
    if not isinstance(ln, int) or ln < 1 or ln > nl:
        errs.append("source.line must be an int in 1..%d, got %r" % (nl, ln))
    elif f in ranges and not (ranges[f][0] - 3 <= ln <= ranges[f][1] + 3):
        errs.append("line %d is outside this shard's range %s" % (ln, ranges[f]))
    if not contains(f, an):
        errs.append("anchor is not a verbatim substring of the source file: %r" % an[:90])
    if r["statement_mode"] == "verbatim" and not contains(f, st):
        errs.append("statement_mode verbatim but the statement is not verbatim in the source (use excerpts or derived): %r" % st[:90])
    elif r["statement_mode"] == "excerpts":
        for piece in re.split(r"\s*(?:…|\.\.\.)\s*", st):
            if len(norm(piece)) >= 8 and not contains(f, piece):
                errs.append("an excerpt is not verbatim in the source: %r" % piece[:90])
                break
    return errs


def validate_ledger(r, files):
    errs = []
    f = r.get("file")
    if f not in files:
        errs.append("file is not one of the shard's files: %r" % f)
    if r.get("mode") not in LMODES:
        errs.append("bad mode %r (allowed: %s)" % (r.get("mode"), " ".join(sorted(LMODES))))
    if r.get("yield") not in ("laws", "none"):
        errs.append("yield must be 'laws' or 'none'")
    if r.get("yield") == "none" and not str(r.get("why_none") or "").strip():
        errs.append("yield none needs why_none")
    if not str(r.get("method") or "").strip():
        errs.append("method is required")
    return errs
