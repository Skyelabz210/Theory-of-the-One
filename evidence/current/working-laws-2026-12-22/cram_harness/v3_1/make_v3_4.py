"""Builds cram_contract_v3_4.py from cram_contract_v3_3.py (Claude, 28 December 2026). Run from this folder.
v3_3 stays byte for byte as it is: preflight.py and d8_run/d8_conformant.py pin its hash."""
s = open('cram_contract_v3_3.py').read()


def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)


rep('"""[v3.3 PATCH NOTES', '''"""[v3.4 PATCH NOTES, built from v3.3 by make_v3_4.py (Claude, 28 Dec 2026):
 (1) step_add() lifts the tower itself, to the next rung (P, P + 1), before a step passes the top rung; v3.3 refused that step.
 (2) Config stores the moduli before checking them, so sisters, carried rails and lanes given as generators are kept.]
[v3.3 PATCH NOTES''')
rep('''        for v in list(sisters) + list(carried) + list(extension):
''', '''        self.sisters = tuple(sisters)       # stored before the check, so a generator is read once
        self.carried = tuple(carried)
        self.extension = tuple(extension)

        for v in self.sisters + self.carried + self.extension:
''')
rep('''                raise ContractViolation(f"gate 1: modulus {v!r} is not an integer >= 2")

        self.sisters = tuple(sisters)
        self.carried = tuple(carried)
        self.extension = tuple(extension)
''', '''                raise ContractViolation(f"gate 1: modulus {v!r} is not an integer >= 2")
''')
rep('''    def step_add(self, v, event):
        if not isinstance(v, int) or isinstance(v, bool):
            raise ContractViolation(f"gate 2 (A1): step_add requires an exact integer, got {v!r}")
''', '''    def _source_read(self):
        """rung + E*W of the admitted readings, or None when the sisters cannot tell the sign. Nothing is stored."""
        self.admit()
        fits = [e for e, bad in self._winding_misfits().items() if not bad]
        if len(fits) > 1:
            return None
        rung = self._tower_value() if self.cfg.tower else self.g.val + M * ((self.g.val - self.adj.val) % A_ADJ)
        return rung + fits[0] * self.cfg.window_limit

    def _lifted(self, x):
        """The same source on the next rung (P, P + 1). Every other tray keeps its reading."""
        c = self.cfg
        cfg = Config(c.sisters, c.carried, c.extension, len(c.tower) + 1, c.signed)
        a_t = cfg.tower[-1][1]
        rungs = {**self.tower_readings, a_t: Reading(a_t, x, self.source, self.event)}
        return State(cfg, self.lanes, self.g, self.sis, self.car, self.adj, rungs, self.source, self.event, self.ledger)

    def step_add(self, v, event):
        if not isinstance(v, int) or isinstance(v, bool):
            raise ContractViolation(f"gate 2 (A1): step_add requires an exact integer, got {v!r}")

        # the tower lifts itself before the step passes the top rung (AGENTS.md, Update Law)
        x, w = self._source_read(), self.cfg.window_limit
        if x is not None and (x + v >= w or (self.cfg.signed and x + v < -w)):
            return self._lifted(x).step_add(v, event)
''')
open('cram_contract_v3_4.py', 'w').write(s)
