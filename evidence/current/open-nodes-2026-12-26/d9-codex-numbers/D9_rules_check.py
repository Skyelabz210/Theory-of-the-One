#!/usr/bin/env python3
"""D9_rules_check.py  (agent codexD9)  Syntax-tree scan of the codexD9 scripts for his rules A1 and A2:
floating-point literals, true division, float()/math sqrt-log-exp calls, and three-argument pow calls (printed with their source, to show the exponent).
Usage: python3 -I D9_rules_check.py <outdir>   (scans the D9_*.py files in outdir)"""
import ast, os, sys
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
FILES = ['D9_factor_tables.py', 'D9_extensions.py', 'D9_slip_test.py', 'D9_image_readings.py', 'D9_cofactors.py']
tot = dict(floatlit=0, truediv=0, floatcall=0, mathcall=0, pow3=0)
for fn in FILES:
    src = open(os.path.join(OUT, fn), encoding='utf-8').read()
    tree = ast.parse(src)
    c = dict(floatlit=0, truediv=0, floatcall=0, mathcall=0, pow3=0)
    pows = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            c['floatlit'] += 1
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            c['truediv'] += 1
        if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Div):
            c['truediv'] += 1
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id == 'float':
                c['floatcall'] += 1
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in ('math', 'np', 'numpy') and f.attr in ('sqrt', 'log', 'log2', 'log10', 'exp', 'pow', 'float64', 'float32', 'floor_divide_float'):
                c['mathcall'] += 1
            if isinstance(f, ast.Name) and f.id == 'pow' and len(node.args) == 3:
                c['pow3'] += 1
                pows.append((node.lineno, ast.get_source_segment(src, node)))
    for k in tot:
        tot[k] += c[k]
    print(f'{fn}: float literals {c["floatlit"]} | true divisions {c["truediv"]} | float() calls {c["floatcall"]} | math/numpy float calls {c["mathcall"]} | three-argument pow calls {c["pow3"]}', pows)
print('total:', tot)
