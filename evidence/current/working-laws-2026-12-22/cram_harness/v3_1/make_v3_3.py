s=open('cram_contract_v3_2.py').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(s.count(old),old[:80]); s=s.replace(old,new)
rep('"""[v3.2 PATCH NOTES', '''"""[v3.3 PATCH NOTES, built from v3.2 by make_v3_3.py on the owner's 22 Dec 2026 instruction:
 (1) signed sources are native: T03f/T09 test one COMMON rung winding E in {0,-1}, so X in [-W, W) is admitted as written
     (W = M*A_ADJ or the tower top). E is read lazily from the sisters, never stored. Config(signed=False) pins E = 0.
 (2) transduce() and boundary_X() call admit() first: contradicting readings fail closed instead of returning a wrong value.
 (3) boundary_X() returns the authentic signed integer.  (4) transduce() also uses tower-rung readings, matching readable().
 (5) run_controls derives its targets from cfg.R (no preset list, never vacuous), samples both signs, tests every d=1 rail.]
[v3.2 PATCH NOTES''')
rep("def __init__(self, sisters, carried=(), extension=(), tower_rungs=0):","def __init__(self, sisters, carried=(), extension=(), tower_rungs=0, signed=True):")
rep("        self.R = lcm(*all_k_moduli)\n","""        self.R = lcm(*all_k_moduli)
        self.k_moduli = tuple(sorted({a for a in all_k_moduli if a > 1}))
        self.signed = bool(signed)
        self.windings = (0, -1) if self.signed else (0,)
        # the sisters can tell E = 0 from E = -1 iff some reading modulus does not divide the window W
        self.sign_resolvable = (not self.signed) or any(
            self.window_limit % m for m in self.sisters + self.carried + self.extension)
""")
a=s.index("        if self.cfg.tower:\n            cur_r = self._tower_value()\n            if cur_r % A_ADJ"); b=s.index("        return v\n\n    def admit(self):")
s=s[:a]+'''        if self.cfg.tower and self._tower_value() % A_ADJ != self.adj.val:
            v.append(("Tower", "gate 4 (Tower): tower rungs disagree with adjacent anchor"))

        fits = self._winding_misfits()
        if all(fits.values()):              # no common E fits every reading: name the misfits of the best E
            e_best = min(fits, key=lambda e: (len(fits[e]), -e))
            for tag, m in fits[e_best]:
                what = f"extension lane {m} fault detected" if tag == "T09" else f"defect D_{m} != 0"
                v.append((tag, f"gate 4 ({tag}): {what} (no common winding E in {self.cfg.windings})"))
'''+s[b:]
rep("    def admit(self):\n",'''    def _rung_residue(self, m):
        """Residue mod m of the rung representative in [0, W): r_A + A*kappa_full (never inverts A mod m)."""
        if self.cfg.tower:
            return self._tower_value() % m
        kappa = (self.g.val - self.adj.val) % M
        return (self.adj.val + A_ADJ * (kappa % m)) % m

    def _winding_misfits(self):
        """{E: [(tag, modulus), ...]} readings that contradict X = rung + E*W. An empty list means E fits every reading."""
        w = self.cfg.window_limit
        reads = [("T09", p, self.lanes[p].val) for p in self.cfg.extension]
        reads += [("T03f", a, r.val) for a, r in list(self.sis.items()) + list(self.car.items())]
        base = [(tag, m, val, self._rung_residue(m), w % m) for tag, m, val in reads]
        return {e: [(tag, m) for tag, m, val, r0, wm in base if (val - r0 - e * wm) % m] for e in self.cfg.windings}

    def winding_E(self):
        """Next rung's winding, read lazily from the sisters: 0 for [0, W), -1 for [-W, 0)."""
        ok = [e for e, bad in self._winding_misfits().items() if not bad]
        if not ok:
            raise ContractViolation("gate 4 (T03f): no winding E fits the sister readings")
        if len(ok) > 1:
            raise ContractViolation("gate 5: sign not resolvable, every sister modulus divides W; add a sister or use signed=False")
        self.ledger.record("EliminationFirst", "winding_E")
        return ok[0]

    def admit(self):
''')
rep("        s = self.sis[a_mod] if a_mod in self.sis else self.car[a_mod]\n","        s = next(d_[a_mod] for d_ in (self.sis, self.car, self.tower_readings) if a_mod in d_)\n")
rep('''        h = b // gcd(M, b)
        if h == 1:
            return self.g.val % b

        all_mods = list(self.sis) + list(self.car) + [A_ADJ]
''','''        self.admit()                        # fail closed on contradicting readings
        h = b // gcd(M, b)
        if h == 1:
            return self.g.val % b

        all_mods = list(self.sis) + list(self.car) + [A_ADJ] + [a_t for a_t in self.tower_readings if a_t != A_ADJ]
''')
rep('''        self.ledger.record("Materialization", "boundary_X")
        if self.cfg.tower:
            return self._tower_value()
        return self.g.val + M * self.K_star(self.adj, 1, 1)
''','''        """Authentic signed integer X = rung + E*W."""
        self.admit()
        self.ledger.record("Materialization", "boundary_X")
        rung = self._tower_value() if self.cfg.tower else self.g.val + M * self.K_star(self.adj, 1, 1)
        return rung + self.winding_E() * self.cfg.window_limit
''')
rep("def run_controls(cfg, oracle_targets=(23, 37, 89, 178, 260, 11960)):",'''def implied_targets(cfg):
    """Targets the config itself implies: every K modulus, every pair product (needs multi-sister combination),
    every declared modulus, R and L = M*R."""
    ks = cfg.k_moduli
    t = set(ks) | {lcm(p, q) for p in ks for q in ks} | set(cfg.sisters) | set(cfg.carried) | {A_ADJ, cfg.R, M * cfg.R}
    return tuple(sorted(t))


def _signed_samples(cfg, count):
    """Exact integers across the whole declared window, both signs when signed, plus the edges."""
    w = cfg.window_limit
    lo = -w if cfg.signed else 0
    span = w - lo
    pts = {0, 1, M - 1, M, w - 1, lo, lo + 1} | set(range(0, 700, 7))
    if cfg.signed:
        pts |= {-1, -M, -M - 1} | set(range(-700, 0, 7))
    return sorted(pts | {lo + (i * span) // count for i in range(count)})


def run_controls(cfg, oracle_targets=()):''')
a=s.index("    caught, total = 0, 0\n    for x in range(0, 200000, 97):"); b=s.index("    return rep\n",a)
s=s[:a]+'''    caught, total = 0, 0
    rails = [("car", c) for c in cfg.carried] + [("sis", c) for c in cfg.sisters if gcd(M, c) == 1] + [("adj", A_ADJ)]
    for x in _signed_samples(cfg, 2000):
        st = State.ingest(cfg, x, "ctl", 0)
        for kind, c in rails:
            car, sis, adj = st.car, st.sis, st.adj
            if kind == "car":
                car = {**car, c: Reading(c, car[c].val + 1, "ctl", 0)}
            elif kind == "sis":
                sis = {**sis, c: Reading(c, sis[c].val + 1, "ctl", 0)}
            else:
                adj = Reading(A_ADJ, adj.val + 1, "ctl", 0)
            mut = State(cfg, st.lanes, st.g, sis, car, adj, st.tower_readings, "ctl", 0)
            total += 1
            want = "Tower" if kind == "adj" and cfg.tower else "T03f"   # with a tower, A_ADJ is checked by the rung gate
            if want in {t for t, _ in mut.violations()}:
                caught += 1
    if caught != total:
        raise ContractViolation(f"control T03f failed: {total - caught}/{total} mutants not caught (K is derived from A_ADJ alone here; no sister gives a second derivation to compare)")
    rep["T03f_off_by_one_defect"] = f"{caught}/{total} REJECTED BY T03f over rails {[c for _, c in rails]}"

    targets = sorted(set(implied_targets(cfg)) | set(oracle_targets))
    tested = [b for b in targets if cfg.readable(b)]
    skipped = [b for b in targets if not cfg.readable(b)]
    if not tested:
        raise ContractViolation("oracle: no target tested (vacuous control)")
    samples = _signed_samples(cfg, 1500)
    for x in samples:
        st = State.ingest(cfg, x, "ctl", 1)
        for b in tested:
            if st.transduce(b) != x % b:
                raise ContractViolation(f"oracle: transduction to {b} failed at {x}")
        if cfg.sign_resolvable and st.boundary_X() != x:
            raise ContractViolation(f"oracle: boundary_X failed at {x}")
    unreadable = [b for b in range(2, 200) if not cfg.readable(b)][:5]
    for b in unreadable:
        try:
            base.transduce(b)
        except ContractViolation:
            continue
        raise ContractViolation(f"oracle: unreadable target {b} was answered")

    rep["oracle_tested_targets"] = tested
    rep["oracle_samples"] = f"{len(samples)} ({sum(x < 0 for x in samples)} negative)"
    rep["oracle_unreadable_refused"] = unreadable
    rep["oracle_skipped_unreadable"] = skipped
'''+s[b:]
open('cram_contract_v3_3.py','w').write(s)
