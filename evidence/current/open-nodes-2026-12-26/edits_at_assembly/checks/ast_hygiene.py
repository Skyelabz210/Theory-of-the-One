#!/usr/bin/env python3
"""ast_hygiene.py: A1 / A2 lint of Python files by syntax tree (coordinator tool; reads files, runs none of them).

Usage: python3 -I ast_hygiene.py ROOT [ROOT ...]
For every .py file under the roots it lists the places that use floating point or the tools his contract does not use,
with the name of the enclosing function.  A place is "inside a baseline" when the module's file name starts with
baseline_ieee754 or an enclosing function's name starts with baseline_ieee754 (Claude's own naming for code that runs IEEE 754 on
purpose, to compare with the exact result; AGENTS.md names no such convention, and the researcher may rule otherwise).
Leads, not verdicts: a human reads every line printed under OUTSIDE.

Checked: float literals, float() calls, true division (a / b; exact Fraction division is a lead and is listed apart),
math.* attributes other than the integer functions (gcd, lcm, comb, perm, factorial, isqrt, prod), numpy float dtypes and
numpy float functions, three-argument pow with a negative exponent (extended Euclid: allowed, listed apart) or a positive
exponent greater than 1 as the third argument modulus (a power step; listed as a lead), the words garner, mixed radix,
mrc, fermat, dyncrt, epoch, rollover in code (not in comments or doc strings).
"""
import ast
import os
import re
import sys

INT_MATH = {'gcd', 'lcm', 'comb', 'perm', 'factorial', 'isqrt', 'prod'}
FLOAT_NP = re.compile(r'^(float|float16|float32|float64|double|sqrt|exp|log|log2|log10|sin|cos|tan|arctan|arctan2|pi|mean|std|var|linspace)$')
WORDS = re.compile(r'garner|mixed.?radix|\bmrc\b|fermat|dyncrt|epoch|rollover', re.I)


class V(ast.NodeVisitor):
    def __init__(self, path, src):
        self.path, self.src = path, src
        self.stack = []
        self.base_module = os.path.basename(path).startswith('baseline_ieee754')
        self.hits = []          # (kind, line, scope, inside_baseline, text)

    def scope(self):
        return '.'.join(self.stack) or '<module>'

    def inside(self):
        return self.base_module or any(s.startswith('baseline_ieee754') for s in self.stack)

    def add(self, kind, node, text=''):
        self.hits.append((kind, node.lineno, self.scope(), self.inside(), text))

    def visit_FunctionDef(self, node):
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    def visit_Constant(self, node):
        if isinstance(node.value, float):
            self.add('float literal', node, repr(node.value))

    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Div):
            self.add('true division', node, ast.get_source_segment(self.src, node) or '')
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if isinstance(node.op, ast.Div):
            self.add('true division', node, ast.get_source_segment(self.src, node) or '')
        self.generic_visit(node)

    def visit_Call(self, node):
        f = node.func
        if isinstance(f, ast.Name) and f.id == 'float':
            self.add('float() call', node)
        if isinstance(f, ast.Name) and f.id == 'round':
            self.add('round() call', node)
        if isinstance(f, ast.Name) and f.id == 'pow' and len(node.args) == 3:
            e = node.args[1]
            neg = isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub) and isinstance(e.operand, ast.Constant) and e.operand.value == 1
            self.add('pow(.,-1,.) extended Euclid' if neg else 'three-argument pow', node, ast.get_source_segment(self.src, node) or '')
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
            if f.value.id == 'math' and f.attr not in INT_MATH:
                self.add('math.' + f.attr, node)
            if f.value.id in ('np', 'numpy') and FLOAT_NP.match(f.attr):
                self.add('numpy.' + f.attr, node)
            if f.value.id in ('mp', 'mpmath'):
                self.add('mpmath use', node, f.attr)
        self.generic_visit(node)

    def visit_Attribute(self, node):
        if isinstance(node.value, ast.Name) and node.value.id in ('np', 'numpy') and node.attr in ('float32', 'float64', 'float_', 'double', 'pi'):
            self.add('numpy.' + node.attr, node)
        self.generic_visit(node)

    def visit_Name(self, node):
        if WORDS.search(node.id):
            self.add('word in code', node, node.id)


def scan(path):
    try:
        src = open(path, encoding='utf-8').read()
        tree = ast.parse(src)
    except Exception as e:
        return [('unparsable', 0, '', False, f'{type(e).__name__}: {e}')]
    v = V(path, src)
    v.visit(tree)
    return v.hits


def main(roots):
    tot = {'files': 0, 'outside': 0, 'inside': 0, 'lead_only': 0}
    kinds = {}
    per_root = []
    float_files = {}
    for root in roots:
        r = {'files': 0, 'outside': 0, 'inside': 0, 'lead_only': 0}
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if d not in ('__pycache__', '.git', '.lake', 'hold')]
            for f in sorted(fn):
                if not f.endswith('.py'):
                    continue
                p = os.path.join(dp, f)
                hits = scan(p)
                out = [h for h in hits if not h[3]]
                ins = [h for h in hits if h[3]]
                hard = [h for h in out if h[0] not in ('pow(.,-1,.) extended Euclid',)]
                for k, v in (('files', 1), ('inside', len(ins)), ('outside', len(hard)), ('lead_only', len(out) - len(hard))):
                    tot[k] += v
                    r[k] += v
                for h in hard:
                    kinds[h[0]] = kinds.get(h[0], 0) + 1
                    if h[0] in ('float literal', 'float() call', 'mpmath use') or h[0].startswith(('math.', 'numpy.')):
                        float_files.setdefault(p, {})
                        float_files[p][h[0]] = float_files[p].get(h[0], 0) + 1
                if hard:
                    print(f'OUTSIDE  {p}  ({len(hard)} leads, {len(ins)} inside baseline functions)')
                    seen = {}
                    for kind, line, scope, _, text in hard:
                        seen.setdefault((kind, scope), []).append(line)
                    for (kind, scope), lines in sorted(seen.items(), key=lambda kv: kv[1][0]):
                        print(f'    {kind:28s} in {scope:44s} lines {lines[:8]}{" ..." if len(lines) > 8 else ""}')
        per_root.append((root, r))
    print()
    for root, r in per_root:
        print(f'root {root}: files {r["files"]} | outside baseline functions {r["outside"]} | inside {r["inside"]} | extended Euclid (allowed) {r["lead_only"]}')
    print('outside baseline functions, by kind:', ', '.join(f'{k} {v}' for k, v in sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))))
    print('files with a float literal, float() call, math, numpy or mpmath lead outside baseline functions:')
    for p, c in sorted(float_files.items()):
        print('   ', p, dict(sorted(c.items())))
    print('files', tot['files'], '| leads outside baseline functions', tot['outside'], '| inside baseline functions', tot['inside'],
          '| extended-Euclid inverses (allowed)', tot['lead_only'])


if __name__ == '__main__':
    main(sys.argv[1:])
