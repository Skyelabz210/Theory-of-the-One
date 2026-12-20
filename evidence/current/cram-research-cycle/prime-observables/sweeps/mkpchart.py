"""Derive pchart.py from the delivered chart.py by seven asserted, mechanical edits.
Everything else in the producer is byte-for-byte the delivered code."""
import sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text()
edits = [
 ("P = 11\n", "import os\nP = int(os.environ.get('CRAM_P', '11'))\nBACK = int(os.environ.get('CRAM_BASE', '10000'))\n"),
 ("    def __init__(self, cap, shape):\n", "    def __init__(self, cap, shape, seed=(1, -1, 0, 0)):\n"),
 ("        self.x = [1,self.mod-1,0,0]\n",
  "        d0, d1, j0, j1 = seed\n"
  "        if any(BACK + d == 0 for d in (d0, d1, -d0-d1)):\n"
  "            raise ValueError('initial physical density is zero')\n"
  "        self.initial_rest = j0 == 0 and j1 == 0\n"
  "        self.x = [v % self.mod for v in seed]\n"),
 ("        if self.t==0:\n", "        if self.t==0 and self.initial_rest:\n"),
 ("        background=0 if self.e>=cap else 10000*P**self.e\n", "        background=0 if self.e>=cap else BACK*P**self.e\n"),
 ("                shift=self.e-v\n                ru=(D//P**v + (0 if shift>=cap else 10000*P**shift))%ring\n",
  "                shift=self.e-v\n                ru=(D//P**v + (0 if shift>=cap else BACK*P**shift))%ring\n"),
 ("                total=D+10000*P**self.e\n", "                total=D+BACK*P**self.e\n"),
]
for a, b in edits:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
assert "10000" not in src.replace("BACK = int(os.environ.get('CRAM_BASE', '10000'))", "")
pathlib.Path(sys.argv[2]).write_text(src)
