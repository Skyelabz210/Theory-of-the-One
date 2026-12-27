#!/usr/bin/env python3
"""Replay of an uploaded CRAM contract module's own pre-run controls on the Dresden sisters, with and without a declared carried register.

The module is evidence, not part of this repository: it is not copied here. This file checks the module's sha256 against the value given on the command line, inspects its text statically (imports and calls), and only then loads it by path.
It runs `Config(...)` and `run_controls(cfg)` of the module and nothing else, three times: with the carried registers 23 and 37 and the extension lanes 17 and 19 declared (the Dresden configuration), with the same sisters and extension lanes but no carried register, and with the same sisters and neither.
For each run it prints which of the four mandatory controls (T05, T08b, O8, T03f) have an entry in the module's report. A control with no entry was skipped, which the instance contract does not allow (a gate that cannot be met stops the run).
After each run it also probes, outside `run_controls`, what `State.admit` does with a +1 on the adjacent-anchor reading (the T03f mutant of the anchor itself) for the same three configurations.
It does not replace the active kernel `cram_contract_v3_2.py`, which was not supplied.

Usage:  python3 -I tools/replay_contract_controls.py --module PATH --sha256 HEX
Exit 0: the three calls completed (whatever `run_controls` returned or raised is printed); 2: sha256 differs; 3: the static inspection refused the module.
A1: no float literal, no float(), no true division in this file (self-gate below).
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import inspect
import re
import sys
from collections import Counter
from math import gcd

SISTERS = (260, 365, 584, 819, 242, 11960, 36, 530)
CARRIED = (23, 37)
EXTENSION = (17, 19)
TARGETS = (23, 37, 89, 178, 260, 11960)
LABELS = ("T05", "T08b", "O8", "T03f")
REFUSED_IMPORTS = {"os", "subprocess", "socket", "urllib", "http", "shutil", "pickle", "marshal", "ctypes", "importlib", "pathlib", "requests"}
REFUSED_CALLS = {"eval", "exec", "compile", "__import__"}


def self_gate():
    with open(__file__, "r", encoding="utf-8") as fh:
        src = fh.read()
    for nd in ast.walk(ast.parse(src)):
        if isinstance(nd, ast.Constant) and type(nd.value).__name__ == "float":
            raise SystemExit(f"A1 self-gate FAIL: float literal {nd.value!r}")
        if isinstance(nd, ast.Name) and nd.id == "float":
            raise SystemExit("A1 self-gate FAIL: float name")
        if isinstance(nd, ast.BinOp) and isinstance(nd.op, ast.Div):
            raise SystemExit("A1 self-gate FAIL: true division")
    return hashlib.sha256(src.encode("utf-8")).hexdigest()


def inspect_text(text):
    """Static inspection before anything is executed: imports, and calls to open / eval / exec / compile / __import__ with their lines."""
    tree = ast.parse(text)
    imports, calls = set(), {}
    for nd in ast.walk(tree):
        if isinstance(nd, ast.Import):
            imports.update(a.name.split(".")[0] for a in nd.names)
        elif isinstance(nd, ast.ImportFrom) and nd.module:
            imports.add(nd.module.split(".")[0])
        elif isinstance(nd, ast.Call) and isinstance(nd.func, ast.Name) and (nd.func.id in REFUSED_CALLS or nd.func.id == "open"):
            calls.setdefault(nd.func.id, []).append(nd.lineno)
    return sorted(imports), calls


def run_text_facts(run_controls):
    """What the text of run_controls writes into the tray: the ingested values with tag and event, and the ranges it loops over."""
    try:
        src = inspect.getsource(run_controls)
    except (OSError, TypeError):
        return None
    ing = sorted(set(re.findall(r'State\.ingest\(cfg,\s*(\w+),\s*"(\w+)",\s*(\d+)\)', src)))
    rng = sorted(set(re.findall(r"range\((\d+),\s*(\d+),\s*(\d+)\)", src)))
    return ing, rng


def adjacent_probe(K, cfg):
    """+1 on the adjacent-anchor reading of 2062 authentic states (x = 0, 97, ..., below 200000): how many does State.admit refuse, and by which gate."""
    gates, total = Counter(), 0
    for x in range(0, 200000, 97):
        st = K.State.ingest(cfg, x, "ctl", 0)
        mut = copy.copy(st)
        mut.adj = K.Reading(K.A_ADJ, st.adj.val + 1, "ctl", 0)
        total += 1
        try:
            mut.admit()
            gates["ADMITTED"] += 1
        except K.ContractViolation as e:
            gates[str(e).split(":")[0][:40]] += 1
    return total, dict(gates)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--module", required=True)
    ap.add_argument("--sha256", required=True)
    args = ap.parse_args()
    print(f"A1 self-gate on this file: PASS; source sha256: {self_gate()}")
    with open(args.module, "rb") as fh:
        raw = fh.read()
    got = hashlib.sha256(raw).hexdigest()
    print(f"module: {len(raw)} bytes; sha256 {got}; expected {args.sha256}; match: {got == args.sha256}")
    if got != args.sha256:
        return 2
    imports, calls = inspect_text(raw.decode("utf-8"))
    print(f"static inspection: imports {imports}; calls to open/eval/exec/compile/__import__ (name: lines) {calls}")
    if set(imports) & REFUSED_IMPORTS or any(k in REFUSED_CALLS for k in calls):
        print("static inspection REFUSED the module (a refused import or call is present); nothing was executed")
        return 3
    spec = importlib.util.spec_from_file_location("uploaded_contract_module", args.module)
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    print(f"python: {sys.version.split()[0]}")
    cfg = K.Config(sisters=SISTERS, carried=CARRIED, extension=EXTENSION)
    print(f"setup: primary S6 = {K.S6}, M = {K.M}; sheet split {K.SHEET_SHELL} x {K.SHEET_ANCHOR}; adjacent anchor A = {K.A_ADJ}")
    for a in cfg.sisters:
        d = gcd(K.M, a)
        print(f"  sister {a:>5}: d = {d:>4}, reduced a = {a // d:>4}, guards {sorted(p for p in K.S6 if d % p == 0)}")
    print(f"  carried registers (coprime to M): {list(cfg.carried)}; extension lanes: {list(cfg.extension)}; guarded union: {cfg.guarded}")
    print(f"  R = {cfg.R}; readable targets among {TARGETS}: {[b for b in TARGETS if cfg.readable(b)]}")
    facts = run_text_facts(K.run_controls)
    if facts is None:
        print("  starting offsets: the source text of run_controls is not available")
    else:
        ing, rng = facts
        print(f"  starting offsets: run_controls writes its own states, State.ingest(cfg, value, source tag, event) with {ing} and loops over range(start, stop, step) {rng}; the Dresden station rows were not supplied and are not used")
    runs = (
        ("carried registers 23 and 37 declared, extension lanes 17 and 19", cfg),
        ("same sisters, no carried register, extension lanes 17 and 19", K.Config(sisters=SISTERS, carried=(), extension=EXTENSION)),
        ("same sisters, no carried register, no extension lanes", K.Config(sisters=SISTERS)),
    )
    for label, c in runs:
        print(f"-- run_controls, {label}:")
        try:
            rep = K.run_controls(c)
        except Exception as e:                      # the module's own failure is part of the record
            print(f"  raised {type(e).__name__}: {e}")
            continue
        for k, v in rep.items():
            print(f"  {k}: {v}")
        named = [t for t in LABELS if any(k.startswith(t) for k in rep)]
        print(f"  mandatory controls with an entry in the report: {named} ({len(named)} of 4); without an entry: {[t for t in LABELS if t not in named]}")
        total, gates = adjacent_probe(K, c)
        print(f"  probe, +1 on the adjacent-anchor reading, State.admit on {total} authentic states: {gates}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
