#!/usr/bin/env python3
"""venus_t1_queries.py -- list the Horizons API queries behind test 1 with their print time-stamps and the sha256 of each raw response.
Usage: python venus_t1_queries.py DATADIR OUTFILE
"""
import sys, os, json, hashlib, re
datadir, outfile = sys.argv[1], sys.argv[2]
lines = ["Horizons API queries behind venus test 1 (retrieved 2026-12-26 through the Firecrawl research tool; host ssd.jpl.nasa.gov, JPL Horizons, target source DE441)", ""]
for fn in sorted(os.listdir(datadir)):
    if not fn.startswith("horizons_") or not fn.endswith(".json"):
        continue
    raw = open(os.path.join(datadir, fn), "rb").read()
    d = json.loads(raw)
    md = d["markdown"]
    ts = re.search(r"Ephemeris / API_USER ([^\n]*?)\s*Pasadena", md)
    src = re.search(r"Target body name: ([^\n]*)", md)
    rows = md.count("\n", md.find("$$SOE"), md.find("$$EOE")) - 1
    lines.append("%s | rows %d | sha256 %s" % (fn, rows, hashlib.sha256(raw).hexdigest()))
    lines.append("   print time: %s | %s" % (ts.group(1) if ts else "?", src.group(1).strip() if src else "(vector table, Earth-centred Sun position)"))
    lines.append("   query: %s" % d["metadata"]["sourceURL"])
    lines.append("")
open(outfile, "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
